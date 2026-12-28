
import time
from study.session_manager import SessionManager

session = SessionManager()

print("Starting session...")
session.start_session()

time.sleep(3)
print("Elapsed:", session.get_formatted_time())

print("Pausing session...")
session.pause_session()

time.sleep(2)
print("Elapsed while paused:", session.get_formatted_time())

print("Resuming session...")
session.resume_session()

time.sleep(3)
print("Elapsed after resume:", session.get_formatted_time())

print("Ending session...")
session.end_session()

print("Final duration:", session.get_formatted_time())
print("Test completed!")
