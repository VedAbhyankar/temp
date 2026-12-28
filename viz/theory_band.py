"""A thin band under the run bar (milestone A4): each subsystem of an adaptive world in a row, coloured by the theory
it is stepped in over the run, the run's end at the right; each crossing a tick. Hovering a crossing shows its edge,
its parameter and the margin across the step; hovering a stretch shows its theory and its margin at its end.

The band only reads the scene (simulation.solvers.handover.band) and hides itself where no system hands over.
"""

import math

from PySide6.QtCore import QRectF, Qt
from PySide6.QtGui import QColor, QPainter, QPen
from PySide6.QtWidgets import QToolTip, QWidget

from simulation.solvers import handover

ROW = 12  # px a subsystem
NAME = 70  # px for the subsystem's name
COLOURS = {"newtonian": "#9ec5e8", "special_relativistic": "#f0b37e"}
WORDS = {"newtonian": "Newtonian", "special_relativistic": "special relativity"}


class TheoryBand(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMouseTracking(True)
        self.data = None
        self.setVisible(False)

    def refresh(self, scene):
        self.data = handover.band(scene)
        self.setVisible(self.data is not None)
        if self.data is not None:
            self.setFixedHeight(4 + ROW * len(self.data["rows"]))
            self.update()

    def _x(self, t):
        width = max(1, self.width() - NAME - 6)
        return NAME + width * min(1.0, t / self.data["until"])

    def paintEvent(self, _event):
        if self.data is None:
            return
        painter = QPainter(self)
        painter.fillRect(self.rect(), QColor("#ffffff"))
        font = painter.font()
        font.setPointSizeF(8.0)
        painter.setFont(font)
        rows = {name: k for k, (name, _s) in enumerate(self.data["rows"])}
        for k, (name, stretches) in enumerate(self.data["rows"]):
            y = 2 + k * ROW
            painter.setPen(QColor("#222222"))
            painter.drawText(QRectF(2, y - 1, NAME - 4, ROW + 1), Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, name)
            for t0, t1, theory, _m, _s in stretches:
                x0, x1 = self._x(t0), max(self._x(t1), self._x(t0) + 1)
                painter.fillRect(QRectF(x0, y + 1, x1 - x0, ROW - 2), QColor(COLOURS.get(theory, "#cccccc")))
        painter.setPen(QPen(QColor("#b00020"), 2))
        for h in self.data["crossings"]:
            k = rows.get(h["subsystem"], 0)
            x = self._x(h["t"])
            painter.drawLine(int(x), 2 + k * ROW, int(x), 2 + (k + 1) * ROW)
        painter.end()

    def mouseMoveEvent(self, event):
        if self.data is None:
            return
        x, y = event.position().x(), event.position().y()
        k = int((y - 2) // ROW)
        if not 0 <= k < len(self.data["rows"]):
            return QToolTip.hideText()
        name, stretches = self.data["rows"][k]
        near = [h for h in self.data["crossings"] if h["subsystem"] == name and abs(self._x(h["t"]) - x) <= 4]
        if near:
            h = near[0]
            m0, m1 = h["margins"]
            text = (f"{name} crosses at t = {h['t']:.6g} s (estimate)\n"
                    f"edge {WORDS.get(h['from'], h['from'])} -> {WORDS.get(h['to'], h['to'])}\n"
                    f"parameter {h['symbol'] or '-'} = {h['beta']:.4g}" +
                    (f", correction {h['correction']:.4g} against the share {h['share']:g}\n" if h["correction"]
                     is not None else "\n") + f"margin {m0:.4g} -> {m1:.4g}")
        else:
            here = [s for s in stretches if self._x(s[0]) <= x <= self._x(s[1]) + 1]
            if not here:
                return QToolTip.hideText()
            t0, t1, theory, m, symbol = here[0]
            margin = "no term read" if m == math.inf else f"{m:.4g} ({symbol})"
            text = f"{name}: {WORDS.get(theory, theory)} from {t0:.6g} s to {t1:.6g} s\nmargin at its end {margin}"
        QToolTip.showText(event.globalPosition().toPoint(), text, self)
