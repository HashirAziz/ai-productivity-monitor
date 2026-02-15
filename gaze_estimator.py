import cv2
import numpy as np
import mediapipe as mp


class GazeEstimator:
    def __init__(self):
        BaseOptions = mp.tasks.BaseOptions
        FaceLandmarker = mp.tasks.vision.FaceLandmarker
        FaceLandmarkerOptions = mp.tasks.vision.FaceLandmarkerOptions
        VisionRunningMode = mp.tasks.vision.RunningMode
        
        options = FaceLandmarkerOptions(
            base_options=BaseOptions(model_asset_path='face_landmarker.task'),
            running_mode=VisionRunningMode.IMAGE,
            num_faces=1,
            min_face_detection_confidence=0.5,
            min_face_presence_confidence=0.5,
            min_tracking_confidence=0.5
        )
        
        try:
            self.detector = FaceLandmarker.create_from_options(options)
            self.use_tasks_api = True
        except:
            self.use_tasks_api = False
            self.download_model()
            self.detector = FaceLandmarker.create_from_options(options)
        
        self.nose_tip_idx = 1
        self.chin_idx = 152
        self.left_eye_idx = 33
        self.right_eye_idx = 263
    
    def download_model(self):
        import urllib.request
        import os
        url = 'https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/1/face_landmarker.task'
        if not os.path.exists('face_landmarker.task'):
            print("Downloading face landmarker model...")
            urllib.request.urlretrieve(url, 'face_landmarker.task')
            print("Model downloaded!")
        
    def estimate(self, frame):
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=frame)
        detection_result = self.detector.detect(mp_image)
        
        if not detection_result.face_landmarks:
            return None
        
        face_landmarks = detection_result.face_landmarks[0]
        h, w = frame.shape[:2]
        
        landmarks_3d = []
        for landmark in face_landmarks:
            x = landmark.x * w
            y = landmark.y * h
            z = landmark.z * w
            landmarks_3d.append([x, y, z])
        
        landmarks_3d = np.array(landmarks_3d)
        
        nose_tip = landmarks_3d[self.nose_tip_idx]
        chin = landmarks_3d[self.chin_idx]
        left_eye = landmarks_3d[self.left_eye_idx]
        right_eye = landmarks_3d[self.right_eye_idx]
        
        face_center = (nose_tip + chin + left_eye + right_eye) / 4
        
        gaze_vector = nose_tip - face_center
        gaze_vector = gaze_vector / (np.linalg.norm(gaze_vector) + 1e-6)
        
        nose_2d = (int(nose_tip[0]), int(nose_tip[1]))
        
        gaze_end = nose_tip + gaze_vector * 200
        gaze_end_2d = (int(gaze_end[0]), int(gaze_end[1]))
        
        return {
            'nose_position': nose_2d,
            'gaze_vector': gaze_vector,
            'gaze_end': gaze_end_2d,
            'face_center': face_center,
            'landmarks': landmarks_3d
        }
    
    def draw_gaze(self, frame, gaze_data):
        if gaze_data is None:
            return frame
        
        cv2.circle(frame, gaze_data['nose_position'], 5, (0, 255, 0), -1)
        cv2.line(frame, gaze_data['nose_position'], gaze_data['gaze_end'], 
                (0, 255, 0), 2)
        cv2.arrowedLine(frame, gaze_data['nose_position'], gaze_data['gaze_end'],
                       (0, 255, 0), 2, tipLength=0.3)
        
        return frame