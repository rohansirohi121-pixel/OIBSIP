"""
speech_utils.py
----------------
Core speech input/output utilities for the voice assistant.
Handles: microphone capture -> text (speech_recognition)
         text -> spoken audio (pyttsx3)
"""

import speech_recognition as sr
import pyttsx3

# ---- TTS engine setup (initialized once, reused across the app) ----
_engine = pyttsx3.init()
_engine.setProperty("rate", 175)   # speaking speed
_engine.setProperty("volume", 1.0)


def speak(text: str) -> None:
    """Convert text to speech and play it aloud. Also prints to console for logging."""
    print(f"Assistant: {text}")
    _engine.say(text)
    _engine.runAndWait()


def listen(timeout: int = 5, phrase_time_limit: int = 8) -> str | None:
    """
    Listen via the default microphone and return recognized text (lowercase),
    or None if nothing could be understood.

    timeout: seconds to wait for speech to start before giving up
    phrase_time_limit: max seconds of speech to capture in one go
    """
    recognizer = sr.Recognizer()
    recognizer.energy_threshold = 300  # adjust if mic is too sensitive/insensitive
    recognizer.dynamic_energy_threshold = True

    with sr.Microphone() as source:
        print("Listening...")
        recognizer.adjust_for_ambient_noise(source, duration=0.5)
        try:
            audio = recognizer.listen(source, timeout=timeout, phrase_time_limit=phrase_time_limit)
        except sr.WaitTimeoutError:
            return None

    try:
        text = recognizer.recognize_google(audio)
        print(f"You said: {text}")
        return text.lower()
    except sr.UnknownValueError:
        # Speech was captured but not understood
        return None
    except sr.RequestError as e:
        speak("I'm having trouble reaching the speech recognition service.")
        print(f"API error: {e}")
        return None
