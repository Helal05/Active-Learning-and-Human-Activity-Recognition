# PPE Detection System Documentation

## Overview

This enhanced factory safety monitoring system provides comprehensive Personal Protective Equipment (PPE) detection and verification capabilities. The system combines YOLO-based object detection with optional Vision Language Model (VLM) verification for high-accuracy safety compliance monitoring.

## Supported PPE Types

### Primary PPE (High Priority)

| PPE Type | Detection Method | Severity | VLM Verification |
|----------|-----------------|----------|------------------|
| **Safety Helmet** | YOLO + VLM | HIGH | ✅ Supported |
| **Safety Vest** | YOLO + VLM | MEDIUM | ✅ Supported |
| **Safety Gloves** | YOLO + Keypoints + VLM | MEDIUM | ✅ Supported |
| **Safety Boots** | YOLO + Keypoints + VLM | MEDIUM | ✅ Supported |

### Additional PPE (Optional)

| PPE Type | Detection Method | Severity | VLM Verification |
|----------|-----------------|----------|------------------|
| **Safety Goggles** | YOLO + VLM | MEDIUM | ✅ Supported |
| **Face Mask/Respirator** | YOLO + VLM | MEDIUM | ✅ Supported |
| **Face Shield** | YOLO + VLM | MEDIUM | ✅ Supported |
| **Ear Protection** | YOLO + VLM | LOW | ✅ Supported |
| **Safety Harness** | YOLO | HIGH | ❌ Not yet |

## Detection Methods

### 1. YOLO-based Detection

The primary detection method uses YOLO to identify PPE items directly in the frame.

**Supported YOLO Class Names** (with aliases):
- Helmet: `helmet`, `hardhat`, `hard hat`, `safety_helmet`
- Vest: `vest`, `safety vest`, `high-vis vest`, `reflective vest`
- Gloves: `gloves`, `safety gloves`, `work gloves`
- Boots: `boots`, `safety boots`, `steel toe boots`
- Goggles: `goggles`, `safety goggles`, `eye protection`
- Mask: `mask`, `respirator`, `n95`, `face mask`
- Face Shield: `face shield`, `faceshield`
- Ear Protection: `earplugs`, `earmuffs`, `hearing protection`
- Harness: `harness`, `safety harness`

### 2. Keypoint-based Detection

For PPE items difficult to detect directly (gloves, boots), the system uses YOLO-Pose keypoints to:
- Extract hand regions (wrist keypoints + margin)
- Extract feet regions (ankle keypoints + margin)
- Extract head/face regions (facial keypoints)

These regions are then verified using VLM.

### 3. VLM Verification (Optional)

When enabled (`ENABLE_VLM_VERIFICATION = True`), violations flagged with `needs_vlm_check` are verified using a Vision Language Model (Moondream via Ollama).

**VLM Benefits:**
- ✅ Higher accuracy for ambiguous cases
- ✅ Reduces false positives
- ✅ Can detect PPE missed by YOLO
- ⚠️ Slower processing (use selectively)

## Violation Types

### PPE Violations

| Violation Type | Description | Default Severity |
|---------------|-------------|------------------|
| `NO_HELMET` | Worker without safety helmet/hardhat | HIGH |
| `NO_VEST` | Worker without high-visibility vest | MEDIUM |
| `NO_GLOVES` | Worker without safety gloves | MEDIUM |
| `NO_SAFETY_BOOTS` | Worker without safety boots | MEDIUM |
| `NO_GOGGLES` | Worker without eye protection | MEDIUM |
| `NO_MASK` | Worker without face mask/respirator | MEDIUM |
| `NO_FACE_SHIELD` | Worker without face shield | MEDIUM |
| `NO_EAR_PROTECTION` | Worker without hearing protection | LOW |
| `NO_HARNESS` | Worker without safety harness | HIGH |

### Behavioral Violations

| Violation Type | Description | Severity |
|---------------|-------------|----------|
| `PHONE_USAGE` | Worker using cell phone | MEDIUM |
| `BENDING_TOO_LONG` | Unsafe posture (bending >10s) | MEDIUM |
| `FORKLIFT_PROXIMITY` | Worker too close to forklift | HIGH |

## Configuration

All settings are defined in [config.py](file:///c:/Users/dell/Downloads/factorysafety/models_and_agent/config.py).

### Essential Settings

```python
# YOLO Models
YOLO_MODEL_PATH = "yolo11x.pt"
YOLO_POSE_MODEL_PATH = "yolo11x-pose.pt"

# Device
DEVICE = "cpu"  # or "cuda" if GPU available

# Detection Thresholds
CONF_THRESHOLD = 0.35  # Minimum confidence for detections
KEYPOINT_CONF_THRESHOLD = 0.5  # Minimum confidence for keypoints
```

### VLM Verification Settings

```python
# Enable/Disable VLM Verification
ENABLE_VLM_VERIFICATION = False  # ⚠️ Set True for high accuracy (slower)

# VLM Configuration
VLM_MODEL = "moondream"  # Ollama VLM model
VLM_CONFIDENCE_THRESHOLD = "medium"  # "low", "medium", "high"
VLM_BATCH_SIZE = 5  # Violations to verify in batch
```

### PPE Detection Fine-tuning

```python
# IoU thresholds for matching PPE to persons
PPE_IOU_THRESHOLD_HELMET = 0.05
PPE_IOU_THRESHOLD_VEST = 0.10
PPE_IOU_THRESHOLD_GLOVES = 0.03
PPE_IOU_THRESHOLD_BOOTS = 0.03
PPE_IOU_THRESHOLD_GOGGLES = 0.03
PPE_IOU_THRESHOLD_MASK = 0.03
PPE_IOU_THRESHOLD_EAR_PROTECTION = 0.02
PPE_IOU_THRESHOLD_HARNESS = 0.05
```

### Performance Optimization

```python
# Violation Processing
ENABLE_VIOLATION_DEDUPLICATION = True
MAX_VIOLATIONS_FOR_AGENT = 200  # Limit for AI report
```

## Usage

### Basic Usage (No VLM)

```bash
cd models_and_agent
python main.py
```

This runs the full pipeline with YOLO detection only (fast).

### With VLM Verification (High Accuracy)

1. Enable VLM in `config.py`:
```python
ENABLE_VLM_VERIFICATION = True
```

2. Ensure Ollama is running with Moondream:
```bash
ollama pull moondream
ollama serve
```

3. Run the pipeline:
```bash
python main.py
```

### Streamlit UI

```bash
streamlit run app.py
```

The UI provides:
- Video processing controls
- Real-time violation summary
- VLM verification status
- AI safety officer report

## Architecture

```mermaid
graph TD
    A[Video Frames] --> B[UnifiedDetector]
    B --> C[YOLO Detection]
    B --> D[YOLO-Pose Keypoints]
    C --> E[Rules Engine]
    D --> E
    E --> F{VLM Enabled?}
    F -->|Yes| G[VLM Verification]
    F -->|No| H[Violations List]
    G --> H
    H --> I[Deduplication]
    I --> J[AI Agent Report]
    I --> K[Annotated Video]
```

## Workflow

1. **Frame Processing**
   - Load frames from directory
   - Resize (optional, for performance)
   - Skip frames (optional, e.g., every 2nd frame)

2. **Detection**
   - YOLO detects objects and PPE
   - YOLO-Pose extracts keypoints
   - Class names normalized (e.g., "hard hat" → "helmet")

3. **Rule Evaluation**
   - Check each person for required PPE
   - Use IoU to match PPE items to persons
   - Flag violations with `needs_vlm_check` if detector unsure

4. **VLM Verification** (Optional)
   - Extract regions (hands, feet, face) from keypoints
   - Query VLM for each flagged violation
   - Upgrade severity or remove false positives

5. **Post-Processing**
   - Deduplicate violations (same frame + person + type)
   - Summarize by type and severity
   - Limit violations sent to AI agent

6. **Output**
   - Annotated video with bounding boxes
   - Violation summary table
   - AI-generated safety report

## Performance Tips

### Speed Optimization

1. **Disable VLM** (default): `ENABLE_VLM_VERIFICATION = False`
2. **Resize frames**: `resize_to=(640, 360)`
3. **Skip frames**: `skip=2` (process every 2nd frame)
4. **Use GPU**: Set `DEVICE = "cuda"` if available

### Accuracy Optimization

1. **Enable VLM**: `ENABLE_VLM_VERIFICATION = True`
2. **Lower confidence threshold**: `CONF_THRESHOLD = 0.25`
3. **Process all frames**: `skip=1`
4. **Use full resolution**: `resize_to=None`

### Balanced (Recommended)

```python
ENABLE_VLM_VERIFICATION = False  # Fast
CONF_THRESHOLD = 0.35
resize_to = (640, 360)
skip = 1
```

## Violation Data Structure

Each violation is a dictionary with the following structure:

```python
{
    "frame_id": 42,
    "type": "NO_HELMET",
    "severity": "HIGH",  # "LOW", "MEDIUM", "HIGH"
    "description": "Person without helmet detected.",
    "person_bbox": [x1, y1, x2, y2],  # Bounding box
    "track_id": 5,  # Person tracking ID (optional)
    "needs_vlm_check": False,  # True if VLM verification recommended
    "vlm_verified": False,  # True if VLM has verified
    "extra": {  # Additional metadata
        "hands_regions": [(x1,y1,x2,y2), ...],  # For gloves check
        "feet_regions": [(x1,y1,x2,y2), ...],  # For boots check
        "region_hint": "face",  # For face-based PPE
    }
}
```

## Troubleshooting

### No PPE Detected

**Issue**: YOLO doesn't detect any PPE items.

**Solutions**:
1. Verify model supports PPE classes (use YOLO trained on PPE dataset)
2. Lower `CONF_THRESHOLD` (e.g., 0.25)
3. Check class name aliases in `yolo_detector.py`
4. Enable VLM verification as fallback

### Too Many False Positives

**Issue**: System reports violations incorrectly.

**Solutions**:
1. Enable VLM verification
2. Adjust IoU thresholds in `config.py`
3. Increase `CONF_THRESHOLD` (e.g., 0.45)
4. Review violation deduplication logic

### VLM Verification Slow

**Issue**: Processing takes too long with VLM enabled.

**Solutions**:
1. Reduce `VLM_BATCH_SIZE`
2. Process fewer frames (`skip=3`)
3. Resize frames to smaller resolution
4. Only enable VLM for critical PPE (modify `verify_violations_with_vlm`)

### Import Errors

**Issue**: `ImportError` when running scripts.

**Solutions**:
1. Verify all files are in same directory
2. Check Python path includes `models_and_agent`
3. Install missing dependencies (`pip install -r requirements.txt`)
4. Ensure Ollama is installed if using VLM

## Future Enhancements

- [ ] Person-specific violation tracking (link keypoints to detections)
- [ ] Multi-camera support
- [ ] Real-time streaming support
- [ ] Custom PPE types via configuration
- [ ] VLM verification for helmet and vest
- [ ] Integration with alert systems
- [ ] Historical violation analytics
- [ ] Zone-based PPE requirements

## References

- **YOLO**: [Ultralytics YOLOv11](https://docs.ultralytics.com/)
- **VLM**: [Ollama Moondream](https://ollama.com/library/moondream)
- **PPE Standards**: OSHA PPE Guidelines

---

**Last Updated**: 2026-01-24  
**Version**: 2.0 (Enhanced PPE Detection System)
