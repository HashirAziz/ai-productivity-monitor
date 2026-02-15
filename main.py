import cv2
import time
import argparse
from phone_detector import PhoneDetector
from gaze_estimator import GazeEstimator
from gaze_phone_detector import GazePhoneDetector
from punishment_mode import PunishmentMode


class ProductivityMonitor:
    def __init__(self, punishment_delay=2.0, audio_file=None, video_file=None):
        self.phone_detector = PhoneDetector()
        self.gaze_estimator = GazeEstimator()
        self.gaze_phone_detector = GazePhoneDetector()
        self.punishment_mode = PunishmentMode(audio_file=audio_file, video_file=video_file)
        
        self.punishment_delay = punishment_delay
        self.looking_start_time = None
        self.is_currently_looking = False
        
    def process_frame(self, frame):
        phone_boxes = self.phone_detector.detect(frame)
        gaze_data = self.gaze_estimator.estimate(frame)
        
        is_looking, target_phone = self.gaze_phone_detector.is_gaze_at_phone(
            gaze_data, phone_boxes
        )
        
        current_time = time.time()
        
        if is_looking:
            if not self.is_currently_looking:
                self.looking_start_time = current_time
                self.is_currently_looking = True
            
            elapsed_time = current_time - self.looking_start_time
            
            if elapsed_time >= self.punishment_delay:
                self.punishment_mode.activate()
        else:
            self.is_currently_looking = False
            self.looking_start_time = None
            self.punishment_mode.deactivate()
        
        frame = self.phone_detector.draw_boxes(frame, phone_boxes)
        frame = self.gaze_estimator.draw_gaze(frame, gaze_data)
        frame = self.gaze_phone_detector.draw_status(frame, is_looking, target_phone)
        
        if self.is_currently_looking and self.looking_start_time:
            elapsed = current_time - self.looking_start_time
            remaining = max(0, self.punishment_delay - elapsed)
            
            if remaining > 0:
                timer_text = f"WARNING: {remaining:.1f}s"
                cv2.putText(frame, timer_text, (10, 70),
                           cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
        
        if self.punishment_mode.is_active:
            cv2.putText(frame, "PUNISHMENT ACTIVE", (10, 110),
                       cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 3)
        
        return frame
    
    def run(self, camera_index=0):
        cap = cv2.VideoCapture(camera_index)
        
        if not cap.isOpened():
            print("Error: Could not open camera")
            return
        
        print("Productivity Monitor Started")
        print(f"Punishment delay: {self.punishment_delay} seconds")
        print("Press 'q' to quit")
        
        try:
            while True:
                ret, frame = cap.read()
                if not ret:
                    print("Error: Could not read frame")
                    break
                
                processed_frame = self.process_frame(frame)
                
                cv2.imshow('Productivity Monitor', processed_frame)
                
                if cv2.waitKey(1) & 0xFF == ord('q'):
                    break
        
        finally:
            self.cleanup(cap)
    
    def cleanup(self, cap):
        print("Shutting down...")
        self.punishment_mode.cleanup()
        cap.release()
        cv2.destroyAllWindows()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--camera', type=int, default=0, help='Camera index')
    parser.add_argument('--delay', type=float, default=2.0, 
                       help='Punishment delay in seconds')
    parser.add_argument('--audio', type=str, default=None,
                       help='Path to audio file for punishment')
    parser.add_argument('--video', type=str, default=None,
                       help='Path to video file for punishment')
    
    args = parser.parse_args()
    
    monitor = ProductivityMonitor(
        punishment_delay=args.delay,
        audio_file=args.audio,
        video_file=args.video
    )
    
    monitor.run(camera_index=args.camera)


if __name__ == '__main__':
    main()