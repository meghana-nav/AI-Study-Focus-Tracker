
import time


class AttentionEngine:
    def __init__(self, transition_delay=0.3):
        self.current_state = "Unknown"
        self.last_update_time = time.monotonic()

        self.transition_delay = transition_delay

        self.pending_state = None
        self.pending_duration = 0.0

        self.state_times = {
            "Visually Attentive": 0.0,
            "Looking Away": 0.0,
            "Eyes Closed": 0.0,
            "Possibly Drowsy": 0.0,
            "Not Present": 0.0,
            "Unknown": 0.0
        }

    def analyze(self, faces, head_direction, eye_monitor_state):
        current_time = time.monotonic()

        elapsed = current_time - self.last_update_time
        self.last_update_time = current_time

        # Determine detected attention state
        if len(faces) == 0:
            detected_state = "Not Present"

        elif eye_monitor_state == "Possibly Drowsy":
            detected_state = "Possibly Drowsy"

        elif eye_monitor_state == "Eyes Closed":
            detected_state = "Eyes Closed"

        elif eye_monitor_state == "Unknown":
            detected_state = "Unknown"

        elif head_direction in ["Left", "Right", "Up", "Down"]:
            detected_state = "Looking Away"

        elif eye_monitor_state in ["Open", "Blinking", "Eyes Open"]:
            detected_state = "Visually Attentive"

        else:
            detected_state = "Unknown"

        # Detected state matches current state
        if detected_state == self.current_state:
            self.state_times[self.current_state] += elapsed
            self.pending_state = None
            self.pending_duration = 0.0

            return self.current_state

        # Start or continue pending transition
        if detected_state != self.pending_state:
            self.pending_state = detected_state
            self.pending_duration = elapsed
        else:
            self.pending_duration += elapsed

        # Confirm transition after delay
        if self.pending_duration >= self.transition_delay:

            previous_state = self.current_state

            confirmed_duration = self.pending_duration

            # Remove time already counted for the current frame
            self.state_times[previous_state] -= max(
                0.0,
                confirmed_duration - elapsed
            )

            self.state_times[previous_state] = max(
                0.0,
                self.state_times[previous_state]
            )

            # Assign confirmed duration to new state
            self.state_times[self.pending_state] += confirmed_duration

            self.current_state = self.pending_state

            self.pending_state = None
            self.pending_duration = 0.0

        else:
            # Continue counting the previous state
            self.state_times[self.current_state] += elapsed

        return self.current_state

    def get_statistics(self):
        total_time = sum(self.state_times.values())

        if total_time == 0:
            return {
                state: 0.0 for state in self.state_times
            }

        return {
            state: round(duration / total_time * 100, 2)
            for state, duration in self.state_times.items()
        }
