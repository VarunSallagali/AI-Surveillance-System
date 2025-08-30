import numpy as np
from collections import defaultdict

class UnusualMovementDetector:
    def __init__(self, speed_threshold=2.0):
        self.speed_threshold = speed_threshold  # pixels/frame
        self.track_history = defaultdict(list)
        self.alerted_objects = set()
        
    def update(self, track_id, position, timestamp):
        self.track_history[track_id].append((position, timestamp))
        
        # Keep only recent positions (last 30 frames)
        if len(self.track_history[track_id]) > 30:
            self.track_history[track_id] = self.track_history[track_id][-30:]
        
    def check_unusual_movement(self, track_id):
        if track_id in self.alerted_objects:
            return False
            
        positions = self.track_history[track_id]
        if len(positions) < 5:
            return False
            
        # Calculate speeds between consecutive frames
        speeds = []
        for i in range(1, len(positions)):
            pos1, ts1 = positions[i-1]
            pos2, ts2 = positions[i]
            time_diff = ts2 - ts1
            if time_diff == 0:
                continue
                
            distance = np.sqrt((pos2[0]-pos1[0])**2 + (pos2[1]-pos1[1])**2)
            speed = distance / time_diff
            speeds.append(speed)
            
        if not speeds:
            return False
            
        avg_speed = np.mean(speeds)
        
        # Check if speed is above threshold
        if avg_speed > self.speed_threshold:
            self.alerted_objects.add(track_id)
            return True
            
        return False