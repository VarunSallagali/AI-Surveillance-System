import cv2
import numpy as np

def draw_detections(frame, detections):
    for detection in detections:
        x1, y1, x2, y2 = detection['bbox']
        class_name = detection['class_name']
        confidence = detection['confidence']
        
        # Draw bounding box
        color = (0, 255, 0)  # Green for normal detections
        cv2.rectangle(frame, (int(x1), int(y1)), (int(x2), int(y2)), color, 2)
        
        # Draw label
        label = f"{class_name}: {confidence:.2f}"
        cv2.putText(frame, label, (int(x1), int(y1)-10), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)
                   
    return frame

def draw_tracks(frame, tracks):
    for track_id, track_data in tracks.items():
        centroid = track_data['centroid']
        bbox = track_data['bbox']
        class_name = track_data['class_name']
        
        # Draw bounding box
        color = (255, 0, 0)  # Blue for tracked objects
        x1, y1, x2, y2 = bbox
        cv2.rectangle(frame, (int(x1), int(y1)), (int(x2), int(y2)), color, 2)
        
        # Draw centroid
        cv2.circle(frame, centroid, 5, color, -1)
        
        # Draw track ID
        label = f"ID: {track_id} ({class_name})"
        cv2.putText(frame, label, (centroid[0] - 10, centroid[1] - 10),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)
        
        # Draw path
        path = track_data.get('path', [])
        for i in range(1, len(path)):
            cv2.line(frame, path[i-1], path[i], (0, 255, 255), 2)
            
    return frame

def draw_alert(frame, alert_type, position, message):
    colors = {
        'loitering': (0, 165, 255),  # Orange
        'unusual_movement': (0, 0, 255),  # Red
        'abandoned_object': (255, 0, 0)  # Blue
    }
    
    color = colors.get(alert_type, (0, 255, 255))
    
    # Draw alert box
    x, y = position
    cv2.rectangle(frame, (x-100, y-30), (x+len(message)*6+10, y+10), color, -1)
    cv2.putText(frame, message, (x-90, y), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 2)
    
    return frame
