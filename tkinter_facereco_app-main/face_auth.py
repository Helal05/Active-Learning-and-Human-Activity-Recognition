import os
import cv2
import face_recognition
import pandas as pd
from datetime import datetime
import hashlib
import base64
import numpy as np

class FaceAuthSystem:
    def __init__(self):
        self.KNOWN_FACE_DIR = './pictures_of_people_i_know/'
        self.REGISTER_CSV_FILE = "register_users.csv"
        self.LOG_CSV_FILE = "login_logout_logs.csv"
        
        if not os.path.exists(self.KNOWN_FACE_DIR):
            os.makedirs(self.KNOWN_FACE_DIR)

    def hash_password(self, password):
        return hashlib.sha256(password.encode()).hexdigest()

    def _bytes_to_image(self, image_bytes, width, height):
        try:
            decoded_bytes = base64.b64decode(image_bytes)
            nparr = np.frombuffer(decoded_bytes, np.uint8)
            
            # Try decoding as image (JPEG/PNG)
            img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
            
            if img is not None:
                # cv2.imdecode returns BGR, convert to RGB
                return cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
            
            # Fallback to raw BGRA if imdecode fails (legacy/streaming support)
            if width is not None and height is not None:
                img = nparr.reshape((height, width, 4))
                return cv2.cvtColor(img, cv2.COLOR_BGRA2RGB)
                
            return None
        except Exception as e:
            print(f"Error decoding raw image: {e}")
            return None

    def register_user_with_raw_image(self, name, password, image_bytes, width, height):
        # 0. Check if User Already Exists
        if os.path.exists(self.REGISTER_CSV_FILE):
            df = pd.read_csv(self.REGISTER_CSV_FILE)
            if not df.empty and name in df['Name'].values:
                return False, "User already exists!"

        # 1. Decode Image
        img_rgb = self._bytes_to_image(image_bytes, width, height)
        if img_rgb is None:
            return False, "Invalid image data."

        # 2. Validate Face Presence (CRITICAL FIX)
        # Ensure the image actually contains a face before registering
        face_encodings = face_recognition.face_encodings(img_rgb)
        if not face_encodings:
            return False, "No face detected. Please look at the camera and try again."

        # 3. Save Image
        # Convert back to BGR for saving with OpenCV
        img_bgr = cv2.cvtColor(img_rgb, cv2.COLOR_RGB2BGR)
        save_path = os.path.join(self.KNOWN_FACE_DIR, f"{name}.jpg")
        cv2.imwrite(save_path, img_bgr)
        
        # --- STRICT VERIFICATION ---
        # Reload the image from disk to ensure it was saved correctly and is readable
        try:
            test_load = face_recognition.load_image_file(save_path)
            test_encodings = face_recognition.face_encodings(test_load)
            if not test_encodings:
                # If we can't find the face in the saved file, it's corrupted/blurry
                os.remove(save_path)
                return False, "Saved image quality too low. Please try again."
        except Exception as e:
            if os.path.exists(save_path):
                os.remove(save_path)
            return False, f"Error verifying saved image: {e}"
        # ---------------------------

        # 4. Save User Data
        hashed_password = self.hash_password(password)
        now = datetime.now()
        register_date = now.strftime("%Y-%m-%d")
        register_time = now.strftime("%H:%M:%S")
        
        user_data = pd.DataFrame([[name, hashed_password, register_date, register_time]],
                                 columns=["Name", "Hashed_Password", "Register_Date", "Register_Time"])
        if os.path.exists(self.REGISTER_CSV_FILE):
            existing_data = pd.read_csv(self.REGISTER_CSV_FILE)
            user_data = pd.concat([existing_data, user_data], ignore_index=True)
        user_data.to_csv(self.REGISTER_CSV_FILE, index=False)
        
        return True, "Registration successful!"

    def log_event(self, name, action):
        now = datetime.now()
        date = now.strftime("%Y-%m-%d")
        time = now.strftime("%H:%M:%S")
        log_data = pd.DataFrame([[name, date, time, action]], columns=["Name", "Date", "Time", "Action"])
        if os.path.exists(self.LOG_CSV_FILE):
            existing_logs = pd.read_csv(self.LOG_CSV_FILE)
            log_data = pd.concat([existing_logs, log_data], ignore_index=True)
        log_data.to_csv(self.LOG_CSV_FILE, index=False)

    def verify_password(self, name, password):
        if not os.path.exists(self.REGISTER_CSV_FILE):
             return False, "No users registered."
             
        df = pd.read_csv(self.REGISTER_CSV_FILE)
        user_row = df[df['Name'] == name]
        
        if user_row.empty:
            return False, "User not found."
            
        stored_hash = user_row.iloc[0]['Hashed_Password']
        input_hash = self.hash_password(password)
        
        if stored_hash != input_hash:
            return False, "Incorrect password."
            
        return True, "Login successful!"

    def verify_raw_face(self, name, image_bytes, width, height, action="Login"):
        # 1. Verify User Exists
        target_face_path = os.path.join(self.KNOWN_FACE_DIR, f"{name}.jpg")
        if not os.path.exists(target_face_path):
             return False, "User face data not found."

        # 2. Verify Face
        img_rgb = self._bytes_to_image(image_bytes, width, height)
        if img_rgb is None:
            return False, "Invalid image data."

        try:
            # Load known face
            print(f"DEBUG: Loading known face from {target_face_path}")
            known_image = face_recognition.load_image_file(target_face_path)
            print(f"DEBUG: Loaded image shape: {known_image.shape}")
            
            known_encodings = face_recognition.face_encodings(known_image)
            print(f"DEBUG: Found {len(known_encodings)} faces in saved image.")
            
            if not known_encodings:
                return False, "Corrupted registered face."
            known_encoding = known_encodings[0]
        except Exception as e:
            print(f"DEBUG: Error in verify_raw_face: {e}")
            return False, f"Error loading known face: {e}"

        face_locations = face_recognition.face_locations(img_rgb)
        face_encodings = face_recognition.face_encodings(img_rgb, face_locations)
        
        for face_encoding in face_encodings:
            match = face_recognition.compare_faces([known_encoding], face_encoding)[0]
            if match:
                self.log_event(name, action)
                return True, f"Welcome back, {name}!"
        
        return False, "Face not recognized."
