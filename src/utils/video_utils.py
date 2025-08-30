import cv2
import time

class VideoStream:
    def __init__(self, source=0, width=640, height=480, use_dataset=False):
        self.source = source
        self.width = width
        self.height = height
        self.cap = None
        self.fps = 0
        self.frame_count = 0
        self.start_time = time.time()
        self.use_dataset = use_dataset
        
        # Import dataset loader
        self.dataset = None
        if use_dataset:
            from .dataset_loader import AvenueDataset
            self.dataset = AvenueDataset()
        
    def start(self):
        if self.use_dataset:
            if self.dataset is not None:
                # Load the first testing video from Avenue dataset
                success = self.dataset.load_video(0, mode='testing')
                if not success:
                    raise ValueError("Unable to load Avenue dataset video")
            else:
                raise AttributeError("Dataset is not initialized in VideoStream")
        else:
            self.cap = cv2.VideoCapture(self.source)
            if not self.cap.isOpened():
                raise ValueError("Unable to open video source")
            self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, self.width)
            self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, self.height)
        
    def read(self):
        if self.use_dataset:
            ret, frame = self.dataset.read_frame()
            if ret:
                self.frame_count += 1
                # Calculate FPS
                if time.time() - self.start_time >= 1:
                    self.fps = self.frame_count
                    self.frame_count = 0
                    self.start_time = time.time()
            return ret, frame
        else:
            if self.cap is None:
                self.start()
                
            ret, frame = self.cap.read()
            if ret:
                self.frame_count += 1
                # Calculate FPS
                if time.time() - self.start_time >= 1:
                    self.fps = self.frame_count
                    self.frame_count = 0
                    self.start_time = time.time()
                    
            return ret, frame
    
    def release(self):
        if self.use_dataset:
            self.dataset.release()
        elif self.cap is not None:
            self.cap.release()
            
    def get_fps(self):
        return self.fps
    
    def get_current_video_info(self):
        if self.use_dataset:
            try:
                current_frame, total_frames = self.dataset.get_current_position()
                video_info = self.dataset.get_video_info(
                    self.dataset.current_video_index, 
                    self.dataset.current_mode
                )
                return {
                    'current_frame': current_frame,
                    'total_frames': total_frames,
                    'video_name': video_info['name'] if video_info else 'Unknown',
                    'mode': self.dataset.current_mode,
                    'progress_percent': int((current_frame / total_frames) * 100) if total_frames > 0 else 0
                }
            except Exception as e:
                print(f"Error getting video info: {e}")
                return None
        return None
        
    def get_video_progress(self):
        """Get current video progress as percentage"""
        if self.use_dataset and self.dataset:
            try:
                current_frame, total_frames = self.dataset.get_current_position()
                if total_frames > 0:
                    return int((current_frame / total_frames) * 100)
            except:
                pass
        return 0
        
    def is_video_complete(self):
        """Check if current video has reached the end"""
        if self.use_dataset and self.dataset:
            try:
                current_frame, total_frames = self.dataset.get_current_position()
                return current_frame >= total_frames - 1 if total_frames > 0 else False
            except:
                pass
        return False
        
    def reset_video(self):
        """Reset video to beginning"""
        if self.use_dataset and self.dataset and self.dataset.current_video_cap:
            try:
                self.dataset.current_video_cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
                return True
            except:
                pass
        return False
        
    def switch_to_dataset(self, video_index=0, mode='testing'):
        """Switch to dataset mode"""
        if hasattr(self, 'dataset'):
            return self.dataset.load_video(video_index, mode)
        return False