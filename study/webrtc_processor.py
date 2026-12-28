
import cv2
import av

from streamlit_webrtc import VideoProcessorBase

from core.face_detection import FaceDetector
from core.head_pose import HeadPoseEstimator
from core.eye_detector import EyeStateDetector
from core.eye_monitor import EyeMonitor
from core.attention_engine import AttentionEngine

from study.focus_tracker import FocusTracker


class StudyVideoProcessor(VideoProcessorBase):

    def __init__(self, session_manager):

        self.session_manager = session_manager

        self.face_detector = FaceDetector()

        self.pose_estimator = HeadPoseEstimator()

        self.eye_detector = EyeStateDetector()

        self.eye_monitor = EyeMonitor()

        self.attention_engine = AttentionEngine()

        self.focus_tracker = FocusTracker(
            self.attention_engine,
            self.session_manager,
            self.eye_detector,
            self.eye_monitor
        )

    def recv(self, frame):

        image = frame.to_ndarray(format="bgr24")

        faces = self.face_detector.detect_faces(image)

        head_direction = self.pose_estimator.estimate_pose(
            image,
            faces
        )

        # Correct reversed left/right direction labels.
        if head_direction == "Left":
            head_direction = "Right"

        elif head_direction == "Right":
            head_direction = "Left"

        attention_state = self.focus_tracker.update(
            image,
            faces,
            head_direction
        )

        image = self.face_detector.draw_faces(
            image,
            faces
        )

        cv2.putText(
            image,
            f"Attention: {attention_state}",
            (20, 40),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (0, 255, 0),
            2
        )

        cv2.putText(
            image,
            f"Head: {head_direction}",
            (20, 80),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (0, 255, 255),
            2
        )

        cv2.putText(
            image,
            f"Eye Status: {self.focus_tracker.last_monitor_state}",
            (20, 120),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (255, 200, 0),
            2
        )

        return av.VideoFrame.from_ndarray(
            image,
            format="bgr24"
        )

    def close(self):

        self.pose_estimator.close()

        self.eye_detector.close()

