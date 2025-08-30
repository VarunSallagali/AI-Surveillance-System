import time
from collections import defaultdict

class AbandonmentDetector:
    def __init__(self, time_threshold=300):
        self.time_threshold = time_threshold  # seconds
        self.stationary_objects = defaultdict(dict)
        self.alerted_objects = set()
        
    def update(self, track_id, bbox, class_name, timestamp):
        if class_name not in ['suitcase', 'backpack', 'handbag', 'teddy bear']:
            return
            
        if track_id not in self.stationary_objects:
            self.stationary_objects[track_id] = {
                'bbox': bbox,
                'class_name': class_name,
                'first_seen': timestamp,
                'last_seen': timestamp,
                'positions': [((bbox[0] + bbox[2]) / 2, (bbox[1] + bbox[3]) / 2)]
            }
        else:
            self.stationary_objects[track_id]['last_seen'] = timestamp
            self.stationary_objects[track_id]['positions'].append(
                ((bbox[0] + bbox[2]) / 2, (bbox[1] + bbox[3]) / 2)
            )
            
    def check_abandonment(self, track_id, current_time):
        if track_id in self.alerted_objects:
            return False
            
        if track_id not in self.stationary_objects:
            return False
            
        obj_data = self.stationary_objects[track_id]
        time_stationary = current_time - obj_data['first_seen']
        
        # Check if object has been stationary for too long
        if time_stationary >= self.time_threshold:
            self.alerted_objects.add(track_id)
            return True
            
        return False