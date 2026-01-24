# yolo_detector.py
from typing import List, Dict, Optional
import numpy as np
from ultralytics import YOLO

from config import YOLO_MODEL_PATH, DEVICE, CONF_THRESHOLD
from logger import setup_logger

logger = setup_logger("YOLODetector")


# ---------------------------------------------------------
# Normalize / alias YOLO labels -> your rules labels
# ---------------------------------------------------------
CLASS_ALIASES = {
    # helmets
    "hard hat": "helmet",
    "hardhat": "helmet",
    "hard_hat": "helmet",
    "safety_helmet": "helmet",
    "helmet": "helmet",

    # vests
    "safety vest": "vest",
    "safety_vest": "vest",
    "high vis vest": "vest",
    "high-vis vest": "vest",
    "hi-vis vest": "vest",
    "reflective vest": "vest",
    "reflective_vest": "vest",
    "vest": "vest",

    # phones
    "cellphone": "cell phone",
    "mobile phone": "cell phone",
    "phone": "cell phone",
    "cell phone": "cell phone",

    # boots
    "safety boots": "safety_boots",
    "safety_boots": "safety_boots",
    "steel toe boots": "safety_boots",
    "steel_toe_boots": "safety_boots",
    "work boots": "safety_boots",
    "work_boots": "safety_boots",
    "boots": "safety_boots",

    # gloves
    "work gloves": "gloves",
    "work_gloves": "gloves",
    "safety gloves": "gloves",
    "safety_gloves": "gloves",
    "gloves": "gloves",

    # goggles
    "safety goggles": "goggles",
    "safety_goggles": "goggles",
    "eye protection": "goggles",
    "eye_protection": "goggles",
    "goggles": "goggles",

    # mask / respirator
    "face mask": "mask",
    "face_mask": "mask",
    "mask": "mask",
    "respirator": "mask",
    "n95": "mask",

    # face shield
    "face shield": "face_shield",
    "faceshield": "face_shield",
    "face_shield": "face_shield",

    # ear protection
    "ear plugs": "ear_protection",
    "earplugs": "ear_protection",
    "ear_plugs": "ear_protection",
    "ear muffs": "ear_protection",
    "earmuffs": "ear_protection",
    "hearing protection": "ear_protection",
    "hearing_protection": "ear_protection",

    # harness
    "safety harness": "harness",
    "safety_harness": "harness",
    "harness": "harness",
}


def normalize_class_name(name: str) -> str:
    n = (name or "").strip().lower().replace("-", " ").replace("_", " ")
    # collapse double spaces
    n = " ".join(n.split())
    # apply alias map (try exact, then original lower/strip)
    return CLASS_ALIASES.get(n, (name or "").strip().lower())


class YOLODetector:
    """
    Simple wrapper around ultralytics YOLO model.
    Adds:
      - class name normalization / aliasing for PPE
      - optional class filtering
    """

    def __init__(
        self,
        model_path: str = YOLO_MODEL_PATH,
        device: str = DEVICE,
        conf: float = CONF_THRESHOLD,
        allowed_classes: Optional[set] = None,  # optional filter
    ) -> None:
        logger.info(f"Loading YOLO model from '{model_path}' on device '{device}'...")
        self.model = YOLO(model_path)
        self.device = device
        self.conf = conf
        self.allowed_classes = allowed_classes

    def detect(self, frame: np.ndarray) -> List[Dict]:
        """
        Run YOLO on a single frame (OpenCV image).

        Returns:
            List[Dict] detections:
            {
                "class_id": int,
                "class_name": str,   # normalized (lowercase, aliased)
                "raw_class_name": str,
                "confidence": float,
                "bbox": [x1, y1, x2, y2]
            }
        """
        results = self.model.predict(
            frame,
            device=self.device,
            conf=self.conf,
            verbose=False,
        )

        detections: List[Dict] = []
        r = results[0]

        # If no boxes
        if r.boxes is None or len(r.boxes) == 0:
            logger.debug("Detected 0 objects")
            return detections

        for idx, box in enumerate(r.boxes):
            cls_id = int(box.cls)
            raw_name = str(r.names.get(cls_id, cls_id))
            cls_name = normalize_class_name(raw_name)
            score = float(box.conf)

            # additional guard
            if score < self.conf:
                continue

            # optional filtering
            if self.allowed_classes is not None and cls_name not in self.allowed_classes:
                continue

            x1, y1, x2, y2 = box.xyxy[0].tolist()

            detections.append(
                {
                    "det_id": idx,
                    "class_id": cls_id,
                    "raw_class_name": raw_name,
                    "class_name": cls_name,
                    "confidence": score,
                    "bbox": [x1, y1, x2, y2],
                }
            )

        logger.debug(f"Detected {len(detections)} objects")
        return detections
