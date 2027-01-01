"""2D canvas rendering for general-solver adapters (fields, obstacles, probes, and summaries)."""

import math

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QBrush, QColor, QImage, QLinearGradient, QPen

from viz.chrome import theme


def _heat_rgb(norm_val):
    """Map [0, 1] onto a legible cool-warm diverging RGB tuple."""
    t = max(0.0, min(1.0, float(norm_val)))
    if t < 0.5:
        u = t * 2.0
        r = int(28 + (242 - 28) * u)
        g = int(78 + (244 - 78) * u)
        b = int(170 + (248 - 170) * u)
    else:
        u = (t - 0.5) * 2.0
        r = int(242 + (204 - 242) * u)
        g = int(244 + (62 - 244) * u)
        b = int(248 + (42 - 248) * u)
    return r, g, b


def _field_image(values, nx, ny, vmin, vmax):
    """Build a crisp QImage from a row-major flat field array."""
    span = vmax - vmin
    if span <= 1e-18:
        span = 1.0
    img = QImage(nx, ny, QImage.Format.Format_RGB32)
    total = len(values)
    for j in range(ny):
        row_off = j * nx
        for i in range(nx):
            idx = row_off + i
            v = values[idx] if idx < total else 0.0
            if not math.isfinite(v):
                r, g, b = 128, 128, 128
            else:
                r, g, b = _heat_rgb((v - vmin) / span)
            img.setPixel(i, ny - 1 - j, (255 << 24) | (r << 16) | (g << 8) | b)
    return img


def _draw_metric_line(metrics):
    items = []
    for k, v in list(metrics.items())[:4]:
        items.append(f"{k}={v:.3g}")
    return "  ".join(items)


def _draw_field_card(painter, rect, item, probes, ink):
    """Draw one 2D field heatmap panel with border, obstacle marker, microphones, and colour bar."""
    paper = QColor(theme.PAPER)
    painter.setBrush(QBrush(paper))
    painter.setPen(QPen(QColor(ink.red(), ink.green(), ink.blue(), 80), 1.0))
    painter.drawRoundedRect(rect, 6.0, 6.0)

    header = QRectF(rect.left() + 10, rect.top() + 6, rect.width() - 20, 20)
    painter.setPen(ink)
    painter.drawText(
        header,
        Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter,
        f"{item['name']}  ({item['kind']})",
    )

    bar_h = 10.0
    footer_h = 34.0
    plot = QRectF(
        rect.left() + 10,
        rect.top() + 28,
        max(10.0, rect.width() - 20),
        max(10.0, rect.height() - 28 - footer_h - bar_h),
    )

    nx = int(item.get("nx") or 0)
    ny = int(item.get("ny") or 0)
    field = item.get("field") or []
    if nx <= 0 or ny <= 0 or len(field) < nx * ny:
        side = max(1, int(math.isqrt(len(field))))
        nx = side
        ny = max(1, len(field) // side)
    vmin = float(item.get("vmin", 0.0))
    vmax = float(item.get("vmax", 1.0))
    img = _field_image(field, nx, ny, vmin, vmax)
    painter.drawImage(plot, img)
    painter.setPen(QPen(QColor(ink.red(), ink.green(), ink.blue(), 110), 1.0))
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.drawRect(plot)

    length = float(item.get("length") or 1.0)
    if length <= 0.0:
        length = 1.0
    ox = item.get("obstacle_x")
    oy = item.get("obstacle_y")
    osize = item.get("obstacle_size")
    if ox is not None and oy is not None and osize is not None:
        cx = plot.left() + (float(ox) / length) * plot.width()
        cy = plot.bottom() - (float(oy) / length) * plot.height()
        rx = (float(osize) / length) * plot.width()
        ry = (float(osize) / length) * plot.height()
        painter.setBrush(QBrush(QColor(40, 48, 56, 200)))
        painter.setPen(QPen(QColor("#ffffff"), 1.0))
        painter.drawRect(QRectF(cx - 0.5 * rx, cy - 0.5 * ry, rx, ry))

    for probe in probes:
        if probe.get("target") != item["name"]:
            continue
        px = probe.get("x")
        py = probe.get("y")
        if px is None or py is None:
            continue
        sx = plot.left() + (float(px) / length) * plot.width()
        sy = plot.bottom() - (float(py) / length) * plot.height()
        painter.setBrush(QBrush(QColor("#f59e0b")))
        painter.setPen(QPen(QColor("#111827"), 1.2))
        painter.drawEllipse(QPointF(sx, sy), 5.0, 5.0)
        painter.setPen(ink)
        painter.drawText(QPointF(sx + 7, sy + 4), str(probe["name"]))

    bar = QRectF(plot.left(), plot.bottom() + 6, plot.width(), bar_h)
    grad = QLinearGradient(bar.topLeft(), bar.topRight())
    for frac in (0.0, 0.25, 0.5, 0.75, 1.0):
        r, g, b = _heat_rgb(frac)
        grad.setColorAt(frac, QColor(r, g, b))
    painter.fillRect(bar, QBrush(grad))
    painter.setPen(QPen(QColor(ink.red(), ink.green(), ink.blue(), 80), 0.8))
    painter.drawRect(bar)

    metrics = item.get("metrics") or {}
    t_str = f"t={item.get('frame_time', 0.0):.4g} s"
    cap = f"{nx}x{ny}  {t_str}  min={vmin:.3g}  max={vmax:.3g}"
    meta_rect = QRectF(bar.left(), bar.bottom() + 2, bar.width(), 14)
    painter.setPen(QColor(ink.red(), ink.green(), ink.blue(), 190))
    painter.drawText(meta_rect, Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, cap)
    if metrics:
        m_rect = QRectF(bar.left(), bar.bottom() + 16, bar.width(), 14)
        painter.drawText(
            m_rect,
            Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter,
            _draw_metric_line(metrics),
        )


def _draw_summary_strip(painter, rect, items, ink):
    """Draw compact telemetry chips for non-grid adapters (couplings, probes, unified entities)."""
    if not items:
        return
    y = rect.top()
    painter.setPen(ink)
    x = rect.left()
    for item in items:
        text = f"{item['name']} ({item['kind']})"
        metrics = item.get("metrics") or {}
        if metrics:
            text += " · " + _draw_metric_line(metrics)
        elif item.get("source") and item.get("target"):
            text += f": {item['source']} -> {item['target']}"
        elif item.get("target"):
            text += f" @ {item['target']}"
        wide = painter.fontMetrics().horizontalAdvance(text) + 18
        if x + wide > rect.right() and x > rect.left():
            x = rect.left()
            y += 26
        if y + 22 > rect.bottom():
            break
        box = QRectF(x, y, min(wide, rect.width()), 22)
        painter.setBrush(QBrush(QColor(theme.PAPER)))
        painter.setPen(QPen(QColor(ink.red(), ink.green(), ink.blue(), 90), 1.0))
        painter.drawRoundedRect(box, 4.0, 4.0)
        painter.setPen(ink)
        painter.drawText(
            box.adjusted(8, 0, -8, 0),
            Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter,
            text,
        )
        x += box.width() + 8


def draw_general_solvers_2d(painter, rect, items, ink):
    """Render general-solver fields and entity summaries over `rect`."""
    if not items:
        return
    fields = [it for it in items if it.get("field")]
    probes = [it for it in items if it.get("kind") == "microphone"]
    others = [it for it in items if not it.get("field")]

    pad = 14.0
    area = QRectF(rect).adjusted(pad, pad + 18, -pad, -pad)
    painter.save()
    painter.fillRect(rect, QColor(theme.PAPER))
    painter.setPen(ink)
    painter.drawText(
        QRectF(rect.left() + pad, rect.top() + 4, rect.width() - 2 * pad, 18),
        Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter,
        f"General solver view: {len(items)} active entities ({len(fields)} field grids)",
    )

    strip_h = 56.0 if others else 0.0
    if fields:
        field_area = QRectF(area.left(), area.top(), area.width(), max(120.0, area.height() - strip_h))
        cols = 1 if len(fields) == 1 else 2
        rows = math.ceil(len(fields) / cols)
        gap = 12.0
        cw = (field_area.width() - gap * (cols - 1)) / cols
        ch = (field_area.height() - gap * (rows - 1)) / rows
        for idx, item in enumerate(fields):
            c = idx % cols
            r = idx // cols
            card = QRectF(
                field_area.left() + c * (cw + gap),
                field_area.top() + r * (ch + gap),
                cw,
                ch,
            )
            _draw_field_card(painter, card, item, probes, ink)
        if others:
            strip = QRectF(area.left(), field_area.bottom() + 8, area.width(), strip_h - 8)
            _draw_summary_strip(painter, strip, others, ink)
    else:
        _draw_summary_strip(painter, area, others, ink)
    painter.restore()
