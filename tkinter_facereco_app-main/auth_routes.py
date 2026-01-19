import os
import cv2
import face_recognition
import numpy as np
import base64
import hashlib
from flask import Blueprint, request, jsonify
from database import db
from datetime import datetime

auth_routes = Blueprint('auth_routes', __name__)

KNOWN_FACE_DIR = './pictures_of_people_i_know/'
if not os.path.exists(KNOWN_FACE_DIR):
    os.makedirs(KNOWN_FACE_DIR)

def _bytes_to_image(image_bytes):
    """Convert base64 bytes to OpenCV image"""
    try:
        decoded_bytes = base64.b64decode(image_bytes)
        nparr = np.frombuffer(decoded_bytes, np.uint8)
        img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        return img
    except Exception as e:
        print(f"Error decoding image: {e}")
        return None

def hash_password(password):
    """Hash password using SHA256"""
    return hashlib.sha256(password.encode()).hexdigest()

@auth_routes.route('/api/auth/register', methods=['POST'])
def register():
    """Register a new user with password and face"""
    try:
        data = request.json
        name = data.get('name')
        password = data.get('password')
        image_data = data.get('image')  # Base64 string
        
        if not name or not password or not image_data:
            return jsonify({"success": False, "message": "Missing required fields"}), 400
            
        email = data.get('email', '')
        
        # Check if user exists
        if db.get_user_by_name(name):
            return jsonify({"success": False, "message": "User already exists"}), 409
            
        # Process image
        img = _bytes_to_image(image_data)
        if img is None:
            return jsonify({"success": False, "message": "Invalid image data"}), 400
            
        # Verify face presence
        rgb_img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        face_encodings = face_recognition.face_encodings(rgb_img)
        
        if not face_encodings:
            return jsonify({"success": False, "message": "No face detected in image"}), 400
            
        # Save face image
        face_filename = f"{name}.jpg"
        face_path = os.path.join(KNOWN_FACE_DIR, face_filename)
        cv2.imwrite(face_path, img)
        
        # Verify saved image (Safety check)
        try:
            test_load = face_recognition.load_image_file(face_path)
            if not face_recognition.face_encodings(test_load):
                os.remove(face_path)
                return jsonify({"success": False, "message": "Image quality too low"}), 400
        except Exception:
            if os.path.exists(face_path):
                os.remove(face_path)
            return jsonify({"success": False, "message": "Error verifying saved image"}), 500
            
        # Add to database
        hashed = hash_password(password)
        if db.add_user(name, hashed, face_path, email=email):
            db.add_auth_log(name, "Register")
            return jsonify({"success": True, "message": "Registration successful"})
        else:
            return jsonify({"success": False, "message": "Database error"}), 500
            
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500

@auth_routes.route('/api/auth/login', methods=['POST'])
def login():
    """Login with password"""
    try:
        data = request.json
        name = data.get('name')
        password = data.get('password')
        
        if not name or not password:
            return jsonify({"success": False, "message": "Missing credentials"}), 400
            
        user = db.get_user_by_name(name)
        if not user:
            return jsonify({"success": False, "message": "User not found"}), 404
            
        input_hash = hash_password(password)
        if input_hash == user['hashed_password']:
            db.add_auth_log(name, "Login")
            return jsonify({
                "success": True, 
                "message": "Login successful",
                "user": {
                    "name": user['name'],
                    "register_date": user['register_date']
                }
            })
        else:
            return jsonify({"success": False, "message": "Incorrect password"}), 401
            
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500

@auth_routes.route('/api/auth/face_login', methods=['POST'])
def face_login():
    """Login with Face ID"""
    try:
        data = request.json
        name = data.get('name')
        image_data = data.get('image')
        
        if not name or not image_data:
            return jsonify({"success": False, "message": "Missing name or image"}), 400
            
        user = db.get_user_by_name(name)
        if not user:
            return jsonify({"success": False, "message": "User not found"}), 404
            
        face_path = user.get('face_image_path')
        if not face_path or not os.path.exists(face_path):
            return jsonify({"success": False, "message": "No registered face data"}), 404
            
        # Verify
        input_img = _bytes_to_image(image_data)
        if input_img is None:
            return jsonify({"success": False, "message": "Invalid image"}), 400
            
        input_rgb = cv2.cvtColor(input_img, cv2.COLOR_BGR2RGB)
        input_encodings = face_recognition.face_encodings(input_rgb)
        
        if not input_encodings:
            return jsonify({"success": False, "message": "No face detected"}), 400
            
        input_encoding = input_encodings[0]
        
        # Load known face
        known_image = face_recognition.load_image_file(face_path)
        known_encodings = face_recognition.face_encodings(known_image)
        
        if not known_encodings:
             return jsonify({"success": False, "message": "Corrupted saved face data"}), 500
             
        known_encoding = known_encodings[0]
        
        # Compare
        match = face_recognition.compare_faces([known_encoding], input_encoding)[0]
        
        if match:
            db.add_auth_log(name, "Face Login")
            return jsonify({
                "success": True, 
                "message": f"Welcome back, {name}!",
                "user": {
                    "name": user['name'],
                    "register_date": user['register_date']
                }
            })
        else:
            return jsonify({"success": False, "message": "Face not recognized"}), 401
            
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500
