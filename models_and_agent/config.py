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

# 🔹 VLM Verification Settings
ENABLE_VLM_VERIFICATION = False  # ⚠️ Set to True for high accuracy (slower performance)
VLM_CONFIDENCE_THRESHOLD = "medium"  # "low", "medium", "high" - minimum confidence required
VLM_BATCH_SIZE = 5  # Number of violations to verify in batch (performance tuning)

# 🔹 PPE Detection IoU Thresholds (for matching PPE to persons)
PPE_IOU_THRESHOLD_HELMET = 0.05  # Helmet (head area)
PPE_IOU_THRESHOLD_VEST = 0.10    # Vest (torso area)
PPE_IOU_THRESHOLD_GLOVES = 0.03  # Gloves (hands area)
PPE_IOU_THRESHOLD_BOOTS = 0.03   # Safety boots (feet area)
PPE_IOU_THRESHOLD_GOGGLES = 0.03  # Goggles (face area)
PPE_IOU_THRESHOLD_MASK = 0.03    # Mask (face area)
PPE_IOU_THRESHOLD_EAR_PROTECTION = 0.02  # Ear protection
PPE_IOU_THRESHOLD_HARNESS = 0.05  # Safety harness

# 🔹 Violation Processing Settings
ENABLE_VIOLATION_DEDUPLICATION = True  # Remove duplicate violations in same frame
MAX_VIOLATIONS_FOR_AGENT = 200  # Maximum violations to send to AI agent (performance limit)

# 🔹 SAM2 Configuration (if used)
SAM_MODEL_TYPE = "vit_h"
SAM_CHECKPOINT_PATH = "sam_vit_h_4b8939.pth"
SAM_DEVICE = "cpu"
