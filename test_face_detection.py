
from core.camera import Camera
from core.face_detection import FaceDetector
import cv2

camera = Camera()
detector = FaceDetector()

try:
    camera.start()
    print("Face detection started! Press Q to quit.")

    while True:
        frame = camera.get_frame()

        if frame is None:
            break

        faces = detector.detect_faces(frame)
        frame = detector.draw_faces(frame, faces)

        cv2.putText(
            frame,
            f"Faces Detected: {len(faces)}",
            (20, 40),
            cv2.FONT_HERSHEY_SIMPLEX,
            1,
            (0, 255, 0),
            2
        )

        cv2.imshow("AI Study Focus Tracker - Face Detection", frame)

        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

finally:
    camera.stop()
