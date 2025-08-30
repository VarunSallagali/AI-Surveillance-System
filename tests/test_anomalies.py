# tests/test_anomalies.py
import unittest
import time
import numpy as np
from src.anomalies.loitering import LoiteringDetector
from src.anomalies.abandonment import AbandonmentDetector
from src.anomalies.unusual_movement import UnusualMovementDetector

class TestLoiteringDetector(unittest.TestCase):
    def setUp(self):
        self.detector = LoiteringDetector(time_threshold=5, distance_threshold=30)
        
    def test_initialization(self):
        self.assertEqual(self.detector.time_threshold, 5)
        self.assertEqual(self.detector.distance_threshold, 30)
        self.assertEqual(len(self.detector.track_history), 0)
        
    def test_update_and_detection(self):
        track_id = 1
        current_time = time.time()
        
        # Simulate object staying in same area
        for i in range(10):
            self.detector.update(track_id, (100, 100), current_time + i)
            
        # Should detect loitering after time threshold
        self.assertTrue(self.detector.check_loitering(track_id, current_time + 10))

class TestAbandonmentDetector(unittest.TestCase):
    def setUp(self):
        self.detector = AbandonmentDetector(time_threshold=10)
        
    def test_initialization(self):
        self.assertEqual(self.detector.time_threshold, 10)
        self.assertEqual(len(self.detector.stationary_objects), 0)
        
    def test_abandonment_detection(self):
        track_id = 1
        bbox = [100, 100, 200, 200]
        current_time = time.time()
        
        # Update with suitcase (abandonable object)
        self.detector.update(track_id, bbox, 'suitcase', current_time)
        
        # Check after threshold time
        self.assertTrue(self.detector.check_abandonment(track_id, current_time + 15))

class TestUnusualMovementDetector(unittest.TestCase):
    def setUp(self):
        self.detector = UnusualMovementDetector(speed_threshold=1.0)
        
    def test_initialization(self):
        self.assertEqual(self.detector.speed_threshold, 1.0)
        self.assertEqual(len(self.detector.track_history), 0)
        
    def test_unusual_movement_detection(self):
        track_id = 1
        current_time = time.time()
        
        # Simulate fast movement
        for i in range(10):
            self.detector.update(track_id, (i*10, i*10), current_time + i)
            
        # Should detect unusual movement
        self.assertTrue(self.detector.check_unusual_movement(track_id))

if __name__ == '__main__':
    unittest.main()
