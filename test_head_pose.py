
from core.camera import Camera
from core.face_detection import FaceDetector
from core.head_pose import HeadPoseEstimator
import cv2


camera = Camera()
detector = FaceDetector()
pose_estimator = HeadPoseEstimator()

try:
    camera.start()

    print("Head Pose Detection Started")
    print("C = Calibrate neutral head position")
    print("Q = Quit")

    while True:
        frame = camera.get_frame()

        if frame is None:
            break

        faces = detector.detect_faces(frame)

        direction = "No Face"

        if len(faces) > 0:
            direction = pose_estimator.estimate_pose(frame)

            for (x, y, w, h) in faces:
                cv2.rectangle(
                    frame,
                    (x, y),
                    (x + w, y + h),
                    (0, 255, 0),
                    2
                )

        cv2.putText(
            frame,
            f"Head: {direction}",
            (20, 40),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (0, 255, 0),
            2
        )

        cv2.putText(
            frame,
            "C: Calibrate | Q: Quit",
            (20, 80),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6,
            (255, 255, 255),
            2
        )

        cv2.imshow("AI Study Focus Tracker - Head Pose", frame)

        key = cv2.waitKey(1) & 0xFF

        if key == ord("c"):
            print("Calibration started. Sit straight and look naturally forward.")

            # Capture current neutral pose
            if len(faces) > 0:
                height, width = frame.shape[:2]

                rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

                mp_image = None

                import mediapipe as mp
                mp_image = mp.Image(
                    image_format=mp.ImageFormat.SRGB,
                    data=rgb
                )

                results = pose_estimator.landmarker.detect(mp_image)

                if results.face_landmarks:
                    landmarks = results.face_landmarks[0]

                    image_points = [
                        (landmarks[i].x * width, landmarks[i].y * height)
                        for i in pose_estimator.landmark_ids
                    ]

                    import numpy as np

                    image_points = np.array(image_points, dtype=np.float64)

                    success, rotation_vector, translation_vector = cv2.solvePnP(
                        pose_estimator.model_points,
                        image_points,
                        np.array([
                            [width, 0, width / 2],
                            [0, width, height / 2],
                            [0, 0, 1]
                        ], dtype=np.float64),
                        np.zeros((4, 1)),
                        flags=cv2.SOLVEPNP_ITERATIVE
                    )

                    if success:
                        rotation_matrix, _ = cv2.Rodrigues(rotation_vector)

                        angles, _, _, _, _, _ = cv2.RQDecomp3x3(rotation_matrix)

                        pitch = angles[0]
                        yaw = angles[1]

                        if pitch < -90:
                            pitch += 180
                        elif pitch > 90:
                            pitch -= 180

                        pose_estimator.calibrate(pitch, yaw)

                        print("Calibration successful!")
                        print(f"Neutral Pitch: {pitch:.2f}")
                        print(f"Neutral Yaw: {yaw:.2f}")

        elif key == ord("q"):
            break

finally:
    camera.stop()
    pose_estimator.close()
