# rules.py
from typing import List, Dict, Tuple, Optional
import numpy as np
from keypoint_utils import is_phone_in_hand, get_hands_regions, get_feet_regions

# -----------------------------
# Class groups (YOLO labels)
# -----------------------------
PERSON_CLASSES = {"person"}

HELMET_CLASSES = {"helmet", "hardhat"}
VEST_CLASSES = {"vest", "safety_vest", "high_vis_vest", "hi-vis vest", "reflective_vest"}

GLOVES_CLASSES = {"gloves", "safety_gloves", "work_gloves"}
BOOTS_CLASSES = {"safety_boots", "boots", "work_boots", "steel_toe_boots"}

GOGGLES_CLASSES = {"goggles", "safety_goggles", "eye_protection"}
FACE_SHIELD_CLASSES = {"face_shield", "faceshield"}
MASK_CLASSES = {"mask", "respirator", "n95", "face_mask"}

EAR_PROTECTION_CLASSES = {"earmuffs", "ear_plugs", "earplugs", "hearing_protection"}
HARNESS_CLASSES = {"harness", "safety_harness"}

PHONE_CLASSES = {"cell phone", "phone"}

FORKLIFT_CLASSES = {"forklift", "truck"}  # keep as you had

# -----------------------------
# Helpers
# -----------------------------
def iou(boxA, boxB) -> float:
    xA = max(boxA[0], boxB[0]); yA = max(boxA[1], boxB[1])
    xB = min(boxA[2], boxB[2]); yB = min(boxA[3], boxB[3])
    interW = max(0, xB - xA); interH = max(0, yB - yA)
    interArea = interW * interH
    boxAArea = max(0, boxA[2] - boxA[0]) * max(0, boxA[3] - boxA[1])
    boxBArea = max(0, boxB[2] - boxB[0]) * max(0, boxB[3] - boxB[1])
    denom = float(boxAArea + boxBArea - interArea + 1e-6)
    return interArea / denom


def _center(box):
    return ((box[0] + box[2]) / 2.0, (box[1] + box[3]) / 2.0)


def _dist(a, b) -> float:
    return float(((a[0]-b[0])**2 + (a[1]-b[1])**2) ** 0.5)


def _push_violation(
    violations: List[Dict],
    frame_id: int,
    v_type: str,
    severity: str,
    description: str,
    person_bbox=None,
    track_id=None,
    extra: Optional[Dict] = None,
):
    payload = {
        "frame_id": frame_id,
        "type": v_type,
        "severity": severity,
        "description": description,
        "person_bbox": person_bbox,
        "track_id": track_id,
    }
    if extra:
        payload.update(extra)
    violations.append(payload)


def _match_person_item_iou(person_box, items, thr=0.10) -> bool:
    return any(iou(person_box, it["bbox"]) > thr for it in items)


def _match_person_item_top_iou(person_box, items, thr=0.05) -> bool:
    """
    For PPE on head/face, a looser IoU can help if the PPE bbox is small.
    """
    return any(iou(person_box, it["bbox"]) > thr for it in items)


# -----------------------------
# Main rule engine
# -----------------------------
def evaluate_violations(
    frame_id: int,
    detections: List[Dict],
    keypoints: Optional[np.ndarray] = None,
    frame_shape: Optional[Tuple[int, int]] = None,
    har_states: Optional[List[Dict]] = None,
) -> List[Dict]:
    persons, helmets, vests = [], [], []
    gloves, boots = [], []
    goggles, face_shields, masks = [], [], []
    ear_protection, harnesses = [], []
    phones, forklifts = [], []

    for det in detections:
        cls = det.get("class_name", "").lower().strip()
        if cls in PERSON_CLASSES:
            persons.append(det)
        elif cls in HELMET_CLASSES:
            helmets.append(det)
        elif cls in VEST_CLASSES:
            vests.append(det)
        elif cls in GLOVES_CLASSES:
            gloves.append(det)
        elif cls in BOOTS_CLASSES:
            boots.append(det)
        elif cls in GOGGLES_CLASSES:
            goggles.append(det)
        elif cls in FACE_SHIELD_CLASSES:
            face_shields.append(det)
        elif cls in MASK_CLASSES:
            masks.append(det)
        elif cls in EAR_PROTECTION_CLASSES:
            ear_protection.append(det)
        elif cls in HARNESS_CLASSES:
            harnesses.append(det)
        elif cls in PHONE_CLASSES:
            phones.append(det)
        elif cls in FORKLIFT_CLASSES:
            forklifts.append(det)

    violations: List[Dict] = []

    # ------------------------------------------------------------------
    # PPE RULES (direct detection where possible)
    # ------------------------------------------------------------------

    # 1) NO_HELMET
    for p in persons:
        p_box = p["bbox"]
        if not _match_person_item_top_iou(p_box, helmets, thr=0.05):
            _push_violation(
                violations, frame_id,
                "NO_HELMET", "HIGH",
                "Person without helmet detected.",
                person_bbox=p_box, track_id=p.get("track_id")
            )

    # 2) NO_VEST (High-vis / safety vest)
    for p in persons:
        p_box = p["bbox"]
        if not _match_person_item_iou(p_box, vests, thr=0.10):
            _push_violation(
                violations, frame_id,
                "NO_VEST", "MEDIUM",
                "Person without safety/high-vis vest detected.",
                person_bbox=p_box, track_id=p.get("track_id")
            )

    # 3) NO_GOGGLES (eye protection) - if model detects goggles
    #    If your model doesn't detect goggles, it will simply never match -> we also emit VLM check below.
    for p in persons:
        p_box = p["bbox"]
        if len(goggles) > 0 and not _match_person_item_top_iou(p_box, goggles, thr=0.03):
            _push_violation(
                violations, frame_id,
                "NO_GOGGLES", "MEDIUM",
                "Person without safety goggles detected.",
                person_bbox=p_box, track_id=p.get("track_id")
            )

    # 4) NO_FACE_SHIELD - if model detects face shield
    for p in persons:
        p_box = p["bbox"]
        if len(face_shields) > 0 and not _match_person_item_top_iou(p_box, face_shields, thr=0.03):
            _push_violation(
                violations, frame_id,
                "NO_FACE_SHIELD", "MEDIUM",
                "Person without face shield detected.",
                person_bbox=p_box, track_id=p.get("track_id")
            )

    # 5) NO_MASK / RESPIRATOR - if model detects masks/respirators
    for p in persons:
        p_box = p["bbox"]
        if len(masks) > 0 and not _match_person_item_top_iou(p_box, masks, thr=0.03):
            _push_violation(
                violations, frame_id,
                "NO_MASK", "MEDIUM",
                "Person without face mask/respirator detected.",
                person_bbox=p_box, track_id=p.get("track_id")
            )

    # 6) NO_EAR_PROTECTION - if model detects it
    for p in persons:
        p_box = p["bbox"]
        if len(ear_protection) > 0 and not _match_person_item_top_iou(p_box, ear_protection, thr=0.02):
            _push_violation(
                violations, frame_id,
                "NO_EAR_PROTECTION", "LOW",
                "Person without hearing protection detected.",
                person_bbox=p_box, track_id=p.get("track_id")
            )

    # 7) NO_HARNESS - if model detects harness
    for p in persons:
        p_box = p["bbox"]
        if len(harnesses) > 0 and not _match_person_item_iou(p_box, harnesses, thr=0.05):
            _push_violation(
                violations, frame_id,
                "NO_HARNESS", "HIGH",
                "Person without safety harness detected.",
                person_bbox=p_box, track_id=p.get("track_id")
            )

    # 8) NO_GLOVES / NO_SAFETY_BOOTS
    #    If model detects gloves/boots, enforce by IoU; otherwise we will emit VLM-check regions below.
    for p in persons:
        p_box = p["bbox"]
        if len(gloves) > 0 and not _match_person_item_iou(p_box, gloves, thr=0.03):
            _push_violation(
                violations, frame_id,
                "NO_GLOVES", "MEDIUM",
                "Person without gloves detected.",
                person_bbox=p_box, track_id=p.get("track_id")
            )
        if len(boots) > 0 and not _match_person_item_iou(p_box, boots, thr=0.03):
            _push_violation(
                violations, frame_id,
                "NO_SAFETY_BOOTS", "MEDIUM",
                "Person without safety boots detected.",
                person_bbox=p_box, track_id=p.get("track_id")
            )

    # ------------------------------------------------------------------
    # HAR RULES (already present + keep)
    # ------------------------------------------------------------------
    if har_states:
        for hs in har_states:
            if hs.get("bending_seconds", 0) >= 10.0:
                _push_violation(
                    violations, frame_id,
                    "BENDING_TOO_LONG", "MEDIUM",
                    f"Worker bending for {hs['bending_seconds']:.1f}s (possible unsafe posture).",
                    person_bbox=hs.get("bbox"),
                    track_id=hs.get("track_id"),
                    extra={"back_angle": hs.get("back_angle")}
                )

    # ------------------------------------------------------------------
    # KEYPOINT-BASED RULES + VLM CHECK REGIONS (fallback)
    # ------------------------------------------------------------------
    if keypoints is not None and len(keypoints) > 0 and frame_shape is not None:
        # A) PHONE_USAGE (keypoints + detected phone bbox)
        for phone in phones:
            phone_box = phone["bbox"]
            for i, person_kp in enumerate(keypoints):
                if is_phone_in_hand(person_kp, phone_box, threshold=50):
                    person_bbox = persons[i]["bbox"] if i < len(persons) else None
                    _push_violation(
                        violations, frame_id,
                        "PHONE_USAGE", "MEDIUM",
                        "Person using cell phone detected.",
                        person_bbox=person_bbox,
                        track_id=persons[i].get("track_id") if i < len(persons) else None,
                        extra={"phone_bbox": phone_box}
                    )
                    break

        # B) Gloves/Boots VLM-check regions (only if detector doesn't provide classes OR you want verification)
        #    We emit "needs_vlm_check": True so your agent/VLM can confirm.
        for i, person_kp in enumerate(keypoints):
            person_bbox = persons[i]["bbox"] if i < len(persons) else None
            track_id = persons[i].get("track_id") if i < len(persons) else None

            # Gloves region check
            hands = get_hands_regions(person_kp, frame_shape)
            if len(hands) > 0 and len(gloves) == 0:
                _push_violation(
                    violations, frame_id,
                    "NO_GLOVES", "MEDIUM",
                    "Person possibly without gloves (needs verification).",
                    person_bbox=person_bbox,
                    track_id=track_id,
                    extra={"hands_regions": hands, "needs_vlm_check": True}
                )

            # Boots region check
            feet = get_feet_regions(person_kp, frame_shape)
            if len(feet) > 0 and len(boots) == 0:
                _push_violation(
                    violations, frame_id,
                    "NO_SAFETY_BOOTS", "MEDIUM",
                    "Person possibly without safety boots (needs verification).",
                    person_bbox=person_bbox,
                    track_id=track_id,
                    extra={"feet_regions": feet, "needs_vlm_check": True}
                )

            # Eye/Mask/Ear PPE VLM-check (optional fallback if your model doesn't detect them)
            # We only emit these if the detector has zero items of that type in the scene.
            if len(goggles) == 0:
                _push_violation(
                    violations, frame_id,
                    "NO_GOGGLES", "LOW",
                    "Eye protection check needed (needs verification).",
                    person_bbox=person_bbox,
                    track_id=track_id,
                    extra={"needs_vlm_check": True, "region_hint": "face"}
                )
            if len(masks) == 0:
                _push_violation(
                    violations, frame_id,
                    "NO_MASK", "LOW",
                    "Mask/respirator check needed (needs verification).",
                    person_bbox=person_bbox,
                    track_id=track_id,
                    extra={"needs_vlm_check": True, "region_hint": "mouth_nose"}
                )
            if len(ear_protection) == 0:
                _push_violation(
                    violations, frame_id,
                    "NO_EAR_PROTECTION", "LOW",
                    "Hearing protection check needed (needs verification).",
                    person_bbox=person_bbox,
                    track_id=track_id,
                    extra={"needs_vlm_check": True, "region_hint": "ears"}
                )

    # ------------------------------------------------------------------
    # Site-safety (non-PPE but common with PPE policy) – optional
    # ------------------------------------------------------------------
    # Example: Person too close to forklift (simple center-distance heuristic)
    # Enable by setting a threshold in pixels (tune per camera).
    FORKLIFT_CLOSE_PX = 120  # tune
    if len(forklifts) > 0:
        for p in persons:
            pc = _center(p["bbox"])
            for f in forklifts:
                fc = _center(f["bbox"])
                if _dist(pc, fc) < FORKLIFT_CLOSE_PX:
                    _push_violation(
                        violations, frame_id,
                        "FORKLIFT_PROXIMITY", "HIGH",
                        "Person too close to forklift (collision risk).",
                        person_bbox=p["bbox"],
                        track_id=p.get("track_id"),
                        extra={"forklift_bbox": f["bbox"], "distance_px": _dist(pc, fc)}
                    )
                    break

    return violations
