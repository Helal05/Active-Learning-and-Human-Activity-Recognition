# har_buffer.py
from collections import deque
from dataclasses import dataclass
from typing import Deque, Dict, Optional, Tuple
import math
import numpy as np

# YOLO-Pose COCO keypoints indices:
# 5 left_shoulder, 6 right_shoulder, 11 left_hip, 12 right_hip, 13 left_knee, 14 right_knee
LS, RS, LH, RH, LK, RK = 5, 6, 11, 12, 13, 14

def _kp_xy(person_kp: np.ndarray, idx: int):
    x, y, c = person_kp[idx]
    return (float(x), float(y), float(c))

def angle(a, b, c) -> float:
    # angle ABC in degrees
    ax, ay = a; bx, by = b; cx, cy = c
    ab = (ax - bx, ay - by)
    cb = (cx - bx, cy - by)
    dot = ab[0]*cb[0] + ab[1]*cb[1]
    mag1 = math.hypot(ab[0], ab[1]) + 1e-6
    mag2 = math.hypot(cb[0], cb[1]) + 1e-6
    cosang = max(-1.0, min(1.0, dot/(mag1*mag2)))
    return math.degrees(math.acos(cosang))

def compute_back_angle(person_kp: np.ndarray) -> Optional[float]:
    # use mid-shoulder, mid-hip, mid-knee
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
    """
    Keeps last N states per track_id to compute durations.
    """
    def __init__(self, fps: float, maxlen: int = 60, bending_angle_thresh: float = 120.0):
        self.fps = fps
        self.maxlen = maxlen
        self.bending_angle_thresh = bending_angle_thresh
        self.history: Dict[int, Deque[PersonState]] = {}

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
