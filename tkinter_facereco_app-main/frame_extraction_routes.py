"""
Frame Extraction Routes
Extracts frames from processed videos for viewing/download
"""

import os
import cv2
from flask import Blueprint, jsonify, send_file
import tempfile

frame_routes = Blueprint('frame_routes', __name__)

PROCESSED_DIR = 'processed'


@frame_routes.route('/api/videos/<video_id>/frames', methods=['GET'])
def extract_frames(video_id):
    """
    Extract frames from processed video
    
    Returns list of frame timestamps and paths
    """
    try:
        # Find processed video
        video_path = os.path.join(PROCESSED_DIR, f"{video_id}_processed.mp4")
        
        if not os.path.exists(video_path):
            return jsonify({'success': False, 'message': 'Video not found'}), 404
        
        # Create frames directory
        frames_dir = os.path.join(PROCESSED_DIR, f"{video_id}_frames")
        os.makedirs(frames_dir, exist_ok=True)
        
        # Extract frames
        cap = cv2.VideoCapture(video_path)
        fps = cap.get(cv2.CAP_PROP_FPS)
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        
        # Extract every Nth frame (to avoid too many)
        frame_interval = max(1, int(fps))  # Extract 1 frame per second
        
        frames = []
        frame_idx = 0
        saved_count = 0
        
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            # Save every Nth frame
            if frame_idx % frame_interval == 0:
                frame_filename = f"frame_{saved_count:04d}.jpg"
                frame_path = os.path.join(frames_dir, frame_filename)
                cv2.imwrite(frame_path, frame)
                
                frames.append({
                    'id': saved_count,
                    'filename': frame_filename,
                    'timestamp': frame_idx / fps,
                    'frame_number': frame_idx,
                    'url': f"/api/videos/{video_id}/frames/{saved_count}"
                })
                saved_count += 1
            
            frame_idx += 1
        
        cap.release()
        
        return jsonify({
            'success': True,
            'video_id': video_id,
            'total_frames': total_frames,
            'extracted_frames': len(frames),
            'fps': fps,
            'frames': frames
        })
        
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500


@frame_routes.route('/api/videos/<video_id>/frames/<int:frame_id>', methods=['GET'])
def get_frame(video_id, frame_id):
    """
    Get a specific frame image
    """
    try:
        frames_dir = os.path.join(PROCESSED_DIR, f"{video_id}_frames")
        frame_filename = f"frame_{frame_id:04d}.jpg"
        frame_path = os.path.join(frames_dir, frame_filename)
        
        if not os.path.exists(frame_path):
            return jsonify({'success': False, 'message': 'Frame not found'}), 404
        
        return send_file(frame_path, mimetype='image/jpeg')
        
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500
