"""
Test API - Factory Safety Monitoring System
Simplified version without face recognition dependencies
"""

from flask import Flask, request, jsonify, Response
from flask_cors import CORS
import cv2
import time
import numpy as np
from datetime import datetime
import os

# Import new services
from camera_manager import camera_manager
from database import db
from ai_agent_service import generate_safety_report, check_ollama_availability, get_fallback_report

app = Flask(__name__)
CORS(app)

@app.route('/')
def home():
    return jsonify({"message": "Active Learning & HAR API - Running!", "status": "OK"})

# ==================== Camera Management ====================

@app.route('/api/cameras/list', methods=['GET'])
def list_cameras():
    """List all cameras and their status"""
    try:
        cameras = camera_manager.list_cameras()
        return jsonify({"success": True, "cameras": cameras})
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500


@app.route('/api/cameras/add', methods=['POST'])
def add_camera():
    """Add a new camera"""
    data = request.json
    camera_id = data.get('camera_id')
    name = data.get('name', camera_id)
    source = data.get('source')
    fps = data.get('fps', 25)
    
    if not camera_id or source is None:
        return jsonify({"success": False, "message": "camera_id and source are required"}), 400
    
    try:
        success = camera_manager.add_camera(camera_id, str(source), fps)
        if success:
            db.add_camera(camera_id, name, str(source), fps)
            return jsonify({"success": True, "message": f"Camera {camera_id} added"})
        else:
            return jsonify({"success": False, "message": "Failed to add camera"}), 500
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500


@app.route('/api/cameras/<camera_id>/start', methods=['POST'])
def start_camera(camera_id):
    """Start a camera"""
    try:
        success = camera_manager.start_camera(camera_id)
        if success:
            db.update_camera_status(camera_id, True)
            return jsonify({"success": True, "message": f"Camera {camera_id} started"})
        else:
            return jsonify({"success": False, "message": "Failed to start camera"}), 500
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500


@app.route('/api/cameras/<camera_id>/stop', methods=['POST'])
def stop_camera(camera_id):
    """Stop a camera"""
    try:
        success = camera_manager.stop_camera(camera_id)
        if success:
            db.update_camera_status(camera_id, False)
            return jsonify({"success": True, "message": f"Camera {camera_id} stopped"})
        else:
            return jsonify({"success": False, "message": "Failed to stop camera"}), 500
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500


@app.route('/api/cameras/<camera_id>/feed')
def camera_feed(camera_id):
    """Stream video feed with detections from a camera"""
    def generate():
        while True:
            frame = camera_manager.get_camera_frame(camera_id, annotated=True)
            if frame is None:
                time.sleep(0.1)
                continue
            
            ret, buffer = cv2.imencode('.jpg', frame)
            if not ret:
                continue
                
            frame_bytes = buffer.tobytes()
            yield (b'--frame\r\n'
                   b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')
            
            time.sleep(0.033)
    
    return Response(generate(), mimetype='multipart/x-mixed-replace; boundary=frame')


@app.route('/api/cameras/<camera_id>/status', methods=['GET'])
def camera_status(camera_id):
    """Get status of a specific camera"""
    try:
        status = camera_manager.get_camera_status(camera_id)
        if status:
            return jsonify({"success": True, "status": status})
        else:
            return jsonify({"success": False, "message": "Camera not found"}), 404
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500


# ==================== Violations ====================

@app.route('/api/violations/recent', methods=['GET'])
def get_recent_violations():
    """Get recent violations"""
    try:
        limit = request.args.get('limit', 100, type=int)
        camera_id = request.args.get('camera_id', None, type=str)
        
        live_violations = []
        if camera_id:
            live_violations = camera_manager.get_camera_violations(camera_id, max_items=min(limit, 50))
        else:
            live_violations = camera_manager.get_all_violations(max_per_camera=25)
        
        if live_violations:
            db.add_violations_batch(live_violations)
        
        db_violations = db.get_recent_violations(limit=limit, camera_id=camera_id)
        
        return jsonify({"success": True, "violations": db_violations, "count": len(db_violations)})
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500


@app.route('/api/violations/stats', methods=['GET'])
def get_violation_stats():
    """Get violation statistics"""
    try:
        # Flush live violations to DB to ensure stats are up to date
        live_violations = camera_manager.get_all_violations(max_per_camera=50)
        if live_violations:
            db.add_violations_batch(live_violations)

        hours = request.args.get('hours', 24, type=int)
        
        # Parse filters
        filters = {}
        topic = request.args.get('topic')
        people = request.args.get('people')
        if topic: filters['topic'] = topic
        if people: filters['people'] = people
        
        stats = db.get_violation_stats(hours=hours, filters=filters)
        return jsonify({"success": True, "stats": stats})
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500


# ==================== AI Reports ====================

@app.route('/api/reports/generate', methods=['POST'])
def generate_report():
    """Generate AI safety report"""
    try:
        hours = request.json.get('hours', 24) if request.json else 24
        cutoff_time = datetime.now().timestamp() - (hours * 3600)
        
        violations = db.get_recent_violations(limit=1000)
        violations = [v for v in violations if v.get('timestamp', 0) > cutoff_time]
        
        if not violations:
            return jsonify({
                "success": True,
                "report": "No violations detected in the specified period.",
                "violation_count": 0
            })
        
        if check_ollama_availability():
            report_text = generate_safety_report(violations)
        else:
            report_text = get_fallback_report(violations)
        
        report_id = db.add_report(report_text, len(violations))
        
        return jsonify({
            "success": True,
            "report": report_text,
            "violation_count": len(violations),
            "report_id": report_id
        })
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500


@app.route('/api/reports/latest', methods=['GET'])
def get_latest_report():
    """Get the latest AI report"""
    try:
        report = db.get_latest_report()
        if report:
            return jsonify({"success": True, "report": report})
        else:
            return jsonify({"success": False, "message": "No reports found"}), 404
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500


# ==================== Video Upload & Processing ====================

import logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

from video_upload_routes import register_video_upload_endpoints
register_video_upload_endpoints(app, db, logger)

from frame_extraction_routes import frame_routes
app.register_blueprint(frame_routes)

from auth_routes import auth_routes
app.register_blueprint(auth_routes)


# ==================== Webcam Control (Auth Flow) ====================

webcam = None

@app.route('/start_camera', methods=['POST'])
def start_webcam():
    """Start the webcam for auth flow"""
    global webcam
    try:
        if webcam is None or not webcam.isOpened():
            webcam = cv2.VideoCapture(0)
            if not webcam.isOpened():
                return jsonify({"success": False, "message": "Failed to open webcam"}), 500
        
        # Warm up
        ret, frame = webcam.read()
        return jsonify({"success": True, "message": "Webcam started"})
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500

@app.route('/stop_camera', methods=['POST'])
def stop_webcam():
    """Stop the webcam"""
    global webcam
    try:
        if webcam and webcam.isOpened():
            webcam.release()
            webcam = None
        return jsonify({"success": True, "message": "Webcam stopped"})
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500

@app.route('/snapshot', methods=['GET'])
def get_snapshot():
    """Get a single frame from webcam"""
    global webcam
    try:
        if webcam is None or not webcam.isOpened():
             # Try to auto-start if not running (robustness)
             webcam = cv2.VideoCapture(0)
             if not webcam.isOpened():
                return jsonify({"success": False, "message": "Camera not active"}), 400
        
        ret, frame = webcam.read()
        if not ret:
            return jsonify({"success": False, "message": "Failed to read frame"}), 500
            
        ret, buffer = cv2.imencode('.jpg', frame)
        if not ret:
            return jsonify({"success": False, "message": "Encoding failed"}), 500
            
        return Response(buffer.tobytes(), mimetype='image/jpeg')
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500


# ==================== System Status ====================

@app.route('/api/stats/attendance', methods=['GET'])
def get_attendance_stats():
    """Get active worker statistics"""
    try:
        hours = request.args.get('hours', 24, type=int)
        stats = db.get_active_workers_stats(hours=hours)
        return jsonify({"success": True, "stats": stats})
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500

@app.route('/api/status', methods=['GET'])
def system_status():
    """Get overall system status"""
    try:
        # Flush live violations to DB to ensure stats are up to date
        live_violations = camera_manager.get_all_violations(max_per_camera=20)
        if live_violations:
            db.add_violations_batch(live_violations)

        cameras = camera_manager.list_cameras()
        active_cameras = len([c for c in cameras if c.get('is_active')])
        
        recent_violations = db.get_recent_violations(limit=10)
        violation_stats = db.get_violation_stats(hours=1)
        
        ollama_available = check_ollama_availability()
        
        status = {
            "total_cameras": len(cameras),
            "active_cameras": active_cameras,
            "recent_violations_count": len(recent_violations),
            "violations_last_hour": violation_stats.get('total', 0),
            "ollama_available": ollama_available,
            "timestamp": datetime.now().isoformat()
        }
        
        return jsonify({"success": True, "status": status})
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500


if __name__ == '__main__':
    print("\n" + "="*60)
    print("🚀 Active Learning & HAR Backend - Test API")
    print("="*60)
    print("✅ Server starting on http://127.0.0.1:5000")
    print("✅ Camera management ready")
    print("✅ Violation detection ready")
    print("✅ AI reports ready")
    print("="*60 + "\n")
    
    app.run(host='0.0.0.0', port=5000, threaded=True, debug=False)
