# main.py
from collections import Counter
from video_processor import frames_dir_to_video
from agent_graph import run_safety_agent
from logger import setup_logger

logger = setup_logger("Main")

# ترتيب severities عشان نطلع "أعلى" severity في النوع
SEVERITY_RANK = {"LOW": 1, "MEDIUM": 2, "HIGH": 3}


def _dedupe_violations(violations):
    """
    يقلل التكرار: نفس النوع + نفس track_id (أو نفس person_bbox) في نفس frame.
    """
    seen = set()
    out = []
    for v in violations:
        v_type = v.get("type")
        frame_id = v.get("frame_id")
        track_id = v.get("track_id")
        person_bbox = tuple(v.get("person_bbox") or [])
        key = (frame_id, v_type, track_id, person_bbox)
        if key in seen:
            continue
        seen.add(key)
        out.append(v)
    return out


def _summarize_violations(violations):
    """
    يطلع summary سريع: counts لكل violation type + أعلى severity لكل type
    """
    counts = Counter()
    max_sev = {}

    for v in violations:
        t = v.get("type", "UNKNOWN")
        s = (v.get("severity") or "LOW").upper()
        counts[t] += 1

        if t not in max_sev or SEVERITY_RANK.get(s, 0) > SEVERITY_RANK.get(max_sev[t], 0):
            max_sev[t] = s

    return counts, max_sev


def main():
    logger.info("Starting factory safety analysis (Frames -> Video)...")

    frames_dir = "5_tr20"
    output_video = "output_violations.mp4"

    # ✅ Recommended settings:
    # - resize_to=(640,360) for speed
    # - skip=2 for more speed on CPU
    all_violations = frames_dir_to_video(
        frames_dir=frames_dir,
        output_video_path=output_video,
        fps=25,
        resize_to=(640, 360),
        skip=1,
        limit=None,
    )

    if not all_violations:
        logger.info("No violations detected.")
        print(f"\n✅ Output video saved as: {output_video}\n")
        return

    # ✅ 1) Dedupe (مفيد خصوصًا مع PPE rules الجديدة)
    all_violations = _dedupe_violations(all_violations)

    logger.info("Violations detected (after dedupe): %d", len(all_violations))

    # ✅ 2) Quick PPE summary قبل الـ agent
    counts, max_sev = _summarize_violations(all_violations)
    print("\n=== Quick Violation Summary ===")
    for v_type, c in counts.most_common():
        print(f"- {v_type}: {c} (max severity: {max_sev.get(v_type, 'LOW')})")

    # ✅ 3) قلل الحمل على الـ agent لو violations ضخمة
    # خد أحدث/أقوى 200 violation فقط (تقدر تغيّر الرقم)
    MAX_FOR_AGENT = 200
    if len(all_violations) > MAX_FOR_AGENT:
        logger.warning("Too many violations (%d). Sending only last %d to agent.",
                       len(all_violations), MAX_FOR_AGENT)
        all_violations_for_agent = all_violations[-MAX_FOR_AGENT:]
    else:
        all_violations_for_agent = all_violations

    summary = run_safety_agent(all_violations_for_agent)
    print("\n=== AI Safety Report ===\n")
    print(summary)

    print(f"\n✅ Output video saved as: {output_video}\n")


if __name__ == "__main__":
    main()
