
import cv2

from core.camera import Camera
from core.face_detection import FaceDetector
from core.head_pose import HeadPoseEstimator
from core.eye_detector import EyeStateDetector
from core.eye_monitor import EyeMonitor
from core.attention_engine import AttentionEngine

from study.session_manager import SessionManager
from study.focus_tracker import FocusTracker


camera = Camera()
face_detector = FaceDetector()
pose_estimator = HeadPoseEstimator()
eye_detector = EyeStateDetector()
eye_monitor = EyeMonitor()
attention_engine = AttentionEngine()
session_manager = SessionManager()

focus_tracker = FocusTracker(
    attention_engine,
    session_manager,
    eye_detector,
    eye_monitor
)

camera.start()
session_manager.start_session()

try:
    while True:
        frame = camera.get_frame()

        if frame is None:
            break

        faces = face_detector.detect_faces(frame)

        head_direction = pose_estimator.estimate_pose(
            frame, faces
        )

        attention_state = focus_tracker.update(
            frame, faces, head_direction
        )

        cv2.putText(
            frame,
            f"Head: {head_direction}",
            (20, 35),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6,
            (255, 255, 0),
            2
        )

        cv2.putText(
            frame,
            f"Eyes: {focus_tracker.last_monitor_state}",
            (20, 70),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6,
            (0, 255, 255),
            2
        )

        cv2.putText(
            frame,
            f"Attention: {attention_state}",
            (20, 105),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6,
            (0, 255, 0),
            2
        )

        cv2.putText(
            frame,
            f"Session: {session_manager.get_formatted_time()}",
            (20, 140),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6,
            (255, 255, 255),
            2
        )

        cv2.imshow("AI Study Focus Tracker", frame)

        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

finally:
    session_manager.end_session()
    events = focus_tracker.end_tracking()

    print("\n========== EVENT REPORT ==========")

    for event in events:
     print(event)

    print("\nTotal events:", len(events))

    print("\n========== SESSION SUMMARY ==========")
    print(focus_tracker.get_focus_summary())

    camera.stop()
    pose_estimator.close()
    eye_detector.close()
    cv2.destroyAllWindows()
