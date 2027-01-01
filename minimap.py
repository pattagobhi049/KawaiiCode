"""Lightweight code minimap widget synced to CodeEditor."""

from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QPainter
from PySide6.QtWidgets import QWidget


class CodeMinimap(QWidget):
    """Compact Marrow-style minimap on the right edge of the editor."""

    def __init__(self, editor, parent=None):
        super().__init__(parent)
        self.editor = editor
        self.setFixedWidth(74)
        self.accent_color = QColor("#f4b860")
        self.text_color = QColor(255, 245, 230, 85)
        self.viewport_color = QColor(244, 184, 96, 38)

        self.editor.textChanged.connect(self.update)
        self.editor.verticalScrollBar().valueChanged.connect(self.update)

    def set_colors(self, accent_hex: str, text_hex: str) -> None:
        self.accent_color = QColor(accent_hex)
        tc = QColor(text_hex)
        tc.setAlpha(85)
        self.text_color = tc
        vc = QColor(accent_hex)
        vc.setAlpha(38)
        self.viewport_color = vc
        self.update()

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        painter.fillRect(self.rect(), QColor(0, 0, 0, 35))

        doc = self.editor.document()
        total_lines = max(1, doc.blockCount())
        h = self.height()
        line_h = max(1.5, min(3.0, h / total_lines))

        # Draw miniature code lines
        block = doc.begin()
        y = 4.0
        while block.isValid() and y < h - 4:
            txt = block.text()
            if txt.strip():
                indent = min(14, len(txt) - len(txt.lstrip()))
                length = min(self.width() - 10 - indent, max(4, len(txt.strip()) // 2))
                painter.fillRect(int(4 + indent), int(y), int(length), 1, self.text_color)
            y += line_h
            block = block.next()

        # Draw visible viewport indicator
        sb = self.editor.verticalScrollBar()
        max_val = max(1, sb.maximum() + sb.pageStep())
        vp_top = (sb.value() / max_val) * h
        vp_h = max(18.0, (sb.pageStep() / max_val) * h)
        painter.fillRect(0, int(vp_top), self.width(), int(vp_h), self.viewport_color)
        painter.end()

    def mousePressEvent(self, event) -> None:
        if event.button() == Qt.MouseButton.LeftButton:
            ratio = max(0.0, min(1.0, event.position().y() / max(1, self.height())))
            sb = self.editor.verticalScrollBar()
            sb.setValue(int(ratio * sb.maximum()))
