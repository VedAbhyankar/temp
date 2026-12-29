"""The directed phase diagram of any program in the sandbox (Show > Phase portrait, or a program's
`show phase_portrait`): one (q, p) panel a degree of freedom, as `world.py phase` draws it.

Each panel: the run so far as a path with arrowheads evenly spaced in time, the flow of the equations as short grey
arrows, the separatrices dashed, saddles and centres marked, the start, the state now and each watch's firing. A panel
with no flow says why under it. Every number is read from simulation.phase_diagram; the view computes no physics.
Dark text on white, as every view.
"""

import math

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QPainter, QPen, QPolygonF
from PySide6.QtWidgets import QWidget

from simulation.epistemic import phase_diagram

MOST = 6  # panels shown at once: the followed body's first
PATH, FLOW, SEPARATRIX, MARK, START, FAINT = (QColor("#1d5fc8"), QColor("#a7b0bb"), QColor("#c0392b"),
                                              QColor("#c2185b"), QColor("#17734a"), QColor("#5a6470"))
ARROWS = 8


def model(scene, names=None, focus=None, kept=None, time=None):
    """The panels to draw, read from simulation.phase_diagram; `kept` is reused while the run has not moved on."""
    if kept is not None and kept.get("time") == time:
        return kept
    try:
        found = phase_diagram.panels(scene, names, flow=False)
        moving = [p for p in found if len({(q, v) for _, q, v in p["path"]}) > 1] or found
        if focus:
            moving.sort(key=lambda p: not p["name"].startswith(focus))
        shown = phase_diagram.panels(scene, names, [p["name"] for p in moving[:MOST]]) if moving else []
    except (ValueError, ArithmeticError, TypeError, KeyError) as failure:
        return {"time": time, "panels": [], "failure": str(failure)}
    return {"time": time, "panels": shown, "hidden": max(0, len(moving) - MOST), "failure": None}


class PhaseDiagramView(QWidget):
    """The panels of model(), in a grid."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(480, 360)
        self._model = None

    def overlay_shown(self):
        return False

    def show_state(self, shown):
        self._model = shown
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.fillRect(self.rect(), QColor("white"))
        ink = QColor("#1b1f24")
        panels = (self._model or {}).get("panels") or []
        if not panels:
            painter.setPen(ink)
            why = (self._model or {}).get("failure") or "No moving body and no coordinate to draw yet"
            painter.drawText(self.rect(), Qt.AlignmentFlag.AlignCenter, why)
            painter.end()
            return
        cols = 1 if len(panels) == 1 else 2 if len(panels) <= 4 else 3
        rows = math.ceil(len(panels) / cols)
        w, h = self.width() / cols, (self.height() - 18) / rows
        for n, p in enumerate(panels):
            box = QRectF((n % cols) * w + 64, 18 + (n // cols) * h + 26, w - 80, h - 26 - 58)
            self._panel(painter, box, p, ink)
        painter.setPen(FAINT)
        hidden = self._model.get("hidden")
        key = "blue: the run, arrows every 1/8 of it; grey: the flow; red dashed: separatrix; pink: watches"
        painter.drawText(QPointF(8, 14), key + (f"; {hidden} more panels in `world.py phase`" if hidden else ""))
        painter.end()

    def _panel(self, painter, box, p, ink):
        q0, q1, p0, p1 = p["box"]

        def at(q, v):
            return QPointF(box.left() + (q - q0) / (q1 - q0) * box.width(),
                           box.top() + (p1 - v) / (p1 - p0) * box.height())

        painter.setPen(QPen(FAINT, 1))
        painter.drawRect(box)
        painter.save()
        painter.setClipRect(box)
        if p["field"]:
            cell = min(box.width() / phase_diagram.GRID[0], box.height() / phase_diagram.GRID[1])
            sx, sy = box.width() / (q1 - q0), box.height() / (p1 - p0)
            sizes = [math.hypot(dq * sx, dp * sy) for _, _, dq, dp in p["field"]]
            top = max(sizes) or 1.0
            for (q, v, dq, dp), size in zip(p["field"], sizes):
                if size > 0.0:
                    length = 0.72 * cell * (0.35 + 0.65 * math.sqrt(size / top))
                    u = QPointF(dq * sx / size, -dp * sy / size)
                    _arrow(painter, at(q, v) - 0.5 * length * u, length * u, FLOW, 1.0, 4.0)
        pen = QPen(SEPARATRIX, 1.4)
        pen.setStyle(Qt.PenStyle.DashLine)
        painter.setPen(pen)
        for line in p["separatrix"]:
            painter.drawPolyline(QPolygonF([at(q, v) for q, v in line]))
        path = p["path"]
        painter.setPen(QPen(PATH, 1.8))
        painter.drawPolyline(QPolygonF([at(q, v) for _, q, v in path]))
        t0, t1 = path[0][0], path[-1][0]
        if t1 > t0 and len(path) > 4:
            for k in range(ARROWS):
                t = t0 + (t1 - t0) * (k + 0.5) / ARROWS
                j = min(range(len(path)), key=lambda i: abs(path[i][0] - t))
                d = at(*path[min(len(path) - 1, j + 2)][1:]) - at(*path[max(0, j - 2)][1:])
                size = math.hypot(d.x(), d.y())
                if size > 0.3:
                    u = d / size
                    _arrow(painter, at(*path[j][1:]) - 5 * u, 10 * u, PATH, 1.8, 8.0)
        painter.restore()
        for q, v, kind in p["fixed"]:
            painter.setPen(QPen(SEPARATRIX if kind == "saddle" else ink, 1.6))
            painter.setBrush(QColor("white"))
            point = at(q, v)
            if kind == "saddle":
                painter.drawPolygon(QPolygonF([point + QPointF(0, -5), point + QPointF(5, 0), point + QPointF(0, 5),
                                               point + QPointF(-5, 0)]))
            else:
                painter.drawEllipse(point, 4, 4)
            painter.drawText(point + QPointF(-14, -8), kind)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(START)
        painter.drawEllipse(at(*path[0][1:]), 4.5, 4.5)
        painter.setBrush(ink)
        end = at(*path[-1][1:])
        painter.drawRect(QRectF(end.x() - 4.5, end.y() - 4.5, 9, 9))
        for n, (label, q, v, t) in enumerate(p["marks"][:6]):
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(MARK)
            point = at(q, v)
            painter.drawEllipse(point, 3.6, 3.6)
            painter.setPen(MARK)
            painter.drawText(point + QPointF(7, -9 - 12 * n), f"{label}, t = {t:.4g} s")
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.setPen(FAINT)
        for k in range(5):  # the ends and the quarters of each range, with units
            q = q0 + (q1 - q0) * k / 4
            v = p0 + (p1 - p0) * k / 4
            q = 0.0 if abs(q) < 1e-9 * (q1 - q0) else q
            v = 0.0 if abs(v) < 1e-9 * (p1 - p0) else v
            painter.drawText(QPointF(at(q, p0).x() - 18, box.bottom() + 14), f"{q:.3g}")
            painter.drawText(QPointF(box.left() - 60, at(q0, v).y() + 4), f"{v:.3g}")
        painter.setPen(ink)
        painter.drawText(QPointF(box.center().x() - 40, box.bottom() + 30), f"{p['q_label']} ({p['q_unit']})")
        painter.drawText(QPointF(box.left() - 56, box.top() - 8), f"{p['p_label']} ({p['p_unit']})")
        painter.drawText(QPointF(box.right() - 8 * len(p["name"]), box.top() - 8), p["name"])
        note = ("Path only: " + p["note"]) if p["note"] else (
            "Flow with the other coordinates held at their values now." if p.get("held") else "")
        if note:
            painter.setPen(FAINT)
            painter.drawText(QRectF(box.left() - 56, box.bottom() + 34, box.width() + 56, 28),
                             Qt.TextFlag.TextWordWrap, note)


def _arrow(painter, start, delta, colour, width, head):
    size = math.hypot(delta.x(), delta.y())
    if size < 1e-9:
        return
    u = delta / size
    tip = start + delta
    n = QPointF(-u.y(), u.x())
    painter.setPen(QPen(colour, width))
    painter.drawLine(start, tip - 0.6 * head * u)
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(colour)
    painter.drawPolygon(QPolygonF([tip, tip - head * u + 0.5 * head * n, tip - head * u - 0.5 * head * n]))
    painter.setBrush(Qt.BrushStyle.NoBrush)
