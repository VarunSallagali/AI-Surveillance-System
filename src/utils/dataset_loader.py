"""
Dataset loader for Avenue dataset
Provides video loading and frame reading capabilities for testing
"""

import cv2
import os
import glob
import numpy as np
from typing import Dict, Tuple, Optional

class AvenueDataset:
    def __init__(self, dataset_path: str = "data/datasets/avenue"):
        self.dataset_path = dataset_path
        self.training_videos = []
        self.testing_videos = []
        self.current_video_cap = None
        self.current_video_index = 0
        self.current_mode = "testing"
        self._video_info_cache = {}  # Cache for video information
        
        # Load available videos
        self._load_video_paths()
        
    def _load_video_paths(self):
        """Load paths to available training and testing videos"""
        training_path = os.path.join(self.dataset_path, "training_videos")
        testing_path = os.path.join(self.dataset_path, "testing_videos")
        
        if os.path.exists(training_path):
            self.training_videos = sorted(glob.glob(os.path.join(training_path, "*.avi")))
        if os.path.exists(testing_path):
            self.testing_videos = sorted(glob.glob(os.path.join(testing_path, "*.avi")))
            
        # If no videos found, create empty directories for testing
        if not self.training_videos and not self.testing_videos:
            print(f"Warning: No video files found in {self.dataset_path}")
            print("Creating empty directories for testing...")
            os.makedirs(training_path, exist_ok=True)
            os.makedirs(testing_path, exist_ok=True)
            
    def load_video(self, video_index: int = 0, mode: str = "testing") -> bool:
        """Load a specific video from the dataset"""
        try:
            if self.current_video_cap is not None:
                self.current_video_cap.release()
                
            self.current_mode = mode
            self.current_video_index = video_index
            
            if mode == "training" and video_index < len(self.training_videos):
                video_path = self.training_videos[video_index]
            elif mode == "testing" and video_index < len(self.testing_videos):
                video_path = self.testing_videos[video_index]
            else:
                print(f"Video index {video_index} not available for mode {mode}")
                # Fallback to webcam if no dataset videos available
                print("Falling back to webcam...")
                self.current_video_cap = cv2.VideoCapture(0)
                if not self.current_video_cap.isOpened():
                    print("Failed to open webcam")
                    return False
                return True
                
            self.current_video_cap = cv2.VideoCapture(video_path)
            if not self.current_video_cap.isOpened():
                print(f"Failed to open video: {video_path}")
                return False
                
            return True
            
        except Exception as e:
            print(f"Error loading video: {e}")
            return False
            
    def read_frame(self) -> Tuple[bool, Optional[np.ndarray]]:
        """Read the next frame from the current video"""
        if self.current_video_cap is None:
            return False, None
            
        ret, frame = self.current_video_cap.read()
        return ret, frame
        
    def get_current_position(self) -> Tuple[int, int]:
        """Get current frame position and total frames"""
        if self.current_video_cap is None:
            return 0, 0
            
        current_frame = int(self.current_video_cap.get(cv2.CAP_PROP_POS_FRAMES))
        total_frames = int(self.current_video_cap.get(cv2.CAP_PROP_FRAME_COUNT))
        return current_frame, total_frames
        
    def get_video_info(self, video_index: int, mode: str) -> Optional[Dict]:
        """Get information about a specific video with caching"""
        try:
            # Check cache first
            cache_key = f"{mode}_{video_index}"
            if cache_key in self._video_info_cache:
                return self._video_info_cache[cache_key]
            
            if mode == "training" and video_index < len(self.training_videos):
                video_path = self.training_videos[video_index]
            elif mode == "testing" and video_index < len(self.testing_videos):
                video_path = self.testing_videos[video_index]
            else:
                return None
                
            cap = cv2.VideoCapture(video_path)
            if not cap.isOpened():
                return None
                
            fps = cap.get(cv2.CAP_PROP_FPS)
            frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            
            cap.release()
            
            video_info = {
                'name': os.path.basename(video_path),
                'path': video_path,
                'fps': fps,
                'frame_count': frame_count,
                'width': width,
                'height': height
            }
            
            # Cache the result
            self._video_info_cache[cache_key] = video_info
            
            return video_info
            
        except Exception as e:
            print(f"Error getting video info: {e}")
            return None
            
    def release(self):
        """Release the current video capture"""
        if self.current_video_cap is not None:
            self.current_video_cap.release()
            self.current_video_cap = None

# Global instance
avenue_dataset = AvenueDataset()
