
import time


class SessionManager:
    def __init__(self):
        self.is_running = False
        self.start_time = None
        self.pause_time = None
        self.total_paused_time = 0
        self.session_end_time = None

    def start_session(self):
        self.start_time = time.time()
        self.is_running = True
        self.total_paused_time = 0
        self.pause_time = None
        self.session_end_time = None

    def pause_session(self):
        if self.is_running:
            self.pause_time = time.time()
            self.is_running = False

    def resume_session(self):
        if not self.is_running and self.pause_time:
            paused_duration = time.time() - self.pause_time
            self.total_paused_time += paused_duration
            self.is_running = True
            self.pause_time = None

    def end_session(self):
        self.session_end_time = time.time()
        self.is_running = False

    def get_elapsed_time(self):
        if not self.start_time:
            return 0

        if self.is_running:
            current_time = time.time()
        elif self.session_end_time:
            current_time = self.session_end_time
        elif self.pause_time:
            current_time = self.pause_time
        else:
            return 0

        elapsed = (
            current_time
            - self.start_time
            - self.total_paused_time
        )

        return max(0, elapsed)

    def get_formatted_time(self):
        elapsed = int(self.get_elapsed_time())

        hours = elapsed // 3600
        minutes = (elapsed % 3600) // 60
        seconds = elapsed % 60

        return f"{hours:02}:{minutes:02}:{seconds:02}"
