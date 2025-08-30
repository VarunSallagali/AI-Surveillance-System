"""
Object Detection and Tracking Module

This module contains:
- YOLO-based object detection
- Multi-object tracking algorithms
"""

from .object_detector import ObjectDetector
from .tracker import ObjectTracker

__all__ = [
    'ObjectDetector',
    'ObjectTracker'
]
