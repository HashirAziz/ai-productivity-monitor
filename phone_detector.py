import cv2
import numpy as np
from ultralytics import YOLO


class PhoneDetector:
    def __init__(self, model_name='yolov8n.pt', confidence=0.5):
        self.model = YOLO(model_name)
        self.confidence = confidence
        self.phone_class_id = 67
        
    def detect(self, frame):
        results = self.model(frame, verbose=False, conf=self.confidence)
        phone_boxes = []
        
        for result in results:
            boxes = result.boxes
            for box in boxes:
                class_id = int(box.cls[0])
                if class_id == self.phone_class_id:
                    x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                    phone_boxes.append({
                        'bbox': (int(x1), int(y1), int(x2), int(y2)),
                        'confidence': float(box.conf[0])
                    })
        
        return phone_boxes
    
    def draw_boxes(self, frame, phone_boxes):
        for phone in phone_boxes:
            x1, y1, x2, y2 = phone['bbox']
            cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 0, 255), 2)
            label = f"Phone {phone['confidence']:.2f}"
            cv2.putText(frame, label, (x1, y1 - 10), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255), 2)
        return frame