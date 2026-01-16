"""
Video Upload Processing Endpoint
Handles uploaded videos and processes them for violation detection
"""

import os
import uuid
from werkzeug.utils import secure_filename
from flask import jsonify

UPLOAD_FOLDER = 'uploads'
PROCESSED_FOLDER = 'processed'
ALLOWED_EXTENSIONS = {'mp4', 'avi', 'mov', 'mkv'}

# Create folders if not exist
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(PROCESSED_FOLDER, exist_ok=True)

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def register_video_upload_endpoints(app, db, logger):
    """Register video upload and processing endpoints"""
    
    @app.route('/api/videos/upload', methods=['POST'])
    def upload_video():
        """Upload a video file for processing"""
        from flask import request
        
        if 'video' not in request.files:
            return jsonify({'success': False, 'message': 'No video file provided'}), 400
        
        file = request.files['video']
        
        if file.filename == '':
            return jsonify({'success': False, 'message': 'No selected file'}), 400
        
        if file and allowed_file(file.filename):
            # Generate unique filename
            file_id = str(uuid.uuid4())
            ext = file.filename.rsplit('.', 1)[1].lower()
            filename = f"{file_id}.{ext}"
            filepath = os.path.join(UPLOAD_FOLDER, filename)
            
            try:
                file.save(filepath)
                logger.info(f"Video uploaded: {filename}")
                
                return jsonify({
                    'success': True,
                    'message': 'Video uploaded successfully',
                    'video_id': file_id,
                    'filename': filename
                })
            except Exception as e:
                logger.error(f"Upload error: {e}")
                return jsonify({'success': False, 'message': str(e)}), 500
        
        return jsonify({'success': False, 'message': 'Invalid file type'}), 400
    
    
    @app.route('/api/videos/<video_id>/process', methods=['POST'])
    def process_video(video_id):
        """Process an uploaded video"""
        import cv2
        from video_processing_service import VideoProcessor
        from database import db as database
        
        # Find video file
        video_path = None
        for ext in ALLOWED_EXTENSIONS:
            check_path = os.path.join(UPLOAD_FOLDER, f"{video_id}.{ext}")
            if os.path.exists(check_path):
                video_path = check_path
                break
        
        if not video_path:
            return jsonify({'success': False, 'message': 'Video not found'}), 404
        
        try:
            # Open video
            cap = cv2.VideoCapture(video_path)
            if not cap.isOpened():
                return jsonify({'success': False, 'message': 'Failed to open video'}), 500
            
            # Get video properties
            fps = int(cap.get(cv2.CAP_PROP_FPS))
            total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            
            # Create processor
            processor = VideoProcessor(camera_id=f"video_{video_id}", fps=fps)
            
            # Setup output video
            output_path = os.path.join(PROCESSED_FOLDER, f"{video_id}_processed.mp4")
            fourcc = cv2.VideoWriter_fourcc(*'mp4v')
            out = cv2.VideoWriter(output_path, fourcc, fps, (width, height))
            
            all_violations = []
            frame_count = 0
            
            # Process frames
            while True:
                ret, frame = cap.read()
                if not ret:
                    break
                
                annotated_frame, violations = processor.process_frame(frame)
                out.write(annotated_frame)
                
                # Collect violations
                for v in violations:
                    v['video_id'] = video_id
                    all_violations.append(v)
                
                frame_count += 1
            
            cap.release()
            out.release()
            
            # Save violations to database
            if all_violations:
                database.add_violations_batch(all_violations)
            
            logger.info(f"Processed video {video_id}: {frame_count} frames, {len(all_violations)} violations")
            
            return jsonify({
                'success': True,
                'message': 'Video processed successfully',
                'video_id': video_id,
                'total_frames': frame_count,
                'violations_count': len(all_violations),
                'output_video': f"/api/videos/{video_id}/download"
            })
            
        except Exception as e:
            logger.error(f"Processing error: {e}", exc_info=True)
            return jsonify({'success': False, 'message': str(e)}), 500
    
    
    @app.route('/api/videos/<video_id>/download')
    def download_processed_video(video_id):
        """Download processed video"""
        from flask import send_file
        
        output_path = os.path.join(PROCESSED_FOLDER, f"{video_id}_processed.mp4")
        
        if not os.path.exists(output_path):
            return jsonify({'success': False, 'message': 'Processed video not found'}), 404
        
        return send_file(output_path, mimetype='video/mp4', as_attachment=True, 
                        download_name=f'processed_{video_id}.mp4')
    
    
    @app.route('/api/videos/<video_id>/violations', methods=['GET'])
    def get_video_violations(video_id):
        """Get violations for a specific video"""
        try:
            # Get all violations for this video from database
            all_violations = db.get_recent_violations(limit=10000)
            video_violations = [v for v in all_violations if v.get('camera_id') == f"video_{video_id}"]
            
            return jsonify({
                'success': True,
                'violations': video_violations,
                'count': len(video_violations)
            })
        except Exception as e:
            return jsonify({'success': False, 'message': str(e)}), 500
    
    
    @app.route('/api/videos/<video_id>', methods=['DELETE'])
    def delete_video(video_id):
        """Soft delete a video by marking it as deleted"""
        try:
            # Soft delete: just create a marker file
            # The actual files will be cleaned up later or on server restart
            marker_path = os.path.join(UPLOAD_FOLDER, f"{video_id}.deleted")
            
            # Create marker file
            with open(marker_path, 'w') as f:
                f.write("deleted")
            
            logger.info(f"Video {video_id} marked as deleted")
            
            return jsonify({'success': True, 'message': 'Video deleted successfully'})
        except Exception as e:
            logger.error(f"Delete error: {e}")
            return jsonify({'success': False, 'message': f"Error: {str(e)}"}), 500

    @app.route('/api/videos/list', methods=['GET'])
    def list_uploaded_videos():
        """List all uploaded videos (excluding soft-deleted ones)"""
        videos = []
        
        for filename in os.listdir(UPLOAD_FOLDER):
            if allowed_file(filename):
                video_id = filename.rsplit('.', 1)[0]
                
                # Skip if marked as deleted
                if os.path.exists(os.path.join(UPLOAD_FOLDER, f"{video_id}.deleted")):
                    continue
                
                filepath = os.path.join(UPLOAD_FOLDER, filename)
                processed_path = os.path.join(PROCESSED_FOLDER, f"{video_id}_processed.mp4")
                
                # Get violations count from database
                violations_count = 0
                try:
                    all_violations = db.get_recent_violations(limit=10000)
                    video_violations = [v for v in all_violations if v.get('camera_id') == f"video_{video_id}"]
                    violations_count = len(video_violations)
                except:
                    pass
                
                videos.append({
                    'video_id': video_id,
                    'filename': filename,
                    'size': os.path.getsize(filepath),
                    'processed': os.path.exists(processed_path),
                    'violations_count': violations_count
                })
        
        return jsonify({
            'success': True,
            'videos': videos,
            'count': len(videos)
        })
