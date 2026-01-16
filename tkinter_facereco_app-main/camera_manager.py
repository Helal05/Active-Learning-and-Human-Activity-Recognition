"""
Camera Manager
Manages multiple camera sources and their processing threads
"""

import cv2
import threading
import time
from typing import Dict, Optional, List
from queue import Queue
import numpy as np
from video_processing_service import VideoProcessor


class CameraSource:
    """Represents a single camera source"""
    
    def __init__(self, camera_id: str, source: str, fps: int = 25):
        """
        Args:
            camera_id: Unique identifier for this camera
            source: Camera source (device index as int or URL as string)
            fps: Target frames per second
        """
        self.camera_id = camera_id
        self.source = source
        self.fps = fps
        self.is_active = False
        self.capture = None
        self.thread = None
        self.processor = VideoProcessor(camera_id=camera_id, fps=fps)
        self.latest_frame = None
        self.latest_annotated_frame = None
        self.frame_lock = threading.Lock()
        self.last_frame_time = None
        
    def start(self):
        """Start camera capture and processing"""
        if self.is_active:
            print(f"[Camera {self.camera_id}] Already running")
            return False
            
        # Try to open camera
        try:
            # If source is a string that can be converted to int, it's a device index
            try:
                source_int = int(self.source)
                self.capture = cv2.VideoCapture(source_int)
            except ValueError:
                # Otherwise it's a URL
                self.capture = cv2.VideoCapture(self.source)
                
            if not self.capture.isOpened():
                print(f"[Camera {self.camera_id}] Failed to open source: {self.source}")
                return False
                
            self.is_active = True
            self.thread = threading.Thread(target=self._processing_loop, daemon=True)
            self.thread.start()
            print(f"[Camera {self.camera_id}] Started successfully")
            return True
            
        except Exception as e:
            print(f"[Camera {self.camera_id}] Error starting: {e}")
            return False
    
    def stop(self):
        """Stop camera capture and processing"""
        if not self.is_active:
            return
            
        self.is_active = False
        
        if self.thread:
            self.thread.join(timeout=2.0)
            
        if self.capture:
            self.capture.release()
            self.capture = None
            
        print(f"[Camera {self.camera_id}] Stopped")
    
    def _processing_loop(self):
        """Main processing loop (runs in separate thread)"""
        frame_delay = 1.0 / self.fps
        
        while self.is_active:
            start_time = time.time()
            
            if not self.capture or not self.capture.isOpened():
                print(f"[Camera {self.camera_id}] Capture lost, stopping...")
                self.is_active = False
                break
                
            ret, frame = self.capture.read()
            
            if not ret or frame is None:
                print(f"[Camera {self.camera_id}] Failed to read frame")
                time.sleep(0.1)
                continue
            
            # Process frame
            try:
                annotated_frame, violations = self.processor.process_frame(frame)
                
                with self.frame_lock:
                    self.latest_frame = frame.copy()
                    self.latest_annotated_frame = annotated_frame
                    self.last_frame_time = time.time()
                    
            except Exception as e:
                print(f"[Camera {self.camera_id}] Processing error: {e}")
            
            # Maintain target FPS
            elapsed = time.time() - start_time
            sleep_time = max(0, frame_delay - elapsed)
            if sleep_time > 0:
                time.sleep(sleep_time)
    
    def get_latest_frame(self, annotated: bool = True) -> Optional[np.ndarray]:
        """Get the latest frame (optionally annotated)"""
        with self.frame_lock:
            if annotated:
                return self.latest_annotated_frame.copy() if self.latest_annotated_frame is not None else None
            else:
                return self.latest_frame.copy() if self.latest_frame is not None else None
    
    def get_violations(self, max_items: int = 100) -> List[Dict]:
        """Get recent violations from this camera"""
        return self.processor.get_violations(max_items=max_items)


class CameraManager:
    """Manages multiple camera sources"""
    
    def __init__(self):
        self.cameras: Dict[str, CameraSource] = {}
        self.lock = threading.Lock()
        
    def add_camera(self, camera_id: str, source: str, fps: int = 25) -> bool:
        """
        Add a new camera
        
        Args:
            camera_id: Unique identifier
            source: Camera source (0, 1, 2, ... or rtsp://... URL)
            fps: Target frames per second
        """
        with self.lock:
            if camera_id in self.cameras:
                print(f"[CameraManager] Camera {camera_id} already exists")
                return False
                
            camera = CameraSource(camera_id=camera_id, source=source, fps=fps)
            self.cameras[camera_id] = camera
            print(f"[CameraManager] Added camera {camera_id}")
            return True
    
    def remove_camera(self, camera_id: str) -> bool:
        """Remove a camera"""
        with self.lock:
            if camera_id not in self.cameras:
                print(f"[CameraManager] Camera {camera_id} not found")
                return False
                
            camera = self.cameras[camera_id]
            camera.stop()
            del self.cameras[camera_id]
            print(f"[CameraManager] Removed camera {camera_id}")
            return True
    
    def start_camera(self, camera_id: str) -> bool:
        """Start a camera"""
        with self.lock:
            if camera_id not in self.cameras:
                print(f"[CameraManager] Camera {camera_id} not found")
                return False
                
            return self.cameras[camera_id].start()
    
    def stop_camera(self, camera_id: str) -> bool:
        """Stop a camera"""
        with self.lock:
            if camera_id not in self.cameras:
                print(f"[CameraManager] Camera {camera_id} not found")
                return False
                
            self.cameras[camera_id].stop()
            return True
    
    def get_camera_frame(self, camera_id: str, annotated: bool = True) -> Optional[np.ndarray]:
        """Get latest frame from a camera"""
        with self.lock:
            if camera_id not in self.cameras:
                return None
            return self.cameras[camera_id].get_latest_frame(annotated=annotated)
    
    def get_camera_violations(self, camera_id: str, max_items: int = 100) -> List[Dict]:
        """Get violations from a camera"""
        with self.lock:
            if camera_id not in self.cameras:
                return []
            return self.cameras[camera_id].get_violations(max_items=max_items)
    
    def get_all_violations(self, max_per_camera: int = 50) -> List[Dict]:
        """Get violations from all cameras"""
        all_violations = []
        with self.lock:
            for camera in self.cameras.values():
                violations = camera.get_violations(max_items=max_per_camera)
                all_violations.extend(violations)
        
        # Sort by timestamp (most recent first)
        all_violations.sort(key=lambda x: x.get("timestamp", 0), reverse=True)
        return all_violations
    
    def list_cameras(self) -> List[Dict]:
        """List all cameras with their status"""
        with self.lock:
            cameras_info = []
            for camera_id, camera in self.cameras.items():
                cameras_info.append({
                    "id": camera_id,
                    "source": camera.source,
                    "fps": camera.fps,
                    "is_active": camera.is_active,
                    "last_frame_time": camera.last_frame_time
                })
            return cameras_info
    
    def get_camera_status(self, camera_id: str) -> Optional[Dict]:
        """Get status of a specific camera"""
        with self.lock:
            if camera_id not in self.cameras:
                return None
            camera = self.cameras[camera_id]
            return {
                "id": camera_id,
                "source": camera.source,
                "fps": camera.fps,
                "is_active": camera.is_active,
                "last_frame_time": camera.last_frame_time,
                "has_frame": camera.latest_frame is not None
            }
    
    def stop_all(self):
        """Stop all cameras"""
        with self.lock:
            for camera in self.cameras.values():
                camera.stop()
            print("[CameraManager] All cameras stopped")


# Global instance
camera_manager = CameraManager()
