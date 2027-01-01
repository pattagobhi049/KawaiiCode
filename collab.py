"""Online 'Cloud Friends' live collaborative coding via public HTTPS relay (ntfy.sh) — works anywhere, zero port-forwarding."""

import json
import random
import threading
import urllib.request
import uuid
from PySide6.QtCore import QObject, Signal


class CollabManager(QObject):
    """Real-time online collaboration using HTTPS SSE stream + POST (no LAN/port-forward needed)."""

    status_changed = Signal(str)
    peers_changed = Signal(list)
    remote_doc_received = Signal(str, str)   # (filename, content)
    chat_received = Signal(str, str)         # (sender, message)

    RELAY_BASE = "https://ntfy.sh"

    def __init__(self, parent=None):
        super().__init__(parent)
        self.client_id = uuid.uuid4().hex[:8]
        self.nickname = "Coder"
        self.room_code = ""
        self.is_connected = False
        self._stop_event = threading.Event()
        self._thread: threading.Thread | None = None
        self._peers: set[str] = set()
        self._current_doc_provider = None

    def set_doc_provider(self, fn) -> None:
        self._current_doc_provider = fn

    def create_online_room(self, nickname: str) -> str:
        code = f"kawaii-{random.randint(1000, 9999)}-{uuid.uuid4().hex[:4]}"
        self.join_online_room(code, nickname, is_host=True)
        return code

    def join_online_room(self, room_code: str, nickname: str, is_host: bool = False) -> None:
        self.stop()
        self.room_code = room_code.strip()
        self.nickname = nickname or ("Host" if is_host else "Friend")
        self._stop_event.clear()
        self._peers = {self.nickname}
        self.is_connected = True
        self.status_changed.emit(f"🟢 Online Room: {self.room_code}")
        self.peers_changed.emit(sorted(self._peers))

        self._thread = threading.Thread(target=self._listen_loop, daemon=True)
        self._thread.start()
        self._post({"type": "hello", "from": self.client_id, "name": self.nickname})

    def stop(self) -> None:
        self._stop_event.set()
        self.is_connected = False
        self.room_code = ""
        self._peers.clear()
        self.status_changed.emit("⚪ Offline")
        self.peers_changed.emit([])

    def _listen_loop(self) -> None:
        url = f"{self.RELAY_BASE}/{self.room_code}/json"
        while not self._stop_event.is_set():
            try:
                req = urllib.request.Request(url, headers={"User-Agent": "KawaiiCode/1.0"})
                with urllib.request.urlopen(req, timeout=60) as resp:
                    for raw_line in resp:
                        if self._stop_event.is_set():
                            break
                        line = raw_line.decode("utf-8", errors="ignore").strip()
                        if not line:
                            continue
                        outer = json.loads(line)
                        if outer.get("event") != "message":
                            continue
                        msg = json.loads(outer.get("message", "{}"))
                        if msg.get("from") == self.client_id:
                            continue
                        self._handle_msg(msg)
            except Exception:
                if not self._stop_event.is_set():
                    self._stop_event.wait(2.0)

    def _handle_msg(self, msg: dict) -> None:
        mtype = msg.get("type")
        name = msg.get("name", "Friend")
        if mtype == "hello":
            self._peers.add(name)
            self.peers_changed.emit(sorted(self._peers))
            if self._current_doc_provider:
                fname, text = self._current_doc_provider()
                self._post({"type": "sync", "from": self.client_id, "name": self.nickname, "file": fname, "text": text})
        elif mtype == "sync":
            self._peers.add(name)
            self.peers_changed.emit(sorted(self._peers))
            self.remote_doc_received.emit(msg.get("file", "shared.py"), msg.get("text", ""))
        elif mtype == "chat":
            self.chat_received.emit(name, msg.get("text", ""))

    def send_doc_update(self, filename: str, text: str) -> None:
        if self.is_connected:
            self._post({"type": "sync", "from": self.client_id, "name": self.nickname, "file": filename, "text": text})

    def send_chat(self, text: str) -> None:
        if not self.is_connected or not text.strip():
            return
        self.chat_received.emit(self.nickname, text.strip())
        self._post({"type": "chat", "from": self.client_id, "name": self.nickname, "text": text.strip()})

    def _post(self, payload: dict) -> None:
        if not self.room_code:
            return
        def _do():
            try:
                data = json.dumps(payload).encode("utf-8")
                req = urllib.request.Request(
                    f"{self.RELAY_BASE}/{self.room_code}",
                    data=data,
                    headers={"Content-Type": "application/json", "User-Agent": "KawaiiCode/1.0"},
                )
                urllib.request.urlopen(req, timeout=8).read()
            except Exception:
                pass
        threading.Thread(target=_do, daemon=True).start()
