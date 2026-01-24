import os
os.environ["ULTRALYTICS_AUTOINSTALL"] = "false"
os.environ["YOLO_AUTOINSTALL"] = "false"

from ultralytics import YOLO
import numpy as np
from typing import List, Dict, Tuple, Optional
from logger import setup_logger
from yolo_detector import normalize_class_name
import torch

logger = setup_logger("PoseDetector")


def _iou(a, b) -> float:
    xA = max(a[0], b[0]); yA = max(a[1], b[1])
    xB = min(a[2], b[2]); yB = min(a[3], b[3])
    interW = max(0, xB - xA); interH = max(0, yB - yA)
    inter = interW * interH
    areaA = max(0, a[2]-a[0]) * max(0, a[3]-a[1])
    areaB = max(0, b[2]-b[0]) * max(0, b[3]-b[1])
    return inter / float(areaA + areaB - inter + 1e-6)


class SimpleIoUTracker:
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

        logger.info(f"Using device: {self.device}")

        logger.info(f"Loading detection model: {detection_model}")
        self.detector = YOLO(detection_model)

        logger.info(f"Loading pose model: {pose_model}")
        self.pose_model = YOLO(pose_model)

        self.use_half = self.device == "cuda"

        # ✅ IMPORTANT: disable ByteTrack to avoid lap auto-install
        self._bytetrack_available = False
        self._simple_tracker = SimpleIoUTracker(iou_thresh=0.3, max_lost=30)

        logger.info("✅ Models loaded successfully (ByteTrack disabled, using IoU Tracker)")

    def _predict_safe(self, model: YOLO, frame: np.ndarray):
        if self.use_half:
            try:
                return model(frame, device=self.device, conf=self.conf, verbose=False, half=True)
            except TypeError:
                return model(frame, device=self.device, conf=self.conf, verbose=False)
        return model(frame, device=self.device, conf=self.conf, verbose=False)

    def detect_with_pose(self, frame: np.ndarray) -> Tuple[List[Dict], Optional[np.ndarray]]:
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
                    "class_name": cls_name,  # normalized name
                    "raw_class_name": raw_cls_name,  # keep original for debugging
                    "confidence": conf, 
                    "bbox": bbox
                })

        pose_results = self._predict_safe(self.pose_model, frame)

        keypoints = None
        for r in pose_results:
            if r.keypoints is not None and len(r.keypoints.data) > 0:
                keypoints = r.keypoints.data.cpu().numpy()
                break

        return detections, keypoints

    def track_persons(self, frame: np.ndarray) -> List[Dict]:
        det_results = self.detector.predict(
            frame,
            device=self.device,
            conf=self.conf,
            verbose=False,
            classes=[0],  # person
        )

        persons = []
        r = det_results[0]
        for b in r.boxes:
            bbox = b.xyxy[0].tolist()
            conf = float(b.conf)
            persons.append({"bbox": bbox, "confidence": conf})

        tracked = self._simple_tracker.update(persons)
        return [{"track_id": t["track_id"], "bbox": t["bbox"], "confidence": t["confidence"]} for t in tracked]
