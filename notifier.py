import threading
import time
from playsound import playsound
import os

# Path to alarm sound file (make sure this path exists)
ALARM_SOUND = os.path.join("static", "alarm_sounds", "alert.mp3")

# Global control flags
alarm_playing = False
alarm_thread = None


def _loop_alarm():
    """Continuously plays the alarm sound while alarm_playing is True"""
    global alarm_playing
    while alarm_playing:
        try:
            # Play sound file (blocking so it repeats after finishing)
            playsound(ALARM_SOUND)
        except Exception as e:
            print(f"⚠️ Error playing alarm sound: {e}")
            time.sleep(1)  # Wait briefly before retrying


def play_alarm():
    """Start alarm sound in background"""
    global alarm_playing, alarm_thread

    if alarm_playing:
        print("🔁 Alarm already playing")
        return

    # Check if sound file exists before playing
    if not os.path.exists(ALARM_SOUND):
        print(f"❌ Alarm sound not found at: {ALARM_SOUND}")
        return

    alarm_playing = True
    alarm_thread = threading.Thread(target=_loop_alarm, daemon=True)
    alarm_thread.start()
    print("🔊 Alarm started")


def stop_alarm():
    """Stop the alarm sound"""
    global alarm_playing
    if not alarm_playing:
        print("🔇 Alarm already stopped")
        return

    alarm_playing = False
    print("🔇 Alarm stopped")
