
import cv2

from core.camera import Camera
from core.eye_detector import EyeStateDetector
from core.eye_monitor import EyeMonitor

camera = Camera()
eye_detector = EyeStateDetector()
eye_monitor = EyeMonitor()

camera.start()

try:
    while True:
        frame = camera.get_frame()

        if frame is None:
            break

        eye_state, ear = eye_detector.detect_eye_state(frame)

        monitor_state = eye_monitor.update(eye_state)

        cv2.putText(
            frame,
            f"Eye State: {eye_state}",
            (20, 40),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (0, 255, 255),
            2
        )

        cv2.putText(
            frame,
            f"Monitor: {monitor_state}",
            (20, 80),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (0, 255, 0),
            2
        )

        cv2.putText(
            frame,
            f"EAR: {ear}",
            (20, 120),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (255, 255, 0),
            2
        )

        cv2.imshow("Live Eye Monitor", frame)

        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

finally:
    camera.stop()
    eye_detector.close()
    cv2.destroyAllWindows()
