"""Full character themes and Marrow-style pookie QSS generator for Patta Code."""

from dataclasses import dataclass
from pathlib import Path
import struct
import sys

BASE_DIR = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))
ASSETS_DIR = BASE_DIR / "assets" / "themes"
IMAGE_EXTS = (".jpg", ".jpeg", ".png", ".webp")


@dataclass(frozen=True)
class CharacterTheme:
    id: str
    display_name: str
    badge: str
    tagline: str
    quotes: tuple[str, ...]
    wallpaper_path: Path
    portrait_path: Path
    bg_deep: str
    bg_panel: str
    bg_editor: str
    bg_hover: str
    border: str
    accent: str
    accent_soft: str
    accent_text: str
    text_primary: str
    text_muted: str
    syn_keyword: str
    syn_builtin: str
    syn_string: str
    syn_number: str
    syn_comment: str
    syn_func: str
    syn_class: str
    syn_operator: str
    term_bg: str
    term_fg: str


def _is_wide(path: Path) -> bool:
    """Return True if image width > height using fast header read (no external deps)."""
    try:
        with open(path, "rb") as f:
            head = f.read(24)
            if head[:8] == b"\x89PNG\r\n\x1a\n" and len(head) >= 24:
                w, h = struct.unpack(">II", head[16:24])
                return w > h
            if head[:2] == b"\xff\xd8":
                f.seek(2)
                while True:
                    b = f.read(1)
                    while b and b != b"\xff":
                        b = f.read(1)
                    while b == b"\xff":
                        b = f.read(1)
                    if not b:
                        break
                    marker = b[0]
                    if marker in (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF):
                        f.read(3)
                        h, w = struct.unpack(">HH", f.read(4))
                        return w > h
                    if marker in (0xD8, 0xD9):
                        continue
                    seg_len = struct.unpack(">H", f.read(2))[0]
                    f.seek(seg_len - 2, 1)
    except Exception:
        pass
    return "portrait" not in path.stem.lower()


def _find_img(folder: Path, kind: str) -> Path:
    if folder.is_dir():
        imgs = sorted(
            [f for f in folder.iterdir() if f.is_file() and f.suffix.lower() in IMAGE_EXTS],
            key=lambda p: p.stat().st_mtime,
            reverse=True,
        )
        for f in imgs:
            wide = _is_wide(f)
            if kind == "wallpaper" and wide:
                return f
            if kind == "portrait" and not wide:
                return f
        if imgs:
            return imgs[0]
    return folder / f"{kind}.jpg"


def _hex_rgba(hex_color: str, alpha: int) -> str:
    h = hex_color.lstrip("#")
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    return f"rgba({r}, {g}, {b}, {alpha})"


def _make_theme(
    tid: str,
    display_name: str,
    badge: str,
    tagline: str,
    quotes: tuple[str, ...],
    bg_deep: str,
    accent: str,
    border: str,
    text_primary: str = "#f7effa",
    text_muted: str = "#bfa8cc",
    syn_string: str = "#a3be8c",
    syn_builtin: str = "#8ecae6",
) -> CharacterTheme:
    folder = ASSETS_DIR / tid
    return CharacterTheme(
        id=tid,
        display_name=display_name,
        badge=badge,
        tagline=tagline,
        quotes=quotes,
        wallpaper_path=_find_img(folder, "wallpaper"),
        portrait_path=_find_img(folder, "portrait"),
        bg_deep=bg_deep,
        bg_panel=_hex_rgba(bg_deep, 206),
        bg_editor=_hex_rgba(bg_deep, 214),
        bg_hover=_hex_rgba(accent, 42),
        border=border,
        accent=accent,
        accent_soft=_hex_rgba(accent, 56),
        accent_text=bg_deep,
        text_primary=text_primary,
        text_muted=text_muted,
        syn_keyword=accent,
        syn_builtin=syn_builtin,
        syn_string=syn_string,
        syn_number="#ffb86c",
        syn_comment=text_muted,
        syn_func="#ffd166",
        syn_class="#f7cad0",
        syn_operator=accent,
        term_bg=_hex_rgba(bg_deep, 224),
        term_fg=text_primary,
    )


_SPECS = [
    ("reze", "Reze · Golden Daisy", "🌼 Reze Mode", "Golden-hour daisy field & quiet precision", ("\"Let's run away and write clean code together ♡\"", "\"Golden-hour focus, zero syntax errors.\""), "#17120e", "#f4b860", "#6e5233", "#fff5e6", "#c9b497"),
    ("marin", "Marin Kitagawa · Sparkle", "✨ Marin Mode", "Pastel sakura energy & cosplay-grade polish", ("\"OMG your code is literally SO cute right now!! ✨\"", "\"Pookie! Don't forget to hit Ctrl+S ♡\""), "#241120", "#ff85c0", "#8c446e", "#fff0f7", "#d6a3be"),
    ("makima", "Makima · Control", "👁️ Makima Mode", "Crimson authority & absolute focus", ("\"Good. Keep writing clean code for me.\"", "\"Every process is under control.\""), "#14070a", "#e63946", "#7a1f2b", "#fcebed", "#c28d94"),
    ("nezuko-kamado", "Nezuko Kamado · Kawaii", "🌸 Nezuko Mode", "Soft bamboo-pink warmth & gentle focus", ("\"Mmmph! (Clean code approved!) ♡\"", "\"Stay cozy and keep shipping.\""), "#1a0d14", "#ff85a1", "#6e334d", "#fff0f5", "#cfa0b4"),
    ("anya-forger", "Anya Forger · Waku Waku", "🥜 Anya Mode", "Waku waku! Telepathic bug hunting", ("\"Waku waku! Anya found the bug!\"", "\"Peanuts first, then deploy ♡\""), "#1c1018", "#ff9ebb", "#733f5a", "#fff2f6", "#cfa6ba"),
    ("kanna-kamui", "Kanna Kamui · Dragon", "⚡ Kanna Mode", "Calm lavender dragon energy", ("\"That's wicked. Keep coding.\"", "\"Recharging batteries... and writing Python.\""), "#14111f", "#c8b6ff", "#574882", "#f5f0ff", "#b8add9"),
    ("chika-fujiwara", "Chika Fujiwara · Chaos", "🎀 Chika Mode", "Playful student council pastel energy", ("\"I'll teach you clean code for a cola!\"", "\"3 IQ? No, 300 IQ debugging!\""), "#1e121a", "#ffb3c6", "#7a4458", "#fff0f5", "#d1a3b4"),
    ("yuki-itose", "Yuki Itose · Snow", "❄️ Yuki Mode", "Gentle pastel sky-blue serenity", ("\"Quiet focus, soft snowfall, clean code ♡\"", "\"Every small commit counts.\""), "#131722", "#a2d2ff", "#3e5778", "#f0f7ff", "#a5bbd6"),
    ("hitori-bocchi-goto", "Bocchi · Pink Rock", "🎸 Bocchi Mode", "Shy pink guitar-hero focus", ("\"M-maybe this code will actually compile...\"", "\"Silent focus mode engaged ♡\""), "#1b1019", "#ff70a6", "#6e344e", "#fff0f6", "#cc9eb4"),
    ("hinata-hyuga", "Hinata Hyuga · Byakugan", "💜 Hinata Mode", "Quiet violet loyalty & sharp vision", ("\"I'll watch every line with Byakugan ♡\"", "\"You can do this, pookie!\""), "#121024", "#9d8df1", "#4b4182", "#f3f0ff", "#b2a8d9"),
    ("mai-sakurajima", "Mai Sakurajima · Senpai", "🐰 Mai Mode", "Cool midnight-blue elegance", ("\"Don't skip sleep just to debug.\"", "\"Focus on me—and your syntax.\""), "#121420", "#8ecae6", "#3b5670", "#f0f6ff", "#a4b9cf"),
    ("asuna-yuuki", "Asuna Yuuki · Flash", "⚔️ Asuna Mode", "Warm sakura-crimson speed & grace", ("\"Full speed ahead—zero bugs!\"", "\"Stay sharp, partner ♡\""), "#1f1212", "#ff758f", "#783a44", "#fff0f2", "#cfa3aa"),
    ("kaguya-shinomiya", "Kaguya Shinomiya · Genius", "🥀 Kaguya Mode", "Sharp crimson-noir perfection", ("\"O kawaii koto... a syntax error?\"", "\"Only flawless code is acceptable.\""), "#180a0e", "#e63946", "#6e222d", "#fcebed", "#c28d94"),
    ("zero-two", "Zero Two · Darling", "🌸 Zero Two Mode", "Sakura-rose boldness & energy", ("\"Found a bug, Darling? Let's crush it!\"", "\"Fly higher with clean code ♡\""), "#210e16", "#ff4d6d", "#7a2c40", "#fff0f3", "#d19aa6"),
    ("tsunade", "Tsunade · Hokage", "🍃 Tsunade Mode", "Emerald strength & steady command", ("\"Hundred Healings for broken builds!\"", "\"Bet everything on clean architecture.\""), "#101c16", "#52b788", "#2d6148", "#eefaf3", "#9cc7b0"),
    ("rangiku-matsumoto", "Rangiku · Autumn", "🍂 Rangiku Mode", "Warm amber confidence & style", ("\"Work smart, relax after shipping ♡\"", "\"Ash-clean code, zero clutter.\""), "#1c130d", "#f4a261", "#70492b", "#fff5eb", "#cca98e"),
    ("esdeath", "Esdeath · Ice General", "❄️ Esdeath Mode", "Glacial cyan precision & dominance", ("\"Only strong code survives.\"", "\"Freeze every race condition.\""), "#0c1824", "#4cc9f0", "#275875", "#eef9ff", "#96bdd1"),
    ("yor-forger", "Yor Forger · Thorn", "🌹 Yor Mode", "Crimson-black elegance & lethal speed", ("\"May I eliminate that bug for you?\"", "\"Gentle heart, razor-sharp code ♡\""), "#18090c", "#d90429", "#6b1925", "#fff0f2", "#c78f97"),
    ("rem", "Rem · Morning Star", "💙 Rem Mode", "Sky-blue devotion & spotless code", ("\"Rem believes in your code, pookie ♡\"", "\"Cleanly swept, zero warnings.\""), "#0d1624", "#4ea8de", "#294f70", "#eff7ff", "#9ab7d1"),
    ("megumin", "Megumin · Explosion", "💥 Megumin Mode", "Crimson-orange explosive output", ("\"EXPLOSION!! (Compile succeeded!)\"", "\"One script, maximum impact!\""), "#1c0b0b", "#ff5400", "#732c19", "#fff2eb", "#cc9c89"),
    ("mitsuri-kanroji", "Mitsuri · Love Hashira", "🍡 Mitsuri Mode", "Sweet sakura-pink & matcha warmth", ("\"Your code is SO amazing!! ♡\"", "\"Sakura mochi break after this commit!\""), "#1d1018", "#ff85c0", "#753c59", "#fff0f7", "#cfa1b8"),
    ("shinobu-kocho", "Shinobu Kocho · Butterfly", "🦋 Shinobu Mode", "Wisteria-violet grace & precision", ("\"Ara ara~ another clean build ♪\"", "\"Gentle smile, lethal debugging.\""), "#150e24", "#b583ff", "#553880", "#f6f0ff", "#b7a3d6"),
    ("nico-robin", "Nico Robin · Scholar", "📖 Robin Mode", "Deep violet wisdom & calm focus", ("\"History is written in clean code.\"", "\"Calm mind, sharp logic ♡\""), "#140f21", "#9d4edd", "#4c2c70", "#f5f0ff", "#b4a0cc"),
]

THEMES: dict[str, CharacterTheme] = {}
for spec in _SPECS:
    t = _make_theme(*spec)
    # Include core themes always, and any character folder that currently has an image
    if t.id in ("reze", "marin", "makima") or t.wallpaper_path.is_file():
        THEMES[t.id] = t


def build_qss(t: CharacterTheme) -> str:
    """Generate full Marrow-inspired pookie-styled QSS stylesheet for the active character theme."""
    return f"""
    QMainWindow {{
        background-color: {t.bg_deep};
        color: {t.text_primary};
        font-family: "JetBrains Mono", "Fira Code", "Segoe UI", "Noto Sans", sans-serif;
    }}
    QWidget {{
        color: {t.text_primary};
    }}
    #TopBar {{
        background-color: {t.bg_panel};
        border-bottom: 1px solid {t.border};
    }}
    #MenuBtn {{
        background: transparent;
        border: none;
        border-radius: 6px;
        padding: 4px 9px;
        font-size: 12px;
        font-weight: 500;
        color: {t.text_muted};
    }}
    #MenuBtn:hover {{
        background-color: {t.bg_hover};
        color: {t.text_primary};
    }}
    #SearchPill {{
        background-color: {t.bg_editor};
        color: {t.text_muted};
        border: 1px solid {t.border};
        border-radius: 8px;
        padding: 3px 14px;
        font-size: 12px;
        min-width: 280px;
    }}
    #SearchPill:hover {{
        border: 1px solid {t.accent};
        color: {t.text_primary};
    }}
    #ActivityBar {{
        background-color: {t.bg_panel};
        border-right: 1px solid {t.border};
    }}
    #ActivityBtn {{
        background: transparent;
        border: none;
        border-left: 2px solid transparent;
        border-radius: 0px;
        padding: 10px 0px;
        font-size: 16px;
        color: {t.text_muted};
    }}
    #ActivityBtn:hover {{
        color: {t.text_primary};
        background-color: {t.bg_hover};
    }}
    #ActivityBtn[active="true"] {{
        color: {t.accent};
        border-left: 2px solid {t.accent};
        background-color: {t.accent_soft};
    }}
    #BreadcrumbBar {{
        background-color: {t.bg_editor};
        border-bottom: 1px solid {t.border};
        color: {t.text_muted};
        font-size: 11px;
        padding: 3px 12px;
    }}
    #SidebarHeader {{
        font-size: 11px;
        font-weight: 700;
        letter-spacing: 0.8px;
        color: {t.text_muted};
        padding: 6px 8px;
    }}
    #AppTitle {{
        font-size: 13px;
        font-weight: 700;
        color: {t.accent};
        padding: 0 6px;
    }}
    QPushButton {{
        background-color: {t.bg_hover};
        color: {t.text_primary};
        border: 1px solid {t.border};
        border-radius: 10px;
        padding: 5px 12px;
        font-size: 12px;
        font-weight: 600;
    }}
    QPushButton:hover {{
        background-color: {t.accent_soft};
        border: 1px solid {t.accent};
    }}
    QPushButton:pressed {{
        background-color: {t.accent};
        color: {t.accent_text};
    }}
    QPushButton#RunBtn {{
        background-color: {t.accent};
        color: {t.accent_text};
        border: 1px solid {t.accent};
    }}
    QPushButton#RunBtn:hover {{
        border: 1px solid {t.text_primary};
    }}
    QComboBox {{
        background-color: {t.bg_editor};
        color: {t.text_primary};
        border: 1px solid {t.accent};
        border-radius: 10px;
        padding: 4px 12px;
        font-size: 12px;
        font-weight: 600;
        min-width: 175px;
    }}
    QComboBox::drop-down {{
        border: none;
        width: 22px;
    }}
    QComboBox QAbstractItemView {{
        background-color: {t.bg_deep};
        color: {t.text_primary};
        border: 1px solid {t.accent};
        selection-background-color: {t.accent};
        selection-color: {t.accent_text};
        border-radius: 8px;
        padding: 4px;
    }}
    #SidebarPanel, #EditorPanel, #TerminalPanel {{
        background-color: {t.bg_panel};
        border-right: 1px solid {t.border};
    }}
    #TerminalPanel {{
        border-right: none;
        border-top: 1px solid {t.border};
    }}
    #CharacterCard {{
        background-color: {t.bg_editor};
        border: 1px solid {t.accent};
        border-radius: 14px;
    }}
    #CharBadge {{
        background-color: {t.accent};
        color: {t.accent_text};
        border-radius: 8px;
        padding: 2px 8px;
        font-size: 11px;
        font-weight: 700;
    }}
    #CharQuote {{
        color: {t.text_muted};
        font-size: 11px;
        font-style: italic;
    }}
    QTreeView {{
        background-color: transparent;
        border: none;
        outline: none;
        font-size: 12px;
        padding: 4px;
    }}
    QTreeView::item {{
        padding: 4px 6px;
        border-radius: 8px;
    }}
    QTreeView::item:hover {{
        background-color: {t.bg_hover};
    }}
    QTreeView::item:selected {{
        background-color: {t.accent_soft};
        border: 1px solid {t.accent};
        color: {t.text_primary};
    }}
    QTabWidget::pane {{
        border: none;
        background-color: transparent;
    }}
    QTabBar::tab {{
        background-color: {t.bg_editor};
        color: {t.text_muted};
        border: 1px solid {t.border};
        border-radius: 10px;
        padding: 6px 14px;
        margin-right: 4px;
        font-size: 12px;
    }}
    QTabBar::tab:selected {{
        background-color: {t.accent_soft};
        color: {t.text_primary};
        border: 1px solid {t.accent};
        font-weight: 700;
    }}
    QTabBar::tab:hover {{
        border: 1px solid {t.accent};
    }}
    QPlainTextEdit {{
        background-color: {t.bg_editor};
        color: {t.text_primary};
        border: 1px solid {t.border};
        border-radius: 12px;
        selection-background-color: {t.accent_soft};
        font-family: "JetBrains Mono", "Fira Code", "Consolas", monospace;
        font-size: 13px;
    }}
    #TerminalOutput {{
        background-color: {t.term_bg};
        color: {t.term_fg};
        border: 1px solid {t.border};
        border-radius: 10px;
        font-family: "JetBrains Mono", "Fira Code", "Consolas", monospace;
        font-size: 12px;
    }}
    QLineEdit {{
        background-color: {t.bg_editor};
        color: {t.text_primary};
        border: 1px solid {t.border};
        border-radius: 9px;
        padding: 5px 10px;
        font-size: 12px;
    }}
    QLineEdit:focus {{
        border: 1px solid {t.accent};
    }}
    #StatusBar {{
        background-color: {t.bg_panel};
        border: 1px solid {t.border};
        border-radius: 10px;
        padding: 2px 10px;
        font-size: 11px;
        color: {t.text_muted};
    }}
    QScrollBar:vertical, QScrollBar:horizontal {{
        background: transparent;
        width: 8px;
        height: 8px;
    }}
    QScrollBar::handle:vertical, QScrollBar::handle:horizontal {{
        background: {t.border};
        border-radius: 4px;
    }}
    QScrollBar::handle:vertical:hover, QScrollBar::handle:horizontal:hover {{
        background: {t.accent};
    }}
    QScrollBar::add-line, QScrollBar::sub-line {{
        width: 0px;
        height: 0px;
    }}
    QSplitter::handle {{
        background: transparent;
    }}
    """
