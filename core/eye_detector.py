
import cv2
import mediapipe as mp
import numpy as np
import os


class EyeStateDetector:
    def __init__(self, closed_threshold=0.20):
        base_dir = os.path.dirname(
            os.path.dirname(os.path.abspath(__file__))
        )

        model_path = os.path.join(
            base_dir, "models", "face_landmarker.task"
        )

        base_options = mp.tasks.BaseOptions(
            model_asset_path=model_path
        )

        options = mp.tasks.vision.FaceLandmarkerOptions(
            base_options=base_options,
            running_mode=mp.tasks.vision.RunningMode.IMAGE,
            num_faces=1
        )

        self.landmarker = (
            mp.tasks.vision.FaceLandmarker.create_from_options(options)
        )

        self.closed_threshold = closed_threshold

        # MediaPipe eye landmark indices
        self.left_eye = [362, 385, 387, 263, 373, 380]
        self.right_eye = [33, 160, 158, 133, 153, 144]

    def calculate_ear(self, landmarks, eye_indices):
        points = np.array([
            [landmarks[i].x, landmarks[i].y]
            for i in eye_indices
        ])

        vertical_1 = np.linalg.norm(points[1] - points[5])
        vertical_2 = np.linalg.norm(points[2] - points[4])
        horizontal = np.linalg.norm(points[0] - points[3])

        if horizontal == 0:
            return 0.0

        ear = (
            vertical_1 + vertical_2
        ) / (2.0 * horizontal)

        return ear

    def detect_eye_state(self, frame):
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        mp_image = mp.Image(
            image_format=mp.ImageFormat.SRGB,
            data=rgb
        )

        results = self.landmarker.detect(mp_image)

        if not results.face_landmarks:
            return "Unknown", 0.0

        landmarks = results.face_landmarks[0]

        left_ear = self.calculate_ear(
            landmarks, self.left_eye
        )

        right_ear = self.calculate_ear(
            landmarks, self.right_eye
        )

        average_ear = (left_ear + right_ear) / 2
        print(
              f"Left EAR: {left_ear:.3f} | "
              f"Right EAR: {right_ear:.3f} | "
              f"Average EAR: {average_ear:.3f}"
        )

        if average_ear < self.closed_threshold:
            state = "Closed"
        else:
            state = "Open"

        return state, round(average_ear, 3)

    def close(self):
        self.landmarker.close()
