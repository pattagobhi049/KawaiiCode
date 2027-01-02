"""Crisp Marrow-style minimalist vector line-art icons rendered via QPainter."""

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QIcon, QPainter, QPainterPath, QPen, QPixmap


def make_icon(name: str, color: str = "#9aa0b0", size: int = 20) -> QIcon:
    """Render a crisp 2x HiDPI vector line-art icon."""
    dpr = 2
    px = size * dpr
    pm = QPixmap(px, px)
    pm.fill(Qt.GlobalColor.transparent)
    pm.setDevicePixelRatio(dpr)

    p = QPainter(pm)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    pen = QPen(QColor(color), 1.65, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin)
    p.setPen(pen)
    p.setBrush(Qt.BrushStyle.NoBrush)

    # Coordinate space: 20x20 logical (scaled to `size`)
    s = size / 20.0
    p.scale(s, s)

    if name == "files":
        # Overlapping two-page document outline (Marrow Explorer icon)
        back = QPainterPath()
        back.moveTo(6.5, 4.5)
        back.lineTo(6.5, 2.8)
        back.quadTo(6.5, 2.0, 7.3, 2.0)
        back.lineTo(13.2, 2.0)
        back.lineTo(16.5, 5.3)
        back.lineTo(16.5, 13.7)
        back.quadTo(16.5, 14.5, 15.7, 14.5)
        back.lineTo(14.0, 14.5)
        p.drawPath(back)

        front = QPainterPath()
        front.addRoundedRect(QRectF(3.5, 5.0, 10.0, 12.8), 1.4, 1.4)
        p.drawPath(front)

    elif name == "search":
        p.drawEllipse(QPointF(8.8, 8.8), 5.3, 5.3)
        p.drawLine(QPointF(12.7, 12.7), QPointF(17.0, 17.0))

    elif name == "git":
        # Source control branch
        p.drawEllipse(QPointF(6.2, 4.5), 1.8, 1.8)
        p.drawEllipse(QPointF(6.2, 15.5), 1.8, 1.8)
        p.drawEllipse(QPointF(14.2, 6.8), 1.8, 1.8)
        p.drawLine(QPointF(6.2, 6.3), QPointF(6.2, 13.7))
        branch = QPainterPath()
        branch.moveTo(14.2, 8.6)
        branch.cubicTo(14.2, 12.0, 6.2, 10.5, 6.2, 13.7)
        p.drawPath(branch)

    elif name == "backups":
        # Archive box with lid & handle slot (Marrow Backups icon)
        p.drawRoundedRect(QRectF(2.5, 3.5, 15.0, 3.4), 1.0, 1.0)
        p.drawRoundedRect(QRectF(3.7, 6.9, 12.6, 9.6), 1.2, 1.2)
        p.drawLine(QPointF(8.0, 10.4), QPointF(12.0, 10.4))

    elif name == "friends":
        # Two overlapping people silhouettes
        p.drawEllipse(QPointF(8.0, 6.5), 2.7, 2.7)
        arc1 = QPainterPath()
        arc1.moveTo(3.2, 16.5)
        arc1.cubicTo(3.2, 12.8, 12.8, 12.8, 12.8, 16.5)
        p.drawPath(arc1)

        arc2 = QPainterPath()
        arc2.moveTo(12.2, 4.2)
        arc2.cubicTo(14.8, 4.2, 15.4, 8.5, 12.5, 9.2)
        p.drawPath(arc2)
        arc3 = QPainterPath()
        arc3.moveTo(13.6, 12.2)
        arc3.cubicTo(16.2, 12.5, 17.2, 14.3, 17.2, 16.5)
        p.drawPath(arc3)

    elif name == "theme":
        # Clean minimalist heart outline
        heart = QPainterPath()
        heart.moveTo(10.0, 16.6)
        heart.cubicTo(4.0, 12.6, 2.4, 8.8, 2.8, 6.2)
        heart.cubicTo(3.2, 3.8, 6.6, 3.2, 9.0, 5.4)
        heart.lineTo(10.0, 6.5)
        heart.lineTo(11.0, 5.4)
        heart.cubicTo(13.4, 3.2, 16.8, 3.8, 17.2, 6.2)
        heart.cubicTo(17.6, 8.8, 16.0, 12.6, 10.0, 16.6)
        p.drawPath(heart)

    elif name == "folder":
        folder = QPainterPath()
        folder.moveTo(2.5, 5.2)
        folder.lineTo(2.5, 15.2)
        folder.quadTo(2.5, 16.2, 3.5, 16.2)
        folder.lineTo(16.5, 16.2)
        folder.quadTo(17.5, 16.2, 17.5, 15.2)
        folder.lineTo(17.5, 7.2)
        folder.quadTo(17.5, 6.2, 16.5, 6.2)
        folder.lineTo(9.8, 6.2)
        folder.lineTo(8.2, 4.2)
        folder.lineTo(3.5, 4.2)
        folder.quadTo(2.5, 4.2, 2.5, 5.2)
        p.drawPath(folder)

    elif name == "play":
        tri = QPainterPath()
        tri.moveTo(6.0, 4.2)
        tri.lineTo(15.8, 10.0)
        tri.lineTo(6.0, 15.8)
        tri.closeSubpath()
        p.drawPath(tri)

    p.end()
    return QIcon(pm)
