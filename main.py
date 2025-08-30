import cv2
import time
import threading
from src.detection.object_detector import ObjectDetector
from src.detection.tracker import ObjectTracker
from src.anomalies.loitering import LoiteringDetector
from src.anomalies.abandonment import AbandonmentDetector
from src.anomalies.unusual_movement import UnusualMovementDetector
from src.utils.video_utils import VideoStream
from src.utils.visualization import draw_detections, draw_tracks, draw_alert
from src.utils.dataset_loader import avenue_dataset
from src.dashboard.app import add_alert, update_status, update_dataset_info
import numpy as np

class AISurveillanceSystem:
    def __init__(self, config):
        self.config = config
        self.detector = ObjectDetector(
            model_path=config['model']['name'],
            conf_threshold=config['model']['confidence_threshold']
        )
        self.tracker = ObjectTracker()
        self.loitering_detector = LoiteringDetector(
            time_threshold=config['anomaly_detection']['loitering_time_threshold']
        )
        self.abandonment_detector = AbandonmentDetector(
            time_threshold=config['anomaly_detection']['abandonment_time_threshold']
        )
        self.unusual_movement_detector = UnusualMovementDetector(
            speed_threshold=config['anomaly_detection']['unusual_movement_threshold']
        )
        
        # Determine if we're using dataset or webcam
        self.use_dataset = config['video'].get('use_dataset', False)
        self.video_stream = VideoStream(
            source=config['video']['source'],
            width=config['video']['width'],
            height=config['video']['height'],
            use_dataset=self.use_dataset
        )
        
        self.is_running = False
        self.current_dataset_info = {}
        
    def start(self):
        """Start the surveillance system"""
        self.is_running = True
        self.video_stream.start()
        print("✅ Surveillance system started")
        
        # Update status immediately
        update_status(0, 0)
        
        # Start a background thread for continuous status updates
        import threading
        def status_update_thread():
            while self.is_running:
                try:
                    # Get current FPS and object count
                    fps = self.video_stream.get_fps()
                    if hasattr(self, 'tracker'):
                        track_count = self.tracker.get_track_count()
                    else:
                        track_count = 0
                    
                    # Update status every 50ms for real-time feel (increased frequency)
                    update_status(fps, track_count)
                    time.sleep(0.05)
                except Exception as e:
                    print(f"Error in status update thread: {e}")
                    time.sleep(0.5)
        
        self.status_thread = threading.Thread(target=status_update_thread, daemon=True)
        self.status_thread.start()
        
    def stop(self):
        """Stop the surveillance system"""
        self.is_running = False
        self.video_stream.release()
        print("✅ Surveillance system stopped")
        
        # Update status to show stopped state
        update_status(0, 0)
        
    def switch_to_dataset(self, video_index=0, mode='testing'):
        """Switch to using the Avenue dataset"""
        if hasattr(self.video_stream, 'dataset'):
            success = self.video_stream.dataset.load_video(video_index, mode)
            if success:
                self.use_dataset = True
                self.video_stream.use_dataset = True
                return True
        return False
        
    def switch_to_webcam(self, source=0):
        """Switch to using webcam"""
        self.use_dataset = False
        self.video_stream.use_dataset = False
        if self.video_stream.cap is not None:
            self.video_stream.cap.release()
        self.video_stream.cap = cv2.VideoCapture(source)
        return self.video_stream.cap.isOpened()
        
    def switch_to_custom_video(self, video_path):
        """Switch to using a custom video file"""
        self.use_dataset = False
        self.video_stream.use_dataset = False
        if self.video_stream.cap is not None:
            self.video_stream.cap.release()
        self.video_stream.cap = cv2.VideoCapture(video_path)
        return self.video_stream.cap.isOpened()
        
    def process_video(self):
        frame_count = 0
        start_time = time.time()
        
        while self.is_running:
            ret, frame = self.video_stream.read()
            if not ret:
                # If using dataset and video ends, loop it
                if self.use_dataset and hasattr(self.video_stream, 'dataset'):
                    try:
                        # Reset video to beginning
                        self.video_stream.dataset.current_video_cap.set(
                            cv2.CAP_PROP_POS_FRAMES, 0
                        )
                        print("🔄 Video ended, looping back to start")
                        ret, frame = self.video_stream.read()
                        if not ret:
                            print("❌ Failed to loop video, stopping")
                            break
                    except Exception as e:
                        print(f"❌ Error looping video: {e}")
                        break
                else:
                    print("❌ Video ended and not using dataset, stopping")
                    break
                    
            frame_count += 1
            current_time = time.time()
            
            # Get dataset info if using dataset
            if self.use_dataset:
                try:
                    self.current_dataset_info = self.video_stream.get_current_video_info() or {}
                    update_dataset_info(self.current_dataset_info)
                except Exception as e:
                    print(f"Error getting dataset info: {e}")
                    self.current_dataset_info = {}
            
            # Perform object detection
            detections, annotated_frame = self.detector.detect(frame)
            
            # Update object tracker
            tracks = self.tracker.update(detections)
            
            # Check for anomalies
            for track_id, track_data in tracks.items():
                centroid = track_data['centroid']
                bbox = track_data['bbox']
                class_name = track_data['class_name']
                confidence = track_data.get('confidence', 0.0)
                
                # Update detectors
                self.loitering_detector.update(track_id, centroid, current_time)
                self.abandonment_detector.update(track_id, bbox, class_name, current_time)
                self.unusual_movement_detector.update(track_id, centroid, current_time)
                
                # Check for loitering
                if self.loitering_detector.check_loitering(track_id, current_time):
                    alert = add_alert('Loitering', f'Person {track_id} is loitering', track_id, 
                                    confidence=confidence, 
                                    location=f"({centroid[0]}, {centroid[1]})")
                    draw_alert(annotated_frame, 'loitering', centroid, f"Loitering: ID {track_id}")
                    print(f"🚨 LOITERING ALERT: Person {track_id} detected loitering")
                
                # Check for abandoned objects
                if self.abandonment_detector.check_abandonment(track_id, current_time):
                    alert = add_alert('Abandoned Object', f'{class_name} {track_id} appears abandoned', track_id,
                                    confidence=confidence,
                                    location=f"({centroid[0]}, {centroid[1]})")
                    draw_alert(annotated_frame, 'abandoned_object', centroid, f"Abandoned: {class_name} {track_id}")
                    print(f"🚨 ABANDONMENT ALERT: {class_name} {track_id} appears abandoned")
                
                # Check for unusual movement
                if self.unusual_movement_detector.check_unusual_movement(track_id):
                    alert = add_alert('Unusual Movement', f'Object {track_id} moving unusually fast', track_id,
                                    confidence=confidence,
                                    location=f"({centroid[0]}, {centroid[1]})")
                    draw_alert(annotated_frame, 'unusual_movement', centroid, f"Fast movement: ID {track_id}")
                    print(f"🚨 MOVEMENT ALERT: Object {track_id} moving unusually fast")
                
                # Log ALL detections for monitoring
                if class_name in ['person', 'laptop', 'backpack', 'handbag', 'suitcase']:
                    print(f"📹 Detection: {class_name} {track_id} at {centroid} (conf: {confidence:.2f})")
            
            # Draw tracks on frame
            annotated_frame = draw_tracks(annotated_frame, tracks)
            
            # Calculate FPS
            elapsed_time = time.time() - start_time
            fps = frame_count / elapsed_time if elapsed_time > 0 else 0
            
            # Update status with real-time data
            update_status(round(fps, 1), len(tracks))
            
            # Encode frame for streaming
            ret, buffer = cv2.imencode('.jpg', annotated_frame)
            frame_bytes = buffer.tobytes()
            
            yield (b'--frame\r\n'
                   b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')
            
            # Add small delay to prevent high CPU usage
            time.sleep(0.01)
            
        self.video_stream.release()
        
    def get_video_frame(self):
        """Get the current video frame for streaming"""
        if not self.is_running:
            return None
            
        ret, frame = self.video_stream.read()
        if not ret:
            # Handle video end for dataset videos
            if self.use_dataset and hasattr(self.video_stream, 'dataset'):
                try:
                    # Reset video to beginning
                    self.video_stream.dataset.current_video_cap.set(
                        cv2.CAP_PROP_POS_FRAMES, 0
                    )
                    ret, frame = self.video_stream.read()
                    if not ret:
                        return None
                except:
                    return None
            else:
                return None
            
        # Perform object detection
        detections, annotated_frame = self.detector.detect(frame)
        
        # Update object tracker
        tracks = self.tracker.update(detections)
        
        # Update status with real-time data (more frequently)
        fps = self.video_stream.get_fps()
        update_status(fps, len(tracks))
        
        # Draw tracks on frame
        annotated_frame = draw_tracks(annotated_frame, tracks)
        
        # Encode frame for streaming
        ret, buffer = cv2.imencode('.jpg', annotated_frame)
        frame_bytes = buffer.tobytes()
        
        return (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')

# Global instance
surveillance_system = None

def create_system(config):
    global surveillance_system
    surveillance_system = AISurveillanceSystem(config)
    return surveillance_system

def get_system():
    return surveillance_system