# vlm_ppe_classifier.py
from typing import Dict, Optional
import cv2
import numpy as np
import tempfile
import os
import json
import ollama

from logger import setup_logger
from config import VLM_MODEL

logger = setup_logger("VLM_PPE")


def extract_head_and_torso(
    frame: np.ndarray,
    person_bbox,
    person_mask: Optional[np.ndarray] = None,
) -> Dict[str, np.ndarray]:
    """
    من فريم (BGR) + bbox (+ optional mask من SAM2) نرجّع:
      head_crop, torso_crop, full_crop
    """
    h, w = frame.shape[:2]
    x1, y1, x2, y2 = map(int, person_bbox)

    # clamp
    x1 = max(0, min(x1, w - 1))
    x2 = max(0, min(x2, w - 1))
    y1 = max(0, min(y1, h - 1))
    y2 = max(0, min(y2, h - 1))

    # لو فيه mask نحاول نضبط الـ bounds أكتر
    if person_mask is not None:
        ys, xs = np.where(person_mask)
        if ys.size > 0 and xs.size > 0:
            sx1 = int(xs.min())
            sy1 = int(ys.min())
            sx2 = int(xs.max())
            sy2 = int(ys.max())
            sx1 = max(0, min(sx1, w - 1))
            sx2 = max(0, min(sx2, w - 1))
            sy1 = max(0, min(sy1, h - 1))
            sy2 = max(0, min(sy2, h - 1))
            x1, y1, x2, y2 = sx1, sy1, sx2, sy2

    H = max(1, y2 - y1)

    head_y2 = y1 + int(0.30 * H)
    torso_y1 = y1 + int(0.30 * H)
    torso_y2 = y1 + int(0.65 * H)

    head_crop = frame[y1:head_y2, x1:x2].copy()
    torso_crop = frame[torso_y1:torso_y2, x1:x2].copy()
    full_crop = frame[y1:y2, x1:x2].copy()

    return {
        "head": head_crop,
        "torso": torso_crop,
        "full": full_crop,
    }


def _save_temp_image(img: np.ndarray, prefix: str) -> str:
    """
    نحفظ صورة مؤقتة كـ jpg ونرجّع المسار.
    Ollama vision models تقبل file paths في images.
    """
    tmp_dir = tempfile.gettempdir()
    path = os.path.join(tmp_dir, f"{prefix}_ppe_tmp.jpg")
    cv2.imwrite(path, img)
    return path


def query_vlm_for_ppe(
    head_crop: np.ndarray,
    torso_crop: np.ndarray,
) -> Dict[str, bool]:
    """
    ننده على Vision LLM (moondream مثلاً) ونخليه يرجع:
      { "person": bool, "helmet": bool, "vest": bool }
    """
    head_path = _save_temp_image(head_crop, "head")
    torso_path = _save_temp_image(torso_crop, "torso")

    prompt = (
        "You are a strict factory safety inspector.\n"
        "You will see 2 images: the worker's HEAD and TORSO.\n"
        "Analyse them and answer ONLY in valid JSON with keys:\n"
        '{ "person": true/false, "helmet": true/false, "vest": true/false }\n\n'
        "- person: true if this region clearly belongs to a human worker (not background).\n"
        "- helmet: true if the worker is wearing an industrial safety helmet / hardhat.\n"
        "- vest: true if the worker is wearing a high-visibility safety vest.\n"
        "Do NOT add any extra text, just JSON."
    )

    try:
        response = ollama.chat(
            model=VLM_MODEL,
            messages=[
                {
                    "role": "user",
                    "content": prompt,
                    "images": [head_path, torso_path],
                }
            ],
            stream=False,
        )
        content = response["message"]["content"].strip()
        # نحاول نقرأ JSON
        try:
            data = json.loads(content)
        except Exception:
            # نحاول نقتطع أول {} في النص
            start = content.find("{")
            end = content.rfind("}")
            if start != -1 and end != -1 and end > start:
                data = json.loads(content[start : end + 1])
            else:
                raise ValueError("No JSON found in VLM output")

        person = bool(data.get("person", False))
        helmet = bool(data.get("helmet", False))
        vest = bool(data.get("vest", False))

        return {
            "person": person,
            "helmet": helmet,
            "vest": vest,
        }

    except Exception as e:
        logger.error(f"Error calling VLM {VLM_MODEL}: {e}")
        # fallback: نرجع إن مفيش PPE ومش متأكد إنه شخص
        return {
            "person": False,
            "helmet": False,
            "vest": False,
        }


def classify_ppe_for_person(
    frame: np.ndarray,
    person_bbox,
    person_mask: Optional[np.ndarray] = None,
) -> Dict[str, bool]:
    """
    بيجهز الـ crops وينادي الـ VLM.
    Returns:
        {
            "is_person": bool,
            "has_helmet": bool,
            "has_vest": bool
        }
    """
    crops = extract_head_and_torso(frame, person_bbox, person_mask)
    head_crop = crops["head"]
    torso_crop = crops["torso"]

    vlm_result = query_vlm_for_ppe(head_crop, torso_crop)

    is_person  = bool(vlm_result.get("person", False))
    has_helmet = bool(vlm_result.get("helmet", False))
    has_vest   = bool(vlm_result.get("vest", False))

    return {
        "is_person": is_person,
        "has_helmet": has_helmet,
        "has_vest": has_vest,
    }


def verify_gloves_vlm(frame: np.ndarray, hand_region: tuple) -> bool:
    """
    Use VLM to verify if gloves are worn in a hand region
    
    Args:
        frame: Full BGR frame
        hand_region: (x1, y1, x2, y2) of hand area
    
    Returns:
        True if gloves detected, False otherwise
    """
    try:
        x1, y1, x2, y2 = map(int, hand_region)
        hand_crop = frame[y1:y2, x1:x2]
        
        if hand_crop.size == 0:
            return False
        
        # Save to temp file
        temp_path = os.path.join(tempfile.gettempdir(), "hand_check.jpg")
        cv2.imwrite(temp_path, hand_crop)
        
        # VLM prompt
        prompt = """You are a factory safety inspector examining a worker's hand.
        
Your task: Determine if the worker is wearing SAFETY GLOVES.

Rules:
- Look for gloves (any color: yellow, orange, white, black, etc.)
- Bare skin = NO gloves
- Partial gloves still count as wearing gloves
- If unclear, assume NO gloves (safety first)

Respond in JSON format:
{
  "gloves": true/false,
  "confidence": "high/medium/low",
  "reason": "brief explanation"
}
"""
        
        # Query VLM
        response = ollama.chat(
            model=VLM_MODEL,
            messages=[
                {
                    "role": "user",
                    "content": prompt,
                    "images": [temp_path],
                }
            ],
        )
        
        # Parse response
        content = response["message"]["content"].strip()
        
        # Try parse JSON
        try:
            result = json.loads(content)
            has_gloves = result.get("gloves", False)
            logger.debug(f"VLM Gloves check: {has_gloves} ({result.get('confidence', 'unknown')})")
            return has_gloves
        except json.JSONDecodeError:
            # Fallback: simple text parsing
            has_gloves = "true" in content.lower() or "gloves" in content.lower()
            logger.debug(f"VLM Gloves check (fallback): {has_gloves}")
            return has_gloves
            
    except Exception as e:
        logger.error(f"VLM gloves check error: {e}")
        return False  # Assume no gloves if error


def verify_boots_vlm(frame: np.ndarray, foot_region: tuple) -> bool:
    """
    Use VLM to verify if safety boots are worn in a foot region
    
    Args:
        frame: Full BGR frame
        foot_region: (x1, y1, x2, y2) of foot area
    
    Returns:
        True if safety boots detected, False otherwise
    """
    try:
        x1, y1, x2, y2 = map(int, foot_region)
        foot_crop = frame[y1:y2, x1:x2]
        
        if foot_crop.size == 0:
            return False
        
        # Save to temp file
        temp_path = os.path.join(tempfile.gettempdir(), "foot_check.jpg")
        cv2.imwrite(temp_path, foot_crop)
        
        # VLM prompt
        prompt = """You are a factory safety inspector examining a worker's footwear.
        
Your task: Determine if the worker is wearing SAFETY BOOTS (steel-toe or similar).

Rules:
- Safety boots are typically: heavy-duty, high-top, work boots
- Regular shoes/sneakers = NOT safety boots
- Sandals/slippers = NOT safety boots
- If unclear or only partial view, assume NO safety boots (safety first)

Respond in JSON format:
{
  "safety_boots": true/false,
  "confidence": "high/medium/low",
  "reason": "brief explanation"
}
"""
        
        # Query VLM
        response = ollama.chat(
            model=VLM_MODEL,
            messages=[
                {
                    "role": "user",
                    "content": prompt,
                    "images": [temp_path],
                }
            ],
        )
        
        # Parse response
        content = response["message"]["content"].strip()
        
        # Try parse JSON
        try:
            result = json.loads(content)
            has_boots = result.get("safety_boots", False)
            logger.debug(f"VLM Boots check: {has_boots} ({result.get('confidence', 'unknown')})")
            return has_boots
        except json.JSONDecodeError:
            # Fallback: simple text parsing
            has_boots = "true" in content.lower() or "safety" in content.lower()
            logger.debug(f"VLM Boots check (fallback): {has_boots}")
            return has_boots
            
    except Exception as e:
        logger.error(f"VLM boots check error: {e}")
        return False  # Assume no boots if error
