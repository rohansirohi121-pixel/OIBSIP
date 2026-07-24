"""
main.py
-------
Advanced Voice Assistant - full feature set:
 - Voice capture + TTS (speech_utils.py)
 - Flexible intent parsing, not just exact keywords (intents.py)
 - Live weather via OpenWeatherMap (weather_service.py)
 - Email sending via voice command (email_service.py)
 - Timed reminders with audible alert (reminder_service.py)
 - General knowledge Q&A (qa_service.py)
 - User-addable custom commands (config.json)
 - Graceful error handling + retry logic

Say "exit", "quit", or "goodbye" to stop.

PRIVACY NOTE: see README.md for a full breakdown of what data is processed
and where it is sent.
"""

import json
import datetime
import webbrowser
import urllib.parse
import os

from speech_utils import listen, speak
from intents import parse_intent
from weather_service import get_weather
from email_service import send_email
from reminder_service import set_reminder
from qa_service import answer_question

MAX_RETRIES = 2
CONFIG_PATH = os.path.join(os.path.dirname(__file__), "config.json")


def load_config() -> dict:
    with open(CONFIG_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def save_config(config: dict) -> None:
    with open(CONFIG_PATH, "w", encoding="utf-8") as f:
        json.dump(config, f, indent=2)


def listen_with_retries() -> str | None:
    """Listen for speech, retrying up to MAX_RETRIES times if unclear."""
    for attempt in range(MAX_RETRIES + 1):
        text = listen()
        if text:
            return text
        if attempt < MAX_RETRIES:
            speak("Sorry, I didn't catch that. Could you repeat?")
    return None


def handle_email_flow():
    """Multi-step voice flow to collect recipient, subject, and body, then send."""
    speak("Who should I send this to? Please say the email address.")
    recipient = listen_with_retries()
    if not recipient:
        speak("I didn't get a recipient. Cancelling email.")
        return
    recipient = recipient.replace(" at ", "@").replace(" dot ", ".").replace(" ", "")

    speak("What's the subject?")
    subject = listen_with_retries() or "No subject"

    speak("What should the email say?")
    body = listen_with_retries() or ""

    config = load_config()
    email_cfg = config["email"]
    result = send_email(
        sender=email_cfg["sender_address"],
        app_password=email_cfg["app_password"],
        recipient=recipient,
        subject=subject,
        body=body,
        smtp_server=email_cfg["smtp_server"],
        smtp_port=email_cfg["smtp_port"],
    )
    speak(result)


def handle_add_command_flow(config: dict):
    """Multi-step voice flow to let the user register a new custom command."""
    speak("What phrase should trigger the new command?")
    trigger = listen_with_retries()
    if not trigger:
        speak("I didn't catch a trigger phrase. Cancelling.")
        return

    speak("And what should I say in response?")
    response_text = listen_with_retries()
    if not response_text:
        speak("I didn't catch a response. Cancelling.")
        return

    config["custom_commands"][trigger.lower()] = response_text
    save_config(config)
    speak(f"Got it. I'll respond to '{trigger}' from now on.")


def handle_command(command: str, config: dict) -> bool:
    """Process one command. Returns False if the assistant should stop."""

    if command in config.get("custom_commands", {}):
        speak(config["custom_commands"][command])
        return True

    intent, entities = parse_intent(command)

    if intent == "exit":
        speak("Goodbye! Shutting down now.")
        return False

    if intent == "greeting":
        speak("Hello! How can I help you today?")
        return True

    if intent == "time":
        now = datetime.datetime.now().strftime("%I:%M %p")
        speak(f"The current time is {now}")
        return True

    if intent == "date":
        today = datetime.datetime.now().strftime("%A, %B %d, %Y")
        speak(f"Today's date is {today}")
        return True

    if intent == "weather":
        city = entities.get("city") or ""
        if not city:
            speak("Which city would you like the weather for?")
            city = listen_with_retries() or ""
        result = get_weather(city, config.get("openweathermap_api_key", ""))
        speak(result)
        return True

    if intent == "reminder":
        result = set_reminder(entities["amount"], entities["unit"], entities["task"], speak)
        speak(result)
        return True

    if intent == "email":
        handle_email_flow()
        return True

    if intent == "add_command":
        handle_add_command_flow(config)
        return True

    if intent == "search":
        query = entities.get("query", "")
        speak(f"Searching the web for {query}")
        webbrowser.open("https://www.google.com/search?q=" + urllib.parse.quote(query))
        return True

    if intent == "question":
        answer = answer_question(entities.get("query", command))
        speak(answer)
        return True

    speak("I didn't understand that command yet. Say 'add a command' to teach me a new one.")
    return True


def run_assistant():
    config = load_config()
    speak("Voice assistant is online. Say 'hello' to get started, or 'exit' to quit.")
    running = True

    while running:
        recognized_text = listen_with_retries()
        if not recognized_text:
            speak("I'm having trouble hearing you. I'll keep listening whenever you're ready.")
            continue
        running = handle_command(recognized_text, config)


if __name__ == "__main__":
    run_assistant()
