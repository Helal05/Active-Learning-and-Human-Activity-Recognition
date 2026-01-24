import os
import glob
import cv2
import streamlit as st
import pandas as pd
import subprocess
import shutil
from collections import Counter
from config import FRAMES_DIR
from video_processor import frames_dir_to_video
from agent_graph import run_safety_agent


# ---------------- FFmpeg discovery ----------------
# Prefer config path if exists, else try PATH, else fallback to your old hardcoded path.
DEFAULT_HARDCODED = r"C:\Users\Ra7ma\AppData\Local\Microsoft\WinGet\Links\ffmpeg.exe"

def get_ffmpeg_path() -> str:
    # 1) environment override
    env_path = os.environ.get("FFMPEG_PATH", "").strip()
    if env_path and os.path.exists(env_path):
        return env_path

    # 2) system PATH
    p = shutil.which("ffmpeg")
    if p:
        return p

    # 3) fallback hardcoded (if exists)
    if os.path.exists(DEFAULT_HARDCODED):
        return DEFAULT_HARDCODED

    return ""


FFMPEG_PATH = get_ffmpeg_path()


# ---------------- Small helpers ----------------
SEVERITY_RANK = {"LOW": 1, "MEDIUM": 2, "HIGH": 3}

def get_frame_paths(frames_dir: str):
    patterns = ["*.jpg", "*.jpeg", "*.png"]
    paths = []
    for p in patterns:
        paths.extend(glob.glob(os.path.join(frames_dir, p)))
    paths.sort()
    return paths


def convert_avi_to_mp4_h264(avi_path: str, mp4_path: str):
    if not FFMPEG_PATH:
        return False, "FFmpeg not found. Install ffmpeg OR add it to PATH OR set env var FFMPEG_PATH."

    cmd = [
        FFMPEG_PATH, "-y",
        "-i", os.path.abspath(avi_path),
        "-c:v", "libx264",
        "-preset", "veryfast",
        "-crf", "23",
        "-pix_fmt", "yuv420p",
        "-movflags", "+faststart",
        os.path.abspath(mp4_path),
    ]

    p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if p.returncode != 0:
        return False, p.stderr[-3000:]
    return True, ""


def dedupe_violations(violations):
    """
    Reduce duplicates: same frame_id + type + track_id (or same bbox) repeated.
    """
    seen = set()
    out = []
    for v in violations or []:
        frame_id = v.get("frame_id")
        v_type = v.get("type")
        track_id = v.get("track_id")
        person_bbox = tuple(v.get("person_bbox") or [])
        key = (frame_id, v_type, track_id, person_bbox)
        if key in seen:
            continue
        seen.add(key)
        out.append(v)
    return out


def summarize_violations(violations):
    counts = Counter()
    max_sev = {}
    needs_vlm = 0

    for v in violations or []:
        t = v.get("type", "UNKNOWN")
        s = (v.get("severity") or "LOW").upper()
        counts[t] += 1

        if v.get("needs_vlm_check"):
            needs_vlm += 1

        if t not in max_sev or SEVERITY_RANK.get(s, 0) > SEVERITY_RANK.get(max_sev[t], 0):
            max_sev[t] = s

    rows = []
    for t, c in counts.most_common():
        rows.append({"type": t, "count": c, "max_severity": max_sev.get(t, "LOW")})
    return pd.DataFrame(rows), needs_vlm


# ---------------- UI setup ----------------
st.set_page_config(page_title="Factory Safety Monitoring", layout="wide")
st.title("🏭 Factory Safety Monitoring")
st.write("")

# ---------------- Session State ----------------
if "analysis_done" not in st.session_state:
    st.session_state.analysis_done = False
    st.session_state.all_violations = []
    st.session_state.output_avi = ""
    st.session_state.output_mp4 = ""
    st.session_state.total_frames = 0

# ---------------- Sidebar ----------------
with st.sidebar:
    st.header("Controls")

    frames_dir = st.text_input("Frames Folder", value=FRAMES_DIR)
    fps = st.number_input("FPS", min_value=1, max_value=60, value=25)
    resize = st.selectbox("Resize", ["640x360 (faster)", "Original"])
    skip = st.number_input("Skip Frames", min_value=1, max_value=10, value=1)
    limit = st.number_input("Max Frames (0 = all)", min_value=0, value=0)

    st.caption(f"FFmpeg: {'✅ Found' if FFMPEG_PATH else '❌ Not Found'}")
    if not FFMPEG_PATH:
        st.warning("FFmpeg not found. Add ffmpeg to PATH or set env var FFMPEG_PATH.")

    run_btn = st.button("🎥 Run & Export MP4 (H264)")

# ---------------- Run Pipeline ----------------
if run_btn:
    if not os.path.isdir(frames_dir):
        st.error(f"Frames folder not found: {frames_dir}")
        st.stop()

    frame_paths = get_frame_paths(frames_dir)
    st.session_state.total_frames = len(frame_paths)

    if not frame_paths:
        st.error("No frames found (jpg/png).")
        st.stop()

    resize_to = (640, 360) if resize.startswith("640") else None
    limit_val = int(limit) if int(limit) > 0 else None

    avi_path = "output_violations.avi"
    mp4_path = "output_violations.mp4"

    for f in [avi_path, mp4_path]:
        if os.path.exists(f):
            os.remove(f)

    with st.spinner("1️⃣ Exporting AVI (OpenCV MJPG)..."):
        all_violations = frames_dir_to_video(
            frames_dir=frames_dir,
            output_video_path=avi_path,
            fps=int(fps),
            resize_to=resize_to,
            skip=int(skip),
            limit=limit_val,
        )

    if not os.path.exists(avi_path) or os.path.getsize(avi_path) < 50_000:
        st.error("AVI not created correctly (file missing or too small).")
        st.stop()

    st.success(f"✅ AVI created ({os.path.getsize(avi_path)/1024/1024:.2f} MB)")

    with st.spinner("2️⃣ Converting AVI → MP4 (H264)..."):
        ok, err = convert_avi_to_mp4_h264(avi_path, mp4_path)

    if not ok or (not os.path.exists(mp4_path)) or os.path.getsize(mp4_path) < 50_000:
        st.error("MP4 conversion failed.")
        st.code(err)
        st.stop()

    st.success(f"✅ MP4 created ({os.path.getsize(mp4_path)/1024/1024:.2f} MB)")

    # ✅ Dedupe before storing (important with PPE rules)
    all_violations = dedupe_violations(all_violations)

    st.session_state.output_avi = avi_path
    st.session_state.output_mp4 = mp4_path
    st.session_state.all_violations = all_violations
    st.session_state.analysis_done = True

# ---------------- UI ----------------
if st.session_state.analysis_done:
    st.markdown("---")
    st.subheader("🎬 Output Video (MP4 H264)")
    st.video(st.session_state.output_mp4)

    st.markdown("---")
    st.subheader("📋 Violations Summary")

    summary_df, needs_vlm_cnt = summarize_violations(st.session_state.all_violations)
    if not summary_df.empty:
        st.dataframe(summary_df, use_container_width=True)
        if needs_vlm_cnt > 0:
            st.info(f"ℹ️ {needs_vlm_cnt} violations are flagged as needs_vlm_check=True (needs verification).")
    else:
        st.success("No violations detected.")

    st.markdown("---")
    st.subheader("🧾 All Violations (raw)")
    df = pd.DataFrame(st.session_state.all_violations)
    if not df.empty:
        st.dataframe(df, use_container_width=True)
    else:
        st.success("No violations detected.")

    st.markdown("---")
    st.subheader("🧠 AI Safety Officer Report")

    if st.session_state.all_violations:
        # ✅ Avoid sending huge payload to the agent
        MAX_FOR_AGENT = 200
        payload = st.session_state.all_violations[-MAX_FOR_AGENT:]
        if len(st.session_state.all_violations) > MAX_FOR_AGENT:
            st.warning(f"Too many violations. Sending last {MAX_FOR_AGENT} to AI report.")
        st.write(run_safety_agent(payload))
else:
    st.info("Set options and click **Run & Export MP4 (H264)**.")
