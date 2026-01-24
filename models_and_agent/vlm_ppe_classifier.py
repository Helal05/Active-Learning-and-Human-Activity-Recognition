# vlm_ppe_classifier.py
from typing import Dict, Optional, Tuple
import cv2
import numpy as np
import tempfile
import os
import json
import uuid
import ollama

from logger import setup_logger
from config import VLM_MODEL

logger = setup_logger("VLM_PPE")

# -----------------------------
# Utils
# -----------------------------
def _clamp_box(box: Tuple[int, int, int, int], w: int, h: int) -> Tuple[int, int, int, int]:
    x1, y1, x2, y2 = map(int, box)
    x1 = max(0, min(x1, w - 1))
    x2 = max(0, min(x2, w - 1))
    y1 = max(0, min(y1, h - 1))
    y2 = max(0, min(y2, h - 1))
    # ensure valid
    if x2 <= x1:
        x2 = min(w - 1, x1 + 1)
    if y2 <= y1:
        y2 = min(h - 1, y1 + 1)
    return x1, y1, x2, y2


def _save_temp_image(img: np.ndarray, prefix: str) -> str:
    """Save image to a unique temp path and return it."""
    tmp_dir = tempfile.gettempdir()
    path = os.path.join(tmp_dir, f"{prefix}_{uuid.uuid4().hex}.jpg")
    cv2.imwrite(path, img)
    return path


def _parse_json_strict(content: str) -> Dict:
    """Parse JSON from model output robustly."""
    content = (content or "").strip()
    try:
        return json.loads(content)
    except Exception:
        # try extract first {...}
        start = content.find("{")
        end = content.rfind("}")
        if start != -1 and end != -1 and end > start:
            return json.loads(content[start:end + 1])
        raise ValueError("No JSON found in VLM output")


# -----------------------------
# Crops
# -----------------------------
def extract_head_torso_face(
    frame: np.ndarray,
    person_bbox,
    person_mask: Optional[np.ndarray] = None,
) -> Dict[str, np.ndarray]:
    """
    From frame (BGR) + bbox (+ optional mask) return:
      head_crop, face_crop, torso_crop, full_crop
    """
    h, w = frame.shape[:2]
    x1, y1, x2, y2 = _clamp_box(person_bbox, w, h)

    # If mask provided, tighten bounds
    if person_mask is not None:
        ys, xs = np.where(person_mask)
        if ys.size > 0 and xs.size > 0:
            sx1, sy1, sx2, sy2 = int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())
            x1, y1, x2, y2 = _clamp_box((sx1, sy1, sx2, sy2), w, h)

    H = max(1, y2 - y1)

    head_y2 = y1 + int(0.30 * H)
    face_y1 = y1 + int(0.05 * H)
    face_y2 = y1 + int(0.35 * H)

    torso_y1 = y1 + int(0.30 * H)
    torso_y2 = y1 + int(0.70 * H)

    head_crop = frame[y1:head_y2, x1:x2].copy()
    face_crop = frame[face_y1:face_y2, x1:x2].copy()
    torso_crop = frame[torso_y1:torso_y2, x1:x2].copy()
    full_crop = frame[y1:y2, x1:x2].copy()

    return {"head": head_crop, "face": face_crop, "torso": torso_crop, "full": full_crop}


# -----------------------------
# VLM queries (generic)
# -----------------------------
def verify_ppe_region_vlm(frame: np.ndarray, region: Tuple[int, int, int, int], ppe_type: str) -> Dict:
    """
    Generic region PPE verification via VLM.
    Returns a dict containing:
      { "<ppe_key>": bool, "confidence": "high/medium/low", "reason": str }
    """
    h, w = frame.shape[:2]
    x1, y1, x2, y2 = _clamp_box(region, w, h)
    crop = frame[y1:y2, x1:x2]

    if crop.size == 0:
        return {"ok": False, "confidence": "low", "reason": "empty crop"}

    temp_path = _save_temp_image(crop, f"{ppe_type}_check")

    # define prompts & json keys per PPE type
    ppe_type = ppe_type.lower().strip()
    prompt_map = {
        "gloves": (
            "You are a factory safety inspector examining a worker's hand.\n"
            "Task: Determine if the worker is wearing SAFETY GLOVES.\n"
            "Rules: Bare skin = NO gloves. If unclear, assume NO gloves.\n"
            "Respond ONLY valid JSON:\n"
            '{ "gloves": true/false, "confidence": "high/medium/low", "reason": "brief" }'
        ),
        "safety_boots": (
            "You are a factory safety inspector examining a worker's footwear.\n"
            "Task: Determine if the worker is wearing SAFETY BOOTS (steel-toe/work boots).\n"
            "Rules: sneakers/sandals = NOT safety boots. If unclear, assume NO.\n"
            "Respond ONLY valid JSON:\n"
            '{ "safety_boots": true/false, "confidence": "high/medium/low", "reason": "brief" }'
        ),
        "goggles": (
            "You are a factory safety inspector examining a worker's eye area.\n"
            "Task: Determine if SAFETY GOGGLES / eye protection are worn.\n"
            "If unclear, assume NO.\n"
            "Respond ONLY valid JSON:\n"
            '{ "goggles": true/false, "confidence": "high/medium/low", "reason": "brief" }'
        ),
        "mask": (
            "You are a factory safety inspector examining a worker's mouth/nose area.\n"
            "Task: Determine if a FACE MASK / RESPIRATOR is worn.\n"
            "If unclear, assume NO.\n"
            "Respond ONLY valid JSON:\n"
            '{ "mask": true/false, "confidence": "high/medium/low", "reason": "brief" }'
        ),
        "ear_protection": (
            "You are a factory safety inspector examining a worker's ear area.\n"
            "Task: Determine if HEARING PROTECTION is worn (earplugs/earmuffs).\n"
            "If unclear, assume NO.\n"
            "Respond ONLY valid JSON:\n"
            '{ "ear_protection": true/false, "confidence": "high/medium/low", "reason": "brief" }'
        ),
        "face_shield": (
            "You are a factory safety inspector examining a worker's face.\n"
            "Task: Determine if a FACE SHIELD is worn.\n"
            "If unclear, assume NO.\n"
            "Respond ONLY valid JSON:\n"
            '{ "face_shield": true/false, "confidence": "high/medium/low", "reason": "brief" }'
        ),
        "helmet": (
            "You are a factory safety inspector examining a worker's head.\n"
            "Task: Determine if an industrial SAFETY HELMET / HARDHAT is worn.\n"
            "If unclear, assume NO.\n"
            "Respond ONLY valid JSON:\n"
            '{ "helmet": true/false, "confidence": "high/medium/low", "reason": "brief" }'
        ),
        "vest": (
            "You are a factory safety inspector examining a worker's torso.\n"
            "Task: Determine if a HIGH-VISIBILITY SAFETY VEST is worn.\n"
            "If unclear, assume NO.\n"
            "Respond ONLY valid JSON:\n"
            '{ "vest": true/false, "confidence": "high/medium/low", "reason": "brief" }'
        ),
    }

    if ppe_type not in prompt_map:
        return {"ok": False, "confidence": "low", "reason": f"unknown ppe_type: {ppe_type}"}

    prompt = prompt_map[ppe_type]

    try:
        response = ollama.chat(
            model=VLM_MODEL,
            messages=[{"role": "user", "content": prompt, "images": [temp_path]}],
            stream=False,
        )
        content = response["message"]["content"].strip()
        data = _parse_json_strict(content)

        # normalize
        key = ppe_type
        if ppe_type == "safety_boots":
            key = "safety_boots"

        val = bool(data.get(key, False))
        conf = (data.get("confidence") or "low").lower()
        reason = data.get("reason") or ""

        return {key: val, "confidence": conf, "reason": reason}

    except Exception as e:
        logger.error(f"VLM {ppe_type} check error ({VLM_MODEL}): {e}")
        # safety-first: assume not wearing
        key = "safety_boots" if ppe_type == "safety_boots" else ppe_type
        return {key: False, "confidence": "low", "reason": "vlm_error"}


# -----------------------------
# Multi-crop PPE (head+torso) – kept but expanded
# -----------------------------
def query_vlm_for_ppe(head_crop: np.ndarray, torso_crop: np.ndarray) -> Dict[str, bool]:
    """
    HEAD + TORSO check: returns booleans for person/helmet/vest (basic).
    """
    head_path = _save_temp_image(head_crop, "head")
    torso_path = _save_temp_image(torso_crop, "torso")

    prompt = (
        "You are a strict factory safety inspector.\n"
        "You will see 2 images: the worker's HEAD and TORSO.\n"
        "Answer ONLY valid JSON with keys:\n"
        '{ "person": true/false, "helmet": true/false, "vest": true/false }\n'
        "If unclear, assume false for PPE.\n"
        "Do NOT add any extra text."
    )

    try:
        response = ollama.chat(
            model=VLM_MODEL,
            messages=[{"role": "user", "content": prompt, "images": [head_path, torso_path]}],
            stream=False,
        )
        content = response["message"]["content"].strip()
        data = _parse_json_strict(content)

        return {
            "person": bool(data.get("person", False)),
            "helmet": bool(data.get("helmet", False)),
            "vest": bool(data.get("vest", False)),
        }

    except Exception as e:
        logger.error(f"Error calling VLM {VLM_MODEL}: {e}")
        return {"person": False, "helmet": False, "vest": False}


def classify_ppe_for_person(
    frame: np.ndarray,
    person_bbox,
    person_mask: Optional[np.ndarray] = None,
) -> Dict[str, bool]:
    """
    Returns:
      { "is_person": bool, "has_helmet": bool, "has_vest": bool }
    """
    crops = extract_head_torso_face(frame, person_bbox, person_mask)
    vlm_result = query_vlm_for_ppe(crops["head"], crops["torso"])

    return {
        "is_person": bool(vlm_result.get("person", False)),
        "has_helmet": bool(vlm_result.get("helmet", False)),
        "has_vest": bool(vlm_result.get("vest", False)),
    }


# -----------------------------
# Backward-compatible wrappers
# -----------------------------
def verify_gloves_vlm(frame: np.ndarray, hand_region: tuple) -> bool:
    res = verify_ppe_region_vlm(frame, hand_region, "gloves")
    return bool(res.get("gloves", False))


def verify_boots_vlm(frame: np.ndarray, foot_region: tuple) -> bool:
    res = verify_ppe_region_vlm(frame, foot_region, "safety_boots")
    return bool(res.get("safety_boots", False))


# New helpers for your added PPE rules (optional but useful)
def verify_goggles_vlm(frame: np.ndarray, face_region: tuple) -> bool:
    res = verify_ppe_region_vlm(frame, face_region, "goggles")
    return bool(res.get("goggles", False))


def verify_mask_vlm(frame: np.ndarray, face_region: tuple) -> bool:
    res = verify_ppe_region_vlm(frame, face_region, "mask")
    return bool(res.get("mask", False))


def verify_ear_protection_vlm(frame: np.ndarray, ear_region: tuple) -> bool:
    res = verify_ppe_region_vlm(frame, ear_region, "ear_protection")
    return bool(res.get("ear_protection", False))


def verify_face_shield_vlm(frame: np.ndarray, face_region: tuple) -> bool:
    res = verify_ppe_region_vlm(frame, face_region, "face_shield")
    return bool(res.get("face_shield", False))
