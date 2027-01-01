"""Live collaborative coding ('Cloud Friends') using PySide6.QtNetwork (zero external deps)."""

import json
import socket
from PySide6.QtCore import QObject, Signal
from PySide6.QtNetwork import QHostAddress, QTcpServer, QTcpSocket


def get_local_ip() -> str:
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "127.0.0.1"


class CollabManager(QObject):
    """Lightweight newline-delimited JSON sync server/client for two+ coders on one page."""

    status_changed = Signal(str)
    peers_changed = Signal(list)
    remote_doc_received = Signal(str, str)   # (filename, content)
    chat_received = Signal(str, str)         # (sender, message)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.server: QTcpServer | None = None
        self.clients: dict[QTcpSocket, str] = {}
        self.client_sock: QTcpSocket | None = None
        self._buffers: dict[QTcpSocket, bytes] = {}
        self.nickname = "Coder"
        self.is_hosting = False
        self.is_connected = False
        self._current_doc_provider = None

    def set_doc_provider(self, fn) -> None:
        self._current_doc_provider = fn

    def start_host(self, port: int, nickname: str) -> tuple[bool, str]:
        self.stop()
        self.nickname = nickname or "Host"
        self.server = QTcpServer(self)
        if not self.server.listen(QHostAddress.SpecialAddress.Any, port):
            err = self.server.errorString()
            self.server = None
            return False, err

        self.server.newConnection.connect(self._on_new_client)
        self.is_hosting = True
        self.is_connected = True
        addr = f"{get_local_ip()}:{port}"
        self.status_changed.emit(f"🟢 Hosting at {addr}")
        self._emit_peers()
        return True, addr

    def join_host(self, host_port: str, nickname: str) -> tuple[bool, str]:
        self.stop()
        self.nickname = nickname or "Friend"
        if ":" in host_port:
            host, port_s = host_port.rsplit(":", 1)
            port = int(port_s.strip())
        else:
            host, port = host_port.strip(), 5566

        sock = QTcpSocket(self)
        sock.connected.connect(self._on_client_connected)
        sock.disconnected.connect(self._on_client_disconnected)
        sock.readyRead.connect(lambda s=sock: self._on_ready_read(s))
        sock.errorOccurred.connect(lambda _: self.status_changed.emit(f"🔴 {sock.errorString()}"))
        self.client_sock = sock
        self._buffers[sock] = b""
        sock.connectToHost(host.strip(), port)
        self.status_changed.emit(f"🟡 Connecting to {host}:{port}...")
        return True, f"{host}:{port}"

    def stop(self) -> None:
        if self.server:
            for c in list(self.clients.keys()):
                c.close()
            self.clients.clear()
            self.server.close()
            self.server = None
        if self.client_sock:
            self.client_sock.close()
            self.client_sock = None
        self._buffers.clear()
        self.is_hosting = False
        self.is_connected = False
        self.status_changed.emit("⚪ Offline")
        self.peers_changed.emit([])

    def _on_new_client(self) -> None:
        if not self.server:
            return
        while self.server.hasPendingConnections():
            sock = self.server.nextPendingConnection()
            self.clients[sock] = "Friend"
            self._buffers[sock] = b""
            sock.readyRead.connect(lambda s=sock: self._on_ready_read(s))
            sock.disconnected.connect(lambda s=sock: self._on_host_client_left(s))
            if self._current_doc_provider:
                fname, text = self._current_doc_provider()
                self._send_to(sock, {"type": "sync", "file": fname, "text": text})
            self._emit_peers()

    def _on_host_client_left(self, sock: QTcpSocket) -> None:
        self.clients.pop(sock, None)
        self._buffers.pop(sock, None)
        self._emit_peers()

    def _on_client_connected(self) -> None:
        self.is_connected = True
        self.status_changed.emit("🟢 Connected to Friend")
        if self.client_sock:
            self._send_to(self.client_sock, {"type": "hello", "name": self.nickname})

    def _on_client_disconnected(self) -> None:
        self.is_connected = False
        self.status_changed.emit("⚪ Disconnected")
        self.peers_changed.emit([])

    def _on_ready_read(self, sock: QTcpSocket) -> None:
        buf = self._buffers.get(sock, b"") + bytes(sock.readAll())
        while b"\n" in buf:
            line, buf = buf.split(b"\n", 1)
            if not line.strip():
                continue
            try:
                msg = json.loads(line.decode("utf-8"))
                self._handle_msg(sock, msg)
            except Exception:
                continue
        self._buffers[sock] = buf

    def _handle_msg(self, sock: QTcpSocket, msg: dict) -> None:
        mtype = msg.get("type")
        if mtype == "hello" and self.is_hosting:
            self.clients[sock] = msg.get("name", "Friend")
            self._emit_peers()
            self._broadcast({"type": "peers", "peers": self._peer_names()}, exclude=None)
        elif mtype == "peers":
            self.peers_changed.emit(msg.get("peers", []))
        elif mtype == "sync":
            self.remote_doc_received.emit(msg.get("file", "shared.py"), msg.get("text", ""))
            if self.is_hosting:
                self._broadcast(msg, exclude=sock)
        elif mtype == "chat":
            self.chat_received.emit(msg.get("name", "Friend"), msg.get("text", ""))
            if self.is_hosting:
                self._broadcast(msg, exclude=sock)

    def send_doc_update(self, filename: str, text: str) -> None:
        if not self.is_connected:
            return
        msg = {"type": "sync", "file": filename, "text": text}
        if self.is_hosting:
            self._broadcast(msg)
        elif self.client_sock:
            self._send_to(self.client_sock, msg)

    def send_chat(self, text: str) -> None:
        if not self.is_connected or not text.strip():
            return
        msg = {"type": "chat", "name": self.nickname, "text": text.strip()}
        self.chat_received.emit(self.nickname, text.strip())
        if self.is_hosting:
            self._broadcast(msg)
        elif self.client_sock:
            self._send_to(self.client_sock, msg)

    def _peer_names(self) -> list[str]:
        return [f"{self.nickname} (Host)"] + list(self.clients.values())

    def _emit_peers(self) -> None:
        names = self._peer_names() if self.is_hosting else []
        self.peers_changed.emit(names)

    def _broadcast(self, msg: dict, exclude: QTcpSocket | None = None) -> None:
        for c in list(self.clients.keys()):
            if c is not exclude:
                self._send_to(c, msg)

    def _send_to(self, sock: QTcpSocket, msg: dict) -> None:
        if sock.state() == QTcpSocket.SocketState.ConnectedState:
            data = (json.dumps(msg) + "\n").encode("utf-8")
            sock.write(data)
