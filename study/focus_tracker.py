
import time
from study.event_tracker import EventTracker


class FocusTracker:
    def __init__(
        self,
        attention_engine,
        session_manager,
        eye_detector,
        eye_monitor
    ):
        self.attention_engine = attention_engine
        self.session_manager = session_manager
        self.eye_detector = eye_detector
        self.eye_monitor = eye_monitor

        self.event_tracker = EventTracker()

        self.state_history = []
        self.last_state = None
        self.last_eye_state = "Unknown"
        self.last_monitor_state = "Unknown"

        # Face-presence stability
        self.face_grace_period = 0.5
        self.last_face_seen_time = None
        self.last_head_direction = "Unknown"

    def update(self, frame, faces, head_direction):
        if not self.session_manager.is_running:
            return "Session Not Running"

        current_time = time.monotonic()

        if len(faces) > 0:
            self.last_face_seen_time = current_time
            self.last_head_direction = head_direction

            eye_state, ear = self.eye_detector.detect_eye_state(frame)
            monitor_state = self.eye_monitor.update(eye_state)

            effective_faces = faces
            effective_direction = head_direction

        else:
            time_since_face = (
                current_time - self.last_face_seen_time
                if self.last_face_seen_time is not None
                else float("inf")
            )

            if time_since_face <= self.face_grace_period:
                # Temporarily retain the previous tracking state
                eye_state = self.last_eye_state
                monitor_state = self.last_monitor_state

                effective_faces = [None]
                effective_direction = self.last_head_direction

            else:
                eye_state = "Unknown"
                monitor_state = self.eye_monitor.update("Unknown")

                effective_faces = []
                effective_direction = "Unknown"

        attention_state = self.attention_engine.analyze(
            effective_faces,
            effective_direction,
            monitor_state
        )

        self.last_eye_state = eye_state
        self.last_monitor_state = monitor_state
        self.last_state = attention_state

        self.state_history.append(attention_state)

        self.event_tracker.update(attention_state)

        return attention_state

    def get_focus_summary(self):
        return {
            "session_duration": self.session_manager.get_formatted_time(),
            "attention_statistics": self.attention_engine.get_statistics(),
            "last_attention_state": self.last_state,
            "last_eye_state": self.last_eye_state,
            "last_monitor_state": self.last_monitor_state,
            "total_state_updates": len(self.state_history)
        }

    def end_tracking(self):
        self.event_tracker.end_tracking()
        return self.event_tracker.get_events()
