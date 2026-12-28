
from core.camera import Camera
from core.face_detection import FaceDetector
from core.head_pose import HeadPoseEstimator
from exam.event_detector import ExamEventDetector


class ExamMonitor:
    def __init__(self):
        self.camera = Camera()
        self.face_detector = FaceDetector()
        self.pose_estimator = HeadPoseEstimator()
        self.event_detector = ExamEventDetector()

        self.is_running = False

    def start(self):
        self.camera.start()
        self.is_running = True

    def process_frame(self):
        if not self.is_running:
            return None, None, "Monitor Not Running"

        frame = self.camera.get_frame()

        if frame is None:
            return None, None, "Camera Error"

        faces = self.face_detector.detect_faces(frame)
        head_direction = self.pose_estimator.estimate_pose(
            frame, faces
        )

        self.event_detector.update(faces, head_direction)

        annotated_frame = self.face_detector.draw_faces(
            frame, faces
        )

        return annotated_frame, faces, head_direction

    def get_events(self):
        return self.event_detector.get_events()

    def stop(self):
        if self.is_running:
            events = self.event_detector.end_tracking()
            self.camera.stop()
            self.pose_estimator.close()
            self.is_running = False
            return events

        return self.event_detector.get_events()
