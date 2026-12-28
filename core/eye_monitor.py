
import time


class EyeMonitor:
    def __init__(self):
        self.closed_start_time = None
        self.last_state = "Unknown"

    def update(self, eye_state):
        current_time = time.time()

        if eye_state == "Unknown":
            self.closed_start_time = None
            self.last_state = "Unknown"
            return "Unknown"

        if eye_state == "Open":
            if self.closed_start_time is None:
                self.last_state = "Eyes Open"
                return self.last_state

            closed_duration = (
                current_time - self.closed_start_time
            )

            self.closed_start_time = None

            if closed_duration < 0.4:
                self.last_state = "Blinking"
            else:
                self.last_state = "Eyes Open"

            return self.last_state

        if eye_state == "Closed":
            if self.closed_start_time is None:
                self.closed_start_time = current_time

            closed_duration = (
                current_time - self.closed_start_time
            )

            if closed_duration < 0.4:
                self.last_state = "Blinking"

            elif closed_duration < 2.0:
                self.last_state = "Eyes Closed"

            else:
                self.last_state = "Possibly Drowsy"

            return self.last_state

        return "Unknown"
