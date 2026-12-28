
import time
from datetime import datetime


class EventTracker:
    def __init__(self, min_duration=0.5):
        self.events = []
        self.active_event = None
        self.min_duration = min_duration

        self.tracked_states = [
            "Looking Away",
            "Eyes Closed",
            "Possibly Drowsy",
            "Not Present"
        ]

    def update(self, attention_state):
        current_time = time.time()

        if attention_state not in self.tracked_states:
            self._end_event(current_time)
            return

        if (
            self.active_event is not None
            and self.active_event["event"] == attention_state
        ):
            return

        self._end_event(current_time)

        self.active_event = {
            "event": attention_state,
            "start_time": current_time,
            "timestamp": datetime.now().strftime(
                "%Y-%m-%d %H:%M:%S"
            )
        }

    def _end_event(self, end_time):
        if self.active_event is None:
            return

        duration = end_time - self.active_event["start_time"]

        # Save only events that meet the minimum duration
        if duration >= self.min_duration:
            completed_event = {
                "event": self.active_event["event"],
                "timestamp": self.active_event["timestamp"],
                "duration_seconds": round(duration, 2)
            }

            self.events.append(completed_event)

        self.active_event = None

    def get_events(self):
        return self.events.copy()

    def end_tracking(self):
        self._end_event(time.time())
