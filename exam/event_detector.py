
import time
from datetime import datetime


class ExamEventDetector:
    def __init__(self, min_duration=0.5):
        self.min_duration = min_duration
        self.active_event = None
        self.events = []

    def update(self, faces, head_direction):
        current_time = time.time()

        if len(faces) == 0:
            detected_event = "Face Not Detected"
        elif len(faces) > 1:
            detected_event = "Multiple Faces Detected"
        elif head_direction in ["Left", "Right", "Up", "Down"]:
            detected_event = "Looking Away"
        else:
            detected_event = None

        if detected_event == (
            self.active_event["event"]
            if self.active_event else None
        ):
            return

        self._end_event(current_time)

        if detected_event:
            self.active_event = {
                "event": detected_event,
                "start_time": current_time,
                "timestamp": datetime.now().strftime(
                    "%Y-%m-%d %H:%M:%S"
                )
            }

    def _end_event(self, end_time):
        if self.active_event is None:
            return

        duration = end_time - self.active_event["start_time"]

        if duration >= self.min_duration:
            self.events.append({
                "event": self.active_event["event"],
                "timestamp": self.active_event["timestamp"],
                "duration_seconds": round(duration, 2)
            })

        self.active_event = None

    def end_tracking(self):
        self._end_event(time.time())
        return self.events.copy()

    def get_events(self):
        return self.events.copy()
