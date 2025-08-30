"""
AI Surveillance System - Source Package

This package contains the core components for the AI-powered surveillance system:
- Object detection and tracking
- Anomaly detection algorithms
- Web dashboard interface
- Utility functions and helpers
"""

__version__ = "1.0.0"
__author__ = "AI Surveillance System Team"

# Import main components for easy access
from .detection import ObjectDetector, ObjectTracker
from .anomalies import LoiteringDetector, AbandonmentDetector, UnusualMovementDetector
from .utils import VideoStream, draw_detections, draw_tracks, draw_alert
from .dashboard import app

__all__ = [
    'ObjectDetector',
    'ObjectTracker', 
    'LoiteringDetector',
    'AbandonmentDetector',
    'UnusualMovementDetector',
    'VideoStream',
    'draw_detections',
    'draw_tracks',
    'draw_alert',
    'app'
]
