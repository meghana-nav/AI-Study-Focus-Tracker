
import cv2

from core.camera import Camera
from core.eye_detector import EyeStateDetector

camera = Camera()
eye_detector = EyeStateDetector()

camera.start()

try:
    while True:
        frame = camera.get_frame()

        if frame is None:
            break

        eye_state, ear = eye_detector.detect_eye_state(frame)

        cv2.putText(
            frame,
            f"Eye State: {eye_state}",
            (20, 40),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (0, 255, 0),
            2
        )

        cv2.putText(
            frame,
            f"EAR: {ear}",
            (20, 80),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (255, 255, 0),
            2
        )

        cv2.imshow("Eye Detection Test", frame)

        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

finally:
    camera.stop()
    eye_detector.close()
    cv2.destroyAllWindows()
