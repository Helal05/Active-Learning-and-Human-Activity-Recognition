from flask import Flask, request, jsonify, Response
from face_auth import FaceAuthSystem
import cv2
import threading
import time

app = Flask(__name__)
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

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, threaded=True)
