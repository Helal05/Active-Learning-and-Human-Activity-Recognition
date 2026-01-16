# yolo_detector.py
from typing import List, Dict
import numpy as np
from ultralytics import YOLO

from config import YOLO_MODEL_PATH, DEVICE, CONF_THRESHOLD
from logger import setup_logger

logger = setup_logger("YOLODetector")


class YOLODetector:
    """
    Simple wrapper around YOLO11x model.
    """

    def __init__(
        self,
        model_path: str = YOLO_MODEL_PATH,
        device: str = DEVICE,
        conf: float = CONF_THRESHOLD,
    ) -> None:
        logger.info(f"Loading YOLO model from '{model_path}' on device '{device}'...")
        self.model = YOLO(model_path)
        self.device = device
        self.conf = conf

    def detect(self, frame: np.ndarray) -> List[Dict]:
        """
        Run YOLO on a single frame (OpenCV image).

        Returns:
            List of detections, each:
            {
                "class_id": int,
                "class_name": str,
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

        for box in r.boxes:
            cls_id = int(box.cls)
            cls_name = r.names[cls_id]
            score = float(box.conf)

            x1, y1, x2, y2 = box.xyxy[0].tolist()

            detections.append(
                {
                    "class_id": cls_id,
                    "class_name": cls_name,
                    "confidence": score,
                    "bbox": [x1, y1, x2, y2],
                }
            )

        logger.info(f"Detected {len(detections)} objects")
        return detections
