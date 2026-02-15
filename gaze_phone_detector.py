import numpy as np
import cv2


class GazePhoneDetector:
    def __init__(self, distance_threshold=100):
        self.distance_threshold = distance_threshold
        
    def point_to_line_distance(self, point, line_start, line_end):
        line_vec = np.array(line_end) - np.array(line_start)
        point_vec = np.array(point) - np.array(line_start)
        
        line_len = np.linalg.norm(line_vec)
        if line_len < 1e-6:
            return np.linalg.norm(point_vec)
        
        line_unitvec = line_vec / line_len
        projection = np.dot(point_vec, line_unitvec)
        
        if projection < 0:
            return np.linalg.norm(point_vec)
        elif projection > line_len:
            return np.linalg.norm(np.array(point) - np.array(line_end))
        else:
            closest_point = np.array(line_start) + projection * line_unitvec
            return np.linalg.norm(np.array(point) - closest_point)
    
    def bbox_center(self, bbox):
        x1, y1, x2, y2 = bbox
        return ((x1 + x2) / 2, (y1 + y2) / 2)
    
    def bbox_corners(self, bbox):
        x1, y1, x2, y2 = bbox
        return [
            (x1, y1), (x2, y1), (x2, y2), (x1, y2)
        ]
    
    def is_gaze_at_phone(self, gaze_data, phone_boxes):
        if gaze_data is None or not phone_boxes:
            return False, None
        
        nose_pos = gaze_data['nose_position']
        gaze_end = gaze_data['gaze_end']
        
        for phone in phone_boxes:
            bbox = phone['bbox']
            center = self.bbox_center(bbox)
            
            distance = self.point_to_line_distance(center, nose_pos, gaze_end)
            
            if distance < self.distance_threshold:
                corners = self.bbox_corners(bbox)
                min_corner_dist = min(
                    self.point_to_line_distance(corner, nose_pos, gaze_end)
                    for corner in corners
                )
                
                if min_corner_dist < self.distance_threshold * 1.5:
                    return True, phone
        
        return False, None
    
    def draw_status(self, frame, is_looking, phone):
        status_text = "LOOKING AT PHONE!" if is_looking else "Safe"
        color = (0, 0, 255) if is_looking else (0, 255, 0)
        
        cv2.putText(frame, status_text, (10, 30),
                   cv2.FONT_HERSHEY_SIMPLEX, 1, color, 2)
        
        if is_looking and phone:
            x1, y1, x2, y2 = phone['bbox']
            cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 0, 255), 3)
        
        return frame