"""
server.py
---------
Multi-client, multi-room chat server.

Protocol: newline-delimited JSON messages over TCP sockets.

Client -> Server message types:
  {"type": "register", "username": str, "password": str}
  {"type": "login",    "username": str, "password": str}
  {"type": "join_room","room": str}
  {"type": "message",  "room": str, "content": str}

Server -> Client message types:
  {"type": "auth_result", "success": bool, "message": str}
  {"type": "room_joined", "room": str, "history": [ {username, content, timestamp}, ... ]}
  {"type": "message", "room": str, "username": str, "content": str, "timestamp": str}
  {"type": "system",  "room": str, "content": str}   # join/leave notices
  {"type": "error",   "message": str}

SECURITY NOTE: Messages are sent over a plain (unencrypted) TCP socket.
This is suitable for local/learning use only - see README.md.
"""

import socket
import threading
import json

import database

HOST = "127.0.0.1"
PORT = 5050

# room_name -> list of (conn, username)
rooms_lock = threading.Lock()
room_clients: dict[str, list] = {}


def broadcast(room: str, payload: dict, exclude_conn=None):
    """Send a JSON payload to every client currently in a room."""
    data = (json.dumps(payload) + "\n").encode("utf-8")
    with rooms_lock:
        clients = room_clients.get(room, [])
        for conn, _username in list(clients):
            if conn is exclude_conn:
                continue
            try:
                conn.sendall(data)
            except OSError:
                pass  # client will be cleaned up on its own recv failure


def send_to(conn, payload: dict):
    try:
        conn.sendall((json.dumps(payload) + "\n").encode("utf-8"))
    except OSError:
        pass


def remove_client(conn, username, room):
    with rooms_lock:
        if room in room_clients:
            room_clients[room] = [(c, u) for c, u in room_clients[room] if c is not conn]
    if username and room:
        broadcast(room, {"type": "system", "room": room, "content": f"{username} left the room."})


def handle_client(conn, addr):
    print(f"[CONNECTED] {addr}")
    buffer = ""
    username = None
    current_room = None

    try:
        while True:
            chunk = conn.recv(4096)
            if not chunk:
                break
            buffer += chunk.decode("utf-8")

            while "\n" in buffer:
                line, buffer = buffer.split("\n", 1)
                if not line.strip():
                    continue
                try:
                    msg = json.loads(line)
                except json.JSONDecodeError:
                    send_to(conn, {"type": "error", "message": "Malformed message."})
                    continue

                msg_type = msg.get("type")

                if msg_type == "register":
                    success, text = database.create_user(msg.get("username", ""), msg.get("password", ""))
                    send_to(conn, {"type": "auth_result", "success": success, "message": text})

                elif msg_type == "login":
                    success, text = database.verify_user(msg.get("username", ""), msg.get("password", ""))
                    send_to(conn, {"type": "auth_result", "success": success, "message": text})
                    if success:
                        username = msg.get("username")

                elif msg_type == "join_room":
                    if not username:
                        send_to(conn, {"type": "error", "message": "Please log in first."})
                        continue

                    # Leave previous room if switching
                    if current_room:
                        remove_client(conn, username, current_room)

                    room = msg.get("room", "general")
                    database.get_or_create_room(room)
                    current_room = room

                    with rooms_lock:
                        room_clients.setdefault(room, []).append((conn, username))

                    history = database.get_room_history(room)
                    send_to(conn, {"type": "room_joined", "room": room, "history": history})
                    broadcast(room, {"type": "system", "room": room, "content": f"{username} joined the room."},
                              exclude_conn=conn)

                elif msg_type == "message":
                    if not username or not current_room:
                        send_to(conn, {"type": "error", "message": "Join a room before sending messages."})
                        continue
                    content = msg.get("content", "")
                    timestamp = database.save_message(current_room, username, content)
                    broadcast(current_room, {
                        "type": "message", "room": current_room,
                        "username": username, "content": content, "timestamp": timestamp
                    })

                else:
                    send_to(conn, {"type": "error", "message": f"Unknown message type: {msg_type}"})

    except (ConnectionResetError, ConnectionAbortedError):
        pass
    finally:
        remove_client(conn, username, current_room)
        conn.close()
        print(f"[DISCONNECTED] {addr}")


def run_server():
    database.init_db()
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server_socket.bind((HOST, PORT))
    server_socket.listen()
    print(f"[LISTENING] Chat server running on {HOST}:{PORT}")

    while True:
        conn, addr = server_socket.accept()
        thread = threading.Thread(target=handle_client, args=(conn, addr), daemon=True)
        thread.start()


if __name__ == "__main__":
    run_server()
