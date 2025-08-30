import numpy as np
from collections import defaultdict

class ObjectTracker:
    def __init__(self, max_disappeared=50, max_distance=50):
        self.next_object_id = 0
        self.objects = defaultdict(dict)
        self.disappeared = defaultdict(int)
        self.max_disappeared = max_disappeared
        self.max_distance = max_distance
        
    def register(self, centroid, bbox, class_name, confidence):
        self.objects[self.next_object_id] = {
            'centroid': centroid,
            'bbox': bbox,
            'class_name': class_name,
            'confidence': confidence,
            'path': [centroid]
        }
        self.next_object_id += 1
        
    def deregister(self, object_id):
        del self.objects[object_id]
        if object_id in self.disappeared:
            del self.disappeared[object_id]
            
    def update(self, detections):
        if len(detections) == 0:
            for object_id in list(self.disappeared.keys()):
                self.disappeared[object_id] += 1
                if self.disappeared[object_id] > self.max_disappeared:
                    self.deregister(object_id)
            return self.objects
        
        # Calculate centroids for new detections
        input_centroids = np.zeros((len(detections), 2), dtype="int")
        for (i, detection) in enumerate(detections):
            x1, y1, x2, y2 = detection['bbox']
            cX = int((x1 + x2) / 2.0)
            cY = int((y1 + y2) / 2.0)
            input_centroids[i] = (cX, cY)
            
        if len(self.objects) == 0:
            for i in range(len(input_centroids)):
                self.register(input_centroids[i], detections[i]['bbox'], 
                             detections[i]['class_name'], detections[i]['confidence'])
        else:
            object_ids = list(self.objects.keys())
            object_centroids = [self.objects[obj_id]['centroid'] for obj_id in object_ids]
            
            # Compute distances between existing objects and new inputs
            D = np.linalg.norm(np.array(object_centroids)[:, np.newaxis] - input_centroids, axis=2)
            
            # Find optimal assignments using Hungarian algorithm
            rows = D.min(axis=1).argsort()
            cols = D.argmin(axis=1)[rows]
            
            used_rows = set()
            used_cols = set()
            
            for (row, col) in zip(rows, cols):
                if row in used_rows or col in used_cols:
                    continue
                    
                if D[row, col] > self.max_distance:
                    continue
                    
                object_id = object_ids[row]
                self.objects[object_id]['centroid'] = input_centroids[col]
                self.objects[object_id]['bbox'] = detections[col]['bbox']
                self.objects[object_id]['path'].append(input_centroids[col])
                self.disappeared[object_id] = 0
                
                used_rows.add(row)
                used_cols.add(col)
                
            # Handle unused rows and columns
            unused_rows = set(range(0, D.shape[0])).difference(used_rows)
            unused_cols = set(range(0, D.shape[1])).difference(used_cols)
            
            for row in unused_rows:
                object_id = object_ids[row]
                self.disappeared[object_id] += 1
                if self.disappeared[object_id] > self.max_disappeared:
                    self.deregister(object_id)
                    
            for col in unused_cols:
                self.register(input_centroids[col], detections[col]['bbox'],
                             detections[col]['class_name'], detections[col]['confidence'])
                
        return self.objects

    def get_tracks(self):
        """Get current active tracks"""
        return self.objects
        
    def get_track_count(self):
        """Get count of currently tracked objects"""
        return len(self.objects)
        
    def get_track_info(self, object_id):
        """Get information about a specific track"""
        if object_id in self.objects:
            return self.objects[object_id]
        return None
        
    def clear_tracks(self):
        """Clear all tracks"""
        self.objects.clear()
        self.disappeared.clear()
        self.next_object_id = 0