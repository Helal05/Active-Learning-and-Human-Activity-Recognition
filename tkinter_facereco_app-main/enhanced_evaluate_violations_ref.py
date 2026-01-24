# New enhanced evaluate_violations for video_processing_service.py
# Replace lines 329-469

def evaluate_violations(
    frame_id: int,
    detections: List[Dict],
   keypoints: Optional[np.ndarray] = None,
    har_states: Optional[List[PersonState]] = None,
) -> List[Dict]:
    """Evaluate safety violations based on detections (Enhanced - 9 PPE types)"""
    persons, helmets, vests = [], [], []
    gloves, boots = [], []
    goggles, face_shields, masks = [], [], []
    ear_protection, harnesses = [], []
    phones, forklifts = [], []

    for det in detections:
        cls = det["class_name"].lower()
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

    # ==================== PPE VIOLATIONS ====================
    
    # 1) NO_HELMET (HIGH severity)
    for p in persons:
        p_box = p["bbox"]
        if not any(iou(p_box, h["bbox"]) > 0.05 for h in helmets):
            violations.append({
                "frame_id": frame_id,
                "type": "NO_HELMET",
                "severity": "HIGH",
                "description": "Person without helmet/hardhat detected.",
                "person_bbox": p_box,
                "track_id": p.get("track_id"),
                "confidence": p.get("confidence", 0.0)
            })
    
    # 2) NO_VEST (MEDIUM severity)
    for p in persons:
        p_box = p["bbox"]
        if not any(iou(p_box, v["bbox"]) > 0.10 for v in vests):
            violations.append({
                "frame_id": frame_id,
                "type": "NO_VEST",
                "severity": "MEDIUM",
                "description": "Person without high-visibility safety vest detected.",
                "person_bbox": p_box,
                "track_id": p.get("track_id"),
                "confidence": p.get("confidence", 0.0)
            })
    
    # 3) NO_GLOVES (MEDIUM severity) - YOLO detection if available
    if len(gloves) > 0:
        for p in persons:
            p_box = p["bbox"]
            if not any(iou(p_box, g["bbox"]) > 0.03 for g in gloves):
                violations.append({
                    "frame_id": frame_id,
                    "type": "NO_GLOVES",
                    "severity": "MEDIUM",
                    "description": "Worker without safety gloves detected.",
                    "person_bbox": p_box,
                    "track_id": p.get("track_id"),
                    "confidence": p.get("confidence", 0.0)
                })
    
    # 4) NO_SAFETY_BOOTS (MEDIUM severity) - YOLO detection if available
    if len(boots) > 0:
        for p in persons:
            p_box = p["bbox"]
            if not any(iou(p_box, b["bbox"]) > 0.03 for b in boots):
                violations.append({
                    "frame_id": frame_id,
                    "type": "NO_SAFETY_BOOTS",
                    "severity": "MEDIUM",
                    "description": "Worker without safety boots detected.",
                    "person_bbox": p_box,
                    "track_id": p.get("track_id"),
                    "confidence": p.get("confidence", 0.0)
                })
    
    # 5) NO_GOGGLES (MEDIUM severity)
    if len(goggles) > 0:
        for p in persons:
            p_box = p["bbox"]
            if not any(iou(p_box, g["bbox"]) > 0.03 for g in goggles):
                violations.append({
                    "frame_id": frame_id,
                    "type": "NO_GOGGLES",
                    "severity": "MEDIUM",
                    "description": "Worker without safety goggles/eye protection detected.",
                    "person_bbox": p_box,
                    "track_id": p.get("track_id"),
                    "confidence": p.get("confidence", 0.0)
                })
    
    # 6) NO_FACE_SHIELD (MEDIUM severity)
    if len(face_shields) > 0:
        for p in persons:
            p_box = p["bbox"]
            if not any(iou(p_box, fs["bbox"]) > 0.03 for fs in face_shields):
                violations.append({
                    "frame_id": frame_id,
                    "type": "NO_FACE_SHIELD",
                    "severity": "MEDIUM",
                    "description": "Worker without face shield detected.",
                    "person_bbox": p_box,
                    "track_id": p.get("track_id"),
                    "confidence": p.get("confidence", 0.0)
                })
    
    # 7) NO_MASK (MEDIUM severity)
    if len(masks) > 0:
        for p in persons:
            p_box = p["bbox"]
            if not any(iou(p_box, m["bbox"])  > 0.03 for m in masks):
                violations.append({
                    "frame_id": frame_id,
                    "type": "NO_MASK",
                    "severity": "MEDIUM",
                    "description": "Worker without face mask/respirator detected.",
                    "person_bbox": p_box,
                    "track_id": p.get("track_id"),
                    "confidence": p.get("confidence", 0.0)
                })
    
    # 8) NO_EAR_PROTECTION (LOW severity)
    if len(ear_protection) > 0:
        for p in persons:
            p_box = p["bbox"]
            if not any(iou(p_box, ep["bbox"]) > 0.02 for ep in ear_protection):
                violations.append({
                    "frame_id": frame_id,
                    "type": "NO_EAR_PROTECTION",
                    "severity": "LOW",
                    "description": "Worker without hearing protection detected.",
                    "person_bbox": p_box,
                    "track_id": p.get("track_id"),
                    "confidence": p.get("confidence", 0.0)
                })
    
    # 9) NO_HARNESS (HIGH severity)
    if len(harnesses) > 0:
        for p in persons:
            p_box = p["bbox"]
            if not any(i ou(p_box, h["bbox"]) > 0.05 for h in harnesses):
                violations.append({
                    "frame_id": frame_id,
                    "type": "NO_HARNESS",
                    "severity": "HIGH",
                    "description": "Worker without safety harness detected.",
                    "person_bbox": p_box,
                    "track_id": p.get("track_id"),
                    "confidence": p.get("confidence", 0.0)
                })

    # ==================== BEHAVIORAL VIOLATIONS ====================
    
    # PHONE_USAGE (MEDIUM severity) - keypoint-based
    if len(phones) > 0:
        for phone in phones:
            phone_box = phone["bbox"]
            # Find closest person
            for p in persons:
                p_box = p["bbox"]
                phone_center = ((phone_box[0] + phone_box[2]) / 2, (phone_box[1] + phone_box[3]) / 2)
                person_center = ((p_box[0] + p_box[2]) / 2, (p_box[1] + p_box[3]) / 2)
                dist = ((phone_center[0] - person_center[0])**2 + (phone_center[1] - person_center[1])**2) ** 0.5
                
                if dist < 150:  # Pixel distance threshold
                    violations.append({
                        "frame_id": frame_id,
                        "type": "PHONE_USAGE",
                        "severity": "MEDIUM",
                        "description": "Worker using cell phone detected.",
                        "person_bbox": p_box,
                        "track_id": p.get("track_id"),
                        "phone_bbox": phone_box
                    })
                    break  # One violation per phone
    
    # BENDING_TOO_LONG (MEDIUM severity) - HAR
    if har_states:
        for hs in har_states:
            if hs.bending_seconds >= 10.0:
                violations.append({
                    "frame_id": frame_id,
                    "type": "BENDING_TOO_LONG",
                    "severity": "MEDIUM",
                    "description": f"Worker bending for {hs.bending_seconds:.1f}s (possible unsafe posture).",
                    "person_bbox": None,
                    "track_id": hs.track_id,
                    "back_angle": hs.back_angle,
                })
    
    # FORKLIFT_PROXIMITY (HIGH severity)
    if len(forklifts) > 0:
        FORKLIFT_CLOSE_PX = 120  # Distance threshold in pixels
        for p in persons:
            p_box = p["bbox"]
            p_center = ((p_box[0] + p_box[2]) / 2, (p_box[1] + p_box[3]) / 2)
            
            for f in forklifts:
                f_box = f["bbox"]
                f_center = ((f_box[0] + f_box[2]) / 2, (f_box[1] + f_box[3]) / 2)
                dist = ((p_center[0] - f_center[0])**2 + (p_center[1] - f_center[1])**2) ** 0.5
                
                if dist < FORKLIFT_CLOSE_PX:
                    violations.append({
                        "frame_id": frame_id,
                        "type": "FORKLIFT_PROXIMITY",
                        "severity": "HIGH",
                        "description": f"Person dangerously close to forklift ({dist:.0f}px).",
                        "person_bbox": p_box,
                        "track_id": p.get("track_id"),
                        "forklift_bbox": f_box,
                        "distance_px": dist
                    })
                    break  # One violation per person

    return violations
