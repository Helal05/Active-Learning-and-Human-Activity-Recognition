from typing import List, Dict, Tuple, Optional
import os
import glob
import cv2
import numpy as np

from config import FRAMES_DIR, ENABLE_VLM_VERIFICATION
from pose_detector import UnifiedDetector
from rules import evaluate_violations
from logger import setup_logger

# VLM verification imports (optional, only used if ENABLE_VLM_VERIFICATION=True)
if ENABLE_VLM_VERIFICATION:
    from vlm_ppe_classifier import (
        verify_gloves_vlm, 
        verify_boots_vlm, 
        verify_goggles_vlm,
        verify_mask_vlm,
        verify_ear_protection_vlm,
        verify_face_shield_vlm
    )
    from keypoint_utils import get_hands_regions, get_feet_regions, get_head_region

logger = setup_logger("VideoProcessor")


def get_frame_paths(frames_dir: str = FRAMES_DIR) -> List[str]:
    patterns = ["*.jpg", "*.jpeg", "*.png"]
    paths: List[str] = []
    for p in patterns:
        paths.extend(glob.glob(os.path.join(frames_dir, p)))
    paths.sort()
    return paths


def draw_overlays(
    frame: np.ndarray,
    detections: List[Dict],
    violations: List[Dict],
    keypoints: Optional[np.ndarray] = None,
    fps: Optional[float] = None,
    frame_id: Optional[int] = None,
) -> np.ndarray:
    img = frame.copy()

    # detections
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

    # violations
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

    # keypoints
    if keypoints is not None and len(keypoints) > 0:
        for person_kp in keypoints:
            for i in range(17):
                x, y, c = person_kp[i]
                if c > 0.5:
                    cv2.circle(img, (int(x), int(y)), 3, (255, 255, 0), -1)

    # timestamp
    if fps and frame_id is not None and fps > 0:
        t = frame_id / fps
        cv2.putText(
            img,
            f"{t:.2f}s",
            (10, 25),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (255, 255, 255),
            2,
        )

    return img


def verify_violations_with_vlm(
    frame: np.ndarray,
    violations: List[Dict],
    keypoints: Optional[np.ndarray] = None,
    frame_shape: Optional[Tuple[int, int]] = None,
) -> List[Dict]:
    """
    Verify violations flagged with 'needs_vlm_check' using VLM.
    Only processes violations if ENABLE_VLM_VERIFICATION is True.
    
    Returns:
        Updated violations list with VLM verification results
    """
    if not ENABLE_VLM_VERIFICATION:
        return violations
    
    if keypoints is None or frame_shape is None:
        logger.warning("VLM verification requires keypoints and frame_shape")
        return violations
    
    verified_violations = []
    
    for v in violations:
        # Only verify if flagged
        if not v.get("needs_vlm_check", False):
            verified_violations.append(v)
            continue
        
        v_type = v.get("type", "")
        extra = v.get("extra", {})
        
        # VLM verification based on violation type
        try:
            if v_type == "NO_GLOVES" and "hands_regions" in extra:
                # Check each hand region
                has_gloves = False
                for hand_region in extra["hands_regions"]:
                    if verify_gloves_vlm(frame, hand_region):
                        has_gloves = True
                        break
                
                if has_gloves:
                    logger.debug(f"VLM verified gloves present - removing violation")
                    continue  # Skip this violation
                else:
                    v["vlm_verified"] = True
                    v["severity"] = "HIGH"  # Upgrade severity after VLM confirmation
            
            elif v_type == "NO_SAFETY_BOOTS" and "feet_regions" in extra:
                # Check each foot region
                has_boots = False
                for foot_region in extra["feet_regions"]:
                    if verify_boots_vlm(frame, foot_region):
                        has_boots = True
                        break
                
                if has_boots:
                    logger.debug(f"VLM verified safety boots present - removing violation")
                    continue
                else:
                    v["vlm_verified"] = True
                    v["severity"] = "HIGH"
            
            elif v_type == "NO_GOGGLES" and "region_hint" in extra:
                # Get head/face region for verification
                person_idx = 0  # Would need proper person matching in production
                if person_idx < len(keypoints):
                    head_region = get_head_region(keypoints[person_idx], frame_shape)
                    if head_region and verify_goggles_vlm(frame, head_region):
                        logger.debug(f"VLM verified goggles present - removing violation")
                        continue
                    else:
                        v["vlm_verified"] = True
            
            elif v_type == "NO_MASK" and "region_hint" in extra:
                person_idx = 0
                if person_idx < len(keypoints):
                    head_region = get_head_region(keypoints[person_idx], frame_shape)
                    if head_region and verify_mask_vlm(frame, head_region):
                        logger.debug(f"VLM verified mask present - removing violation")
                        continue
                    else:
                        v["vlm_verified"] = True
            
            elif v_type == "NO_EAR_PROTECTION" and "region_hint" in extra:
                person_idx = 0
                if person_idx < len(keypoints):
                    head_region = get_head_region(keypoints[person_idx], frame_shape)
                    if head_region and verify_ear_protection_vlm(frame, head_region):
                        logger.debug(f"VLM verified ear protection present - removing violation")
                        continue
                    else:
                        v["vlm_verified"] = True
        
        except Exception as e:
            logger.error(f"VLM verification error for {v_type}: {e}")
            # Keep violation if VLM fails
        
        verified_violations.append(v)
    
    logger.info(f"VLM verification: {len(violations)} → {len(verified_violations)} violations")
    return verified_violations


def frames_dir_to_video(
    frames_dir: str = FRAMES_DIR,
    output_video_path: str = "output_violations.avi",
    fps: int = 25,
    limit: int | None = None,
    resize_to: Optional[Tuple[int, int]] = (640, 360),
    skip: int = 1,
) -> List[Dict]:
    frame_paths = get_frame_paths(frames_dir)
    if limit is not None:
        frame_paths = frame_paths[:limit]

    if not frame_paths:
        raise RuntimeError(f"No frames found in: {frames_dir}")

    logger.info("Initializing UnifiedDetector (YOLO + Pose)...")
    detector = UnifiedDetector(device="auto")

    first = cv2.imread(frame_paths[0])
    if first is None:
        raise RuntimeError("Could not read the first frame.")

    if resize_to is None:
        out_w, out_h = first.shape[1], first.shape[0]
    else:
        out_w, out_h = resize_to

    # ✅ write AVI always (MJPG) — stable on Windows
    fourcc = cv2.VideoWriter_fourcc(*"MJPG")
    out = cv2.VideoWriter(output_video_path, fourcc, float(fps), (out_w, out_h))
    if not out.isOpened():
        raise RuntimeError(f"Could not open VideoWriter: {output_video_path}")

    all_violations: List[Dict] = []
    written = 0

    for idx, path in enumerate(frame_paths):
        if skip > 1 and (idx % skip != 0):
            continue

        frame = cv2.imread(path)
        if frame is None:
            logger.warning("Could not read frame %s", path)
            continue

        if resize_to is not None:
            frame = cv2.resize(frame, (out_w, out_h), interpolation=cv2.INTER_LINEAR)

        detections, keypoints = detector.detect_with_pose(frame)

        violations = evaluate_violations(
            frame_id=idx,
            detections=detections,
            keypoints=keypoints,
            frame_shape=frame.shape[:2],
        )
        
        # ✅ Optional VLM verification (if enabled in config)
        if ENABLE_VLM_VERIFICATION:
            violations = verify_violations_with_vlm(
                frame, violations, keypoints, frame.shape[:2]
            )

        all_violations.extend(violations)

        overlay = draw_overlays(
            frame,
            detections,
            violations,
            keypoints=keypoints,
            fps=float(fps),
            frame_id=idx,
        )

        out.write(overlay)
        written += 1

        if written % 50 == 0:
            logger.info("Wrote %d frames...", written)

        if limit is not None and written >= limit:
            break

    out.release()
    logger.info("✅ Saved AVI: %s", output_video_path)
    logger.info("Total frames written: %d", written)
    logger.info("Total violations found: %d", len(all_violations))
    return all_violations
