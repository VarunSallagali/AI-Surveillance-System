# tests/test_detection.py
import unittest
import cv2
import numpy as np
from src.detection.object_detector import ObjectDetector
from src.detection.tracker import ObjectTracker

class TestDetection(unittest.TestCase):
    def setUp(self):
        self.detector = ObjectDetector("yolov8n.pt", conf_threshold=0.5)
        self.tracker = ObjectTracker(max_disappeared=50, max_distance=50)
        
    def test_detector_initialization(self):
        self.assertIsNotNone(self.detector.model)
        
    def test_tracker_initialization(self):
        self.assertEqual(self.tracker.next_object_id, 0)
        self.assertEqual(len(self.tracker.objects), 0)
        
    def test_detection_on_blank_image(self):
        blank_image = np.zeros((480, 640, 3), dtype=np.uint8)
        detections, _ = self.detector.detect(blank_image)
        self.assertEqual(len(detections), 0)
        
if __name__ == '__main__':
    unittest.main()