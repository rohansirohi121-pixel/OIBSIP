# Advanced Chat Application

**Submitted by:** Rohan
**Track:** Python Programming
**Task:** 5 — Chat Application (Advanced Tier)

A multi-room chat app with a GUI client, user accounts, and message history,
built on raw Python sockets (no external dependencies required).

## Setup

No pip installs needed - everything used is in the Python standard library.

**1. Start the server** (run this first, once):
```
python server.py
```
This creates `chat.db` (SQLite) on first run and starts listening on
`127.0.0.1:5050`.

**2. Start one or more clients** (run in separate terminals/machines-on-same-network):
```
python client.py
```

## Using it

1. Register a username/password, then log in.
2. You'll land in the `general` room automatically.
3. Click **Switch/Create Room** to join an existing room or create a new one
   by typing a name that doesn't exist yet.
4. Type a message and hit Enter or click Send.
5. Use emoji shortcodes like `:smile:` `:fire:` `:heart:` `:tada:` `:thumbsup:`
   — they render as Unicode emoji automatically.
6. If the chat window loses focus and a new message arrives, the window
   title changes and the system bell sounds as a notification.

## Feature Checklist Coverage

- [x] Server listens for incoming connections (`server.py`)
- [x] Client connects to server (`client.py`)
- [x] Real-time bidirectional messaging
- [x] Timestamp prefix on every message
- [x] Graceful disconnect handling (other users notified)
- [x] Runs on localhost
- [x] GUI chat window (tkinter)
- [x] Registration + login (SQLite, hashed passwords)
- [x] Multiple rooms - create or join by name
- [x] Message history loaded on room join
- [x] Notification (title change + bell) when unfocused
- [x] Emoji shortcode rendering
- [x] Security transparency documentation (below)

## Security & Data Transparency (required documentation)

This is a learning project, **not production-secure software**. Be aware:

| Aspect | What actually happens |
|---|---|
| **Transport encryption** | None. All messages travel over a **plain, unencrypted TCP socket**. Anyone on the same network with a packet sniffer could read message content in transit. |
| **Password storage** | Passwords are **not** stored in plain text - they're hashed with SHA-256 plus a unique random salt per user before being saved to SQLite. |
| **Message storage** | Message content is stored **in plain text** in `chat.db`. Anyone with file access to `chat.db` can read full chat history. |
| **Authentication** | Username/password only, checked once at login. There is no session token or re-authentication - the connection itself is treated as the authenticated session. |
| **Server trust** | The server has full plaintext access to every message that passes through it. |

### If you wanted to make this production-ready, you'd need:
- TLS (`ssl` module wrapping the socket) for transport encryption
- A proper session/token system instead of trusting the raw connection
- Encrypting message content at rest, or moving to end-to-end encryption
- Rate limiting and input sanitization against malicious clients
