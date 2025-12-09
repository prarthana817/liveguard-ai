import speech_recognition as sr
import threading
import time
from notifier import play_alarm, stop_alarm

recognizer = sr.Recognizer()
keep_listening = True

def speak(text):
    """Simple console feedback (optional to expand with TTS)."""
    print(f"🗣 {text}")

def voice_listener():
    """Main loop for voice commands."""
    global keep_listening
    try:
        with sr.Microphone() as source:
            print("🎙 Voice Assistant Active — Say 'start alarm' or 'stop alarm'")
            recognizer.adjust_for_ambient_noise(source, duration=1)

            while keep_listening:
                try:
                    print("🎧 Listening...")
                    audio = recognizer.listen(source, timeout=5, phrase_time_limit=6)
                    command = recognizer.recognize_google(audio, language="en-IN").lower()
                    print(f"🗣 You said: {command}")

                    # ✅ Start alarm
                    if "start alarm" in command or command.strip() == "start":
                        play_alarm()
                        speak("Alarm started.")

                    # ✅ Stop alarm
                    elif "stop alarm" in command or command.strip() == "stop":
                        stop_alarm()
                        speak("Alarm stopped.")

                except sr.WaitTimeoutError:
                    continue
                except sr.UnknownValueError:
                    continue
                except sr.RequestError:
                    print("⚠️ Speech service unavailable.")
                    break
                except Exception as e:
                    print(f"⚠️ Voice error: {e}")
                    time.sleep(1)

    except AttributeError as e:
        if "pyaudio" in str(e).lower():
            print("⚠️ PyAudio not installed. Voice assistant disabled.")
            return
        else:
            raise
    except Exception as e:
        print(f"⚠️ Voice assistant init error: {e}")
        print("💡 Voice assistant disabled. App will continue without it.")
        return

def start_voice_assistant():
    """Start voice listener in background thread."""
    t = threading.Thread(target=voice_listener, daemon=True)
    t.start()
    print("🎤 Voice assistant thread started.")
