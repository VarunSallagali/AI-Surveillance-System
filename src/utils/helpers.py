"""
Helper utility functions for the AI Surveillance System
"""

import cv2
import numpy as np
from typing import Tuple, List, Dict, Any
import json
import os

def calculate_distance(point1: Tuple[float, float], point2: Tuple[float, float]) -> float:
    """Calculate Euclidean distance between two points."""
    return np.sqrt((point2[0] - point1[0])**2 + (point2[1] - point1[1])**2)

def calculate_speed(position1: Tuple[float, float], position2: Tuple[float, float], 
                   time_diff: float) -> float:
    """Calculate speed between two positions over time."""
    if time_diff <= 0:
        return 0.0
    distance = calculate_distance(position1, position2)
    return distance / time_diff

def get_bbox_center(bbox: List[float]) -> Tuple[float, float]:
    """Get the center point of a bounding box."""
    x1, y1, x2, y2 = bbox
    center_x = (x1 + x2) / 2.0
    center_y = (y1 + y2) / 2.0
    return (center_x, center_y)

def get_bbox_area(bbox: List[float]) -> float:
    """Calculate the area of a bounding box."""
    x1, y1, x2, y2 = bbox
    width = x2 - x1
    height = y2 - y1
    return width * height

def resize_frame(frame: np.ndarray, target_width: int, target_height: int) -> np.ndarray:
    """Resize frame to target dimensions while maintaining aspect ratio."""
    height, width = frame.shape[:2]
    
    # Calculate scaling factors
    scale_x = target_width / width
    scale_y = target_height / height
    scale = min(scale_x, scale_y)
    
    # Calculate new dimensions
    new_width = int(width * scale)
    new_height = int(height * scale)
    
    # Resize frame
    resized = cv2.resize(frame, (new_width, new_height))
    
    # Create canvas with target dimensions
    canvas = np.zeros((target_height, target_width, 3), dtype=np.uint8)
    
    # Place resized frame in center of canvas
    y_offset = (target_height - new_height) // 2
    x_offset = (target_width - new_width) // 2
    canvas[y_offset:y_offset+new_height, x_offset:x_offset+new_width] = resized
    
    return canvas

def save_config(config: Dict[str, Any], filepath: str) -> bool:
    """Save configuration to JSON file."""
    try:
        with open(filepath, 'w') as f:
            json.dump(config, f, indent=2)
        return True
    except Exception as e:
        print(f"Error saving config: {e}")
        return False

def load_config(filepath: str) -> Dict[str, Any]:
    """Load configuration from JSON file."""
    try:
        with open(filepath, 'r') as f:
            return json.load(f)
    except Exception as e:
        print(f"Error loading config: {e}")
        return {}

def ensure_directory(path: str) -> bool:
    """Ensure directory exists, create if it doesn't."""
    try:
        os.makedirs(path, exist_ok=True)
        return True
    except Exception as e:
        print(f"Error creating directory: {e}")
        return False

def format_timestamp(timestamp: float) -> str:
    """Format timestamp to human-readable string."""
    from datetime import datetime
    return datetime.fromtimestamp(timestamp).strftime("%Y-%m-%d %H:%M:%S")

def calculate_fps(frame_count: int, elapsed_time: float) -> float:
    """Calculate frames per second."""
    if elapsed_time <= 0:
        return 0.0
    return frame_count / elapsed_time
