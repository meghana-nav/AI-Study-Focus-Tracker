
import time
from unittest.mock import Mock

from study.focus_tracker import FocusTracker


class FakeSession:
    is_running = True

    def get_formatted_time(self):
        return "00:00:05"


class FakeEyeDetector:
    def detect_eye_state(self, frame):
        return "Open", 0.37


class FakeEyeMonitor:
    def update(self, state):
        return "Eyes Open" if state == "Open" else "Unknown"


class FakeAttentionEngine:
    def analyze(self, faces, direction, monitor_state):
        if len(faces) == 0:
            return "Not Present"
        return "Visually Attentive"

    def get_statistics(self):
        return {}


tracker = FocusTracker(
    FakeAttentionEngine(),
    FakeSession(),
    FakeEyeDetector(),
    FakeEyeMonitor()
)

frame = None
face = [(0, 0, 100, 100)]

print("1. Face detected:")
print(tracker.update(frame, face, "Straight"))

print("\n2. Brief detection loss (0.2 seconds):")
time.sleep(0.2)
print(tracker.update(frame, [], "Unknown"))

print("\n3. Longer detection loss (0.8 seconds):")
time.sleep(0.8)
print(tracker.update(frame, [], "Unknown"))
