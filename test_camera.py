
from core.camera import Camera
import cv2

camera = Camera()

try:
    camera.start()
    print("Camera started! Press Q to quit.")

    while True:
        frame = camera.get_frame()

        if frame is None:
            print("Failed to capture frame")
            break

        cv2.imshow("AI Study Focus Tracker - Camera Test", frame)

        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

finally:
    camera.stop()
