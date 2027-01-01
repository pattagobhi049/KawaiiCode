"""Real PTY-backed integrated terminal for PookieCode (Linux) and QProcess fallback (Windows)."""

import os
import re
import sys
from pathlib import Path
from PySide6.QtCore import QProcess, QSocketNotifier, Qt
from PySide6.QtGui import QTextCursor
from PySide6.QtWidgets import QHBoxLayout, QLabel, QLineEdit, QPlainTextEdit, QPushButton, QVBoxLayout, QWidget

if os.name == "posix":
    import fcntl
    import pty
    import signal
    import subprocess
    import termios

# Strip both CSI (\x1b[...) and OSC (\x1b]...\x07) terminal escape sequences
ANSI_ESCAPE_RE = re.compile(r"\x1B\][^\x07\x1B]*(?:\x07|\x1B\\)|\x1B(?:[@-Z\\-_]|\[[0-?]*[ -/]*[@-~])")


class IntegratedTerminal(QWidget):
    """Interactive terminal panel using a real PTY on Linux and QProcess on Windows."""

    def __init__(self, working_dir: str | None = None, parent=None):
        super().__init__(parent)
        self.working_dir = working_dir or str(Path.home())
        self._master_fd: int | None = None
        self._notifier: QSocketNotifier | None = None
        self._posix_proc = None
        self._win_proc: QProcess | None = None

        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 6, 8, 8)
        layout.setSpacing(6)

        header = QHBoxLayout()
        self.title_label = QLabel("✦ Terminal")
        self.title_label.setStyleSheet("font-weight: 700; font-size: 12px;")
        clear_btn = QPushButton("Clear")
        clear_btn.setFixedHeight(24)
        clear_btn.clicked.connect(self.clear_output)
        restart_btn = QPushButton("Restart")
        restart_btn.setFixedHeight(24)
        restart_btn.clicked.connect(self.restart_shell)
        header.addWidget(self.title_label)
        header.addStretch()
        header.addWidget(clear_btn)
        header.addWidget(restart_btn)
        layout.addLayout(header)

        self.output = QPlainTextEdit()
        self.output.setObjectName("TerminalOutput")
        self.output.setReadOnly(True)
        layout.addWidget(self.output)

        input_row = QHBoxLayout()
        self.prompt_lbl = QLabel("❯")
        self.prompt_lbl.setStyleSheet("font-weight: 700; font-size: 13px;")
        self.cmd_input = QLineEdit()
        self.cmd_input.setPlaceholderText("Type a command and press Enter...")
        self.cmd_input.returnPressed.connect(self._send_input)
        input_row.addWidget(self.prompt_lbl)
        input_row.addWidget(self.cmd_input)
        layout.addLayout(input_row)

        self.start_shell()

    def start_shell(self) -> None:
        self._stop_shell()
        if os.name == "posix":
            master_fd, slave_fd = pty.openpty()
            # Disable echo so commands aren't duplicated if we echo, or keep standard shell echo
            attrs = termios.tcgetattr(slave_fd)
            attrs[3] = attrs[3] & ~termios.ECHO
            termios.tcsetattr(slave_fd, termios.TCSANOW, attrs)

            shell = "/bin/bash" if Path("/bin/bash").exists() else os.environ.get("SHELL", "/bin/sh")
            env = os.environ.copy()
            env["TERM"] = "dumb"
            env["PS1"] = ""

            self._posix_proc = subprocess.Popen(
                [shell, "--norc", "--noprofile"],
                stdin=slave_fd,
                stdout=slave_fd,
                stderr=slave_fd,
                cwd=self.working_dir,
                env=env,
                start_new_session=True,
            )
            os.close(slave_fd)
            flags = fcntl.fcntl(master_fd, fcntl.F_GETFL)
            fcntl.fcntl(master_fd, fcntl.F_SETFL, flags | os.O_NONBLOCK)
            self._master_fd = master_fd
            self._notifier = QSocketNotifier(master_fd, QSocketNotifier.Type.Read, self)
            self._notifier.activated.connect(self._on_posix_read)
        else:
            self._win_proc = QProcess(self)
            self._win_proc.setProcessChannelMode(QProcess.ProcessChannelMode.MergedChannels)
            self._win_proc.readyReadStandardOutput.connect(self._on_win_read)
            self._win_proc.setWorkingDirectory(self.working_dir)
            self._win_proc.start("cmd.exe", ["/Q"])

        self._append_text(f"[KawaiiCode Terminal ready in {self.working_dir}]\n")

    def _stop_shell(self) -> None:
        if self._notifier:
            self._notifier.setEnabled(False)
            self._notifier.deleteLater()
            self._notifier = None
        if self._master_fd is not None:
            try:
                os.close(self._master_fd)
            except OSError:
                pass
            self._master_fd = None
        if self._posix_proc and self._posix_proc.poll() is None:
            try:
                os.killpg(os.getpgid(self._posix_proc.pid), signal.SIGKILL)
            except Exception:
                self._posix_proc.kill()
            self._posix_proc = None
        if self._win_proc and self._win_proc.state() != QProcess.ProcessState.NotRunning:
            self._win_proc.kill()
            self._win_proc.waitForFinished(500)
            self._win_proc = None

    def restart_shell(self) -> None:
        self.clear_output()
        self.start_shell()

    def set_working_dir(self, path: str) -> None:
        if Path(path).is_dir():
            self.working_dir = path
            self.run_command(f'cd "{path}"')

    def run_command(self, cmd: str) -> None:
        if os.name == "posix":
            if self._master_fd is None or (self._posix_proc and self._posix_proc.poll() is not None):
                self.start_shell()
            self._append_text(f"❯ {cmd}\n")
            os.write(self._master_fd, (cmd + "\n").encode("utf-8"))
        else:
            if not self._win_proc or self._win_proc.state() == QProcess.ProcessState.NotRunning:
                self.start_shell()
            self._append_text(f"❯ {cmd}\n")
            self._win_proc.write((cmd + "\n").encode("utf-8"))

    def _send_input(self) -> None:
        cmd = self.cmd_input.text()
        self.cmd_input.clear()
        if cmd.strip() == "clear":
            self.clear_output()
            return
        self.run_command(cmd)

    def _on_posix_read(self) -> None:
        if self._master_fd is None:
            return
        try:
            data = os.read(self._master_fd, 8192)
        except OSError:
            return
        if not data:
            return
        raw = data.decode("utf-8", errors="replace")
        clean = ANSI_ESCAPE_RE.sub("", raw).replace("\r\n", "\n").replace("\r", "")
        if clean:
            self._append_text(clean)

    def _on_win_read(self) -> None:
        if not self._win_proc:
            return
        raw = bytes(self._win_proc.readAllStandardOutput()).decode("utf-8", errors="replace")
        clean = ANSI_ESCAPE_RE.sub("", raw).replace("\r\n", "\n")
        self._append_text(clean)

    def _append_text(self, text: str) -> None:
        cursor = self.output.textCursor()
        cursor.movePosition(QTextCursor.MoveOperation.End)
        cursor.insertText(text)
        self.output.setTextCursor(cursor)
        self.output.ensureCursorVisible()

    def clear_output(self) -> None:
        self.output.clear()

    def closeEvent(self, event) -> None:
        self._stop_shell()
        super().closeEvent(event)
