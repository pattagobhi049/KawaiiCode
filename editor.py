"""Lightweight code editor widget with line numbers, autocomplete, and smart brackets."""

import re
from PySide6.QtCore import QRect, QSize, QStringListModel, Qt, Signal
from PySide6.QtGui import QColor, QKeyEvent, QPainter, QTextCursor, QTextFormat
from PySide6.QtWidgets import QCompleter, QPlainTextEdit, QTextEdit, QWidget

from highlighter import LANGUAGE_KEYWORDS, UniversalHighlighter, detect_language
from themes import CharacterTheme

PAIRS = {"(": ")", "[": "]", "{": "}", '"': '"', "'": "'"}


class LineNumberArea(QWidget):
    def __init__(self, editor: "CodeEditor"):
        super().__init__(editor)
        self.editor = editor

    def sizeHint(self) -> QSize:
        return QSize(self.editor.line_number_area_width(), 0)

    def paintEvent(self, event) -> None:
        self.editor.line_number_area_paint_event(event)


class CodeEditor(QPlainTextEdit):
    """Lightweight editor with gutter, auto-indent, bracket pairing, and word completion."""

    cursor_moved_info = Signal(int, int)

    def __init__(self, theme: CharacterTheme, file_path: str | None = None, parent=None):
        super().__init__(parent)
        self.theme = theme
        self.file_path = file_path
        self.language = detect_language(file_path)
        self._dirty = False

        self.setTabStopDistance(self.fontMetrics().horizontalAdvance(" ") * 4)
        self.setLineWrapMode(QPlainTextEdit.LineWrapMode.NoWrap)

        self.line_number_area = LineNumberArea(self)
        self.highlighter = UniversalHighlighter(self.document(), theme, self.language)

        self.completer = QCompleter(self)
        self.completer.setWidget(self)
        self.completer.setCompletionMode(QCompleter.CompletionMode.PopupCompletion)
        self.completer.setCaseSensitivity(Qt.CaseSensitivity.CaseInsensitive)
        self.completer.activated.connect(self._insert_completion)
        self._completer_model = QStringListModel(self)
        self.completer.setModel(self._completer_model)

        self.blockCountChanged.connect(self._update_line_number_area_width)
        self.updateRequest.connect(self._update_line_number_area)
        self.cursorPositionChanged.connect(self._on_cursor_changed)

        self._update_line_number_area_width(0)
        self._highlight_current_line()

    def set_theme(self, theme: CharacterTheme) -> None:
        self.theme = theme
        self.highlighter.set_theme(theme)
        self._highlight_current_line()
        self.line_number_area.update()

    def set_file_path(self, file_path: str) -> None:
        self.file_path = file_path
        self.language = detect_language(file_path)
        self.highlighter.set_language(self.language)

    def line_number_area_width(self) -> int:
        digits = len(str(max(1, self.blockCount())))
        return 14 + self.fontMetrics().horizontalAdvance("9") * digits

    def _update_line_number_area_width(self, _) -> None:
        self.setViewportMargins(self.line_number_area_width(), 0, 0, 0)

    def _update_line_number_area(self, rect: QRect, dy: int) -> None:
        if dy:
            self.line_number_area.scroll(0, dy)
        else:
            self.line_number_area.update(0, rect.y(), self.line_number_area.width(), rect.height())
        if rect.contains(self.viewport().rect()):
            self._update_line_number_area_width(0)

    def resizeEvent(self, event) -> None:
        super().resizeEvent(event)
        cr = self.contentsRect()
        self.line_number_area.setGeometry(QRect(cr.left(), cr.top(), self.line_number_area_width(), cr.height()))

    def line_number_area_paint_event(self, event) -> None:
        painter = QPainter(self.line_number_area)
        painter.fillRect(event.rect(), QColor(self.theme.bg_deep))

        block = self.firstVisibleBlock()
        block_number = block.blockNumber()
        top = round(self.blockBoundingGeometry(block).translated(self.contentOffset()).top())
        bottom = top + round(self.blockBoundingRect(block).height())
        current_line = self.textCursor().blockNumber()

        while block.isValid() and top <= event.rect().bottom():
            if block.isVisible() and bottom >= event.rect().top():
                color = QColor(self.theme.accent) if block_number == current_line else QColor(self.theme.text_muted)
                painter.setPen(color)
                painter.drawText(
                    0, top, self.line_number_area.width() - 6,
                    self.fontMetrics().height(), Qt.AlignmentFlag.AlignRight, str(block_number + 1)
                )
            block = block.next()
            top = bottom
            bottom = top + round(self.blockBoundingRect(block).height())
            block_number += 1

    def _on_cursor_changed(self) -> None:
        self._highlight_current_line()
        cursor = self.textCursor()
        self.cursor_moved_info.emit(cursor.blockNumber() + 1, cursor.positionInBlock() + 1)

    def _highlight_current_line(self) -> None:
        selection = QTextEdit.ExtraSelection()
        line_color = QColor(self.theme.accent)
        line_color.setAlpha(28)
        selection.format.setBackground(line_color)
        selection.format.setProperty(QTextFormat.Property.FullWidthSelection, True)
        selection.cursor = self.textCursor()
        selection.cursor.clearSelection()
        self.setExtraSelections([selection])

    def _word_under_cursor(self) -> str:
        tc = self.textCursor()
        tc.select(QTextCursor.SelectionType.WordUnderCursor)
        return tc.selectedText()

    def _insert_completion(self, completion: str) -> None:
        tc = self.textCursor()
        extra = len(completion) - len(self.completer.completionPrefix())
        tc.movePosition(QTextCursor.MoveOperation.Left)
        tc.movePosition(QTextCursor.MoveOperation.EndOfWord)
        tc.insertText(completion[-extra:] if extra > 0 else "")
        self.setTextCursor(tc)

    def _refresh_completions(self) -> None:
        words = set(LANGUAGE_KEYWORDS.get(self.language, ()))
        words.update(re.findall(r"\b[A-Za-z_][A-Za-z0-9_]{2,}\b", self.toPlainText()))
        self._completer_model.setStringList(sorted(words))

    def keyPressEvent(self, event: QKeyEvent) -> None:
        if self.completer.popup().isVisible():
            if event.key() in (Qt.Key.Key_Enter, Qt.Key.Key_Return, Qt.Key.Key_Escape, Qt.Key.Key_Tab):
                event.ignore()
                return

        # Tab -> 4 spaces
        if event.key() == Qt.Key.Key_Tab:
            self.insertPlainText("    ")
            return

        # Smart auto-indent on Enter
        if event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
            line = self.textCursor().block().text()
            indent = re.match(r"^\s*", line).group(0)
            if line.rstrip().endswith((":", "{", "(")):
                indent += "    "
            super().keyPressEvent(event)
            self.insertPlainText(indent)
            return

        # Auto-pair brackets/quotes
        ch = event.text()
        if ch in PAIRS and not self.textCursor().hasSelection():
            super().keyPressEvent(event)
            self.insertPlainText(PAIRS[ch])
            tc = self.textCursor()
            tc.movePosition(QTextCursor.MoveOperation.Left)
            self.setTextCursor(tc)
            return

        super().keyPressEvent(event)

        prefix = self._word_under_cursor()
        if len(prefix) >= 2 and (event.text().isalnum() or event.text() == "_"):
            self._refresh_completions()
            if prefix != self.completer.completionPrefix():
                self.completer.setCompletionPrefix(prefix)
                self.completer.popup().setCurrentIndex(self.completer.completionModel().index(0, 0))
            cr = self.cursorRect()
            cr.setWidth(220)
            self.completer.complete(cr)
        else:
            self.completer.popup().hide()
