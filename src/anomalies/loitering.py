import numpy as np
from collections import defaultdict
import time

class LoiteringDetector:
    def __init__(self, time_threshold=10, distance_threshold=50):
        self.time_threshold = time_threshold  # seconds
        self.distance_threshold = distance_threshold  # pixels
        self.track_history = defaultdict(list)
        self.alerted_objects = set()
        
    def update(self, track_id, position, timestamp):
        self.track_history[track_id].append((position, timestamp))
        
        # Keep only recent positions (last minute)
        self.track_history[track_id] = [
            (pos, ts) for pos, ts in self.track_history[track_id] 
            if timestamp - ts <= 60
        ]
        
    def check_loitering(self, track_id, current_time):
        if track_id in self.alerted_objects:
            return False
            
        positions = self.track_history[track_id]
        if len(positions) < 2:
            return False
            
        # Calculate total distance traveled
        total_distance = 0
        for i in range(1, len(positions)):
            pos1, _ = positions[i-1]
            pos2, _ = positions[i]
            total_distance += np.sqrt((pos2[0]-pos1[0])**2 + (pos2[1]-pos1[1])**2)
            
        # Calculate time spent in area
        time_spent = positions[-1][1] - positions[0][1]
        
        # Check if loitering (low movement over long time)
        if time_spent >= self.time_threshold and total_distance <= self.distance_threshold:
            self.alerted_objects.add(track_id)
            return True
            
        return False