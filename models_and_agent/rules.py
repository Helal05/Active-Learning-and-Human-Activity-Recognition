# rules.py
from typing import List, Dict, Tuple, Optional
import math
import numpy as np
from keypoint_utils import is_phone_in_hand, get_hands_regions, get_feet_regions

PERSON_CLASSES = {"person"}
HELMET_CLASSES = {"helmet", "hardhat"}
VEST_CLASSES = {"vest", "safety_vest"}
PHONE_CLASSES = {"cell phone", "phone"}
FORKLIFT_CLASSES = {"forklift", "truck"}

def iou(boxA, boxB) -> float:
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
    frame_shape: Optional[Tuple[int, int]] = None,
    har_states: Optional[List[Dict]] = None,   # ✅ NEW
) -> List[Dict]:
    persons = []
    helmets = []
    vests = []
    phones = []
    forklifts = []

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
        elif cls in FORKLIFT_CLASSES:
            forklifts.append(det)

    violations: List[Dict] = []

    # Rule 1: NO_HELMET
    for p in persons:
        p_box = p["bbox"]
        has_helmet = any(iou(p_box, h["bbox"]) > 0.1 for h in helmets)
        if not has_helmet:
            violations.append({
                "frame_id": frame_id,
                "type": "NO_HELMET",
                "severity": "HIGH",
                "description": "Person without helmet detected.",
                "person_bbox": p_box,
                "track_id": p.get("track_id"),
            })

    # Rule 2: NO_VEST
    for p in persons:
        p_box = p["bbox"]
        has_vest = any(iou(p_box, v["bbox"]) > 0.1 for v in vests)
        if not has_vest:
            violations.append({
                "frame_id": frame_id,
                "type": "NO_VEST",
                "severity": "MEDIUM",
                "description": "Person without safety vest detected.",
                "person_bbox": p_box,
                "track_id": p.get("track_id"),
            })

    # Rule: BENDING_TOO_LONG (HAR)
    if har_states:
        for hs in har_states:
            # hs: {track_id, bending_seconds, back_angle, bbox}
            if hs.get("bending_seconds", 0) >= 10.0:
                violations.append({
                    "frame_id": frame_id,
                    "type": "BENDING_TOO_LONG",
                    "severity": "MEDIUM",
                    "description": f"Worker bending for {hs['bending_seconds']:.1f}s (possible unsafe posture).",
                    "person_bbox": hs.get("bbox"),
                    "track_id": hs.get("track_id"),
                    "back_angle": hs.get("back_angle"),
                })

    # Existing keypoint rules
    if keypoints is not None and len(keypoints) > 0 and frame_shape is not None:
        # PHONE_USAGE
        for phone in phones:
            phone_box = phone["bbox"]
            for i, person_kp in enumerate(keypoints):
                if is_phone_in_hand(person_kp, phone_box, threshold=50):
                    person_bbox = persons[i]["bbox"] if i < len(persons) else None
                    violations.append({
                        "frame_id": frame_id,
                        "type": "PHONE_USAGE",
                        "severity": "MEDIUM",
                        "description": "Person using cell phone detected.",
                        "person_bbox": person_bbox,
                        "phone_bbox": phone_box,
                        "track_id": persons[i].get("track_id") if i < len(persons) else None,
                    })
                    break

        # NO_GLOVES (needs VLM later)
        for i, person_kp in enumerate(keypoints):
            person_bbox = persons[i]["bbox"] if i < len(persons) else None
            hands = get_hands_regions(person_kp, frame_shape)
            if len(hands) > 0:
                violations.append({
                    "frame_id": frame_id,
                    "type": "NO_GLOVES",
                    "severity": "MEDIUM",
                    "description": "Person possibly without gloves (needs verification).",
                    "person_bbox": person_bbox,
                    "hands_regions": hands,
                    "needs_vlm_check": True,
                    "track_id": persons[i].get("track_id") if i < len(persons) else None,
                })

        # NO_SAFETY_BOOTS (needs VLM later)
        for i, person_kp in enumerate(keypoints):
            person_bbox = persons[i]["bbox"] if i < len(persons) else None
            feet = get_feet_regions(person_kp, frame_shape)
            if len(feet) > 0:
                violations.append({
                    "frame_id": frame_id,
                    "type": "NO_SAFETY_BOOTS",
                    "severity": "MEDIUM",
                    "description": "Person possibly without safety boots (needs verification).",
                    "person_bbox": person_bbox,
                    "feet_regions": feet,
                    "needs_vlm_check": True,
                    "track_id": persons[i].get("track_id") if i < len(persons) else None,
                })

    return violations
