"""MingCute kawaii-minimalist line icons with dynamic theme color tinting."""

from pathlib import Path
import sys

from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QIcon, QPainter, QPixmap

BASE_DIR = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))
ICONS_DIR = BASE_DIR / "assets" / "icons"

_SRC_CACHE: dict[str, QPixmap] = {}
_ICON_CACHE: dict[tuple[str, str, int], QIcon] = {}


def _load_base(name: str) -> QPixmap | None:
    if name in _SRC_CACHE:
        return _SRC_CACHE[name]
    path = ICONS_DIR / f"{name}.png"
    if not path.is_file():
        return None
    pm = QPixmap(str(path))
    if pm.isNull():
        return None
    _SRC_CACHE[name] = pm
    return pm


def make_icon(name: str, color: str = "#9aa0b0", size: int = 20) -> QIcon:
    """Return a crisp 2x HiDPI MingCute icon tinted to `color`."""
    key = (name, color.lower(), size)
    cached = _ICON_CACHE.get(key)
    if cached is not None:
        return cached

    src = _load_base(name)
    if src is None:
        return QIcon()

    dpr = 2
    px = size * dpr
    scaled = src.scaled(
        px,
        px,
        Qt.AspectRatioMode.KeepAspectRatio,
        Qt.TransformationMode.SmoothTransformation,
    )

    tinted = QPixmap(px, px)
    tinted.fill(Qt.GlobalColor.transparent)
    p = QPainter(tinted)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    p.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
    ox = (px - scaled.width()) // 2
    oy = (px - scaled.height()) // 2
    p.drawPixmap(ox, oy, scaled)
    p.setCompositionMode(QPainter.CompositionMode.CompositionMode_SourceIn)
    p.fillRect(tinted.rect(), QColor(color))
    p.end()

    tinted.setDevicePixelRatio(dpr)
    icon = QIcon(tinted)
    _ICON_CACHE[key] = icon
    return icon
