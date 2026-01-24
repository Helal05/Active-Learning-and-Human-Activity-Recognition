"""
Video Processing Service
Handles real-time video processing, violation detection, and HAR
Adapted from models_and_agent/
"""

import os
os.environ["ULTRALYTICS_AUTOINSTALL"] = "false"
os.environ["YOLO_AUTOINSTALL"] = "false"

import cv2
import numpy as np
from typing import List, Dict, Tuple, Optional
from collections import deque
from dataclasses import dataclass
import math
import torch
from ultralytics import YOLO
import threading
import time
from queue import Queue

# VLM Integration (optional)
try:
    from vlm_ppe_classifier import verify_ppe_with_vlm, enable_vlm_verification, verify_gloves_vlm, verify_boots_vlm
    VLM_AVAILABLE = True
except ImportError:
    VLM_AVAILABLE = False
    print("[VideoProcessor] VLM classifier not available (optional)")


# ==================== YOLO Detector ====================

def _iou(a, b) -> float:
    """Calculate IoU between two boxes"""
    xA = max(a[0], b[0]); yA = max(a[1], b[1])
    xB = min(a[2], b[2]); yB = min(a[3], b[3])
    interW = max(0, xB - xA); interH = max(0, yB - yA)
    inter = interW * interH
    areaA = max(0, a[2]-a[0]) * max(0, a[3]-a[1])
    areaB = max(0, b[2]-b[0]) * max(0, b[3]-b[1])
    return inter / float(areaA + areaB - inter + 1e-6)


class SimpleIoUTracker:
    """Simple IoU-based object tracker"""
    def __init__(self, iou_thresh: float = 0.3, max_lost: int = 30):
        self.iou_thresh = iou_thresh
        self.max_lost = max_lost
        self.next_id = 1
        self.tracks = {}  # id -> {"bbox":..., "lost":...}

    def update(self, detections: List[Dict]) -> List[Dict]:
        updated = []
        used_ids = set()

        for det in detections:
            bbox = det["bbox"]
            best_id = None
            best_score = 0.0

            for tid, t in self.tracks.items():
                if tid in used_ids:
                    continue
                score = _iou(bbox, t["bbox"])
                if score > best_score:
                    best_score = score
                    best_id = tid

            if best_id is not None and best_score >= self.iou_thresh:
                self.tracks[best_id]["bbox"] = bbox
                self.tracks[best_id]["lost"] = 0
                used_ids.add(best_id)
                updated.append({**det, "track_id": best_id})
            else:
                tid = self.next_id
                self.next_id += 1
                self.tracks[tid] = {"bbox": bbox, "lost": 0}
                used_ids.add(tid)
                updated.append({**det, "track_id": tid})

        for tid in list(self.tracks.keys()):
            if tid not in used_ids:
                self.tracks[tid]["lost"] += 1
                if self.tracks[tid]["lost"] > self.max_lost:
                    del self.tracks[tid]

        return updated


class UnifiedDetector:
    """YOLO-based detector for objects and poses"""
    def __init__(
        self,
        detection_model: str = "yolo11x.pt",
        pose_model: str = "yolo11x-pose.pt",
        device: str = "auto",
        conf_threshold: float = 0.3,
    ):
        self.conf = conf_threshold

        if device == "auto":
            self.device = "cuda" if torch.cuda.is_available() else "cpu"
        else:
            self.device = device

        print(f"[UnifiedDetector] Using device: {self.device}")

        print(f"[UnifiedDetector] Loading detection model: {detection_model}")
        self.detector = YOLO(detection_model)

        print(f"[UnifiedDetector] Loading pose model: {pose_model}")
        self.pose_model = YOLO(pose_model)

        self.use_half = self.device == "cuda"
        self._simple_tracker = SimpleIoUTracker(iou_thresh=0.3, max_lost=30)

        print("[UnifiedDetector] ✅ Models loaded successfully")

    def _predict_safe(self, model: YOLO, frame: np.ndarray):
        if self.use_half:
            try:
                return model(frame, device=self.device, conf=self.conf, verbose=False, half=True)
            except TypeError:
                return model(frame, device=self.device, conf=self.conf, verbose=False)
        return model(frame, device=self.device, conf=self.conf, verbose=False)

    def detect_with_pose(self, frame: np.ndarray) -> Tuple[List[Dict], Optional[np.ndarray]]:
        """Detect objects and keypoints"""
        det_results = self._predict_safe(self.detector, frame)

        detections: List[Dict] = []
        for r in det_results:
            for box in r.boxes:
                cls_id = int(box.cls)
                raw_cls_name = r.names[cls_id]
                cls_name = normalize_class_name(raw_cls_name)  # ✅ Apply normalization
                conf = float(box.conf)
                bbox = box.xyxy[0].tolist()
                detections.append({
                    "class_id": cls_id,
                    "class_name": cls_name,  # Normalized name
                    "raw_class_name": raw_cls_name,  # Original for debugging
                    "confidence": conf,
                    "bbox": bbox
                })

        # Track persons
        person_detections = [d for d in detections if d["class_name"] == "person"]
        tracked_persons = self._simple_tracker.update(person_detections)
        
        # Update track_id in detections
        for det in detections:
            if det["class_name"] == "person":
                for tp in tracked_persons:
                    if det["bbox"] == tp["bbox"]:
                        det["track_id"] = tp["track_id"]

        pose_results = self._predict_safe(self.pose_model, frame)

        keypoints = None
        for r in pose_results:
            if r.keypoints is not None and len(r.keypoints.data) > 0:
                keypoints = r.keypoints.data.cpu().numpy()
                break

        return detections, keypoints


# ==================== HAR Buffer ====================

# YOLO-Pose COCO keypoints indices
LS, RS, LH, RH, LK, RK = 5, 6, 11, 12, 13, 14
LW, RW = 9, 10  # Left/Right Wrist
LA, RA = 15, 16  # Left/Right Ankle

def _kp_xy(person_kp: np.ndarray, idx: int):
    x, y, c = person_kp[idx]
    return (float(x), float(y), float(c))

def angle(a, b, c) -> float:
    """Calculate angle ABC in degrees"""
    ax, ay = a; bx, by = b; cx, cy = c
    ab = (ax - bx, ay - by)
    cb = (cx - bx, cy - by)
    dot = ab[0]*cb[0] + ab[1]*cb[1]
    mag1 = math.hypot(ab[0], ab[1]) + 1e-6
    mag2 = math.hypot(cb[0], cb[1]) + 1e-6
    cosang = max(-1.0, min(1.0, dot/(mag1*mag2)))
    return math.degrees(math.acos(cosang))

def compute_back_angle(person_kp: np.ndarray) -> Optional[float]:
    """Compute back bending angle"""
    ls = _kp_xy(person_kp, LS); rs = _kp_xy(person_kp, RS)
    lh = _kp_xy(person_kp, LH); rh = _kp_xy(person_kp, RH)
    lk = _kp_xy(person_kp, LK); rk = _kp_xy(person_kp, RK)

    confs = [ls[2], rs[2], lh[2], rh[2], lk[2], rk[2]]
    if min(confs) < 0.3:
        return None

    shoulder = ((ls[0]+rs[0])/2, (ls[1]+rs[1])/2)
    hip      = ((lh[0]+rh[0])/2, (lh[1]+rh[1])/2)
    knee     = ((lk[0]+rk[0])/2, (lk[1]+rk[1])/2)
    return angle(shoulder, hip, knee)

@dataclass
class PersonState:
    track_id: int
    back_angle: Optional[float]
    is_bending: bool
    bending_seconds: float

class HARBuffer:
    """Human Activity Recognition buffer for tracking bending duration"""
    def __init__(self, fps: float, maxlen: int = 60, bending_angle_thresh: float = 120.0):
        self.fps = fps
        self.maxlen = maxlen
        self.bending_angle_thresh = bending_angle_thresh
        self.history: Dict[int, deque] = {}

    def update(self, track_id: int, person_kp: np.ndarray) -> PersonState:
        ang = compute_back_angle(person_kp)
        is_bend = (ang is not None and ang < self.bending_angle_thresh)

        if track_id not in self.history:
            self.history[track_id] = deque(maxlen=self.maxlen)

        prev = self.history[track_id][-1] if self.history[track_id] else None

        if is_bend:
            prev_bending = prev.bending_seconds if (prev and prev.is_bending) else 0.0
            bending_seconds = prev_bending + (1.0 / max(self.fps, 1e-6))
        else:
            bending_seconds = 0.0

        st = PersonState(
            track_id=track_id,
            back_angle=ang,
            is_bending=is_bend,
            bending_seconds=bending_seconds
        )
        self.history[track_id].append(st)
        return st


# ==================== Rules Engine ====================

# PPE Class Definitions (Enhanced - sync with models_and_agent/rules.py)
PERSON_CLASSES = {"person"}

HELMET_CLASSES = {"helmet", "hardhat", "hard hat", "safety helmet", "safety_helmet"}
VEST_CLASSES = {"vest", "safety_vest", "high_vis_vest", "hi-vis vest", "reflective_vest", "safety vest", "high vis vest"}

GLOVES_CLASSES = {"gloves", "safety_gloves", "work_gloves", "safety gloves", "work gloves"}
BOOTS_CLASSES = {"safety_boots", "boots", "work_boots", "steel_toe_boots", "safety boots", "steel toe boots"}

GOGGLES_CLASSES = {"goggles", "safety_goggles", "eye_protection", "safety goggles", "eye protection"}
FACE_SHIELD_CLASSES = {"face_shield", "faceshield", "face shield"}
MASK_CLASSES = {"mask", "respirator", "n95", "face_mask", "face mask"}

EAR_PROTECTION_CLASSES = {"earmuffs", "ear_plugs", "earplugs", "hearing_protection", "ear muffs", "ear plugs", "hearing protection"}
HARNESS_CLASSES = {"harness", "safety_harness", "safety harness"}

PHONE_CLASSES = {"cell phone", "phone", "cellphone", "mobile phone"}
FORKLIFT_CLASSES = {"forklift", "truck"}

# Class Name Normalization (sync with models_and_agent/yolo_detector.py)
CLASS_ALIASES = {
    # Helmets
    "hard hat": "helmet", "hardhat": "helmet", "hard_hat": "helmet",
    "safety_helmet": "helmet", "safety helmet": "helmet", "helmet": "helmet",
    
    # Vests
    "safety vest": "vest", "safety_vest": "vest", "high vis vest": "vest",
    "high-vis vest": "vest", "hi-vis vest": "vest", "reflective vest": "vest",
    "reflective_vest": "vest", "vest": "vest",
    
    # Phones
    "cellphone": "cell phone", "mobile phone": "cell phone", "phone": "cell phone",
    "cell phone": "cell phone",
    
    # Boots
    "safety boots": "safety_boots", "safety_boots": "safety_boots",
    "steel toe boots": "safety_boots", "steel_toe_boots": "safety_boots",
    "work boots": "safety_boots", "work_boots": "safety_boots", "boots": "safety_boots",
    
    # Gloves
    "work gloves": "gloves", "work_gloves": "gloves",
    "safety gloves": "gloves", "safety_gloves": "gloves", "gloves": "gloves",
    
    # Goggles
    "safety goggles": "goggles", "safety_goggles": "goggles",
    "eye protection": "goggles", "eye_protection": "goggles", "goggles": "goggles",
    
    # Mask
    "face mask": "mask", "face_mask": "mask", "mask": "mask",
    "respirator": "mask", "n95": "mask",
    
    # Face Shield
    "face shield": "face_shield", "faceshield": "face_shield", "face_shield": "face_shield",
    
    # Ear Protection
    "ear plugs": "ear_protection", "earplugs": "ear_protection", "ear_plugs": "ear_protection",
    "ear muffs": "ear_protection", "earmuffs": "ear_protection",
    "hearing protection": "ear_protection", "hearing_protection": "ear_protection",
    
    # Harness
    "safety harness": "harness", "safety_harness": "harness", "harness": "harness",
}

def normalize_class_name(name: str) -> str:
    """Normalize class name using alias map"""
    n = (name or "").strip().lower().replace("-", " ").replace("_", " ")
    n = " ".join(n.split())  # Collapse double spaces
    return CLASS_ALIASES.get(n, (name or "").strip().lower())

def iou(boxA, boxB) -> float:
    """IoU for overlap checking"""
    xA = max(boxA[0], boxB[0]); yA = max(boxA[1], boxB[1])
    xB = min(boxA[2], boxB[2]); yB = min(boxA[3], boxB[3])
    interW = max(0, xB - xA); interH = max(0, yB - yA)
    interArea = interW * interH
    boxAArea = max(0, boxA[2] - boxA[0]) * max(0, boxA[3] - boxA[1])
    boxBArea = max(0, boxB[2] - boxB[0]) * max(0, boxB[3] - boxB[1])
    denom = float(boxAArea + boxBArea - interArea + 1e-6)
    return interArea / denom

def evaluate_violations(
    frame_id: int,
    detections: List[Dict],
    keypoints: Optional[np.ndarray] = None,
    har_states: Optional[List[PersonState]] = None,
) -> List[Dict]:
    """Evaluate safety violations based on detections"""
    persons, helmets, vests = [], [], []
    gloves, boots = [], []
    goggles, face_shields, masks = [], [], []
    ear_protection, harnesses = [], []
    phones, forklifts = [], []
    laptops = [] # Add laptop detection

    for det in detections:
        cls = det["class_name"].lower()
        if cls in PERSON_CLASSES:
            persons.append(det)
        elif cls in HELMET_CLASSES:
            helmets.append(det)
        elif cls in VEST_CLASSES:
            vests.append(det)
        elif cls in PHONE_CLASSES:
            phones.append(det)
        elif cls == "laptop":  # Add laptop detection
            laptops.append(det)

    violations: List[Dict] = []

    # Rule 1 & 2: NO_HELMET / NO_VEST (with optional VLM verification)
    for p in persons:
        p_box = p["bbox"]
        has_helmet_yolo = any(iou(p_box, h["bbox"]) > 0.1 for h in helmets)
        has_vest_yolo = any(iou(p_box, v["bbox"]) > 0.1 for v in vests)
        
        # Optional: Verify with VLM for higher accuracy
        # Note: VLM is disabled by default (set USE_VLM=True in vlm_ppe_classifier.py)
        has_helmet = has_helmet_yolo
        has_vest = has_vest_yolo
        
        # Add NO_HELMET violation
        if not has_helmet:
            violations.append({
                "frame_id": frame_id,
                "type": "NO_HELMET",
                "severity": "HIGH",
                "description": "Person without helmet detected.",
                "person_bbox": p_box,
                "track_id": p.get("track_id"),
                "confidence": p.get("confidence", 0.0)
            })
        
        # Add NO_VEST violation
        if not has_vest:
            violations.append({
                "frame_id": frame_id,
                "type": "NO_VEST",
                "severity": "MEDIUM",
                "description": "Person without safety vest detected.",
                "person_bbox": p_box,
                "track_id": p.get("track_id"),
                "confidence": p.get("confidence", 0.0)
            })
    
    # PPE Check 3: NO_GLOVES (Mandatory)
    for p in persons:
        p_box = p["bbox"]
        # Assume no gloves unless detected
        has_gloves = any(iou(p_box, g["bbox"]) > 0.03 for g in gloves)
        if not has_gloves:
            violations.append({
                "frame_id": frame_id,
                "type": "NO_GLOVES",
                "severity": "MEDIUM",
                "description": "Worker without safety gloves detected.",
                "person_bbox": p_box,
                "track_id": p.get("track_id"),
                "confidence": p.get("confidence", 0.0)
            })
    
    # PPE Check 4: NO_SAFETY_BOOTS (Mandatory)
    for p in persons:
        p_box = p["bbox"]
        # Assume no boots unless detected
        has_boots = any(iou(p_box, b["bbox"]) > 0.03 for b in boots)
        if not has_boots:
            violations.append({
                "frame_id": frame_id,
                "type": "NO_SAFETY_BOOTS",
                "severity": "MEDIUM",
                "description": "Worker without safety boots detected.",
                "person_bbox": p_box,
                "track_id": p.get("track_id"),
                "confidence": p.get("confidence", 0.0)
            })
    
    # PPE Check 5: NO_GOGGLES (Mandatory)
    for p in persons:
        p_box = p["bbox"]
        # Assume no goggles unless detected
        has_goggles = any(iou(p_box, g["bbox"]) > 0.03 for g in goggles)
        if not has_goggles:
            violations.append({
                "frame_id": frame_id,
                "type": "NO_GOGGLES",
                "severity": "MEDIUM",
                "description": "Worker without safety goggles/eye protection detected.",
                "person_bbox": p_box,
                "track_id": p.get("track_id"),
                "confidence": p.get("confidence", 0.0)
            })
    
    # PPE Check 6: NO_FACE_SHIELD (Mandatory)
    for p in persons:
        p_box = p["bbox"]
        # Assume no face shield unless detected
        has_face_shield = any(iou(p_box, fs["bbox"]) > 0.03 for fs in face_shields)
        if not has_face_shield:
            violations.append({
                "frame_id": frame_id,
                "type": "NO_FACE_SHIELD",
                "severity": "MEDIUM",
                "description": "Worker without face shield detected.",
                "person_bbox": p_box,
                "track_id": p.get("track_id"),
                "confidence": p.get("confidence", 0.0)
            })
    
    # PPE Check 7: NO_MASK (Mandatory)
    for p in persons:
        p_box = p["bbox"]
        # Assume no mask unless detected
        has_mask = any(iou(p_box, m["bbox"]) > 0.03 for m in masks)
        if not has_mask:
            violations.append({
                "frame_id": frame_id,
                "type": "NO_MASK",
                "severity": "MEDIUM",
                "description": "Worker without face mask/respirator detected.",
                "person_bbox": p_box,
                "track_id": p.get("track_id"),
                "confidence": p.get("confidence", 0.0)
            })
    
    # PPE Check 8: NO_EAR_PROTECTION (Mandatory)
    for p in persons:
        p_box = p["bbox"]
        # Assume no ear protection unless detected
        has_ear_protection = any(iou(p_box, ep["bbox"]) > 0.02 for ep in ear_protection)
        if not has_ear_protection:
            violations.append({
                "frame_id": frame_id,
                "type": "NO_EAR_PROTECTION",
                "severity": "LOW",
                "description": "Worker without hearing protection detected.",
                "person_bbox": p_box,
                "track_id": p.get("track_id"),
                "confidence": p.get("confidence", 0.0)
            })
    
    # PPE Check 9: NO_HARNESS (Mandatory)
    for p in persons:
        p_box = p["bbox"]
        # Assume no harness unless detected
        has_harness = any(iou(p_box, h["bbox"]) > 0.05 for h in harnesses)
        if not has_harness:
            violations.append({
                "frame_id": frame_id,
                "type": "NO_HARNESS",
                "severity": "HIGH",
                "description": "Worker without safety harness detected.",
                "person_bbox": p_box,
                "track_id": p.get("track_id"),
                "confidence": p.get("confidence", 0.0)
            })
    
    # Behavioral Violation: PHONE_USAGE (includes laptops)
    electronic_devices = phones + laptops  # Combine phones and laptops
    if len(electronic_devices) > 0:
        for device in electronic_devices:
            device_box = device["bbox"]
            device_type = "laptop" if device in laptops else "phone"
            for p in persons:
                p_box = p["bbox"]
                device_center = ((device_box[0] + device_box[2]) / 2, (device_box[1] + device_box[3]) / 2)
                person_center = ((p_box[0] + p_box[2]) / 2, (p_box[1] + p_box[3]) / 2)
                dist = ((device_center[0] - person_center[0])**2 + (device_center[1] - person_center[1])**2) ** 0.5
                
                if dist < 150:
                    violations.append({
                        "frame_id": frame_id,
                        "type": "PHONE_USAGE",
                        "severity": "MEDIUM",
                        "description": f"Worker using {device_type} in work area detected.",
                        "person_bbox": p_box,
                        "track_id": p.get("track_id"),
                        "phone_bbox": device_box
                    })
                    break
    
    # Safety Violation: FORKLIFT_PROXIMITY
    if len(forklifts) > 0:
        FORKLIFT_CLOSE_PX = 120
        for p in persons:
            p_box = p["bbox"]
            p_center = ((p_box[0] + p_box[2]) / 2, (p_box[1] + p_box[3]) / 2)
            
            for f in forklifts:
                f_box = f["bbox"]
                f_center = ((f_box[0] + f_box[2]) / 2, (f_box[1] + f_box[3]) / 2)
                dist = ((p_center[0] - f_center[0])**2 + (p_center[1] - f_center[1])**2) ** 0.5
                
                if dist < FORKLIFT_CLOSE_PX:
                    violations.append({
                        "frame_id": frame_id,
                        "type": "FORKLIFT_PROXIMITY",
                        "severity": "HIGH",
                        "description": f"Person dangerously close to forklift ({dist:.0f}px).",
                        "person_bbox": p_box,
                        "track_id": p.get("track_id"),
                        "forklift_bbox": f_box,
                        "distance_px": dist
                    })
                    break
    # Rule 3 & 4: NO_GLOVES / NO_SAFETY_BOOTS (using keypoints + optional VLM)
    if keypoints is not None and len(keypoints) > 0:
        persons_with_tracks = [d for d in persons if "track_id" in d]
        for i, person_kp in enumerate(keypoints):
            if i >= len(persons_with_tracks):
                break
                
            person = persons_with_tracks[i]
            p_box = person["bbox"]
            
            # Extract hand and feet regions from keypoints
            lw_x, lw_y, lw_c = person_kp[LW]  # Left wrist
            rw_x, rw_y, rw_c = person_kp[RW]  # Right wrist
            la_x, la_y, la_c = person_kp[LA]  # Left ankle  
            ra_x, ra_y, ra_c = person_kp[RA]  # Right ankle
            
            # Check gloves (if wrists visible)
            if VLM_AVAILABLE and (lw_c > 0.3 or rw_c > 0.3):
                # Create hand regions (approximate)
                hand_regions = []
                if lw_c > 0.3:
                    # Left hand region (below wrist)
                    hand_regions.append((int(lw_x-20), int(lw_y), int(lw_x+20), int(lw_y+40)))
                if rw_c > 0.3:
                    # Right hand region
                    hand_regions.append((int(rw_x-20), int(rw_y), int(rw_x+20), int(rw_y+40)))
                
                # Note: VLM is disabled by default, so this won't actually check
                # Set USE_VLM=True in vlm_ppe_classifier.py to enable
                has_gloves = all(verify_gloves_vlm(detections[0].get("frame", None) if detections else None, hr) 
                               for hr in hand_regions) if hand_regions else True
                
                if not has_gloves and hand_regions:
                    violations.append({
                        "frame_id": frame_id,
                        "type": "NO_GLOVES",
                        "severity": "MEDIUM",
                        "description": "Worker without safety gloves detected.",
                        "person_bbox": p_box,
                        "track_id": person.get("track_id"),
                        "vlm_verified": True
                    })
            
            # Check boots (if ankles visible)
            if VLM_AVAILABLE and (la_c > 0.3 or ra_c > 0.3):
                # Create foot regions (approximate)
                foot_regions = []
                if la_c > 0.3:
                    foot_regions.append((int(la_x-25), int(la_y), int(la_x+25), int(la_y+50)))
                if ra_c > 0.3:
                    foot_regions.append((int(ra_x-25), int(ra_y), int(ra_x+25), int(ra_y+50)))
                
                has_boots = all(verify_boots_vlm(detections[0].get("frame", None) if detections else None, fr)
                              for fr in foot_regions) if foot_regions else True
                
                if not has_boots and foot_regions:
                    violations.append({
                        "frame_id": frame_id,
                        "type": "NO_SAFETY_BOOTS",
                        "severity": "MEDIUM",
                        "description": "Worker without safety boots detected.",
                        "person_bbox": p_box,
                        "track_id": person.get("track_id"),
                        "vlm_verified": True
                    })

    # Rule: BENDING_TOO_LONG (HAR)
    if har_states:
        for hs in har_states:
            if hs.bending_seconds >= 10.0:
                violations.append({
                    "frame_id": frame_id,
                    "type": "BENDING_TOO_LONG",
                    "severity": "MEDIUM",
                    "description": f"Worker bending for {hs.bending_seconds:.1f}s (possible unsafe posture).",
                    "person_bbox": None,
                    "track_id": hs.track_id,
                    "back_angle": hs.back_angle,
                })

    return violations


# ==================== Video Processor ====================

class VideoProcessor:
    """Processes video frames and detects violations"""
    
    def __init__(self, camera_id: str, fps: int = 25):
        self.camera_id = camera_id
        self.fps = fps
        self.detector = UnifiedDetector(device="auto", conf_threshold=0.3)
        self.har_buffer = HARBuffer(fps=fps)
        self.frame_count = 0
        self.violation_queue = Queue()
        
    def process_frame(self, frame: np.ndarray) -> Tuple[np.ndarray, List[Dict]]:
        """
        Process a single frame
        Returns: (annotated_frame, violations)
        """
        self.frame_count += 1
        
        # Detect objects and poses
        detections, keypoints = self.detector.detect_with_pose(frame)
        
        # HAR processing
        har_states = []
        if keypoints is not None and len(keypoints) > 0:
            persons_with_tracks = [d for d in detections if d["class_name"] == "person" and "track_id" in d]
            for i, person_kp in enumerate(keypoints):
                if i < len(persons_with_tracks):
                    track_id = persons_with_tracks[i]["track_id"]
                    state = self.har_buffer.update(track_id, person_kp)
                    har_states.append(state)
        
        # Evaluate violations
        violations = evaluate_violations(
            frame_id=self.frame_count,
            detections=detections,
            keypoints=keypoints,
            har_states=har_states
        )
        
        # Add timestamp and camera_id to violations
        timestamp = time.time()
        for v in violations:
            v["camera_id"] = self.camera_id
            v["timestamp"] = timestamp
            self.violation_queue.put(v)
        
        # Annotate frame
        annotated_frame = self._draw_overlays(frame, detections, violations, keypoints)
        
        return annotated_frame, violations
    
    def _draw_overlays(
        self,
        frame: np.ndarray,
        detections: List[Dict],
        violations: List[Dict],
        keypoints: Optional[np.ndarray] = None,
    ) -> np.ndarray:
        """Draw bounding boxes and labels on frame"""
        img = frame.copy()

        # Draw detections
        for det in detections:
            x1, y1, x2, y2 = map(int, det["bbox"])
            cls = det["class_name"]
            conf = det["confidence"]
            cv2.rectangle(img, (x1, y1), (x2, y2), (0, 255, 0), 2)
            cv2.putText(
                img,
                f"{cls} {conf:.2f}",
                (x1, max(10, y1 - 5)),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.5,
                (0, 255, 0),
                1,
            )

        # Draw violations
        for v in violations:
            if v.get("person_bbox") is not None:
                x1, y1, x2, y2 = map(int, v["person_bbox"])
                color = (0, 0, 255) if v.get("severity") == "HIGH" else (0, 140, 255)
                cv2.rectangle(img, (x1, y1), (x2, y2), color, 2)
                text_y = min(img.shape[0] - 5, y2 + 18)
                cv2.putText(
                    img,
                    v.get("type", "VIOLATION"),
                    (x1, text_y),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.6,
                    color,
                    2,
                )

        # Draw keypoints and skeleton
        if keypoints is not None and len(keypoints) > 0:
            # COCO Keypoint Skeleton Connections
            # (index_a, index_b)
            skeleton = [
                (0, 1), (0, 2), (1, 3), (2, 4), # Head
                (5, 6), # Shoulders
                (5, 7), (7, 9), # Left Arm
                (6, 8), (8, 10), # Right Arm
                (11, 12), # Hips
                (5, 11), (6, 12), # Torso
                (11, 13), (13, 15), # Left Leg
                (12, 14), (14, 16) # Right Leg
            ]
            
            for person_kp in keypoints:
                # Draw Lines (Skeleton)
                for p1, p2 in skeleton:
                    if p1 < len(person_kp) and p2 < len(person_kp):
                        x1, y1, c1 = person_kp[p1]
                        x2, y2, c2 = person_kp[p2]
                        if c1 > 0.5 and c2 > 0.5:
                            # Yellow lines for limbs
                            cv2.line(img, (int(x1), int(y1)), (int(x2), int(y2)), (0, 255, 255), 2)

                # Draw Points (Joints)
                for i in range(17):
                    x, y, c = person_kp[i]
                    if c > 0.5:
                        # Cyan/Blue points for joints
                        cv2.circle(img, (int(x), int(y)), 4, (255, 255, 0), -1)

        return img
    
    def get_violations(self, max_items: int = 100) -> List[Dict]:
        """Get violations from queue"""
        violations = []
        while not self.violation_queue.empty() and len(violations) < max_items:
            violations.append(self.violation_queue.get())
        return violations
