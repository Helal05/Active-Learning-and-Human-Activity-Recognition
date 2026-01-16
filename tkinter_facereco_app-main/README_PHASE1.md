# Active Learning & HAR System - Setup Guide

## 🎯 Phase 1 Backend Integration - COMPLETED ✅

We have successfully integrated the AI models and safety monitoring system into the Flask backend!

## 📁 New Files Created

### Backend Services
1. **video_processing_service.py** - Video processing with YOLO detection, pose estimation, and HAR
2. **camera_manager.py** - Multi-camera management with threading
3. **ai_agent_service.py** - AI report generation using LangGraph + Ollama
4. **database.py** - SQLite database for violations, cameras, and active learning

### Updated Files
- **api.py** - Added 15+ new API endpoints
- **requirement.txt** - Added new dependencies

## 🚀 How to Run

### Step 1: Install Dependencies

```bash
cd tkinter_facereco_app-main
pip install -r requirement.txt
```

**Important**: Make sure you have:
- Python 3.8+
- CUDA (optional, for GPU acceleration)
- Ollama installed (for AI reports)

### Step 2: Install Ollama (Optional but Recommended)

Download from: https://ollama.ai/

Then install the model:
```bash
ollama pull llama3.2:3b
```

### Step 3: Download YOLO Models

The models will download automatically on first run, OR you can pre-download:

```bash
python
>>> from ultralytics import YOLO
>>> YOLO("yolo11x.pt")
>>> YOLO("yolo11x-pose.pt")
>>> exit()
```

### Step 4: Start the Backend

```bash
python api.py
```

The server will start on `http://127.0.0.1:5000`

## 📡 New API Endpoints

### Camera Management
- `GET /api/cameras/list` - List all cameras
- `POST /api/cameras/add` - Add a camera
- `POST /api/cameras/<id>/start` - Start camera
- `POST /api/cameras/<id>/stop` - Stop camera
- `GET /api/cameras/<id>/feed` - Video stream with detections
- `GET /api/cameras/<id>/status` - Camera status

### Violations
- `GET /api/violations/recent` - Recent violations
- `GET /api/violations/stats` - Statistics

### AI Reports
- `POST /api/reports/generate` - Generate AI safety report
- `GET /api/reports/latest` - Get latest report

### Active Learning
- `GET /api/active_learning/queue` - Get uncertain samples
- `POST /api/active_learning/feedback` - Submit feedback
- `GET /api/active_learning/stats` - Statistics

### System
- `GET /api/status` - Overall system status

## 🧪 Testing the Backend

### Test 1: Add a Camera

```bash
curl -X POST http://127.0.0.1:5000/api/cameras/add \
  -H "Content-Type: application/json" \
  -d '{"camera_id": "cam01", "name": "Main Camera", "source": "0", "fps": 25}'
```

### Test 2: Start the Camera

```bash
curl -X POST http://127.0.0.1:5000/api/cameras/cam01/start
```

### Test 3: Check System Status

```bash
curl http://127.0.0.1:5000/api/status
```

### Test 4: View Camera Feed

Open in browser: `http://127.0.0.1:5000/api/cameras/cam01/feed`

### Test 5: Get Violations

```bash
curl http://127.0.0.1:5000/api/violations/recent?limit=10
```

### Test 6: Generate AI Report

```bash
curl -X POST http://127.0.0.1:5000/api/reports/generate \
  -H "Content-Type: application/json" \
  -d '{"hours": 24}'
```

## 📊 Database

A SQLite database `safety_monitoring.db` will be created automatically with the following tables:
- **violations** - All detected violations
- **cameras** - Camera configurations
- **uncertain_samples** - For active learning
- **reports** - AI-generated reports
- **users** - User authentication
- **auth_logs** - Login/logout logs

## ⚙️ Configuration

You can modify detection settings in `video_processing_service.py`:
- **Detection confidence threshold**: `conf_threshold=0.3`
- **Bending angle threshold**: `bending_angle_thresh=120.0`
- **FPS**: Change when adding camera

## 🔍 Troubleshooting

### Issue: YOLO models not loading
**Solution**: Models will auto-download on first run. Be patient (can take 5-10 mins)

### Issue: Camera not starting
**Solution**: 
- Check if camera is already in use by another app
- Try different source numbers (0, 1, 2)
- For external camera, use RTSP URL

### Issue: Ollama not available
**Solution**: System will use fallback rule-based reports. Install Ollama for AI reports.

### Issue: Low FPS
**Solution**: 
- Use GPU if available (install CUDA)
- Reduce FPS when adding camera
- Use smaller YOLO models (yolo11n instead of yolo11x)

## 📝 Next Steps

✅ Phase 1: Backend Integration - **COMPLETED**

🔄 Phase 2: Frontend Enhancement (Next)
- Create Flutter services
- Update Monitoring Screen
- Connect to new APIs

## 🎉 What We Accomplished

1. ✅ Moved all AI models from `models_and_agent/` to Flask backend
2. ✅ Created multi-camera management system
3. ✅ Integrated YOLO detection + pose estimation + HAR
4. ✅ Added AI agent for safety reports
5. ✅ Created SQLite database for persistence
6. ✅ Added 15+ new API endpoints
7. ✅ Kept existing Face Auth system intact

The backend is now a **unified system** that handles:
- Face Authentication ✅
- Multi-camera video processing ✅
- Real-time violation detection ✅
- AI report generation ✅
- Active learning data collection ✅

Ready for Flutter integration! 🚀
