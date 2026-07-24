"""
client.py
---------
Tkinter GUI chat client.

Connects to server.py over a socket, handles login/registration, room
selection, message history display, desktop-style notifications when the
window isn't focused, and emoji shortcode rendering.
"""

import socket
import threading
import json
import queue
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog

from emoji_utils import render_emoji

HOST = "127.0.0.1"
PORT = 5050


class ChatClient(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Chat App - Login")
        self.geometry("380x260")
        self.resizable(False, False)

        self.sock = None
        self.username = None
        self.current_room = "general"
        self.incoming_queue = queue.Queue()
        self.window_focused = True

        self.bind("<FocusIn>", self._on_focus_in)
        self.bind("<FocusOut>", self._on_focus_out)

        self._build_login_screen()

    # ---------------- CONNECTION ----------------
    def _connect(self):
        if self.sock:
            return True
        try:
            self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.sock.connect((HOST, PORT))
            threading.Thread(target=self._recv_loop, daemon=True).start()
            return True
        except (ConnectionRefusedError, OSError):
            messagebox.showerror("Connection Failed", f"Couldn't reach the server at {HOST}:{PORT}.\nMake sure server.py is running.")
            self.sock = None
            return False

    def _send(self, payload: dict):
        if not self.sock:
            return
        try:
            self.sock.sendall((json.dumps(payload) + "\n").encode("utf-8"))
        except OSError:
            messagebox.showerror("Connection Lost", "Lost connection to the server.")

    def _recv_loop(self):
        buffer = ""
        while True:
            try:
                chunk = self.sock.recv(4096)
            except OSError:
                break
            if not chunk:
                break
            buffer += chunk.decode("utf-8")
            while "\n" in buffer:
                line, buffer = buffer.split("\n", 1)
                if line.strip():
                    try:
                        self.incoming_queue.put(json.loads(line))
                    except json.JSONDecodeError:
                        pass

    # ---------------- LOGIN SCREEN ----------------
    def _build_login_screen(self):
        for widget in self.winfo_children():
            widget.destroy()
        self.title("Chat App - Login")

        frame = tk.Frame(self, padx=20, pady=20)
        frame.pack(expand=True)

        tk.Label(frame, text="Username").grid(row=0, column=0, sticky="w", pady=5)
        self.username_entry = ttk.Entry(frame, width=25)
        self.username_entry.grid(row=0, column=1, pady=5)

        tk.Label(frame, text="Password").grid(row=1, column=0, sticky="w", pady=5)
        self.password_entry = ttk.Entry(frame, width=25, show="*")
        self.password_entry.grid(row=1, column=1, pady=5)

        btn_frame = tk.Frame(frame)
        btn_frame.grid(row=2, column=0, columnspan=2, pady=15)
        ttk.Button(btn_frame, text="Login", command=self._do_login).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="Register", command=self._do_register).pack(side="left", padx=5)

        self.login_status = tk.Label(frame, text="", fg="red")
        self.login_status.grid(row=3, column=0, columnspan=2)

    def _do_register(self):
        if not self._connect():
            return
        username = self.username_entry.get().strip()
        password = self.password_entry.get().strip()
        if not username or not password:
            self.login_status.config(text="Enter a username and password.")
            return
        self._send({"type": "register", "username": username, "password": password})
        self.after(100, self._poll_auth_result)

    def _do_login(self):
        if not self._connect():
            return
        username = self.username_entry.get().strip()
        password = self.password_entry.get().strip()
        if not username or not password:
            self.login_status.config(text="Enter a username and password.")
            return
        self._pending_username = username
        self._send({"type": "login", "username": username, "password": password})
        self.after(100, self._poll_auth_result)

    def _poll_auth_result(self):
        try:
            msg = self.incoming_queue.get_nowait()
        except queue.Empty:
            self.after(100, self._poll_auth_result)
            return

        if msg.get("type") == "auth_result":
            if msg.get("success"):
                if hasattr(self, "_pending_username"):
                    self.username = self._pending_username
                    self._build_chat_screen()
                    self._join_room(self.current_room)
                else:
                    self.login_status.config(text="Registered! Now click Login.", fg="green")
            else:
                self.login_status.config(text=msg.get("message", "Failed."), fg="red")
        else:
            self.after(100, self._poll_auth_result)

    # ---------------- CHAT SCREEN ----------------
    def _build_chat_screen(self):
        for widget in self.winfo_children():
            widget.destroy()
        self.geometry("600x520")
        self.title(f"Chat App - {self.username}")

        top_bar = tk.Frame(self, pady=8)
        top_bar.pack(fill="x")
        tk.Label(top_bar, text=f"Room: ", font=("Segoe UI", 10, "bold")).pack(side="left", padx=(10, 0))
        self.room_label = tk.Label(top_bar, text=self.current_room, font=("Segoe UI", 10))
        self.room_label.pack(side="left")
        ttk.Button(top_bar, text="Switch/Create Room", command=self._prompt_room_change).pack(side="right", padx=10)

        self.messages_box = tk.Text(self, state="disabled", wrap="word", font=("Segoe UI", 10))
        self.messages_box.pack(expand=True, fill="both", padx=10, pady=5)

        bottom_bar = tk.Frame(self, pady=8)
        bottom_bar.pack(fill="x", padx=10)
        self.message_entry = ttk.Entry(bottom_bar, font=("Segoe UI", 11))
        self.message_entry.pack(side="left", expand=True, fill="x", padx=(0, 8))
        self.message_entry.bind("<Return>", lambda e: self._send_message())
        ttk.Button(bottom_bar, text="Send", command=self._send_message).pack(side="left")

        hint = tk.Label(self, text="Tip: use :smile: :heart: :fire: :tada: :thumbsup: etc. for emoji", fg="gray", font=("Segoe UI", 8))
        hint.pack(pady=(0, 5))

        self._poll_incoming()

    def _prompt_room_change(self):
        room = simpledialog.askstring("Switch / Create Room", "Enter room name:", parent=self)
        if room:
            self._join_room(room.strip())

    def _join_room(self, room: str):
        self.current_room = room
        self._send({"type": "join_room", "room": room})

    def _send_message(self):
        content = self.message_entry.get().strip()
        if not content:
            return
        content = render_emoji(content)
        self._send({"type": "message", "room": self.current_room, "content": content})
        self.message_entry.delete(0, tk.END)

    def _append_message(self, text: str):
        self.messages_box.config(state="normal")
        self.messages_box.insert(tk.END, text + "\n")
        self.messages_box.see(tk.END)
        self.messages_box.config(state="disabled")

    def _poll_incoming(self):
        try:
            while True:
                msg = self.incoming_queue.get_nowait()
                self._handle_incoming(msg)
        except queue.Empty:
            pass
        self.after(100, self._poll_incoming)

    def _handle_incoming(self, msg: dict):
        msg_type = msg.get("type")

        if msg_type == "room_joined":
            self.current_room = msg["room"]
            self.room_label.config(text=self.current_room)
            self.messages_box.config(state="normal")
            self.messages_box.delete("1.0", tk.END)
            self.messages_box.config(state="disabled")
            for entry in msg.get("history", []):
                self._append_message(f"[{entry['timestamp']}] {entry['username']}: {render_emoji(entry['content'])}")

        elif msg_type == "message":
            if msg["room"] == self.current_room:
                self._append_message(f"[{msg['timestamp']}] {msg['username']}: {render_emoji(msg['content'])}")
                if not self.window_focused and msg["username"] != self.username:
                    self._notify_new_message()

        elif msg_type == "system":
            if msg["room"] == self.current_room:
                self._append_message(f"* {msg['content']}")

        elif msg_type == "error":
            messagebox.showerror("Error", msg.get("message", "Unknown error."))

    # ---------------- NOTIFICATIONS ----------------
    def _on_focus_in(self, event):
        self.window_focused = True
        if self.username:
            self.title(f"Chat App - {self.username}")

    def _on_focus_out(self, event):
        self.window_focused = False

    def _notify_new_message(self):
        self.bell()
        self.title("New Message! - Chat App")


if __name__ == "__main__":
    app = ChatClient()
    app.mainloop()
