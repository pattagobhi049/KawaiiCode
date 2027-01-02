"""KawaiiCode — Marrow-inspired minimalist personal IDE with full anime character themes."""

import json
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path

from PySide6.QtCore import QDir, QSize, QTimer, Qt
from PySide6.QtGui import QColor, QKeySequence, QPainter, QPainterPath, QPixmap, QShortcut, QTextCursor
from PySide6.QtWidgets import (
    QApplication,
    QComboBox,
    QDialog,
    QFileDialog,
    QFileSystemModel,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QMainWindow,
    QMenu,
    QMessageBox,
    QPushButton,
    QSplitter,
    QStackedWidget,
    QTabWidget,
    QTreeView,
    QVBoxLayout,
    QWidget,
)

from collab import CollabManager
from editor import CodeEditor
from icons import make_icon
from minimap import CodeMinimap
from terminal import IntegratedTerminal
from themes import THEMES, CharacterTheme, build_qss

CONFIG_PATH = Path.home() / ".config" / "kawaii-code" / "settings.json"

PY_CMD = "python" if sys.platform.startswith("win") else "python3"
RUNNERS: dict[str, str] = {
    ".py": f'{PY_CMD} "{{file}}"',
    ".sh": 'bash "{file}"',
    ".zsh": 'zsh "{file}"',
    ".js": 'node "{file}"',
    ".ts": 'npx ts-node "{file}"',
    ".go": 'go run "{file}"',
    ".c": 'gcc "{file}" -o /tmp/kawaii_out && /tmp/kawaii_out; rm -f /tmp/kawaii_out',
    ".cpp": 'g++ "{file}" -o /tmp/kawaii_out && /tmp/kawaii_out; rm -f /tmp/kawaii_out',
    ".rs": 'rustc "{file}" -o /tmp/kawaii_out && /tmp/kawaii_out; rm -f /tmp/kawaii_out',
}


def rounded_pixmap(path: Path, width: int, height: int, radius: int = 12) -> QPixmap:
    src = QPixmap(str(path))
    if src.isNull():
        return QPixmap()
    scaled = src.scaled(
        width, height,
        Qt.AspectRatioMode.KeepAspectRatioByExpanding,
        Qt.TransformationMode.SmoothTransformation,
    )
    x = max(0, (scaled.width() - width) // 2)
    y = max(0, (scaled.height() - height) // 5)
    cropped = scaled.copy(x, y, width, height)

    out = QPixmap(width, height)
    out.fill(Qt.GlobalColor.transparent)
    painter = QPainter(out)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    clip = QPainterPath()
    clip.addRoundedRect(0, 0, width, height, radius, radius)
    painter.setClipPath(clip)
    painter.drawPixmap(0, 0, cropped)
    painter.end()
    return out


class WallpaperCanvas(QWidget):
    """Paints the active character wallpaper behind translucent panels."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._wallpaper = QPixmap()
        self._tint = QColor("#17120e")

    def set_wallpaper(self, path: Path, tint_hex: str) -> None:
        self._wallpaper = QPixmap(str(path))
        self._tint = QColor(tint_hex)
        self.update()

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        painter.fillRect(self.rect(), self._tint)
        if not self._wallpaper.isNull():
            scaled = self._wallpaper.scaled(
                self.size(),
                Qt.AspectRatioMode.KeepAspectRatioByExpanding,
                Qt.TransformationMode.SmoothTransformation,
            )
            x = (self.width() - scaled.width()) // 2
            y = (self.height() - scaled.height()) // 2
            painter.drawPixmap(x, y, scaled)
            overlay = QColor(self._tint)
            overlay.setAlpha(95)
            painter.fillRect(self.rect(), overlay)
        painter.end()


class QuickPalette(QDialog):
    """Marrow-style Ctrl+P quick file jump dialog."""

    def __init__(self, workspace: str, on_open_file, parent=None):
        super().__init__(parent)
        self.setWindowFlags(Qt.WindowType.Popup | Qt.WindowType.FramelessWindowHint)
        self.resize(540, 340)
        self.on_open_file = on_open_file

        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(6)

        self.search = QLineEdit()
        self.search.setPlaceholderText("Type file name to jump... (Esc to close)")
        self.search.textChanged.connect(self._filter)
        layout.addWidget(self.search)

        self.results = QListWidget()
        self.results.itemActivated.connect(self._activate)
        layout.addWidget(self.results)

        self._files: list[Path] = []
        root = Path(workspace)
        for p in root.rglob("*"):
            if p.is_file() and ".git" not in p.parts and ".kawaii_snapshots" not in p.parts:
                self._files.append(p)
                if len(self._files) >= 600:
                    break
        self._filter("")
        self.search.setFocus()

    def _filter(self, text: str) -> None:
        self.results.clear()
        q = text.lower().strip()
        for p in self._files:
            s = str(p)
            if not q or q in s.lower():
                item = QListWidgetItem(f"{p.name}   —   {p.parent}")
                item.setData(Qt.ItemDataRole.UserRole, s)
                self.results.addItem(item)
                if self.results.count() >= 50:
                    break
        if self.results.count() > 0:
            self.results.setCurrentRow(0)

    def _activate(self, item: QListWidgetItem) -> None:
        path = item.data(Qt.ItemDataRole.UserRole)
        self.close()
        if path:
            self.on_open_file(path)

    def keyPressEvent(self, event) -> None:
        if event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter) and self.results.currentItem():
            self._activate(self.results.currentItem())
            return
        if event.key() == Qt.Key.Key_Down:
            self.results.setCurrentRow(min(self.results.count() - 1, self.results.currentRow() + 1))
            return
        if event.key() == Qt.Key.Key_Up:
            self.results.setCurrentRow(max(0, self.results.currentRow() - 1))
            return
        super().keyPressEvent(event)


class EditorTabPage(QWidget):
    """Wraps CodeEditor + CodeMinimap side-by-side like Marrow/VS Code."""

    def __init__(self, theme: CharacterTheme, file_path: str | None = None, parent=None):
        super().__init__(parent)
        self.editor = CodeEditor(theme, file_path)
        self.minimap = CodeMinimap(self.editor)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        layout.addWidget(self.editor, stretch=1)
        layout.addWidget(self.minimap)

    def set_theme(self, theme: CharacterTheme) -> None:
        self.editor.set_theme(theme)
        self.minimap.set_colors(theme.accent, theme.text_primary)


class PookieCodeWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("♡ KawaiiCode")
        self.resize(1380, 860)

        self._settings = self._load_settings()
        theme_id = self._settings.get("theme", "reze")
        if theme_id not in THEMES:
            theme_id = "reze"
        self.theme: CharacterTheme = THEMES[theme_id]
        self._quote_idx = 0
        self._applying_remote = False
        self.collab = CollabManager(self)
        self.collab.set_doc_provider(self._get_current_doc_tuple)
        self.collab.status_changed.connect(self._on_collab_status)
        self.collab.peers_changed.connect(self._on_collab_peers)
        self.collab.remote_doc_received.connect(self._on_remote_doc)
        self.collab.chat_received.connect(self._on_collab_chat)
        self._sync_timer = QTimer(self)
        self._sync_timer.setSingleShot(True)
        self._sync_timer.setInterval(80)
        self._sync_timer.timeout.connect(self._push_collab_doc)
        self.workspace_dir = self._settings.get("workspace", str(Path.home()))
        if not Path(self.workspace_dir).is_dir():
            self.workspace_dir = str(Path.home())

        self._build_ui()
        self._bind_shortcuts()
        self.apply_theme(self.theme.id)
        self.new_tab()

    def _load_settings(self) -> dict:
        try:
            if CONFIG_PATH.exists():
                return json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
        except Exception:
            pass
        return {}

    def _save_settings(self) -> None:
        try:
            CONFIG_PATH.parent.mkdir(parents=True, exist_ok=True)
            self._settings["theme"] = self.theme.id
            self._settings["workspace"] = self.workspace_dir
            CONFIG_PATH.write_text(json.dumps(self._settings, indent=2), encoding="utf-8")
        except Exception:
            pass

    def _build_ui(self) -> None:
        self.canvas = WallpaperCanvas()
        self.setCentralWidget(self.canvas)

        root = QVBoxLayout(self.canvas)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # 1. Marrow-style Minimal Top Bar (Menus | Centered Search Pill | Run & Theme)
        top_bar = QWidget()
        top_bar.setObjectName("TopBar")
        top_bar.setFixedHeight(38)
        tl = QHBoxLayout(top_bar)
        tl.setContentsMargins(10, 4, 10, 4)
        tl.setSpacing(4)

        self.app_title = QLabel("♡ KawaiiCode")
        self.app_title.setObjectName("AppTitle")
        tl.addWidget(self.app_title)

        file_btn = QPushButton("File")
        file_btn.setObjectName("MenuBtn")
        file_menu = QMenu(file_btn)
        file_menu.addAction("New File (Ctrl+N)", self.new_tab)
        file_menu.addAction("Open File... (Ctrl+O)", self.open_file_dialog)
        file_menu.addAction("Open Folder...", self.open_folder)
        file_menu.addSeparator()
        file_menu.addAction("Save (Ctrl+S)", self.save_current)
        file_menu.addAction("Close Tab (Ctrl+W)", lambda: self.close_tab(self.tabs.currentIndex()))
        file_btn.setMenu(file_menu)
        tl.addWidget(file_btn)

        edit_btn = QPushButton("Edit")
        edit_btn.setObjectName("MenuBtn")
        edit_menu = QMenu(edit_btn)
        edit_menu.addAction("Find (Ctrl+F)", self.toggle_find_bar)
        edit_menu.addAction("Search in Files", lambda: self.switch_sidebar(1))
        edit_btn.setMenu(edit_menu)
        tl.addWidget(edit_btn)

        view_btn = QPushButton("View")
        view_btn.setObjectName("MenuBtn")
        view_menu = QMenu(view_btn)
        view_menu.addAction("Toggle Sidebar (Ctrl+B)", self.toggle_sidebar)
        view_menu.addAction("Toggle Terminal (Ctrl+`)", self.toggle_terminal)
        view_btn.setMenu(view_menu)
        tl.addWidget(view_btn)

        run_menu_btn = QPushButton("Run")
        run_menu_btn.setObjectName("MenuBtn")
        run_menu_btn.clicked.connect(self.run_current_file)
        tl.addWidget(run_menu_btn)

        term_menu_btn = QPushButton("Terminal")
        term_menu_btn.setObjectName("MenuBtn")
        term_menu_btn.clicked.connect(self.toggle_terminal)
        tl.addWidget(term_menu_btn)

        tl.addStretch()

        self.search_pill = QPushButton(" Search files...   Ctrl+P")
        self.search_pill.setObjectName("SearchPill")
        self.search_pill.setIconSize(QSize(14, 14))
        self.search_pill.clicked.connect(self.open_quick_palette)
        tl.addWidget(self.search_pill)

        tl.addStretch()

        self.run_btn = QPushButton(" Run (F5)")
        self.run_btn.setObjectName("RunBtn")
        self.run_btn.setIconSize(QSize(13, 13))
        self.run_btn.clicked.connect(self.run_current_file)
        tl.addWidget(self.run_btn)

        self.theme_combo = QComboBox()
        for tid, t in THEMES.items():
            self.theme_combo.addItem(t.display_name, tid)
        idx = self.theme_combo.findData(self.theme.id)
        if idx >= 0:
            self.theme_combo.setCurrentIndex(idx)
        self.theme_combo.currentIndexChanged.connect(self._on_theme_selected)
        tl.addWidget(self.theme_combo)

        root.addWidget(top_bar)

        # 2. Middle Area: Activity Bar | Side Panel | Editor + Terminal
        body = QWidget()
        body_layout = QHBoxLayout(body)
        body_layout.setContentsMargins(0, 0, 0, 0)
        body_layout.setSpacing(0)

        # Activity Bar (44px)
        act_bar = QWidget()
        act_bar.setObjectName("ActivityBar")
        act_bar.setFixedWidth(44)
        ab_layout = QVBoxLayout(act_bar)
        ab_layout.setContentsMargins(0, 6, 0, 6)
        ab_layout.setSpacing(2)

        self.act_buttons: list[QPushButton] = []
        self._act_icon_names = ("files", "search", "git", "backups", "friends", "theme")
        for idx, (icon_name, tip) in enumerate((
            ("files", "Explorer"),
            ("search", "Search in Files"),
            ("git", "Git Source Control"),
            ("backups", "Snapshots / Backups"),
            ("friends", "Cloud Friends (Live Coding)"),
            ("theme", "Pookie Character Theme"),
        )):
            b = QPushButton()
            b.setObjectName("ActivityBtn")
            b.setIconSize(QSize(20, 20))
            b.setToolTip(tip)
            b.setProperty("active", idx == 0)
            b.clicked.connect(lambda _, i=idx: self.switch_sidebar(i))
            ab_layout.addWidget(b)
            self.act_buttons.append(b)
        ab_layout.addStretch()
        body_layout.addWidget(act_bar)

        # Main Splitter
        main_split = QSplitter(Qt.Orientation.Horizontal)
        main_split.setChildrenCollapsible(False)

        # Left Side Panel (Stacked views)
        self.sidebar = QWidget()
        self.sidebar.setObjectName("SidebarPanel")
        self.sidebar.setMinimumWidth(220)
        self.sidebar.setMaximumWidth(360)
        sb_outer = QVBoxLayout(self.sidebar)
        sb_outer.setContentsMargins(0, 0, 0, 0)
        sb_outer.setSpacing(0)

        self.side_stack = QStackedWidget()
        self.side_stack.addWidget(self._build_explorer_panel())
        self.side_stack.addWidget(self._build_search_panel())
        self.side_stack.addWidget(self._build_git_panel())
        self.side_stack.addWidget(self._build_snapshots_panel())
        self.side_stack.addWidget(self._build_collab_panel())
        self.side_stack.addWidget(self._build_theme_panel())
        sb_outer.addWidget(self.side_stack)

        main_split.addWidget(self.sidebar)

        # Right Splitter (Editor + Terminal)
        right_split = QSplitter(Qt.Orientation.Vertical)
        right_split.setChildrenCollapsible(False)

        editor_panel = QWidget()
        editor_panel.setObjectName("EditorPanel")
        ep_layout = QVBoxLayout(editor_panel)
        ep_layout.setContentsMargins(0, 0, 0, 0)
        ep_layout.setSpacing(0)

        self.tabs = QTabWidget()
        self.tabs.setTabsClosable(True)
        self.tabs.setMovable(True)
        self.tabs.tabCloseRequested.connect(self.close_tab)
        self.tabs.currentChanged.connect(self._on_tab_changed)
        ep_layout.addWidget(self.tabs, stretch=1)

        # Breadcrumb Bar
        self.breadcrumb = QLabel("untitled.py")
        self.breadcrumb.setObjectName("BreadcrumbBar")
        ep_layout.insertWidget(1, self.breadcrumb)

        # Find Bar (hidden by default)
        self.find_bar = QWidget()
        fb_layout = QHBoxLayout(self.find_bar)
        fb_layout.setContentsMargins(8, 4, 8, 4)
        fb_layout.setSpacing(6)
        self.find_input = QLineEdit()
        self.find_input.setPlaceholderText("Find in current file...")
        self.find_input.returnPressed.connect(self.find_next)
        find_next_btn = QPushButton("Next")
        find_next_btn.clicked.connect(self.find_next)
        self.find_close_btn = QPushButton()
        self.find_close_btn.setFixedSize(28, 26)
        self.find_close_btn.setIconSize(QSize(14, 14))
        self.find_close_btn.setStyleSheet("padding: 0px;")
        self.find_close_btn.setToolTip("Close Find Bar")
        self.find_close_btn.clicked.connect(lambda: self.find_bar.hide())
        fb_layout.addWidget(self.find_input)
        fb_layout.addWidget(find_next_btn)
        fb_layout.addWidget(self.find_close_btn)
        self.find_bar.hide()
        ep_layout.insertWidget(2, self.find_bar)

        right_split.addWidget(editor_panel)

        self.terminal_panel = QWidget()
        self.terminal_panel.setObjectName("TerminalPanel")
        tp_layout = QVBoxLayout(self.terminal_panel)
        tp_layout.setContentsMargins(0, 0, 0, 0)
        self.terminal = IntegratedTerminal(self.workspace_dir)
        tp_layout.addWidget(self.terminal)
        right_split.addWidget(self.terminal_panel)

        right_split.setSizes([580, 200])
        main_split.addWidget(right_split)
        main_split.setSizes([255, 1080])

        body_layout.addWidget(main_split, stretch=1)
        root.addWidget(body, stretch=1)

        # 3. Slim Status Bar
        status_bar = QWidget()
        status_bar.setObjectName("StatusBar")
        status_bar.setFixedHeight(24)
        st_layout = QHBoxLayout(status_bar)
        st_layout.setContentsMargins(10, 0, 10, 0)
        self.status_left = QLabel()
        self.status_right = QLabel("Ln 1, Col 1  |  Spaces: 4  |  UTF-8")
        st_layout.addWidget(self.status_left)
        st_layout.addStretch()
        st_layout.addWidget(self.status_right)
        root.addWidget(status_bar)

    def _build_explorer_panel(self) -> QWidget:
        w = QWidget()
        l = QVBoxLayout(w)
        l.setContentsMargins(6, 4, 6, 6)
        l.setSpacing(4)
        hdr = QHBoxLayout()
        lbl = QLabel("EXPLORER")
        lbl.setObjectName("SidebarHeader")
        self.open_folder_btn = QPushButton()
        self.open_folder_btn.setFixedSize(26, 24)
        self.open_folder_btn.setIconSize(QSize(15, 15))
        self.open_folder_btn.setStyleSheet("padding: 0px;")
        self.open_folder_btn.setToolTip("Open Folder")
        self.open_folder_btn.clicked.connect(self.open_folder)
        hdr.addWidget(lbl)
        hdr.addStretch()
        hdr.addWidget(self.open_folder_btn)
        l.addLayout(hdr)

        self.fs_model = QFileSystemModel()
        self.fs_model.setFilter(QDir.Filter.AllEntries | QDir.Filter.NoDotAndDotDot)
        self.fs_model.setRootPath(self.workspace_dir)

        self.tree = QTreeView()
        self.tree.setModel(self.fs_model)
        self.tree.setRootIndex(self.fs_model.index(self.workspace_dir))
        for col in (1, 2, 3):
            self.tree.hideColumn(col)
        self.tree.setHeaderHidden(True)
        self.tree.doubleClicked.connect(self._on_tree_double_click)
        l.addWidget(self.tree)
        return w

    def _build_search_panel(self) -> QWidget:
        w = QWidget()
        l = QVBoxLayout(w)
        l.setContentsMargins(8, 4, 8, 8)
        l.setSpacing(6)
        lbl = QLabel("SEARCH IN FILES")
        lbl.setObjectName("SidebarHeader")
        l.addWidget(lbl)

        self.global_search_input = QLineEdit()
        self.global_search_input.setPlaceholderText("Search text across workspace...")
        self.global_search_input.returnPressed.connect(self._run_global_search)
        l.addWidget(self.global_search_input)

        self.search_results = QListWidget()
        self.search_results.itemActivated.connect(self._open_search_hit)
        l.addWidget(self.search_results)
        return w

    def _build_git_panel(self) -> QWidget:
        w = QWidget()
        l = QVBoxLayout(w)
        l.setContentsMargins(8, 4, 8, 8)
        l.setSpacing(6)
        hdr = QHBoxLayout()
        lbl = QLabel("SOURCE CONTROL")
        lbl.setObjectName("SidebarHeader")
        self.ref_btn = QPushButton()
        self.ref_btn.setFixedSize(26, 24)
        self.ref_btn.setIconSize(QSize(14, 14))
        self.ref_btn.setStyleSheet("padding: 0px;")
        self.ref_btn.setToolTip("Refresh Git Status")
        self.ref_btn.clicked.connect(self._refresh_git)
        hdr.addWidget(lbl)
        hdr.addStretch()
        hdr.addWidget(self.ref_btn)
        l.addLayout(hdr)

        self.git_msg = QLineEdit()
        self.git_msg.setPlaceholderText("Commit message...")
        l.addWidget(self.git_msg)

        self.commit_btn = QPushButton(" Stage & Commit")
        self.commit_btn.setIconSize(QSize(14, 14))
        self.commit_btn.clicked.connect(self._git_commit)
        l.addWidget(self.commit_btn)

        self.git_list = QListWidget()
        l.addWidget(self.git_list)
        return w

    def _build_snapshots_panel(self) -> QWidget:
        w = QWidget()
        l = QVBoxLayout(w)
        l.setContentsMargins(8, 4, 8, 8)
        l.setSpacing(6)
        lbl = QLabel("BACKUPS / SNAPSHOTS")
        lbl.setObjectName("SidebarHeader")
        l.addWidget(lbl)

        self.snap_btn = QPushButton(" Create snapshot now")
        self.snap_btn.setIconSize(QSize(15, 15))
        self.snap_btn.clicked.connect(self._create_snapshot)
        l.addWidget(self.snap_btn)

        info = QLabel("Snapshots are saved locally in .kawaii_snapshots/ inside your workspace.")
        info.setWordWrap(True)
        info.setStyleSheet("font-size: 11px;")
        l.addWidget(info)

        self.snapshot_list = QListWidget()
        self.snapshot_list.itemActivated.connect(self._restore_snapshot)
        l.addWidget(self.snapshot_list)
        return w

    def _build_theme_panel(self) -> QWidget:
        w = QWidget()
        l = QVBoxLayout(w)
        l.setContentsMargins(8, 4, 8, 8)
        l.setSpacing(8)
        lbl = QLabel("CHARACTER THEME")
        lbl.setObjectName("SidebarHeader")
        l.addWidget(lbl)

        char_card = QWidget()
        char_card.setObjectName("CharacterCard")
        cc_layout = QVBoxLayout(char_card)
        cc_layout.setContentsMargins(10, 10, 10, 10)
        cc_layout.setSpacing(6)

        self.portrait_lbl = QLabel()
        self.portrait_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        cc_layout.addWidget(self.portrait_lbl)

        badge_row = QHBoxLayout()
        self.char_badge = QLabel()
        self.char_badge.setObjectName("CharBadge")
        self.next_quote_btn = QPushButton()
        self.next_quote_btn.setFixedSize(28, 24)
        self.next_quote_btn.setIconSize(QSize(14, 14))
        self.next_quote_btn.setStyleSheet("padding: 0px;")
        self.next_quote_btn.setToolTip("Next character quote")
        self.next_quote_btn.clicked.connect(self.cycle_quote)
        badge_row.addWidget(self.char_badge)
        badge_row.addStretch()
        badge_row.addWidget(self.next_quote_btn)
        cc_layout.addLayout(badge_row)

        self.char_quote = QLabel()
        self.char_quote.setObjectName("CharQuote")
        self.char_quote.setWordWrap(True)
        cc_layout.addWidget(self.char_quote)

        l.addWidget(char_card)
        l.addStretch()
        return w

    def _build_collab_panel(self) -> QWidget:
        w = QWidget()
        l = QVBoxLayout(w)
        l.setContentsMargins(8, 4, 8, 8)
        l.setSpacing(6)
        lbl = QLabel("CLOUD FRIENDS")
        lbl.setObjectName("SidebarHeader")
        l.addWidget(lbl)

        self.collab_status = QLabel("⚪ Offline")
        self.collab_status.setStyleSheet("font-size: 11px; font-weight: 700;")
        self.collab_status.setWordWrap(True)
        l.addWidget(self.collab_status)

        self.collab_name = QLineEdit("Coder")
        self.collab_name.setPlaceholderText("Your nickname...")
        l.addWidget(self.collab_name)

        host_btn = QPushButton("Create Online Room")
        host_btn.clicked.connect(self._host_collab)
        l.addWidget(host_btn)

        join_row = QHBoxLayout()
        self.collab_addr = QLineEdit()
        self.collab_addr.setPlaceholderText("Paste Room Code (e.g. kawaii-1234-abcd)")
        join_btn = QPushButton("Join")
        join_btn.clicked.connect(self._join_collab)
        join_row.addWidget(self.collab_addr, stretch=1)
        join_row.addWidget(join_btn)
        l.addLayout(join_row)

        stop_btn = QPushButton("Disconnect")
        stop_btn.clicked.connect(self.collab.stop)
        l.addWidget(stop_btn)

        self.collab_peers = QListWidget()
        self.collab_peers.setMaximumHeight(75)
        l.addWidget(self.collab_peers)

        self.collab_chat = QListWidget()
        l.addWidget(self.collab_chat, stretch=1)

        chat_row = QHBoxLayout()
        self.collab_chat_in = QLineEdit()
        self.collab_chat_in.setPlaceholderText("Chat with friend...")
        self.collab_chat_in.returnPressed.connect(self._send_collab_chat)
        chat_row.addWidget(self.collab_chat_in)
        l.addLayout(chat_row)
        return w

    def _get_current_doc_tuple(self) -> tuple[str, str]:
        ed = self.current_editor()
        if not ed:
            return ("untitled.py", "")
        name = Path(ed.file_path).name if ed.file_path else "untitled.py"
        return (name, ed.toPlainText())

    def _host_collab(self) -> None:
        code = self.collab.create_online_room(self.collab_name.text().strip())
        self.collab_addr.setText(code)
        QApplication.clipboard().setText(code)

    def _join_collab(self) -> None:
        code = self.collab_addr.text().strip()
        if code:
            self.collab.join_online_room(code, self.collab_name.text().strip())

    def _on_collab_status(self, msg: str) -> None:
        self.collab_status.setText(msg)

    def _on_collab_peers(self, peers: list) -> None:
        self.collab_peers.clear()
        for p in peers:
            self.collab_peers.addItem(f"● {p}")

    def _on_remote_doc(self, filename: str, text: str) -> None:
        ed = self.current_editor()
        if not ed or ed.toPlainText() == text:
            return
        self._applying_remote = True
        pos = ed.textCursor().position()
        ed.setPlainText(text)
        c = ed.textCursor()
        c.setPosition(min(pos, len(text)))
        ed.setTextCursor(c)
        self._applying_remote = False

    def _push_collab_doc(self) -> None:
        if self.collab.is_connected and not self._applying_remote:
            name, text = self._get_current_doc_tuple()
            self.collab.send_doc_update(name, text)

    def _send_collab_chat(self) -> None:
        txt = self.collab_chat_in.text().strip()
        if txt:
            self.collab_chat_in.clear()
            self.collab.send_chat(txt)

    def _on_collab_chat(self, sender: str, text: str) -> None:
        self.collab_chat.addItem(f"{sender}: {text}")
        self.collab_chat.scrollToBottom()

    def switch_sidebar(self, index: int) -> None:
        if not self.sidebar.isVisible():
            self.sidebar.show()
        elif self.side_stack.currentIndex() == index:
            self.sidebar.hide()
            return

        self.side_stack.setCurrentIndex(index)
        for i, btn in enumerate(self.act_buttons):
            btn.setProperty("active", i == index)
            btn.style().unpolish(btn)
            btn.style().polish(btn)
        self._refresh_icons()

        if index == 2:
            self._refresh_git()
        elif index == 3:
            self._refresh_snapshots()

    def _run_global_search(self) -> None:
        q = self.global_search_input.text().strip()
        self.search_results.clear()
        if not q:
            return
        root = Path(self.workspace_dir)
        for p in root.rglob("*"):
            if not p.is_file() or ".git" in p.parts or ".kawaii_snapshots" in p.parts:
                continue
            if p.stat().st_size > 512_000:
                continue
            try:
                for lineno, line in enumerate(p.read_text(encoding="utf-8", errors="ignore").splitlines(), 1):
                    if q.lower() in line.lower():
                        item = QListWidgetItem(f"{p.name}:{lineno}  {line.strip()[:60]}")
                        item.setData(Qt.ItemDataRole.UserRole, (str(p), lineno))
                        self.search_results.addItem(item)
                        if self.search_results.count() >= 100:
                            return
            except Exception:
                continue

    def _open_search_hit(self, item: QListWidgetItem) -> None:
        path, lineno = item.data(Qt.ItemDataRole.UserRole)
        self.open_file(path)
        ed = self.current_editor()
        if ed:
            cursor = QTextCursor(ed.document().findBlockByLineNumber(lineno - 1))
            ed.setTextCursor(cursor)
            ed.centerCursor()

    def _refresh_git(self) -> None:
        self.git_list.clear()
        try:
            res = subprocess.run(
                ["git", "status", "--short"],
                cwd=self.workspace_dir, capture_output=True, text=True, timeout=3,
            )
            lines = [ln for ln in res.stdout.splitlines() if ln.strip()]
            if not lines:
                self.git_list.addItem("Clean working tree (or not a git repo)")
            else:
                for ln in lines:
                    self.git_list.addItem(ln)
        except Exception as exc:
            self.git_list.addItem(f"Git unavailable: {exc}")

    def _git_commit(self) -> None:
        msg = self.git_msg.text().strip()
        if not msg:
            return
        try:
            subprocess.run(["git", "add", "-A"], cwd=self.workspace_dir, check=True, timeout=5)
            subprocess.run(["git", "commit", "-m", msg], cwd=self.workspace_dir, check=True, timeout=5)
            self.git_msg.clear()
            self._refresh_git()
        except Exception as exc:
            QMessageBox.warning(self, "Git Commit", str(exc))

    def _snapshots_dir(self) -> Path:
        return Path(self.workspace_dir) / ".kawaii_snapshots"

    def _create_snapshot(self) -> None:
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        dest = self._snapshots_dir() / stamp
        dest.mkdir(parents=True, exist_ok=True)
        root = Path(self.workspace_dir)
        for p in root.iterdir():
            if p.name in (".git", ".kawaii_snapshots"):
                continue
            target = dest / p.name
            if p.is_dir():
                shutil.copytree(p, target, dirs_exist_ok=True)
            elif p.is_file():
                shutil.copy2(p, target)
        self._refresh_snapshots()

    def _refresh_snapshots(self) -> None:
        self.snapshot_list.clear()
        sdir = self._snapshots_dir()
        if not sdir.exists():
            return
        for d in sorted(sdir.iterdir(), reverse=True):
            if d.is_dir():
                item = QListWidgetItem(f"{d.name}  (double-click to restore)")
                item.setIcon(make_icon("backups", self.theme.accent, 14))
                item.setData(Qt.ItemDataRole.UserRole, str(d))
                self.snapshot_list.addItem(item)

    def _restore_snapshot(self, item: QListWidgetItem) -> None:
        snap = Path(item.data(Qt.ItemDataRole.UserRole))
        reply = QMessageBox.question(
            self, "Restore Snapshot",
            f"Restore files from {snap.name} into {self.workspace_dir}?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )
        if reply == QMessageBox.StandardButton.Yes:
            for p in snap.iterdir():
                target = Path(self.workspace_dir) / p.name
                if p.is_dir():
                    shutil.copytree(p, target, dirs_exist_ok=True)
                else:
                    shutil.copy2(p, target)

    def _bind_shortcuts(self) -> None:
        QShortcut(QKeySequence("Ctrl+N"), self, self.new_tab)
        QShortcut(QKeySequence("Ctrl+O"), self, self.open_file_dialog)
        QShortcut(QKeySequence("Ctrl+S"), self, self.save_current)
        QShortcut(QKeySequence("Ctrl+W"), self, lambda: self.close_tab(self.tabs.currentIndex()))
        QShortcut(QKeySequence("Ctrl+F"), self, self.toggle_find_bar)
        QShortcut(QKeySequence("Ctrl+P"), self, self.open_quick_palette)
        QShortcut(QKeySequence("Ctrl+K"), self, self.open_quick_palette)
        QShortcut(QKeySequence("Ctrl+B"), self, self.toggle_sidebar)
        QShortcut(QKeySequence("Ctrl+`"), self, self.toggle_terminal)
        QShortcut(QKeySequence("F5"), self, self.run_current_file)

    def _on_theme_selected(self) -> None:
        tid = self.theme_combo.currentData()
        if tid in THEMES:
            self.apply_theme(tid)

    def apply_theme(self, theme_id: str) -> None:
        self.theme = THEMES[theme_id]
        self._quote_idx = 0
        self._applying_remote = False
        self.collab = CollabManager(self)
        self.collab.set_doc_provider(self._get_current_doc_tuple)
        self.collab.status_changed.connect(self._on_collab_status)
        self.collab.peers_changed.connect(self._on_collab_peers)
        self.collab.remote_doc_received.connect(self._on_remote_doc)
        self.collab.chat_received.connect(self._on_collab_chat)
        self._sync_timer = QTimer(self)
        self._sync_timer.setSingleShot(True)
        self._sync_timer.setInterval(80)
        self._sync_timer.timeout.connect(self._push_collab_doc)
        self.setStyleSheet(build_qss(self.theme))
        self.canvas.set_wallpaper(self.theme.wallpaper_path, self.theme.bg_deep)
        self.portrait_lbl.setPixmap(rounded_pixmap(self.theme.portrait_path, 200, 175, 12))
        self.char_badge.setText(self.theme.badge)
        self.char_quote.setText(self.theme.quotes[0])
        self.status_left.setText(f"{self.theme.badge}  ·  {self.theme.tagline}")
        self._refresh_icons()

        for i in range(self.tabs.count()):
            page = self.tabs.widget(i)
            if isinstance(page, EditorTabPage):
                page.set_theme(self.theme)

        self._save_settings()

    def _refresh_icons(self) -> None:
        t = self.theme
        for btn, name in zip(self.act_buttons, self._act_icon_names):
            active = bool(btn.property("active"))
            btn.setIcon(make_icon(name, t.accent if active else t.text_muted, 20))
        self.search_pill.setIcon(make_icon("search", t.text_muted, 14))
        self.run_btn.setIcon(make_icon("play", t.accent_text, 13))
        self.open_folder_btn.setIcon(make_icon("folder", t.text_primary, 15))
        self.snap_btn.setIcon(make_icon("backups", t.text_primary, 15))
        self.find_close_btn.setIcon(make_icon("close", t.text_muted, 14))
        self.ref_btn.setIcon(make_icon("refresh", t.text_primary, 14))
        self.commit_btn.setIcon(make_icon("check", t.text_primary, 14))
        self.next_quote_btn.setIcon(make_icon("heart", t.accent, 14))

    def cycle_quote(self) -> None:
        self._quote_idx = (self._quote_idx + 1) % len(self.theme.quotes)
        self.char_quote.setText(self.theme.quotes[self._quote_idx])

    def current_page(self) -> EditorTabPage | None:
        w = self.tabs.currentWidget()
        return w if isinstance(w, EditorTabPage) else None

    def current_editor(self) -> CodeEditor | None:
        p = self.current_page()
        return p.editor if p else None

    def new_tab(self, file_path: str | None = None, content: str = "") -> None:
        page = EditorTabPage(self.theme, file_path)
        page.set_theme(self.theme)
        ed = page.editor
        if content:
            ed.setPlainText(content)
        ed.cursor_moved_info.connect(self._update_cursor_status)
        ed.textChanged.connect(lambda p=page: self._mark_dirty(p))

        title = Path(file_path).name if file_path else "untitled.py"
        idx = self.tabs.addTab(page, title)
        self.tabs.setCurrentIndex(idx)
        ed.setFocus()

    def _mark_dirty(self, page: EditorTabPage) -> None:
        if self.collab.is_connected and not self._applying_remote and page == self.current_page():
            self._sync_timer.start()
        if not page.editor._dirty:
            page.editor._dirty = True
            idx = self.tabs.indexOf(page)
            if idx >= 0 and not self.tabs.tabText(idx).startswith("• "):
                self.tabs.setTabText(idx, "• " + self.tabs.tabText(idx))

    def _clear_dirty(self, page: EditorTabPage) -> None:
        page.editor._dirty = False
        idx = self.tabs.indexOf(page)
        if idx >= 0:
            name = Path(page.editor.file_path).name if page.editor.file_path else "untitled.py"
            self.tabs.setTabText(idx, name)

    def _on_tree_double_click(self, index) -> None:
        path = self.fs_model.filePath(index)
        if Path(path).is_file():
            self.open_file(path)

    def open_folder(self) -> None:
        folder = QFileDialog.getExistingDirectory(self, "Open Project Folder", self.workspace_dir)
        if folder:
            self.workspace_dir = folder
            self.fs_model.setRootPath(folder)
            self.tree.setRootIndex(self.fs_model.index(folder))
            self.terminal.set_working_dir(folder)
            self._save_settings()

    def open_file_dialog(self) -> None:
        path, _ = QFileDialog.getOpenFileName(self, "Open File", self.workspace_dir)
        if path:
            self.open_file(path)

    def open_file(self, path: str) -> None:
        for i in range(self.tabs.count()):
            page = self.tabs.widget(i)
            if isinstance(page, EditorTabPage) and page.editor.file_path == path:
                self.tabs.setCurrentIndex(i)
                return
        try:
            text = Path(path).read_text(encoding="utf-8", errors="replace")
        except Exception as exc:
            QMessageBox.warning(self, "Open Error", str(exc))
            return
        self.new_tab(file_path=path, content=text)
        page = self.current_page()
        if page:
            self._clear_dirty(page)

    def save_current(self) -> bool:
        page = self.current_page()
        if not page:
            return False
        ed = page.editor
        if not ed.file_path:
            path, _ = QFileDialog.getSaveFileName(self, "Save File", self.workspace_dir)
            if not path:
                return False
            ed.set_file_path(path)
        try:
            Path(ed.file_path).write_text(ed.toPlainText(), encoding="utf-8")
            self._clear_dirty(page)
            self._update_breadcrumb(ed.file_path)
            return True
        except Exception as exc:
            QMessageBox.warning(self, "Save Error", str(exc))
            return False

    def close_tab(self, index: int) -> None:
        if index < 0:
            return
        page = self.tabs.widget(index)
        if isinstance(page, EditorTabPage) and page.editor._dirty:
            reply = QMessageBox.question(
                self, "Unsaved Changes", "Save changes before closing?",
                QMessageBox.StandardButton.Save | QMessageBox.StandardButton.Discard | QMessageBox.StandardButton.Cancel,
            )
            if reply == QMessageBox.StandardButton.Cancel:
                return
            if reply == QMessageBox.StandardButton.Save and not self.save_current():
                return
        self.tabs.removeTab(index)
        if self.tabs.count() == 0:
            self.new_tab()

    def _update_breadcrumb(self, file_path: str | None) -> None:
        if not file_path:
            self.breadcrumb.setText(f"{Path(self.workspace_dir).name}  ›  untitled.py")
            return
        try:
            rel = Path(file_path).relative_to(self.workspace_dir)
            parts = "  ›  ".join(rel.parts)
            self.breadcrumb.setText(f"{Path(self.workspace_dir).name}  ›  {parts}")
        except ValueError:
            self.breadcrumb.setText(file_path.replace("/", "  ›  ").replace("\\", "  ›  "))

    def _on_tab_changed(self, _) -> None:
        ed = self.current_editor()
        if ed:
            c = ed.textCursor()
            self._update_cursor_status(c.blockNumber() + 1, c.positionInBlock() + 1)
            self._update_breadcrumb(ed.file_path)

    def _update_cursor_status(self, line: int, col: int) -> None:
        ed = self.current_editor()
        lang = ed.language.upper() if ed else "TEXT"
        self.status_right.setText(f"Ln {line}, Col {col}  |  Spaces: 4  |  UTF-8  |  {lang}")

    def toggle_find_bar(self) -> None:
        if self.find_bar.isVisible():
            self.find_bar.hide()
        else:
            self.find_bar.show()
            self.find_input.setFocus()
            self.find_input.selectAll()

    def find_next(self) -> None:
        ed = self.current_editor()
        query = self.find_input.text()
        if ed and query:
            if not ed.find(query):
                cursor = ed.textCursor()
                cursor.movePosition(cursor.MoveOperation.Start)
                ed.setTextCursor(cursor)
                ed.find(query)

    def toggle_terminal(self) -> None:
        self.terminal_panel.setVisible(not self.terminal_panel.isVisible())

    def toggle_sidebar(self) -> None:
        self.sidebar.setVisible(not self.sidebar.isVisible())

    def open_quick_palette(self) -> None:
        dlg = QuickPalette(self.workspace_dir, self.open_file, self)
        dlg.setStyleSheet(self.styleSheet())
        dlg.exec()

    def run_current_file(self) -> None:
        ed = self.current_editor()
        if not ed:
            return
        if not self.save_current() or not ed.file_path:
            return
        if not self.terminal_panel.isVisible():
            self.terminal_panel.show()

        ext = Path(ed.file_path).suffix.lower()
        tpl = RUNNERS.get(ext)
        if not tpl:
            self.terminal.run_command(f'echo "No auto-runner for {ext}; run it manually here!"')
            return
        self.terminal.run_command(tpl.format(file=ed.file_path))


def main() -> None:
    app = QApplication(sys.argv)
    app.setApplicationName("KawaiiCode")
    win = PookieCodeWindow()
    win.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
