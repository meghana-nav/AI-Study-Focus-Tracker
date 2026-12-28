
import cv2
import av
import time
import traceback

from datetime import datetime
from streamlit_webrtc import VideoProcessorBase

from core.face_detection import FaceDetector
from core.head_pose import HeadPoseEstimator


class ExamVideoProcessor(VideoProcessorBase):

    def __init__(self, session_manager):

        print("DEBUG: Initializing ExamVideoProcessor")

        self.session_manager = session_manager

        self.face_detector = None
        self.pose_estimator = None

        self.current_event = None
        self.event_start_time = None
        self.events = []

        self.last_head_direction = "Unknown"
        self.attention_state = "Waiting"

        self.initialization_error = None

        try:

            print("DEBUG: Loading FaceDetector")

            self.face_detector = FaceDetector()

            print("DEBUG: FaceDetector loaded successfully")

            print("DEBUG: Loading HeadPoseEstimator")

            self.pose_estimator = HeadPoseEstimator()

            print("DEBUG: HeadPoseEstimator loaded successfully")

        except Exception as e:

            self.initialization_error = str(e)

            print("ERROR DURING PROCESSOR INITIALIZATION:")
            traceback.print_exc()

    # ---------------------------------
    # EVENT TRACKING
    # ---------------------------------

    def update_event(self, detected_event):

        current_time = time.time()

        if detected_event == self.current_event:
            return

        self.finish_event(current_time)

        if detected_event != "Normal":

            self.current_event = detected_event
            self.event_start_time = current_time

    def finish_event(self, end_time=None):

        if self.current_event is None:
            return

        if end_time is None:
            end_time = time.time()

        duration = end_time - self.event_start_time

        if duration >= 0.5:

            self.events.append({

                "event": self.current_event,

                "timestamp": datetime.fromtimestamp(
                    self.event_start_time
                ).strftime("%Y-%m-%d %H:%M:%S"),

                "duration_seconds": round(duration, 2)

            })

        self.current_event = None
        self.event_start_time = None

    # ---------------------------------
    # WEBCAM PROCESSING
    # ---------------------------------

    def recv(self, frame):

        image = frame.to_ndarray(format="bgr24")

        try:

            print("DEBUG: Frame received")

            # Check initialization
            if self.initialization_error:

                cv2.putText(
                    image,
                    "PROCESSOR INITIALIZATION FAILED",
                    (20, 40),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.7,
                    (0, 0, 255),
                    2
                )

                cv2.putText(
                    image,
                    self.initialization_error[:70],
                    (20, 80),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.5,
                    (0, 0, 255),
                    1
                )

                return av.VideoFrame.from_ndarray(
                    image,
                    format="bgr24"
                )

            # Face detection
            print("DEBUG: Starting face detection")

            faces = self.face_detector.detect_faces(image)

            print(
                "DEBUG: Face detection successful:",
                len(faces),
                "faces"
            )

            face_count = len(faces)

            head_direction = "Unknown"

            if not self.session_manager.is_running:

                detected_event = "Normal"

                self.finish_event()

                status_text = "EXAM PAUSED"

            else:

                if face_count == 0:

                    detected_event = "Not Present"

                elif face_count > 1:

                    detected_event = "Multiple Faces"

                else:

                    print("DEBUG: Starting head pose estimation")

                    head_direction = (
                        self.pose_estimator.estimate_pose(
                            image,
                            faces
                        )
                    )

                    print(
                        "DEBUG: Head pose successful:",
                        head_direction
                    )

                    # Correct reversed direction labels.
                    if head_direction == "Left":
                        head_direction = "Right"

                    elif head_direction == "Right":
                        head_direction = "Left"

                    if head_direction in [
                        "Left",
                        "Right",
                        "Up",
                        "Down"
                    ]:

                        detected_event = "Looking Away"

                    else:

                        detected_event = "Normal"

                self.update_event(detected_event)

                status_text = detected_event

            self.last_head_direction = head_direction
            self.attention_state = status_text

            # Draw face rectangles
            image = self.face_detector.draw_faces(
                image,
                faces
            )

            # Display information
            cv2.putText(
                image,
                "EXAM CAMERA WORKING",
                (20, 35),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                (0, 255, 0),
                2
            )

            cv2.putText(
                image,
                f"Faces Detected: {face_count}",
                (20, 75),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (255, 255, 0),
                2
            )

            cv2.putText(
                image,
                f"Head Direction: {head_direction}",
                (20, 115),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (0, 255, 255),
                2
            )

            cv2.putText(
                image,
                f"Exam Status: {status_text}",
                (20, 155),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (0, 165, 255),
                2
            )

        except Exception as e:

            print("\n========== EXAM PROCESSOR ERROR ==========")

            traceback.print_exc()

            print("==========================================\n")

            cv2.putText(
                image,
                "PROCESSING ERROR",
                (20, 40),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                (0, 0, 255),
                2
            )

            cv2.putText(
                image,
                str(e)[:70],
                (20, 80),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.5,
                (0, 0, 255),
                1
            )

        # Always return the frame, even if processing fails.
        return av.VideoFrame.from_ndarray(
            image,
            format="bgr24"
        )

    # ---------------------------------
    # GET EVENTS
    # ---------------------------------

    def get_events(self):

        self.finish_event()

        return self.events.copy()

    # ---------------------------------
    # CLOSE PROCESSOR
    # ---------------------------------

    def close(self):

        print("DEBUG: Closing ExamVideoProcessor")

        self.finish_event()

        if self.pose_estimator is not None:

            try:
                self.pose_estimator.close()

                print("DEBUG: HeadPoseEstimator closed")

            except Exception:

                traceback.print_exc()

        print("DEBUG: ExamVideoProcessor closed")
