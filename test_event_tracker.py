
import time
from study.event_tracker import EventTracker

tracker = EventTracker()

print("Starting event tracking...")

print("\nLooking away...")
tracker.update("Looking Away")
time.sleep(3)

print("\nEyes closed...")
tracker.update("Eyes Closed")
time.sleep(2)

print("\nVisually attentive...")
tracker.update("Visually Attentive")
time.sleep(1)

print("\nNot present...")
tracker.update("Not Present")
time.sleep(3)

tracker.end_tracking()

print("\n========== EVENT REPORT ==========")

for event in tracker.get_events():
    print(event)

print("\nTotal events:", len(tracker.get_events()))
