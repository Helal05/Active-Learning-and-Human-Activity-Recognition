from flask import Flask, request, jsonify, Response
<<<<<<< HEAD
=======
from flask_cors import CORS
>>>>>>> origin/dashboard-final-integration
from face_auth import FaceAuthSystem
import cv2
import threading
import time
<<<<<<< HEAD

app = Flask(__name__)
=======
import numpy as np
from datetime import datetime

# Import new services
from camera_manager import camera_manager
from database import db
from ai_agent_service import generate_safety_report, check_ollama_availability, get_fallback_report

app = Flask(__name__)
CORS(app)  # Enable CORS for Flutter app
>>>>>>> origin/dashboard-final-integration
face_system = FaceAuthSystem()

# Global Camera State
camera = None
is_camera_running = False
latest_recognition_result = {"success": False, "message": "Waiting..."}
auth_mode = None # 'login', 'register', 'logout'
target_user = None # For logout/register checks

def get_camera():
    global camera
    if camera is None:
        camera = cv2.VideoCapture(0)
    return camera

def stop_camera():
    global camera
    if camera is not None:
        camera.release()
        camera = None

def generate_frames():
    global camera, is_camera_running, latest_recognition_result, auth_mode, target_user
    
    while is_camera_running:
        if camera is None:
            break
            
        success, frame = camera.read()
        if not success:
            break
            
        # --- Face Recognition Logic (In-Stream) ---
        # We do this here to annotate the frame and update status
        # Optimization: Skip some frames if needed
        
        try:
            # Convert for recognition
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            
            # 1. Detect Faces
            face_locations = face_auth_system_detect(rgb_frame) # Helper we will add or call directly
            
            # Draw rectangles
            for (top, right, bottom, left) in face_locations:
                cv2.rectangle(frame, (left, top), (right, bottom), (0, 255, 0), 2)
            
            # 2. Recognize if needed
            if face_locations and auth_mode == 'login':
                # Verify against all users (or specific logic)
                # For now, let's just say if we found a face, we try to identify it
                # This requires moving verify logic here or calling it.
                # To keep it simple, we will just use the existing verify_raw_face logic 
                # but we need to pass the frame. 
                # Let's defer the heavy recognition to a separate check or do it here?
                # Doing it here makes the stream laggy if not careful.
                pass 

        except Exception as e:
            print(f"Stream Error: {e}")

        # Encode for streaming
        ret, buffer = cv2.imencode('.jpg', frame)
        frame_bytes = buffer.tobytes()
        
        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')

def face_auth_system_detect(rgb_image):
    # Quick access to face_recognition via the system instance if possible, 
    # or just import it here.
    import face_recognition
    return face_recognition.face_locations(rgb_image)

@app.route('/video_feed')
def video_feed():
    global is_camera_running
    if not is_camera_running:
        get_camera()
        is_camera_running = True
    return Response(generate_frames(), mimetype='multipart/x-mixed-replace; boundary=frame')

@app.route('/snapshot')
def snapshot():
    global camera, is_camera_running
    if not is_camera_running or camera is None:
        get_camera()
        is_camera_running = True
        
    if camera is None:
        return jsonify({"error": "Camera not available"}), 500
        
    success, frame = camera.read()
    if success:
        ret, buffer = cv2.imencode('.jpg', frame)
        return Response(buffer.tobytes(), mimetype='image/jpeg')
    else:
        return jsonify({"error": "Failed to capture frame"}), 500

@app.route('/start_camera', methods=['POST'])
def start_camera_endpoint():
    global is_camera_running, auth_mode, target_user, latest_recognition_result
    data = request.json
    auth_mode = data.get('mode') # 'login', 'register'
    target_user = data.get('username')
    
    latest_recognition_result = {"success": False, "message": "Scanning..."}
    
    get_camera()
    is_camera_running = True
    return jsonify({"success": True, "message": "Camera started"})

@app.route('/stop_camera', methods=['POST'])
def stop_camera_endpoint():
    global is_camera_running
    is_camera_running = False
    stop_camera()
    return jsonify({"success": True, "message": "Camera stopped"})

# Keep existing endpoints for fallback or manual upload
@app.route('/register', methods=['POST'])
def register():
    data = request.json
    name = data.get('name')
    password = data.get('password')
    image_data = data.get('image_data') 
    width = data.get('width')
    height = data.get('height')
    
    if not name or not password or not image_data:
        return jsonify({"success": False, "message": "Missing data!"}), 400
        
    success, message = face_system.register_user_with_raw_image(name, password, image_data, width, height)
    return jsonify({"success": success, "message": message})

@app.route('/login', methods=['POST'])
@app.route('/login', methods=['POST'])
def login():
    data = request.json
    name = data.get('name')
    password = data.get('password')
    image_data = data.get('image_data')
    width = data.get('width')
    height = data.get('height')
    
    if not name:
        return jsonify({"success": False, "message": "Username is required!"}), 400

    # Mode 1: Face Login (Username + Face)
    if image_data:
        success, message = face_system.verify_raw_face(name, image_data, width, height, action="Login")
        return jsonify({"success": success, "message": message})
        
    # Mode 2: Password Login (Username + Password)
    if password:
        success, message = face_system.verify_password(name, password)
        return jsonify({"success": success, "message": message})
        
    return jsonify({"success": False, "message": "Missing password or face data!"}), 400

@app.route('/logout', methods=['POST'])
def logout():
    data = request.json
    name = data.get('name')
    image_data = data.get('image_data')
    width = data.get('width')
    height = data.get('height')
    
    if not name or not image_data:
        return jsonify({"success": False, "message": "Missing data!"}), 400
        
    success, message = face_system.verify_raw_face(name, image_data, width, height, action="Logout")
    return jsonify({"success": success, "message": message})

import logging

# Configure logging
logging.basicConfig(filename='backend_error.log', level=logging.ERROR, 
                    format='%(asctime)s %(levelname)s: %(message)s')

@app.errorhandler(Exception)
def handle_exception(e):
    logging.error(f"Unhandled Exception: {e}", exc_info=True)
    return jsonify({"success": False, "message": f"Server error: {str(e)}"}), 500

<<<<<<< HEAD
=======

# ==================== NEW API ENDPOINTS ====================

# -------------------- Camera Management --------------------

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
    source = data.get('source')  # Device index (0, 1, 2) or RTSP URL
    fps = data.get('fps', 25)
    
    if not camera_id or source is None:
        return jsonify({"success": False, "message": "camera_id and source are required"}), 400
    
    try:
        # Add to camera manager
        success = camera_manager.add_camera(camera_id, str(source), fps)
        if success:
            # Add to database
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
            
            # Encode frame as JPEG
            ret, buffer = cv2.imencode('.jpg', frame)
            if not ret:
                continue
                
            frame_bytes = buffer.tobytes()
            yield (b'--frame\r\n'
                   b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')
            
            time.sleep(0.033)  # ~30 FPS
    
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


# -------------------- Violations --------------------

@app.route('/api/violations/recent', methods=['GET'])
def get_recent_violations():
    """Get recent violations"""
    try:
        limit = request.args.get('limit', 100, type=int)
        camera_id = request.args.get('camera_id', None, type=str)
        
        # Get from camera manager (live queue)
        live_violations = []
        if camera_id:
            live_violations = camera_manager.get_camera_violations(camera_id, max_items=min(limit, 50))
        else:
            live_violations = camera_manager.get_all_violations(max_per_camera=25)
        
        # Save to database
        if live_violations:
            db.add_violations_batch(live_violations)
        
        # Get from database
        db_violations = db.get_recent_violations(limit=limit, camera_id=camera_id)
        
        return jsonify({"success": True, "violations": db_violations, "count": len(db_violations)})
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500


@app.route('/api/violations/stats', methods=['GET'])
def get_violation_stats():
    """Get violation statistics"""
    try:
        hours = request.args.get('hours', 24, type=int)
        stats = db.get_violation_stats(hours=hours)
        return jsonify({"success": True, "stats": stats})
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500


# -------------------- AI Reports --------------------

@app.route('/api/reports/generate', methods=['POST'])
def generate_report():
    """Generate AI safety report"""
    try:
        # Get recent violations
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
        
        # Check if Ollama is available
        if check_ollama_availability():
            report_text = generate_safety_report(violations)
        else:
            report_text = get_fallback_report(violations)
        
        # Save report to database
        report_id = db.add_report(report_text, len(violations))
        
        return jsonify({
            "success": True,
            "report": report_text,
            "violation_count": len(violations),
            "report_id": report_id
        })
    except Exception as e:
        logging.error(f"Report generation error: {e}", exc_info=True)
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


# -------------------- Active Learning --------------------

@app.route('/api/active_learning/queue', methods=['GET'])
def get_uncertain_samples():
    """Get uncertain samples for review"""
    try:
        limit = request.args.get('limit', 50, type=int)
        samples = db.get_uncertain_samples(limit=limit, pending_only=True)
        return jsonify({"success": True, "samples": samples, "count": len(samples)})
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500


@app.route('/api/active_learning/feedback', methods=['POST'])
def submit_feedback():
    """Submit feedback for an uncertain sample"""
    try:
        data = request.json
        sample_id = data.get('sample_id')
        feedback = data.get('feedback')  # 'correct' or 'incorrect'
        reviewed_by = data.get('reviewed_by', 'unknown')
        
        if not sample_id or not feedback:
            return jsonify({"success": False, "message": "sample_id and feedback are required"}), 400
        
        success = db.update_sample_feedback(sample_id, feedback, reviewed_by)
        return jsonify({"success": success, "message": "Feedback recorded"})
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500


@app.route('/api/active_learning/stats', methods=['GET'])
def get_active_learning_stats():
    """Get active learning statistics"""
    try:
        # Get all samples
        all_samples = db.get_uncertain_samples(limit=1000, pending_only=False)
        
        total = len(all_samples)
        pending = len([s for s in all_samples if not s.get('user_feedback')])
        reviewed = total - pending
        correct = len([s for s in all_samples if s.get('user_feedback') == 'correct'])
        incorrect = len([s for s in all_samples if s.get('user_feedback') == 'incorrect'])
        
        stats = {
            "total_samples": total,
            "pending_review": pending,
            "reviewed": reviewed,
            "marked_correct": correct,
            "marked_incorrect": incorrect,
            "accuracy": (correct / reviewed * 100) if reviewed > 0 else 0
        }
        
        return jsonify({"success": True, "stats": stats})
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500


# -------------------- System Status --------------------

@app.route('/api/status', methods=['GET'])
def system_status():
    """Get overall system status"""
    try:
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

>>>>>>> origin/dashboard-final-integration
if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, threaded=True)
