
from core.camera import Camera
from core.face_detection import FaceDetector
from core.head_pose import HeadPoseEstimator
from core.eye_detector import EyeStateDetector
from core.eye_monitor import EyeMonitor
from core.attention_engine import AttentionEngine

from study.session_manager import SessionManager
from study.focus_tracker import FocusTracker

import cv2


# Initialize components
camera = Camera()
face_detector = FaceDetector()
pose_estimator = HeadPoseEstimator()
eye_detector = EyeStateDetector()
eye_monitor = EyeMonitor()

attention_engine = AttentionEngine(
    transition_delay=0.3
)

session_manager = SessionManager()

# Integrate FocusTracker and EventTracker
focus_tracker = FocusTracker(
    attention_engine,
    session_manager,
    eye_detector,
    eye_monitor
)


session_manager.start_session()
camera.start()

try:
    while True:

        frame = camera.get_frame()

        if frame is None:
            break

        # Face detection
        faces = face_detector.detect_faces(frame)

        # Head pose detection
        head_direction = pose_estimator.estimate_pose(
            frame,
            faces
        )

        # Complete focus tracking
        attention_state = focus_tracker.update(
            frame,
            faces,
            head_direction
        )

        # Get eye monitor state
        eye_status = focus_tracker.last_monitor_state

        # Get attention statistics
        summary = focus_tracker.get_focus_summary()
        stats = summary["attention_statistics"]

        # Session timer
        session_time = session_manager.get_formatted_time()

        # Display session timer
        cv2.putText(
            frame,
            f"Session Time: {session_time}",
            (20, 40),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (255, 255, 255),
            2
        )

        # Display head direction
        cv2.putText(
            frame,
            f"Head: {head_direction}",
            (20, 85),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (0, 255, 255),
            2
        )

        # Display eye status
        cv2.putText(
            frame,
            f"Eye Status: {eye_status}",
            (20, 130),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (255, 200, 0),
            2
        )

        # Display attention state
        cv2.putText(
            frame,
            f"Attention: {attention_state}",
            (20, 175),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (0, 255, 0),
            2
        )

        # Display attentive percentage
        cv2.putText(
            frame,
            f"Attentive: {stats['Visually Attentive']}%",
            (20, 220),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (0, 255, 255),
            2
        )

        cv2.imshow(
            "AI Study Focus Tracker",
            frame
        )

        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

finally:
    # End session
    session_manager.end_session()

    # Finalize and retrieve events
    events = focus_tracker.end_tracking()

    # Get final summary
    final_summary = focus_tracker.get_focus_summary()

    print("\n" + "=" * 45)
    print("          STUDY SESSION SUMMARY")
    print("=" * 45)

    print(
        "\nSession Duration:",
        final_summary["session_duration"]
    )

    print(
        "Last Attention State:",
        final_summary["last_attention_state"]
    )

    print(
        "Last Eye State:",
        final_summary["last_eye_state"]
    )

    print(
        "Last Monitor State:",
        final_summary["last_monitor_state"]
    )

    print(
        "Total State Updates:",
        final_summary["total_state_updates"]
    )

    print("\nATTENTION STATISTICS")
    print("-" * 30)

    for state, percentage in final_summary[
        "attention_statistics"
    ].items():
        print(f"{state}: {percentage}%")

    print("\nDISTRACTION EVENTS")
    print("-" * 30)

    if events:
        for index, event in enumerate(events, start=1):
            print(f"\nEvent {index}")
            print("Type:", event["event"])
            print("Timestamp:", event["timestamp"])
            print(
                "Duration:",
                event["duration_seconds"],
                "seconds"
            )
    else:
        print("No distraction events recorded.")

    print("\nTotal Events:", len(events))

    print("=" * 45)
    print("             SESSION ENDED")
    print("=" * 45)

    camera.stop()
    pose_estimator.close()
    eye_detector.close()
    cv2.destroyAllWindows()
