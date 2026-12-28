
import cv2
import mediapipe as mp
import numpy as np
import os

from collections import deque


class HeadPoseEstimator:
    def __init__(self):
        BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        model_path = os.path.join(BASE_DIR, "models", "face_landmarker.task")

        print("Model path:", model_path)
        print("Model exists:", os.path.exists(model_path))

        base_options = mp.tasks.BaseOptions(
            model_asset_path=model_path
        )

        options = mp.tasks.vision.FaceLandmarkerOptions(
            base_options=base_options,
            running_mode=mp.tasks.vision.RunningMode.IMAGE,
            num_faces=1
        )

        self.landmarker = mp.tasks.vision.FaceLandmarker.create_from_options(
            options
        )

        self.model_points = np.array([
            (0.0, 0.0, 0.0),
            (0.0, -330.0, -65.0),
            (-225.0, 170.0, -135.0),
            (225.0, 170.0, -135.0),
            (-150.0, -150.0, -125.0),
            (150.0, -150.0, -125.0)
        ], dtype=np.float64)

        self.landmark_ids = [1, 152, 33, 263, 61, 291]

        # Natural head-pose calibration
        self.calibrated = False
        self.neutral_pitch = 0.0
        self.neutral_yaw = 0.0

        # Store recent angle readings for smoothing
        self.pitch_history = deque(maxlen=5)
        self.yaw_history = deque(maxlen=5)

        # Exponential smoothing values
        self.smoothed_pitch = None
        self.smoothed_yaw = None
        self.smoothing_factor = 0.35

        # Remember the previous direction to reduce flickering
        self.current_direction = "Straight"

    def calibrate(self, pitch, yaw):
        self.neutral_pitch = pitch
        self.neutral_yaw = yaw
        self.calibrated = True

        self.pitch_history.clear()
        self.yaw_history.clear()

        self.smoothed_pitch = None
        self.smoothed_yaw = None

        self.current_direction = "Straight"

    def smooth_angles(self, pitch, yaw):
        self.pitch_history.append(pitch)
        self.yaw_history.append(yaw)

        # Median filter removes sudden abnormal readings
        median_pitch = float(np.median(self.pitch_history))
        median_yaw = float(np.median(self.yaw_history))

        # Exponential smoothing
        if self.smoothed_pitch is None:
            self.smoothed_pitch = median_pitch
            self.smoothed_yaw = median_yaw
        else:
            alpha = self.smoothing_factor

            self.smoothed_pitch = (
                alpha * median_pitch
                + (1 - alpha) * self.smoothed_pitch
            )

            self.smoothed_yaw = (
                alpha * median_yaw
                + (1 - alpha) * self.smoothed_yaw
            )

        return self.smoothed_pitch, self.smoothed_yaw

    def classify_direction(self, pitch, yaw):
        enter_threshold = 18
        exit_threshold = 12

        # Continue the current direction until the smaller
        # exit threshold is crossed.
        if self.current_direction == "Left" and yaw > exit_threshold:
            return "Left"

        if self.current_direction == "Right" and yaw < -exit_threshold:
            return "Right"

        if self.current_direction == "Down" and pitch > exit_threshold:
            return "Down"

        if self.current_direction == "Up" and pitch < -exit_threshold:
            return "Up"

        # Detect a new direction
        if yaw > enter_threshold:
            direction = "Left"
        elif yaw < -enter_threshold:
            direction = "Right"
        elif pitch > enter_threshold:
            direction = "Down"
        elif pitch < -enter_threshold:
            direction = "Up"
        else:
            direction = "Straight"

        return direction

    def estimate_pose(self, frame, face=None):
        height, width = frame.shape[:2]

        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        mp_image = mp.Image(
            image_format=mp.ImageFormat.SRGB,
            data=rgb
        )

        results = self.landmarker.detect(mp_image)

        if not results.face_landmarks:
            self.current_direction = "Unknown"
            return "Unknown"

        landmarks = results.face_landmarks[0]

        image_points = np.array([
            (
                landmarks[i].x * width,
                landmarks[i].y * height
            )
            for i in self.landmark_ids
        ], dtype=np.float64)

        camera_matrix = np.array([
            [width, 0, width / 2],
            [0, width, height / 2],
            [0, 0, 1]
        ], dtype=np.float64)

        distortion = np.zeros((4, 1))

        success, rotation_vector, translation_vector = cv2.solvePnP(
            self.model_points,
            image_points,
            camera_matrix,
            distortion,
            flags=cv2.SOLVEPNP_ITERATIVE
        )

        if not success:
            self.current_direction = "Unknown"
            return "Unknown"

        rotation_matrix, _ = cv2.Rodrigues(rotation_vector)

        angles, _, _, _, _, _ = cv2.RQDecomp3x3(rotation_matrix)

        pitch = angles[0]
        yaw = angles[1]

        # Normalize pitch to prevent angle wrapping
        if pitch < -90:
            pitch += 180
        elif pitch > 90:
            pitch -= 180

        # Apply natural head-pose calibration
        if self.calibrated:
            pitch -= self.neutral_pitch
            yaw -= self.neutral_yaw

        # Smooth the angle readings
        pitch, yaw = self.smooth_angles(pitch, yaw)

        print(
            f"Pitch: {pitch:.2f} | "
            f"Yaw: {yaw:.2f}"
        )

        direction = self.classify_direction(pitch, yaw)

        self.current_direction = direction

        return direction

    def close(self):
        self.landmarker.close()
