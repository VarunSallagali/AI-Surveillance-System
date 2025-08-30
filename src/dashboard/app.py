from flask import Flask, render_template, Response, jsonify, request
from flask_socketio import SocketIO, emit
import json
from datetime import datetime
import threading
import time
import cv2
import os

app = Flask(__name__)
app.config['SECRET_KEY'] = 'ai_surveillance_secret_key'
socketio = SocketIO(app, cors_allowed_origins="*")

# Initialize database
def init_database():
    """Initialize the alerts database table"""
    import sqlite3
    import os
    
    db_path = 'alerts.db'
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Create alerts table if it doesn't exist
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS alerts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            type TEXT NOT NULL,
            message TEXT NOT NULL,
            object_id TEXT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
            confidence REAL,
            location TEXT,
            status TEXT DEFAULT 'active'
        )
    ''')
    
    conn.commit()
    conn.close()
    print("✅ Database initialized successfully")

# Initialize database on startup
init_database()

# Global variables for storing alerts and system status
alerts = []
system_status = {
    'is_running': False,
    'fps': 0,
    'objects_detected': 0,
    'alerts_count': 0,
    'uptime': 0,
    'current_video': None,
    'processing_progress': 0,
    'total_frames': 0,
    'current_frame': 0
}

# Global variables for tracking system state
system_start_time = None
status_update_thread = None
video_processing_thread = None

def start_status_updates():
    """Start background thread for status updates"""
    global status_update_thread
    if status_update_thread is None or not status_update_thread.is_alive():
        status_update_thread = threading.Thread(target=update_status_loop, daemon=True)
        status_update_thread.start()
        print("✅ Status update thread started")

def stop_status_updates():
    """Stop background thread for status updates"""
    global status_update_thread
    if status_update_thread and status_update_thread.is_alive():
        status_update_thread.join(timeout=1)

def update_status_loop():
    """Background loop for updating system status"""
    global system_start_time
    print("🔄 Status update loop started")
    
    while True:  # Always run, not just when system is running
        try:
            # Always update uptime if system has been started
            if system_start_time:
                system_status['uptime'] = int(time.time() - system_start_time)
            
            # Get real-time status from surveillance system
            from main import get_system
            surveillance_system = get_system()
            
            if surveillance_system and surveillance_system.is_running:
                # Update FPS and object count from video stream
                if hasattr(surveillance_system, 'video_stream') and surveillance_system.video_stream:
                    try:
                        fps = surveillance_system.video_stream.get_fps()
                        if fps > 0:
                            system_status['fps'] = fps
                    except:
                        pass
                    
                    # Get current video progress if using dataset
                    if surveillance_system.use_dataset and hasattr(surveillance_system.video_stream, 'dataset'):
                        try:
                            current_frame, total_frames = surveillance_system.video_stream.dataset.get_current_position()
                            if total_frames > 0:
                                system_status['current_frame'] = current_frame
                                system_status['total_frames'] = total_frames
                                system_status['processing_progress'] = int((current_frame / total_frames) * 100)
                        except Exception as e:
                            print(f"Warning: Could not get video progress: {e}")
                    
                    # Update object detection count from tracker
                    if hasattr(surveillance_system, 'tracker'):
                        try:
                            track_count = surveillance_system.tracker.get_track_count()
                            system_status['objects_detected'] = track_count
                        except Exception as e:
                            print(f"Warning: Could not get track count: {e}")
            else:
                # Reset values when system is not running
                system_status['fps'] = 0
                system_status['objects_detected'] = 0
                system_status['processing_progress'] = 0
            
            # Emit status update to all connected clients
            socketio.emit('status_update', system_status)
            
            # Update every 100ms for real-time feel (increased frequency)
            time.sleep(0.1)
            
        except Exception as e:
            print(f"Error in status update loop: {e}")
            time.sleep(1)
    
    print("🔄 Status update loop stopped")

def auto_start_detection():
    """Automatically start detection when dashboard loads"""
    try:
        from main import get_system
        surveillance_system = get_system()
        if surveillance_system:
            global system_start_time, system_status
            
            # Start the system automatically
            surveillance_system.start()
            system_status['is_running'] = True
            system_start_time = time.time()
            system_status['uptime'] = 0
            
            # Start status updates
            start_status_updates()
            
            print("✅ Auto-started surveillance system")
            return True
        else:
            print("❌ Surveillance system not available for auto-start")
            return False
    except Exception as e:
        print(f"❌ Error auto-starting detection: {e}")
        return False

# Auto-start detection when the app initializes
def initialize_system():
    """Initialize the system and auto-start detection"""
    print("🚀 Initializing AI Surveillance System...")
    # Don't auto-start here to avoid circular import
    # Auto-start will happen when dashboard loads
    print("✅ System ready for auto-start when dashboard loads")

# Initialize system when app starts
with app.app_context():
    initialize_system()

@app.route('/')
def home():
    return render_template('dashboard.html')  # load the styled one

@app.route('/index')
def index():
    return render_template('index.html')  # keep old one accessible separately

@app.route('/dashboard')
def dashboard():
    return render_template('dashboard.html')

@app.route('/video_feed')
def video_feed():
    """Stream video feed from the surveillance system"""
    try:
        from main import get_system
        surveillance_system = get_system()
        def generate_frames():
            camera = None
            frame_count = 0
            start_time = time.time()
            
            try:
                while True:
                    if surveillance_system and surveillance_system.is_running:
                        frame = surveillance_system.get_video_frame()
                        if frame is not None:
                            frame_count += 1
                            current_time = time.time()
                            
                            # Calculate FPS every 5 frames for more frequent updates (increased frequency)
                            if frame_count % 5 == 0:
                                elapsed_time = current_time - start_time
                                fps = frame_count / elapsed_time if elapsed_time > 0 else 0
                                
                                # Update system status with real-time data
                                if hasattr(surveillance_system, 'tracker'):
                                    try:
                                        track_count = surveillance_system.tracker.get_track_count()
                                        update_status(round(fps, 1), track_count)
                                    except:
                                        update_status(round(fps, 1), 0)
                            
                            yield frame
                        else:
                            # No frame available, try again immediately
                            continue
                    else:
                        # Fallback to webcam if system not running
                        if camera is None:
                            camera = cv2.VideoCapture(0)
                            if not camera.isOpened():
                                break
                        success, frame = camera.read()
                        if not success:
                            continue
                        ret, buffer = cv2.imencode('.jpg', frame)
                        frame_bytes = buffer.tobytes()
                        yield (b'--frame\r\n'
                               b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')
            except (GeneratorExit, ConnectionAbortedError):
                print("Client disconnected from video feed.")
            except Exception as e:
                print(f"Error in video stream: {e}")
        return Response(generate_frames(), mimetype='multipart/x-mixed-replace; boundary=frame')
    except Exception as e:
        print(f"Error in video_feed: {e}")
        return Response("Video feed error", status=500)

@app.route('/alerts')
def get_alerts():
    """Get alerts from database"""
    import sqlite3
    
    try:
        conn = sqlite3.connect('alerts.db')
        cursor = conn.cursor()
        cursor.execute('''
            SELECT id, type, message, object_id, timestamp, confidence, location, status
            FROM alerts 
            ORDER BY timestamp DESC 
            LIMIT 50
        ''')
        
        rows = cursor.fetchall()
        alerts_data = []
        
        for row in rows:
            alerts_data.append({
                'id': row[0],
                'type': row[1],
                'message': row[2],
                'object_id': row[3],
                'timestamp': row[4],
                'confidence': row[5],
                'location': row[6],
                'status': row[7]
            })
        
        conn.close()
        return jsonify(alerts_data)
        
    except Exception as e:
        print(f"❌ Error fetching alerts: {e}")
        # Fallback to memory alerts
        return jsonify(alerts[-20:])

@app.route('/switch_to_webcam', methods=['POST'])
def switch_to_webcam():
    """Switch to webcam feed"""
    try:
        from main import get_system
        surveillance_system = get_system()
        if surveillance_system:
            import threading
            def switch_webcam():
                surveillance_system.stop()
                surveillance_system.switch_to_webcam()
            threading.Thread(target=switch_webcam).start()
            return jsonify({'status': 'success', 'message': 'Switched to webcam'})
        return jsonify({'status': 'error', 'message': 'Surveillance system not available'})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)})

@app.route('/get_available_videos', methods=['GET'])
def get_available_videos():
    """Get list of available videos from dataset"""
    try:
        from src.utils.dataset_loader import AvenueDataset
        dataset = AvenueDataset()
        
        videos = {
            'training': [],
            'testing': []
        }
        
        # Get training videos - optimized for speed
        for i, video_path in enumerate(dataset.training_videos):
            try:
                # Use cached video info or get basic info quickly
                video_name = os.path.basename(video_path)
                videos['training'].append({
                    'index': i,
                    'name': video_name,
                    'path': video_path,
                    'duration': 0  # Will be updated if needed
                })
            except Exception as e:
                print(f"Warning: Could not process training video {i}: {e}")
                continue
        
        # Get testing videos - optimized for speed
        for i, video_path in enumerate(dataset.testing_videos):
            try:
                # Use cached video info or get basic info quickly
                video_name = os.path.basename(video_path)
                videos['testing'].append({
                    'index': i,
                    'name': video_name,
                    'path': video_path,
                    'duration': 0  # Will be updated if needed
                })
            except Exception as e:
                print(f"Warning: Could not process testing video {i}: {e}")
                continue
        
        # Add some sample videos if none found
        if not videos['training'] and not videos['testing']:
            print("No videos found, adding sample videos...")
            videos['testing'].append({
                'index': 0,
                'name': 'sample_testing_video.avi',
                'path': 'data/synthetic/loitering_scenario.avi',
                'duration': 10
            })
            videos['training'].append({
                'index': 0,
                'name': 'sample_training_video.avi',
                'path': 'data/synthetic/mixed_scenario.avi',
                'duration': 20
            })
        
        print(f"✅ Loaded {len(videos['training'])} training videos and {len(videos['testing'])} testing videos")
        return jsonify(videos)
    except Exception as e:
        print(f"❌ Error getting available videos: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': str(e)})

@app.route('/get_video_details/<int:video_index>/<mode>', methods=['GET'])
def get_video_details(video_index, mode):
    """Get detailed information for a specific video"""
    try:
        from src.utils.dataset_loader import AvenueDataset
        dataset = AvenueDataset()
        
        video_info = dataset.get_video_info(video_index, mode)
        if video_info:
            return jsonify({
                'success': True,
                'video': {
                    'index': video_index,
                    'name': video_info['name'],
                    'path': video_info['path'],
                    'duration': video_info['frame_count'] / video_info['fps'] if video_info['fps'] > 0 else 0,
                    'fps': video_info['fps'],
                    'frame_count': video_info['frame_count'],
                    'width': video_info['width'],
                    'height': video_info['height']
                }
            })
        else:
            return jsonify({'success': False, 'error': 'Video not found'})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/preload_video_info', methods=['POST'])
def preload_video_info():
    """Preload video information in the background"""
    try:
        from src.utils.dataset_loader import AvenueDataset
        dataset = AvenueDataset()
        
        # Preload info for first few videos of each type
        preloaded_count = 0
        
        # Preload testing videos
        for i in range(min(5, len(dataset.testing_videos))):
            try:
                dataset.get_video_info(i, 'testing')
                preloaded_count += 1
            except:
                continue
        
        # Preload training videos
        for i in range(min(5, len(dataset.training_videos))):
            try:
                dataset.get_video_info(i, 'training')
                preloaded_count += 1
            except:
                continue
        
        return jsonify({
            'status': 'success', 
            'message': f'Preloaded information for {preloaded_count} videos'
        })
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)})

@app.route('/switch_to_dataset', methods=['POST'])
def switch_to_dataset():
    """Switch to dataset feed"""
    try:
        from main import get_system
        surveillance_system = get_system()
        if surveillance_system:
            data = request.get_json(force=True)
            video_index = int(data.get('video_index', 0))
            mode = data.get('mode', 'testing')
            
            import threading
            def switch_dataset():
                try:
                    surveillance_system.stop()
                    success = surveillance_system.switch_to_dataset(video_index=video_index, mode=mode)
                    if success:
                        print(f"✅ Successfully switched to dataset video {video_index} ({mode})")
                    else:
                        print(f"❌ Failed to switch to dataset video {video_index} ({mode})")
                except Exception as e:
                    print(f"❌ Error switching to dataset: {e}")
            
            threading.Thread(target=switch_dataset, daemon=True).start()
            return jsonify({'status': 'success', 'message': f'Switching to dataset video {video_index} ({mode})'})
        return jsonify({'status': 'error', 'message': 'Surveillance system not available'})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)})

@app.route('/upload_video', methods=['POST'])
def upload_video():
    """Upload, compress, and analyze a custom video file"""
    try:
        if 'video' not in request.files:
            return jsonify({'status': 'error', 'message': 'No video file provided'})
        
        video_file = request.files['video']
        if video_file.filename == '':
            return jsonify({'status': 'error', 'message': 'No video file selected'})
        
        # Validate file type
        allowed_extensions = {'.mp4', '.avi', '.mov', '.mkv', '.wmv', '.flv'}
        file_ext = os.path.splitext(video_file.filename)[1].lower()
        if file_ext not in allowed_extensions:
            return jsonify({'status': 'error', 'message': f'Invalid file type. Allowed: {", ".join(allowed_extensions)}'})
        
        # Save uploaded video
        upload_dir = 'data/input'
        try:
            os.makedirs(upload_dir, exist_ok=True)
            print(f"✅ Upload directory ready: {upload_dir}")
        except Exception as dir_error:
            print(f"❌ Error creating upload directory: {dir_error}")
            return jsonify({'status': 'error', 'message': f'Error creating upload directory: {str(dir_error)}'})
        
        # Create unique filename to avoid conflicts
        import time
        timestamp = int(time.time())
        original_filename = f"original_{timestamp}_{video_file.filename}"
        original_path = os.path.join(upload_dir, original_filename)
        
        try:
            video_file.save(original_path)
            print(f"✅ Original video saved to: {original_path}")
        except Exception as save_error:
            print(f"❌ Error saving video: {save_error}")
            import traceback
            traceback.print_exc()
            return jsonify({'status': 'error', 'message': f'Error saving video: {str(save_error)}'})
        
        # Compress video
        compressed_filename = f"compressed_{timestamp}_{os.path.splitext(video_file.filename)[0]}.mp4"
        compressed_path = os.path.join(upload_dir, compressed_filename)
        
        try:
            print(f"🔄 Compressing video...")
            success = compress_video(original_path, compressed_path)
            if success:
                print(f"✅ Video compressed successfully: {compressed_path}")
                # Use compressed video for analysis
                video_path = compressed_path
                # Clean up original file to save space
                try:
                    os.remove(original_path)
                    print(f"🗑️ Original file removed: {original_path}")
                except:
                    pass
            else:
                print(f"⚠️ Compression failed, using original video")
                video_path = original_path
        except Exception as compress_error:
            print(f"❌ Error compressing video: {compress_error}")
            video_path = original_path
        
        # Switch to uploaded video
        from main import get_system
        surveillance_system = get_system()
        if surveillance_system:
            import threading
            def switch_to_uploaded():
                try:
                    surveillance_system.stop()
                    success = surveillance_system.switch_to_custom_video(video_path)
                    if success:
                        print(f"✅ Successfully switched to uploaded video: {os.path.basename(video_path)}")
                    else:
                        print(f"❌ Failed to switch to uploaded video: {os.path.basename(video_path)}")
                except Exception as e:
                    print(f"❌ Error switching to uploaded video: {e}")
            
            threading.Thread(target=switch_to_uploaded, daemon=True).start()
            return jsonify({'status': 'success', 'message': f'Uploaded, compressed, and switched to {os.path.basename(video_path)}'})
        
        return jsonify({'status': 'error', 'message': 'Surveillance system not available'})
    except Exception as e:
        print(f"❌ Upload error: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'status': 'error', 'message': f'Upload error: {str(e)}'})

def compress_video(input_path, output_path, target_size_mb=50, max_width=1280, max_height=720):
    """
    Compress video to reduce file size and improve processing speed
    
    Args:
        input_path: Path to input video file
        output_path: Path to output compressed video file
        target_size_mb: Target file size in MB (default: 50MB)
        max_width: Maximum width (default: 1280)
        max_height: Maximum height (default: 720)
    
    Returns:
        bool: True if compression successful, False otherwise
    """
    try:
        import cv2
        import numpy as np
        
        print(f"🎬 Starting video compression...")
        print(f"📁 Input: {input_path}")
        print(f"📁 Output: {output_path}")
        
        # Open input video
        cap = cv2.VideoCapture(input_path)
        if not cap.isOpened():
            print(f"❌ Could not open input video: {input_path}")
            return False
        
        # Get video properties
        fps = cap.get(cv2.CAP_PROP_FPS)
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        
        print(f"📊 Original video: {width}x{height}, {fps:.1f} FPS, {total_frames} frames")
        
        # Calculate new dimensions (maintain aspect ratio)
        if width > max_width or height > max_height:
            aspect_ratio = width / height
            if width > height:
                new_width = max_width
                new_height = int(max_width / aspect_ratio)
            else:
                new_height = max_height
                new_width = int(max_height * aspect_ratio)
        else:
            new_width, new_height = width, height
        
        print(f"📊 Compressed video: {new_width}x{new_height}")
        
        # Calculate target bitrate based on desired file size
        duration_seconds = total_frames / fps
        target_size_bits = target_size_mb * 8 * 1024 * 1024  # Convert MB to bits
        target_bitrate = int(target_size_bits / duration_seconds)
        
        # Ensure minimum bitrate for quality
        min_bitrate = 500000  # 500 kbps
        target_bitrate = max(target_bitrate, min_bitrate)
        
        print(f"📊 Target bitrate: {target_bitrate / 1000:.0f} kbps")
        
        # Setup video writer
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        out = cv2.VideoWriter(output_path, fourcc, fps, (new_width, new_height))
        
        if not out.isOpened():
            print(f"❌ Could not create output video writer")
            return False
        
        # Process frames
        frame_count = 0
        processed_frames = 0
        
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            # Resize frame
            if new_width != width or new_height != height:
                frame = cv2.resize(frame, (new_width, new_height), interpolation=cv2.INTER_AREA)
            
            # Write frame
            out.write(frame)
            processed_frames += 1
            
            # Progress update every 100 frames
            if processed_frames % 100 == 0:
                progress = (processed_frames / total_frames) * 100
                print(f"🔄 Compression progress: {progress:.1f}% ({processed_frames}/{total_frames})")
        
        # Cleanup
        cap.release()
        out.release()
        
        # Verify output file
        if os.path.exists(output_path):
            output_size = os.path.getsize(output_path) / (1024 * 1024)  # MB
            print(f"✅ Compression completed!")
            print(f"📊 Output size: {output_size:.1f} MB")
            print(f"📊 Compression ratio: {output_size/target_size_mb:.1f}x")
            return True
        else:
            print(f"❌ Output file not created")
            return False
            
    except Exception as e:
        print(f"❌ Error during compression: {e}")
        import traceback
        traceback.print_exc()
        return False

@app.route('/alert_stats')
def get_alert_stats():
    """Get alert statistics from database"""
    import sqlite3
    
    try:
        conn = sqlite3.connect('alerts.db')
        cursor = conn.cursor()
        
        # Get total alerts
        cursor.execute('SELECT COUNT(*) FROM alerts')
        total_alerts = cursor.fetchone()[0]
        
        # Get alerts by type
        cursor.execute('SELECT type, COUNT(*) FROM alerts GROUP BY type')
        alerts_by_type = dict(cursor.fetchall())
        
        # Get recent activity (last 24 hours)
        cursor.execute('''
            SELECT COUNT(*) FROM alerts 
            WHERE timestamp >= datetime('now', '-1 day')
        ''')
        recent_alerts = cursor.fetchone()[0]
        
        conn.close()
        
        return jsonify({
            'total_alerts': total_alerts,
            'alerts_by_type': alerts_by_type,
            'recent_alerts': recent_alerts
        })
        
    except Exception as e:
        print(f"❌ Error fetching alert stats: {e}")
        return jsonify({'error': str(e)})

@app.route('/test_alert', methods=['POST'])
def create_test_alert():
    """Create a test alert for testing purposes"""
    try:
        test_alert = add_alert(
            'Test Alert', 
            'This is a test alert to verify the system is working', 
            'TEST_001',
            confidence=0.95,
            location='(320, 240)'
        )
        return jsonify({'status': 'success', 'message': 'Test alert created', 'alert': test_alert})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)})

@app.route('/start', methods=['POST'])
def start_detection():
    """Start the surveillance system"""
    try:
        from main import get_system
        surveillance_system = get_system()
        if surveillance_system:
            global system_start_time, system_status
            
            # Start the system
            surveillance_system.start()
            system_status['is_running'] = True
            system_start_time = time.time()
            system_status['uptime'] = 0
            
            # Start status updates
            start_status_updates()
            
            # Start video processing in background
            start_video_processing()
            
            print("✅ Surveillance system started successfully")
            return jsonify({'status': 'success', 'message': 'Detection started'})
        else:
            return jsonify({'status': 'error', 'message': 'Surveillance system not available'})
    except Exception as e:
        print(f"❌ Error starting detection: {e}")
        return jsonify({'status': 'error', 'message': str(e)})

@app.route('/stop', methods=['POST'])
def stop_detection():
    """Stop the surveillance system"""
    try:
        from main import get_system
        surveillance_system = get_system()
        if surveillance_system:
            global system_start_time, system_status
            
            # Stop the system
            surveillance_system.stop()
            system_status['is_running'] = False
            system_status['fps'] = 0
            system_status['objects_detected'] = 0
            system_status['processing_progress'] = 0
            system_status['current_frame'] = 0
            system_status['total_frames'] = 0
            
            # Stop status updates
            stop_status_updates()
            
            # Stop video processing
            stop_video_processing()
            
            print("✅ Surveillance system stopped successfully")
            return jsonify({'status': 'success', 'message': 'Detection stopped'})
        else:
            return jsonify({'status': 'error', 'message': 'Surveillance system not available'})
    except Exception as e:
        print(f"❌ Error stopping detection: {e}")
        return jsonify({'status': 'error', 'message': str(e)})

def start_video_processing():
    """Start video processing in background thread"""
    global video_processing_thread
    if video_processing_thread is None or not video_processing_thread.is_alive():
        video_processing_thread = threading.Thread(target=video_processing_loop, daemon=True)
        video_processing_thread.start()

def stop_video_processing():
    """Stop video processing thread"""
    global video_processing_thread
    if video_processing_thread and video_processing_thread.is_alive():
        video_processing_thread.join(timeout=1)

def video_processing_loop():
    """Background loop for video processing and progress tracking"""
    while system_status['is_running']:
        try:
            from main import get_system
            surveillance_system = get_system()
            
            if surveillance_system and surveillance_system.is_running:
                # Update video progress
                if hasattr(surveillance_system, 'video_stream') and surveillance_system.video_stream:
                    if surveillance_system.use_dataset and hasattr(surveillance_system.video_stream, 'dataset'):
                        try:
                            current_frame, total_frames = surveillance_system.video_stream.dataset.get_current_position()
                            if total_frames > 0:
                                progress = int((current_frame / total_frames) * 100)
                                system_status['processing_progress'] = progress
                                system_status['current_frame'] = current_frame
                                system_status['total_frames'] = total_frames
                                
                                # Check if video is complete
                                if current_frame >= total_frames - 1:
                                    print(f"🎬 Video processing complete: {progress}%")
                                    # Loop video if it's a dataset video
                                    if hasattr(surveillance_system.video_stream.dataset, 'current_video_cap'):
                                        surveillance_system.video_stream.dataset.current_video_cap.set(
                                            cv2.CAP_PROP_POS_FRAMES, 0
                                        )
                                        print("🔄 Video looped back to start")
                        except Exception as e:
                            print(f"Warning: Could not get video progress: {e}")
                    
                    # Update object detection count
                    if hasattr(surveillance_system, 'tracker'):
                        tracks = surveillance_system.tracker.get_tracks()
                        if tracks:
                            system_status['objects_detected'] = len(tracks)
            
            # Update every 100ms for smooth progress (increased frequency)
            time.sleep(0.1)
            
        except Exception as e:
            print(f"Error in video processing loop: {e}")
            time.sleep(1)

def update_status(fps, objects_detected):
    """Update system status with real-time data"""
    global system_status
    system_status['fps'] = fps
    system_status['objects_detected'] = objects_detected
    
    # Emit real-time status updates to all clients
    try:
        socketio.emit('status_update', system_status)
        print(f"📊 Status update sent: FPS={fps}, Objects={objects_detected}")
    except Exception as e:
        print(f"⚠️ Error sending status update: {e}")

def update_system_status():
    """Update system status from surveillance system"""
    try:
        from main import get_system
        surveillance_system = get_system()
        
        if surveillance_system and surveillance_system.is_running:
            # Get current video stream info
            if hasattr(surveillance_system, 'video_stream') and surveillance_system.video_stream:
                # Update FPS
                fps = surveillance_system.video_stream.get_fps()
                if fps > 0:
                    system_status['fps'] = fps
                
                # Update video progress if using dataset
                if surveillance_system.use_dataset and hasattr(surveillance_system.video_stream, 'dataset'):
                    try:
                        current_frame, total_frames = surveillance_system.video_stream.dataset.get_current_position()
                        if total_frames > 0:
                            system_status['current_frame'] = current_frame
                            system_status['total_frames'] = total_frames
                            system_status['processing_progress'] = int((current_frame / total_frames) * 100)
                    except Exception as e:
                        print(f"Warning: Could not get video progress: {e}")
                
                # Update object count from tracker
                if hasattr(surveillance_system, 'tracker'):
                    try:
                        track_count = surveillance_system.tracker.get_track_count()
                        system_status['objects_detected'] = track_count
                    except Exception as e:
                        print(f"Warning: Could not get track count: {e}")
            
            # Update uptime
            if system_start_time:
                system_status['uptime'] = int(time.time() - system_start_time)
            
            # Emit status update
            socketio.emit('status_update', system_status)
            
    except Exception as e:
        print(f"Error updating system status: {e}")

def update_dataset_info(dataset_info):
    """Update dataset information for the dashboard"""
    if dataset_info:
        system_status['dataset_info'] = dataset_info
        system_status['current_video'] = dataset_info.get('video_name', 'Unknown')
        # Emit dataset info updates
        socketio.emit('dataset_update', system_status)

@app.route('/status')
def get_status():
    return jsonify(system_status)

@app.route('/test_status')
def test_status():
    """Test endpoint to verify system status"""
    try:
        from main import get_system
        surveillance_system = get_system()
        
        status_info = {
            'system_exists': surveillance_system is not None,
            'is_running': surveillance_system.is_running if surveillance_system else False,
            'current_status': system_status.copy(),
            'timestamp': time.time()
        }
        
        if surveillance_system:
            try:
                if hasattr(surveillance_system, 'video_stream'):
                    status_info['video_stream_exists'] = True
                    status_info['fps'] = surveillance_system.video_stream.get_fps()
                else:
                    status_info['video_stream_exists'] = False
                    
                if hasattr(surveillance_system, 'tracker'):
                    status_info['tracker_exists'] = True
                    status_info['track_count'] = surveillance_system.tracker.get_track_count()
                else:
                    status_info['tracker_exists'] = False
            except Exception as e:
                status_info['error'] = str(e)
        
        return jsonify(status_info)
    except Exception as e:
        return jsonify({'error': str(e)})

@app.route('/get_current_status')
def get_current_status():
    """Get current system status immediately"""
    try:
        from main import get_system
        surveillance_system = get_system()
        
        # Update status with current data
        if surveillance_system and surveillance_system.is_running:
            if hasattr(surveillance_system, 'video_stream') and surveillance_system.video_stream:
                fps = surveillance_system.video_stream.get_fps()
                if hasattr(surveillance_system, 'tracker'):
                    track_count = surveillance_system.tracker.get_track_count()
                else:
                    track_count = 0
                
                # Update system status
                system_status['fps'] = fps
                system_status['objects_detected'] = track_count
                system_status['is_running'] = True
                
                # Also emit WebSocket update
                try:
                    socketio.emit('status_update', system_status)
                except:
                    pass
        
        return jsonify(system_status)
    except Exception as e:
        return jsonify({'error': str(e)})

@app.route('/get_realtime_status')
def get_realtime_status():
    """Get real-time system status with maximum frequency"""
    try:
        from main import get_system
        surveillance_system = get_system()
        
        # Get immediate status data
        if surveillance_system and surveillance_system.is_running:
            if hasattr(surveillance_system, 'video_stream') and surveillance_system.video_stream:
                fps = surveillance_system.video_stream.get_fps()
                if hasattr(surveillance_system, 'tracker'):
                    track_count = surveillance_system.tracker.get_track_count()
                else:
                    track_count = 0
                
                # Update system status immediately
                system_status['fps'] = fps
                system_status['objects_detected'] = track_count
                system_status['is_running'] = True
                
                # Update uptime
                if system_start_time:
                    system_status['uptime'] = int(time.time() - system_start_time)
                
                # Emit WebSocket update immediately
                try:
                    socketio.emit('status_update', system_status)
                except:
                    pass
                
                # Return status with timestamp for debugging
                return jsonify({
                    **system_status,
                    'timestamp': time.time(),
                    'update_type': 'realtime'
                })
        
        return jsonify(system_status)
    except Exception as e:
        return jsonify({'error': str(e)})

@app.route('/force_status_update')
def force_status_update():
    """Force a status update to test real-time updates"""
    try:
        # Get current status from surveillance system
        from main import get_system
        surveillance_system = get_system()
        
        if surveillance_system and surveillance_system.is_running:
            if hasattr(surveillance_system, 'video_stream') and surveillance_system.video_stream:
                fps = surveillance_system.video_stream.get_fps()
                if hasattr(surveillance_system, 'tracker'):
                    track_count = surveillance_system.tracker.get_track_count()
                else:
                    track_count = 0
                
                # Update and emit status
                update_status(fps, track_count)
                socketio.emit('status_update', system_status)
        
        return jsonify({'status': 'success', 'message': 'Status update forced'})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)})

# Add a route to manually trigger status updates
@app.route('/trigger_status_update')
def trigger_status_update():
    """Manually trigger a status update"""
    try:
        update_system_status()
        return jsonify({'status': 'success', 'message': 'Status update triggered'})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)})

def add_alert(alert_type, message, object_id=None, confidence=None, location=None):
    """Add alert to both memory and database"""
    import sqlite3
    
    # Create alert object
    alert = {
        'type': alert_type,
        'message': message,
        'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        'object_id': object_id,
        'confidence': confidence,
        'location': location
    }
    
    # Add to memory
    alerts.append(alert)
    system_status['alerts_count'] = len(alerts)
    
    # Save to database
    try:
        conn = sqlite3.connect('alerts.db')
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO alerts (type, message, object_id, confidence, location, timestamp)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (alert_type, message, object_id, confidence, location, alert['timestamp']))
        conn.commit()
        conn.close()
        print(f"💾 Alert saved to database: {alert_type} - {message}")
    except Exception as e:
        print(f"❌ Error saving alert to database: {e}")
    
    return alert

@socketio.on('connect')
def handle_connect():
    print('Client connected')
    # Send current status immediately
    emit('status_update', system_status)

@socketio.on('disconnect')
def handle_disconnect():
    print('Client disconnected')

@socketio.on('request_status')
def handle_status_request():
    """Handle client requests for current status"""
    emit('status_update', system_status)

@socketio.on('start_detection')
def handle_start_detection():
    """Handle start detection request from client"""
    try:
        from main import get_system
        surveillance_system = get_system()
        if surveillance_system:
            surveillance_system.start()
            system_status['is_running'] = True
            system_start_time = time.time()
            start_status_updates()
            start_video_processing()
            emit('status_update', system_status)
            emit('detection_started', {'status': 'success'})
        else:
            emit('detection_started', {'status': 'error', 'message': 'System not available'})
    except Exception as e:
        emit('detection_started', {'status': 'error', 'message': str(e)})

@socketio.on('stop_detection')
def handle_stop_detection():
    """Handle stop detection request from client"""
    try:
        from main import get_system
        surveillance_system = get_system()
        if surveillance_system:
            surveillance_system.stop()
            system_status['is_running'] = False
            system_status['fps'] = 0
            system_status['objects_detected'] = 0
            stop_status_updates()
            stop_video_processing()
            emit('status_update', system_status)
            emit('detection_stopped', {'status': 'success'})
        else:
            emit('detection_stopped', {'status': 'error', 'message': 'System not available'})
    except Exception as e:
        emit('detection_stopped', {'status': 'error', 'message': str(e)})

if __name__ == '__main__':
    socketio.run(app, debug=True, host='0.0.0.0', port=5000)