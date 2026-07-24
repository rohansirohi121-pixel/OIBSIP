# Advanced Voice Assistant

**Submitted by:** Rohan
**Track:** Python Programming
**Task:** 1 — Voice Assistant (Advanced Tier)

A Python voice assistant supporting natural language commands, live weather,
email sending, reminders, and general knowledge Q&A.

## Setup

1. Install dependencies:
   ```
   pip install -r requirements.txt
   ```
   On Windows, if `pyaudio` fails to install:
   ```
   pip install pipwin
   pipwin install pyaudio
   ```

2. Edit `config.json`:
   - `openweathermap_api_key`: get a free key at https://openweathermap.org/api
   - `email.sender_address` / `email.app_password`: use a **dummy/test** Gmail
     account. Generate an App Password at
     https://myaccount.google.com/apppasswords (requires 2-Step Verification).

3. Run:
   ```
   python main.py
   ```

## Example commands

- "hello"
- "what time is it"
- "what's the date today"
- "search for python tutorials"
- "what's the weather like in London"
- "remind me to check the oven in 10 minutes"
- "send an email"
- "who created python" (general knowledge)
- "add a command" (teach a new custom phrase/response)
- "exit"

## Privacy Considerations

This project processes the following data. Documented here as required by
the internship checklist:

| Data | What happens to it | Sent to |
|---|---|---|
| Microphone audio | Captured locally, streamed to Google's speech recognition API for transcription (via the `speech_recognition` library's default recognizer). Not stored on disk. | Google Speech-to-Text (external) |
| City names (weather requests) | Sent as a query parameter to look up current conditions. | OpenWeatherMap API (external) |
| Question text | Sent to look up general knowledge answers. | DuckDuckGo Instant Answer API (external) |
| Email recipient/subject/body | Sent via SMTP to deliver the email. Credentials are read from local `config.json` and never transmitted except during SMTP login. | Your configured SMTP provider (e.g. Gmail) |
| Custom commands | Stored in plaintext in local `config.json`. Not sent anywhere. | Local only |
| Email credentials | Stored in plaintext in local `config.json`. **Use a dummy/test account only** - never your primary email. | Local only (never transmitted except SMTP auth) |

**Recommendations if extending this project:** don't commit `config.json`
with real credentials to version control; consider environment variables
or a secrets manager for production use.

## Feature Checklist Coverage

- [x] Voice capture via microphone (`speech_recognition`)
- [x] Greeting response
- [x] Time / date on request
- [x] Web search (opens browser)
- [x] Graceful error handling with repeat-prompt
- [x] Text-to-speech for all responses
- [x] Natural language intent parsing (regex-based, handles free-form phrasing)
- [x] Send email via voice (`smtplib`, dummy account)
- [x] Timed reminders with audible alert (`threading.Timer` + beep)
- [x] Live weather via OpenWeatherMap API
- [x] General knowledge Q&A (DuckDuckGo Instant Answer API + local fallback)
- [x] Custom commands addable via voice, persisted to `config.json`
- [x] Privacy documentation (this section)
