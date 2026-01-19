"""
Enhanced video processor with VLM verification for gloves and boots
"""

from video_processor import process_frames
from vlm_ppe_classifier import verify_gloves_vlm, verify_boots_vlm
import cv2

def process_frames_with_vlm_verification(limit: int = None):
    """
    Process frames with VLM verification for gloves and boots
    """
    print("🚀 Processing frames with VLM verification")
    print("=" * 70)
    
    # First, run standard processing
    all_detections, all_violations, frames_with_overlay = process_frames(limit=limit)
    
    print(f"\n🔍 Initial violations: {len(all_violations)}")
    
    # Filter violations that need VLM check
    needs_vlm = [v for v in all_violations if v.get('needs_vlm_check', False)]
    
    print(f"📋 Violations needing VLM verification: {len(needs_vlm)}")
    
    if not needs_vlm:
        print("✅ No VLM verification needed!")
        return all_detections, all_violations, frames_with_overlay
    
    # Load frames for VLM checks
    from config import FRAMES_DIR
    import os
    
    frame_paths = sorted([os.path.join(FRAMES_DIR, f) for f in os.listdir(FRAMES_DIR) if f.endswith('.jpg')])
    if limit:
        frame_paths = frame_paths[:limit]
    
    # Verify each violation
    verified_violations = []
    removed_count = 0
    
    print("\n🔬 Running VLM verification...")
    
    for v in all_violations:
        if not v.get('needs_vlm_check', False):
            # Keep violations that don't need VLM
            verified_violations.append(v)
            continue
        
        frame_id = v['frame_id']
        violation_type = v['type']
        
        # Load frame
        if frame_id >= len(frame_paths):
            verified_violations.append(v)
            continue
            
        frame = cv2.imread(frame_paths[frame_id])
        if frame is None:
            verified_violations.append(v)
            continue
        
        # Verify based on type
        is_violation = False
        
        if violation_type == "NO_GLOVES" and 'hands_regions' in v:
            # Check each hand
            for hand_region in v['hands_regions']:
                if not verify_gloves_vlm(frame, hand_region):
                    is_violation = True  # At least one hand without gloves
                    break
        
        elif violation_type == "NO_SAFETY_BOOTS" and 'feet_regions' in v:
            # Check each foot
            for foot_region in v['feet_regions']:
                if not verify_boots_vlm(frame, foot_region):
                    is_violation = True  # At least one foot without boots
                    break
        
        # Keep violation only if confirmed
        if is_violation:
            # Remove the flag
            v_copy = v.copy()
            v_copy.pop('needs_vlm_check', None)
            v_copy['verified_by_vlm'] = True
            verified_violations.append(v_copy)
        else:
            removed_count += 1
    
    print(f"\n✅ VLM verification complete!")
    print(f"   • Initial violations: {len(all_violations)}")
    print(f"   • Verified violations: {len(verified_violations)}")
    print(f"   • False positives removed: {removed_count}")
    
    return all_detections, verified_violations, frames_with_overlay


if __name__ == "__main__":
    import sys
    
    limit = int(sys.argv[1]) if len(sys.argv) > 1 else 10
    
    print(f"\n📹 Processing {limit} frames with VLM verification\n")
    
    detections, violations, frames = process_frames_with_vlm_verification(limit=limit)
    
    print("\n" + "=" * 70)
    print("📊 FINAL RESULTS")
    print("=" * 70)
    
    print(f"\n✅ Processed: {len(detections)} frames")
    print(f"🚨 Total violations: {len(violations)}")
    
    # Group by type
    if violations:
        viol_types = {}
        for v in violations:
            vtype = v['type']
            viol_types[vtype] = viol_types.get(vtype, 0) + 1
        
        print("\n📋 Violations by Type:")
        for vtype in sorted(viol_types.keys()):
            count = viol_types[vtype]
            verified = sum(1 for v in violations if v['type'] == vtype and v.get('verified_by_vlm', False))
            if verified > 0:
                print(f"   • {vtype}: {count} ({verified} VLM-verified)")
            else:
                print(f"   • {vtype}: {count}")
