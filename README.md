# Factory Safety Monitoring System

This project consists of two parts:
1. **Backend**: Python (Flask + YOLO + Ollama) for video processing and AI analysis.
2. **Frontend**: Flutter (Windows) for the dashboard and monitoring UI.

## 📦 Prerequisites

- **Python 3.10+**
- **Flutter SDK**
- **Ollama** (for AI Reports) -> Run `ollama pull llama3.2:3b`
- **Git**

---

## 🚀 Setup Guide

### 1. Backend Setup (API & AI)

Navigate to the `tkinter_facereco_app-main` folder:

```bash
cd tkinter_facereco_app-main
```

Create a virtual environment (optional but recommended):
```bash
python -m venv venv
# Windows
.\venv\Scripts\activate
# Mac/Linux
source venv/bin/activate
```

Install dependencies:
```bash
pip install -r requirements.txt
```

**Run the Server:**
```bash
python test_api.py
```
*The API will start at `http://127.0.0.1:5000`*

---

### 2. Frontend Setup (Dashboard)

Navigate to the `active_learning_dashboard` folder:

```bash
cd active_learning_dashboard
```

Install Flutter dependencies:
```bash
flutter pub get
```

**Run the App (Windows):**
```bash
flutter run -d windows
```

---

## 🛠️ Features
- **Live Monitoring**: Real-time RTSP/MJPEG stream processing.
- **AI Reports**: Automatic safety reports generation using Ollama.
- **Dashboard**: Interactive charts for Safety, Productivity, and Attendance.
- **Alerts**: Real-time violation detection (No Helmet, Phone Usage, etc.).

## 🤝 Handover Notes
- Make sure `ollama` is running in the background for AI reports.
- If using RTSP cameras, update `cameras.json` or add them via the UI.
- The database is `factory_safety.db` (SQLite), automatically created on first run.
