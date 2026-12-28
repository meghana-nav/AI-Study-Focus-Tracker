
import cv2


class Camera:
    def __init__(self, camera_index=0):
        self.camera_index = camera_index
        self.cap = None

    def start(self):
        self.cap = cv2.VideoCapture(self.camera_index)

        if not self.cap.isOpened():
            raise RuntimeError("Could not open webcam")

        return True

    def get_frame(self):
        if self.cap is None or not self.cap.isOpened():
            return None

        success, frame = self.cap.read()

        if not success:
            return None

        # Mirror the webcam view
        frame = cv2.flip(frame, 1)

        return frame

    def stop(self):
        if self.cap is not None:
            self.cap.release()
            self.cap = None

        cv2.destroyAllWindows()
