# keypoint_utils.py
"""
Helper functions for working with YOLO-Pose keypoints
17 keypoints per person: nose, eyes, ears, shoulders, elbows, wrists, hips, knees, ankles
"""

import numpy as np
from typing import List, Tuple, Optional

# Keypoint indices
NOSE = 0
LEFT_EYE = 1
RIGHT_EYE = 2
LEFT_EAR = 3
RIGHT_EAR = 4
LEFT_SHOULDER = 5
RIGHT_SHOULDER = 6
LEFT_ELBOW = 7
RIGHT_ELBOW = 8
LEFT_WRIST = 9
RIGHT_WRIST = 10
LEFT_HIP = 11
RIGHT_HIP = 12
LEFT_KNEE = 13
RIGHT_KNEE = 14
LEFT_ANKLE = 15
RIGHT_ANKLE = 16

# Default confidence threshold
KEYPOINT_CONF_THRESHOLD = 0.5


def is_keypoint_valid(keypoint: np.ndarray, conf_threshold: float = KEYPOINT_CONF_THRESHOLD) -> bool:
    """
    Check if a keypoint is valid (visible and confident)
    
    Args:
        keypoint: array [x, y, confidence]
        conf_threshold: minimum confidence required
    
    Returns:
        True if keypoint is valid
    """
    if keypoint is None or len(keypoint) < 3:
        return False
    x, y, conf = keypoint
    return conf > conf_threshold and x > 0 and y > 0


def get_hands_regions(keypoints: np.ndarray, frame_shape: Tuple[int, int], 
                      margin: int = 20) -> List[Tuple[int, int, int, int]]:
    """
    Extract hand regions based on wrist keypoints
    
    Args:
        keypoints: shape [17, 3] - all keypoints for one person
        frame_shape: (height, width)
        margin: pixels around wrist to include
    
    Returns:
        List of (x1, y1, x2, y2) for each hand
    """
    hands = []
    h, w = frame_shape[:2]
    
    # Left wrist
    left_wrist = keypoints[LEFT_WRIST]
    if is_keypoint_valid(left_wrist):
        x, y, _ = left_wrist
        x1 = max(0, int(x) - margin)
        y1 = max(0, int(y) - margin)
        x2 = min(w, int(x) + margin)
        y2 = min(h, int(y) + margin)
        hands.append((x1, y1, x2, y2))
    
    # Right wrist
    right_wrist = keypoints[RIGHT_WRIST]
    if is_keypoint_valid(right_wrist):
        x, y, _ = right_wrist
        x1 = max(0, int(x) - margin)
        y1 = max(0, int(y) - margin)
        x2 = min(w, int(x) + margin)
        y2 = min(h, int(y) + margin)
        hands.append((x1, y1, x2, y2))
    
    return hands


def get_feet_regions(keypoints: np.ndarray, frame_shape: Tuple[int, int],
                     margin_x: int = 15, margin_y_up: int = 10, margin_y_down: int = 40) -> List[Tuple[int, int, int, int]]:
    """
    Extract feet regions based on ankle keypoints
    
    Args:
        keypoints: shape [17, 3]
        frame_shape: (height, width)
        margin_x: horizontal margin
        margin_y_up: margin above ankle
        margin_y_down: margin below ankle (larger for boot)
    
    Returns:
        List of (x1, y1, x2, y2) for each foot
    """
    feet = []
    h, w = frame_shape[:2]
    
    # Left ankle
    left_ankle = keypoints[LEFT_ANKLE]
    if is_keypoint_valid(left_ankle):
        x, y, _ = left_ankle
        x1 = max(0, int(x) - margin_x)
        y1 = max(0, int(y) - margin_y_up)
        x2 = min(w, int(x) + margin_x)
        y2 = min(h, int(y) + margin_y_down)
        feet.append((x1, y1, x2, y2))
    
    # Right ankle
    right_ankle = keypoints[RIGHT_ANKLE]
    if is_keypoint_valid(right_ankle):
        x, y, _ = right_ankle
        x1 = max(0, int(x) - margin_x)
        y1 = max(0, int(y) - margin_y_up)
        x2 = min(w, int(x) + margin_x)
        y2 = min(h, int(y) + margin_y_down)
        feet.append((x1, y1, x2, y2))
    
    return feet


def get_head_region(keypoints: np.ndarray, frame_shape: Tuple[int, int],
                    margin: int = 30) -> Optional[Tuple[int, int, int, int]]:
    """
    Extract head region based on face keypoints
    
    Args:
        keypoints: shape [17, 3]
        frame_shape: (height, width)
        margin: pixels around head center
    
    Returns:
        (x1, y1, x2, y2) or None
    """
    # Head keypoints: nose, eyes, ears
    head_kps = keypoints[0:5]
    valid_kps = [kp for kp in head_kps if is_keypoint_valid(kp)]
    
    if len(valid_kps) < 2:
        return None
    
    h, w = frame_shape[:2]
    
    # Calculate center of head
    xs = [kp[0] for kp in valid_kps]
    ys = [kp[1] for kp in valid_kps]
    x_center = np.mean(xs)
    y_center = np.mean(ys)
    
    # Create bounding box
    x1 = max(0, int(x_center) - margin)
    y1 = max(0, int(y_center) - margin)
    x2 = min(w, int(x_center) + margin)
    y2 = min(h, int(y_center) + margin)
    
    return (x1, y1, x2, y2)


def calculate_distance(point1: np.ndarray, point2: Tuple[float, float]) -> float:
    """
    Calculate Euclidean distance between a keypoint and a point
    
    Args:
        point1: keypoint [x, y, conf]
        point2: (x, y) tuple
    
    Returns:
        Distance in pixels, or inf if keypoint invalid
    """
    if not is_keypoint_valid(point1):
        return float('inf')
    
    x1, y1, _ = point1
    x2, y2 = point2
    return np.sqrt((x1 - x2)**2 + (y1 - y2)**2)


def is_phone_in_hand(keypoints: np.ndarray, phone_bbox: Tuple[float, float, float, float],
                     threshold: float = 50) -> bool:
    """
    Check if a phone is in hand (close to wrist)
    
    Args:
        keypoints: shape [17, 3]
        phone_bbox: [x1, y1, x2, y2]
        threshold: max distance in pixels
    
    Returns:
        True if phone is in hand
    """
    phone_center = ((phone_bbox[0] + phone_bbox[2]) / 2,
                   (phone_bbox[1] + phone_bbox[3]) / 2)
    
    # Check both wrists
    left_wrist = keypoints[LEFT_WRIST]
    right_wrist = keypoints[RIGHT_WRIST]
    
    left_dist = calculate_distance(left_wrist, phone_center)
    right_dist = calculate_distance(right_wrist, phone_center)
    
    return min(left_dist, right_dist) < threshold


def calculate_angle(p1: np.ndarray, p2: np.ndarray, p3: np.ndarray) -> Optional[float]:
    """
    Calculate angle formed by three keypoints
    
    Args:
        p1, p2, p3: keypoints [x, y, conf], p2 is the vertex
    
    Returns:
        Angle in degrees, or None if invalid
    """
    if not all([is_keypoint_valid(p) for p in [p1, p2, p3]]):
        return None
    
    # Vectors
    v1 = np.array([p1[0] - p2[0], p1[1] - p2[1]])
    v2 = np.array([p3[0] - p2[0], p3[1] - p2[1]])
    
    # Angle using dot product
    cos_angle = np.dot(v1, v2) / (np.linalg.norm(v1) * np.linalg.norm(v2) + 1e-6)
    angle = np.arccos(np.clip(cos_angle, -1.0, 1.0))
    
    return np.degrees(angle)


def get_body_lean_angle(keypoints: np.ndarray) -> Optional[float]:
    """
    Calculate body lean angle (useful for unsafe postures)
    
    Args:
        keypoints: shape [17, 3]
    
    Returns:
        Lean angle in degrees from vertical, or None
    """
    shoulder = keypoints[LEFT_SHOULDER]
    hip = keypoints[LEFT_HIP]
    ankle = keypoints[LEFT_ANKLE]
    
    return calculate_angle(shoulder, hip, ankle)
