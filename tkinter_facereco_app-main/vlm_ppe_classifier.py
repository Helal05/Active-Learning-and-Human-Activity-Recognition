"""
VLM PPE Classifier (Simplified)
Uses Vision-Language Model to verify PPE detection
"""

import cv2
import numpy as np
import tempfile
import os
import json
import logging

try:
    import ollama
    VLM_AVAILABLE = True
except ImportError:
    VLM_AVAILABLE = False

logger = logging.getLogger(__name__)

# Configuration
VLM_MODEL = "moondream"  # or "llava" or other vision models
USE_VLM = False  # Set to True to enable VLM verification


def extract_head_and_torso(frame: np.ndarray, bbox) -> dict:
    """
    Extract head and torso regions from person bounding box
    
    Args:
        frame: BGR image
        bbox: (x1, y1, x2, y2) person bounding box
    
    Returns:
        dict with 'head', 'torso', 'full' crops
    """
    h, w = frame.shape[:2]
    x1, y1, x2, y2 = map(int, bbox)
    
    # Clamp to image bounds
    x1 = max(0, min(x1, w - 1))
    x2 = max(0, min(x2, w - 1))
    y1 = max(0, min(y1, h - 1))
    y2 = max(0, min(y2, h - 1))
    
    H = max(1, y2 - y1)
    
    # Split into regions (top 30% = head, next 35% = torso)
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


def query_vlm_for_ppe(head_crop: np.ndarray, torso_crop: np.ndarray) -> dict:
    """
    Ask VLM to detect helmet and vest
    
    Returns:
        {"helmet": bool, "vest": bool}
    """
    if not VLM_AVAILABLE:
        logger.warning("Ollama not available, VLM disabled")
        return {"helmet": False, "vest": False}
    
    # Save crops to temp files
    temp_dir = tempfile.gettempdir()
    head_path = os.path.join(temp_dir, "head_ppe_tmp.jpg")
    torso_path = os.path.join(temp_dir, "torso_ppe_tmp.jpg")
    
    cv2.imwrite(head_path, head_crop)
    cv2.imwrite(torso_path, torso_crop)
    
    prompt = (
        "You are a factory safety inspector.\n"
        "You will see 2 images: HEAD and TORSO of a worker.\n"
        "Respond ONLY in valid JSON:\n"
        '{"helmet": true/false, "vest": true/false}\n\n'
        "- helmet: true if wearing hardhat/safety helmet\n"
        "- vest: true if wearing high-visibility safety vest\n"
        "NO extra text, just JSON."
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
        
        # Parse JSON from response
        try:
            data = json.loads(content)
        except Exception:
            # Try to extract JSON from text
            start = content.find("{")
            end = content.rfind("}")
            if start != -1 and end != -1 and end > start:
                data = json.loads(content[start : end + 1])
            else:
                raise ValueError("No JSON found in VLM output")
        
        helmet = bool(data.get("helmet", False))
        vest = bool(data.get("vest", False))
        
        logger.info(f"VLM Result: helmet={helmet}, vest={vest}")
        
        return {"helmet": helmet, "vest": vest}
        
    except Exception as e:
        logger.error(f"VLM Error: {e}")
        return {"helmet": False, "vest": False}


def verify_ppe_with_vlm(frame: np.ndarray, bbox, yolo_result: dict) -> dict:
    """
    Verify YOLO PPE detection with VLM
    
    Args:
        frame: BGR image
        bbox: person bounding box
        yolo_result: {"has_helmet": bool, "has_vest": bool} from YOLO
    
    Returns:
        {"has_helmet": bool, "has_vest": bool} verified result
    """
    if not USE_VLM or not VLM_AVAILABLE:
        # Return YOLO result as-is
        return yolo_result
    
    # Extract regions
    crops = extract_head_and_torso(frame, bbox)
    
    # Skip if crops are too small
    if crops["head"].size < 100 or crops["torso"].size < 100:
        logger.debug("Crops too small, using YOLO result")
        return yolo_result
    
    # Query VLM
    vlm_result = query_vlm_for_ppe(crops["head"], crops["torso"])
    
    # Combine YOLO + VLM (both must agree)
    # This makes detection more strict/accurate
    final_result = {
        "has_helmet": yolo_result["has_helmet"] and vlm_result["helmet"],
        "has_vest": yolo_result["has_vest"] and vlm_result["vest"],
    }
    
    logger.debug(f"YOLO: {yolo_result}, VLM: {vlm_result}, Final: {final_result}")
    
    return final_result


def enable_vlm_verification(enable: bool = True):
    """Enable or disable VLM verification"""
    global USE_VLM
    USE_VLM = enable and VLM_AVAILABLE
    logger.info(f"VLM verification: {'enabled' if USE_VLM else 'disabled'}")


def verify_gloves_vlm(frame: np.ndarray, hand_region: tuple) -> bool:
    """
    Use VLM to verify if gloves are worn in a hand region
    
    Args:
        frame: Full BGR frame
        hand_region: (x1, y1, x2, y2) of hand area
    
    Returns:
        True if gloves detected, False otherwise
    """
    if not USE_VLM or not VLM_AVAILABLE:
        return False  # Conservative: assume no gloves
    
    try:
        x1, y1, x2, y2 = map(int, hand_region)
        hand_crop = frame[y1:y2, x1:x2]
        
        if hand_crop.size < 100:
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
- If unclear, assume NO gloves (safety first)

Respond in JSON format:
{
  "gloves": true/false,
  "confidence": "high/medium/low"
}
"""
        
        response = ollama.chat(
            model=VLM_MODEL,
            messages=[
                {
                    "role": "user",
                    "content": prompt,
                    "images": [temp_path],
                }
            ],
            stream=False,
        )
        
        content = response["message"]["content"].strip()
        
        try:
            result = json.loads(content)
            has_gloves = result.get("gloves", False)
            logger.debug(f"VLM Gloves: {has_gloves}")
            return has_gloves
        except json.JSONDecodeError:
            has_gloves = "true" in content.lower()
            return has_gloves
            
    except Exception as e:
        logger.error(f"VLM gloves error: {e}")
        return False


def verify_boots_vlm(frame: np.ndarray, foot_region: tuple) -> bool:
    """
    Use VLM to verify if safety boots are worn in a foot region
    
    Args:
        frame: Full BGR frame
        foot_region: (x1, y1, x2, y2) of foot area
    
    Returns:
        True if safety boots detected, False otherwise
    """
    if not USE_VLM or not VLM_AVAILABLE:
        return False  # Conservative: assume no boots
    
    try:
        x1, y1, x2, y2 = map(int, foot_region)
        foot_crop = frame[y1:y2, x1:x2]
        
        if foot_crop.size < 100:
            return False
        
        # Save to temp file
        temp_path = os.path.join(tempfile.gettempdir(), "foot_check.jpg")
        cv2.imwrite(temp_path, foot_crop)
        
        # VLM prompt
        prompt = """You are a factory safety inspector examining a worker's footwear.

Your task: Determine if the worker is wearing SAFETY BOOTS (steel-toe or similar).

Rules:
- Safety boots are: heavy-duty, high-top, work boots
- Regular shoes/sneakers = NOT safety boots
- If unclear, assume NO safety boots (safety first)

Respond in JSON format:
{
  "safety_boots": true/false,
  "confidence": "high/medium/low"
}
"""
        
        response = ollama.chat(
            model=VLM_MODEL,
            messages=[
                {
                    "role": "user",
                    "content": prompt,
                    "images": [temp_path],
                }
            ],
            stream=False,
        )
        
        content = response["message"]["content"].strip()
        
        try:
            result = json.loads(content)
            has_boots = result.get("safety_boots", False)
            logger.debug(f"VLM Boots: {has_boots}")
            return has_boots
        except json.JSONDecodeError:
            has_boots = "true" in content.lower() or "safety" in content.lower()
            return has_boots
            
    except Exception as e:
        logger.error(f"VLM boots error: {e}")
        return False
