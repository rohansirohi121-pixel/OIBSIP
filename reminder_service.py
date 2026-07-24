"""
reminder_service.py
--------------------
Sets timed reminders that trigger an audible alert (and spoken message)
after a specified duration, without blocking the main assistant loop.
"""

import threading
import sys

UNIT_TO_SECONDS = {"second": 1, "minute": 60, "hour": 3600}


def _play_alert_sound():
    """Play a simple beep. Uses winsound on Windows, falls back to terminal bell elsewhere."""
    if sys.platform.startswith("win"):
        import winsound
        for _ in range(3):
            winsound.Beep(1000, 400)
    else:
        for _ in range(3):
            print("\a", end="", flush=True)


def set_reminder(amount: int, unit: str, task: str, speak_fn) -> str:
    """
    Schedule a reminder. `speak_fn` is called with the alert message once the
    timer fires. Returns an immediate confirmation string.
    """
    unit = unit.rstrip("s")  # normalize "minutes" -> "minute"
    seconds = amount * UNIT_TO_SECONDS.get(unit, 60)

    def _fire():
        _play_alert_sound()
        speak_fn(f"Reminder: {task}")

    timer = threading.Timer(seconds, _fire)
    timer.daemon = True
    timer.start()

    return f"Okay, I'll remind you about {task} in {amount} {unit}{'s' if amount != 1 else ''}."
