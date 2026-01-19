# config.py

# 🔹 Where your frames are stored (relative to project root)
FRAMES_DIR = "5_tr20"      # e.g. D:\factory_safety_system\5_tr20

# 🔹 YOLO11x model paths
YOLO_MODEL_PATH = "yolo11x.pt"
YOLO_POSE_MODEL_PATH = "yolo11x-pose.pt"  # For keypoints detection

# 🔹 Device: "cpu" or "cuda"
DEVICE = "cpu"  # لو عندك GPU و CUDA شغّال خليه "cuda"

# 🔹 Detection confidence thresholds
CONF_THRESHOLD = 0.35
KEYPOINT_CONF_THRESHOLD = 0.5  # Minimum confidence for valid keypoint

# 🔹 Local LLM via Ollama
OLLAMA_MODEL = "llama3.2:3b"
VLM_MODEL = "moondream"  # Vision Language Model for PPE verification

# 🔹 New Rules Thresholds
PHONE_HAND_DISTANCE_THRESHOLD = 50  # Max distance (pixels) between phone and hand
HAND_REGION_MARGIN = 20  # Margin around wrist for hand crop
FOOT_REGION_MARGIN_X = 15  # Horizontal margin around ankle
FOOT_REGION_MARGIN_Y_DOWN = 40  # Vertical margin below ankle for boot

# 🔹 SAM2 Configuration (if used)
SAM_MODEL_TYPE = "vit_h"
SAM_CHECKPOINT_PATH = "sam_vit_h_4b8939.pth"
SAM_DEVICE = "cpu"
