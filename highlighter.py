"""Universal multi-language syntax highlighter themed per character."""

import re
from pathlib import Path
from PySide6.QtCore import QRegularExpression
from PySide6.QtGui import QColor, QFont, QSyntaxHighlighter, QTextCharFormat

from themes import CharacterTheme

LANGUAGE_KEYWORDS: dict[str, tuple[str, ...]] = {
    "python": (
        "False", "None", "True", "and", "as", "assert", "async", "await",
        "break", "class", "continue", "def", "del", "elif", "else", "except",
        "finally", "for", "from", "global", "if", "import", "in", "is",
        "lambda", "nonlocal", "not", "or", "pass", "raise", "return", "try",
        "while", "with", "yield",
    ),
    "javascript": (
        "async", "await", "break", "case", "catch", "class", "const", "continue",
        "default", "delete", "do", "else", "export", "extends", "false", "finally",
        "for", "from", "function", "if", "import", "in", "instanceof", "let", "new",
        "null", "return", "static", "super", "switch", "this", "throw", "true",
        "try", "typeof", "undefined", "var", "void", "while", "yield",
    ),
    "c_cpp": (
        "auto", "break", "case", "char", "const", "continue", "default", "do",
        "double", "else", "enum", "extern", "float", "for", "goto", "if", "inline",
        "int", "long", "namespace", "nullptr", "private", "public", "return",
        "short", "signed", "sizeof", "static", "struct", "switch", "template",
        "this", "typedef", "typename", "union", "unsigned", "using", "virtual",
        "void", "volatile", "while", "include", "define",
    ),
    "rust": (
        "as", "async", "await", "break", "const", "continue", "crate", "dyn",
        "else", "enum", "extern", "false", "fn", "for", "if", "impl", "in",
        "let", "loop", "match", "mod", "move", "mut", "pub", "ref", "return",
        "self", "Self", "static", "struct", "super", "trait", "true", "type",
        "unsafe", "use", "where", "while",
    ),
    "go": (
        "break", "case", "chan", "const", "continue", "default", "defer", "else",
        "fallthrough", "for", "func", "go", "goto", "if", "import", "interface",
        "map", "package", "range", "return", "select", "struct", "switch", "type",
        "var", "true", "false", "nil",
    ),
    "bash": (
        "if", "then", "else", "elif", "fi", "case", "esac", "for", "select",
        "while", "until", "do", "done", "in", "function", "time", "export",
        "local", "readonly", "return", "exit", "echo", "sudo", "apt",
    ),
    "sql": (
        "SELECT", "FROM", "WHERE", "INSERT", "INTO", "VALUES", "UPDATE", "SET",
        "DELETE", "CREATE", "TABLE", "DROP", "ALTER", "JOIN", "INNER", "LEFT",
        "RIGHT", "ON", "GROUP", "BY", "ORDER", "LIMIT", "AS", "AND", "OR", "NOT",
    ),
}

EXT_TO_LANG: dict[str, str] = {
    ".py": "python",
    ".pyw": "python",
    ".js": "javascript",
    ".mjs": "javascript",
    ".jsx": "javascript",
    ".ts": "javascript",
    ".tsx": "javascript",
    ".c": "c_cpp",
    ".h": "c_cpp",
    ".cpp": "c_cpp",
    ".hpp": "c_cpp",
    ".cc": "c_cpp",
    ".rs": "rust",
    ".go": "go",
    ".sh": "bash",
    ".zsh": "bash",
    ".bash": "bash",
    ".sql": "sql",
    ".json": "json",
    ".yaml": "yaml",
    ".yml": "yaml",
    ".toml": "toml",
    ".md": "markdown",
    ".html": "html",
    ".css": "css",
}


def detect_language(file_path: str | None) -> str:
    if not file_path:
        return "python"
    return EXT_TO_LANG.get(Path(file_path).suffix.lower(), "text")


def _fmt(color_hex: str, bold: bool = False, italic: bool = False) -> QTextCharFormat:
    fmt = QTextCharFormat()
    fmt.setForeground(QColor(color_hex))
    if bold:
        fmt.setFontWeight(QFont.Weight.Bold)
    if italic:
        fmt.setFontItalic(True)
    return fmt


class UniversalHighlighter(QSyntaxHighlighter):
    """Lightweight regex-based multi-language syntax highlighter."""

    def __init__(self, document, theme: CharacterTheme, language: str = "python"):
        super().__init__(document)
        self.theme = theme
        self.language = language
        self.rules: list[tuple[QRegularExpression, QTextCharFormat]] = []
        self._build_rules()

    def set_theme(self, theme: CharacterTheme) -> None:
        self.theme = theme
        self._build_rules()
        self.rehighlight()

    def set_language(self, language: str) -> None:
        if language != self.language:
            self.language = language
            self._build_rules()
            self.rehighlight()

    def _build_rules(self) -> None:
        t = self.theme
        self.rules.clear()

        kw_fmt = _fmt(t.syn_keyword, bold=True)
        builtin_fmt = _fmt(t.syn_builtin)
        str_fmt = _fmt(t.syn_string)
        num_fmt = _fmt(t.syn_number)
        cmt_fmt = _fmt(t.syn_comment, italic=True)
        fn_fmt = _fmt(t.syn_func, bold=True)
        cls_fmt = _fmt(t.syn_class, bold=True)
        op_fmt = _fmt(t.syn_operator)

        keywords = LANGUAGE_KEYWORDS.get(self.language, ())
        for kw in keywords:
            self.rules.append((QRegularExpression(rf"\b{re.escape(kw)}\b"), kw_fmt))

        # Common builtins & types
        for b in ("print", "len", "range", "str", "int", "float", "list", "dict",
                  "set", "tuple", "bool", "console", "printf", "println", "fmt", "std"):
            self.rules.append((QRegularExpression(rf"\b{b}\b"), builtin_fmt))

        # HTML tags / Markdown headings
        if self.language == "html":
            self.rules.append((QRegularExpression(r"</?[A-Za-z0-9\-]+"), kw_fmt))
        elif self.language == "markdown":
            self.rules.append((QRegularExpression(r"^#{1,6}\s.*$"), fn_fmt))

        # Function & class definitions
        self.rules.append((QRegularExpression(r"\b(?:def|fn|func|function)\s+([A-Za-z_][A-Za-z0-9_]*)"), fn_fmt))
        self.rules.append((QRegularExpression(r"\b(?:class|struct|enum|trait|interface)\s+([A-Za-z_][A-Za-z0-9_]*)"), cls_fmt))

        # Numbers & hex
        self.rules.append((QRegularExpression(r"\b0x[0-9A-Fa-f]+\b|\b\d+(?:\.\d+)?\b"), num_fmt))

        # Operators & decorators
        self.rules.append((QRegularExpression(r"@[A-Za-z_][A-Za-z0-9_\.]*"), op_fmt))

        # Strings (single & double quoted)
        self.rules.append((QRegularExpression(r'"[^"\\]*(?:\\.[^"\\]*)*"'), str_fmt))
        self.rules.append((QRegularExpression(r"'[^'\\]*(?:\\.[^'\\]*)*'"), str_fmt))

        # Comments (# or //)
        if self.language in ("python", "bash", "yaml", "toml", "text"):
            self.rules.append((QRegularExpression(r"#[^\n]*"), cmt_fmt))
        else:
            self.rules.append((QRegularExpression(r"//[^\n]*"), cmt_fmt))
            self.rules.append((QRegularExpression(r"#[^\n]*"), cmt_fmt))

    def highlightBlock(self, text: str) -> None:
        for pattern, fmt in self.rules:
            it = pattern.globalMatch(text)
            while it.hasNext():
                match = it.next()
                self.setFormat(match.capturedStart(), match.capturedLength(), fmt)
