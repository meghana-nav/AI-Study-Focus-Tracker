
import time
from core.eye_monitor import EyeMonitor


def test_eye_closure(duration):
    monitor = EyeMonitor()

    print(f"\nTesting eye closure: {duration} seconds")

    print("Closing eyes...")
    print("State:", monitor.update("Closed"))

    time.sleep(duration)

    print("State:", monitor.update("Closed"))

    print("Opening eyes...")
    print("State:", monitor.update("Open"))


test_eye_closure(0.2)
test_eye_closure(0.8)
test_eye_closure(2.5)

print("\nEye monitor test completed!")
