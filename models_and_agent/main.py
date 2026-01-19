# main.py
from video_processor import frames_dir_to_video
from agent_graph import run_safety_agent
from logger import setup_logger

logger = setup_logger("Main")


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

    logger.info("Violations detected: %d", len(all_violations))

    if all_violations:
        summary = run_safety_agent(all_violations)
        print("\n=== AI Safety Report ===\n")
        print(summary)

    print(f"\n✅ Output video saved as: {output_video}\n")


if __name__ == "__main__":
    main()
