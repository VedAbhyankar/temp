"""The Gas panel's two pictures of the chosen gas: the histogram of its speeds with Maxwell and
Boltzmann's curve over it, and the gauge board with the pressure on each wall, the temperature
and Z. Drawing only: every bin, count, curve point and gauge value is read by
simulation.gas_readings (speed_histogram, gauges) as plain numbers.

Dark text on white. The histogram's bars carry whiskers of ±√n, the counting error of each bin;
the curve carries a band of ±√ of its expected count in a bin.
"""

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QBrush, QColor, QFont, QPainter, QPainterPath, QPen, QPolygonF
from PySide6.QtWidgets import QWidget

from viz.chrome.formatting import number, ticks

BAR = QColor("#9ecae1")  # the discs' counts
CURVE = "#D55E00"  # the law's expected count, with its band
MEASURED = QColor("#08519c")
INK = QColor(20, 20, 20)
PAPER = QColor(255, 255, 255)
LEFT, RIGHT, TOP, BOTTOM = 56, 14, 44, 38  # pixels
EMPTY_HISTOGRAM = "A gas's speeds are drawn here."
EMPTY_GAUGES = "A gas's gauges are drawn here."


def _unread(d):
    """Why the gauges give no pressure: a leaking gas has no steady count (A12.34)."""
    if d.get("leaks"):
        return "pressures and Z: none, the walls leak and the count of discs falls (A12.34)"
    return "pressures and Z: after the settling time"


def _blocks(d):
    """Where each σ comes from: the block average over the pressures' window (A12.6)."""
    start, end = d["window"]
    return f"σ: block-averaged standard error over t = {number(start, 3)} to {number(end, 3)} s (A12.6)"


def _frame(painter, rect, x_ticks, y_ticks, map_x, map_y):
    quiet = QColor(INK)
    quiet.setAlpha(45)
    painter.setPen(QPen(quiet, 1.0))
    for value in y_ticks:
        y = map_y(value)
        painter.drawLine(QPointF(rect.left(), y), QPointF(rect.right(), y))
    painter.setPen(INK)
    for value in y_ticks:
        painter.drawText(QRectF(0, map_y(value) - 8, LEFT - 6, 16),
                         Qt.AlignmentFlag.AlignRight, number(value, 4))  # fmt: skip
    for value in x_ticks:
        painter.drawText(QRectF(map_x(value) - 30, rect.bottom() + 4, 60, 16),
                         Qt.AlignmentFlag.AlignCenter, number(value, 4))  # fmt: skip
    painter.setPen(QPen(INK, 1.0))
    painter.drawRect(rect)


class SpeedHistogram(QWidget):
    """The speeds of one gas's discs in bins, with the law's curve and both counting errors."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(420, 330)
        self._data = None
        self._name = ""

    def show_state(self, name, data):
        """name: the gas; data: gas_readings.speed_histogram's reading, None for none."""
        self._name, self._data = name, data
        self.update()

    def text(self):
        """The words drawn, for the tests."""
        d = self._data
        if d is None:
            return EMPTY_HISTOGRAM
        return (f"{self._name}: speeds of {d['count']} discs now, bars with ±√n; {d['form']} "
                f"curve at {number(d['temperature'], 6)} K ({d['temperature_label']}) with its "
                "±√n band")  # fmt: skip

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.fillRect(self.rect(), PAPER)
        painter.setPen(INK)
        if self._data is None:
            painter.drawText(self.rect(), Qt.AlignmentFlag.AlignCenter, EMPTY_HISTOGRAM)
            painter.end()
            return
        d = self._data
        rect = QRectF(LEFT, TOP, self.width() - LEFT - RIGHT, self.height() - TOP - BOTTOM)
        peak = max([c + e for c, e in zip(d["counts"], d["errors"])]
                   + [p["high"] for p in d["curve"]] + [1.0])  # fmt: skip
        top = 1.08 * peak
        edges, last = d["edges"], d["edges"][-1]

        def map_x(v):
            return rect.left() + rect.width() * v / last

        def map_y(n):
            return rect.bottom() - rect.height() * n / top

        _frame(painter, rect, ticks(0.0, last, 6), ticks(0.0, top, 5), map_x, map_y)
        painter.save()
        painter.setClipRect(rect.adjusted(-1, -1, 1, 1))
        painter.setPen(QPen(MEASURED, 1.0))
        painter.setBrush(QBrush(BAR))
        for i, count in enumerate(d["counts"]):
            painter.drawRect(QRectF(QPointF(map_x(edges[i]), map_y(count)),
                                    QPointF(map_x(edges[i + 1]), rect.bottom())))  # fmt: skip
        painter.setPen(QPen(INK, 1.4))
        for i, (count, error) in enumerate(zip(d["counts"], d["errors"])):  # ±√n whiskers
            x = map_x(0.5 * (edges[i] + edges[i + 1]))
            painter.drawLine(QPointF(x, map_y(count - error)), QPointF(x, map_y(count + error)))
            for level in (count - error, count + error):
                painter.drawLine(QPointF(x - 3, map_y(level)), QPointF(x + 3, map_y(level)))
        band = QColor(CURVE)
        band.setAlpha(55)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QBrush(band))
        upper = [QPointF(map_x(p["speed"]), map_y(p["high"])) for p in d["curve"]]
        lower = [QPointF(map_x(p["speed"]), map_y(p["low"])) for p in reversed(d["curve"])]
        painter.drawPolygon(QPolygonF(upper + lower))
        path = QPainterPath(QPointF(map_x(d["curve"][0]["speed"]), map_y(d["curve"][0]["count"])))
        for p in d["curve"][1:]:
            path.lineTo(QPointF(map_x(p["speed"]), map_y(p["count"])))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.setPen(QPen(QColor(CURVE), 2.2))
        painter.drawPath(path)
        painter.setPen(QPen(QColor(CURVE), 1.0, Qt.PenStyle.DashLine))
        painter.drawLine(QPointF(map_x(d["peak"]), rect.top()), QPointF(map_x(d["peak"]), rect.bottom()))
        painter.restore()
        painter.setPen(INK)
        painter.drawText(QRectF(LEFT, 2, rect.width(), 18), Qt.AlignmentFlag.AlignLeft,
                         f"{self._name}: speeds of {d['count']} discs now ({d['label']}), "
                         "bars with whiskers ±√n, the counting error of each bin")  # fmt: skip
        painter.drawText(QRectF(LEFT, 22, rect.width(), 18), Qt.AlignmentFlag.AlignLeft,
                         f"{d['form']} curve at T = {number(d['temperature'], 6)} K "
                         f"({d['temperature_label']}), band ±√n of its expected count; "
                         f"dashed: the peak {number(d['peak'], 4)} m/s")  # fmt: skip
        painter.drawText(QRectF(LEFT, rect.bottom() + 20, rect.width(), 16),
                         Qt.AlignmentFlag.AlignCenter, "speed (m/s); height: discs per bin")  # fmt: skip
        painter.end()


class GaugeBoard(QWidget):
    """One gas's pressure on each wall with its standard error, its temperature, and Z beside
    the equation of state's value and the ideal gas's 1."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(380, 330)
        self._data = None
        self._name = ""

    def show_state(self, name, data):
        """name: the gas; data: gas_readings.gauges's reading, None for none."""
        self._name, self._data = name, data
        self.update()

    def lines(self):
        """The gauge board's words, a line each, for the tests."""
        d = self._data
        if d is None:
            return [EMPTY_GAUGES]
        found = [f"{self._name}: temperature {number(d['temperature'], 6)}"
                 + (f" ± {number(d['temperature_error'], 2)}" if d["temperature_error"] else "")
                 + f" K ({d['temperature_label']}); from the kinetic energy now "
                 f"{number(d['temperature_now'], 6)} K"]  # fmt: skip
        if not d["walls"]:
            return found + [_unread(d)]
        found += [f"{w['name']}: {number(w['value'], 5)} ± {number(w['error'], 2)} {d['unit']}"
                  for w in d["walls"]]  # fmt: skip
        found.append(_blocks(d))
        z = d["z"]
        found.append(f"Z at {z['where']}, packing {number(z['packing'], 4)}: "
                     f"{number(z['value'], 4)} ± {number(z['error'], 2)}; {z['model']} "
                     f"{number(z['model_value'], 4)}: {z['verdict']}; ideal 1: {z['ideal_verdict']}")  # fmt: skip
        return found

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.fillRect(self.rect(), PAPER)
        painter.setPen(INK)
        if self._data is None:
            painter.drawText(self.rect(), Qt.AlignmentFlag.AlignCenter, EMPTY_GAUGES)
            painter.end()
            return
        d = self._data
        bold = QFont(painter.font())
        bold.setBold(True)
        y = 4.0
        painter.setFont(bold)
        painter.drawText(QRectF(8, y, self.width() - 16, 18), Qt.AlignmentFlag.AlignLeft,
                         f"{self._name}: temperature")  # fmt: skip
        painter.setFont(QFont(bold.family(), bold.pointSize()))
        y += 20
        error = f" ± {number(d['temperature_error'], 2)}" if d["temperature_error"] else ""
        painter.drawText(QRectF(8, y, self.width() - 16, 18), Qt.AlignmentFlag.AlignLeft,
                         f"T = {number(d['temperature'], 6)}{error} K, {d['temperature_label']}; "
                         f"from the kinetic energy now {number(d['temperature_now'], 6)} K")  # fmt: skip
        y += 24
        if not d["walls"]:
            painter.drawText(QRectF(8, y, self.width() - 16, 18), Qt.AlignmentFlag.AlignLeft,
                             _unread(d))  # fmt: skip
            painter.end()
            return
        y = self._walls(painter, d, y, bold)
        self._z(painter, d["z"], y + 4, bold)
        painter.end()

    def _walls(self, painter, d, y, bold):
        """A bar for each wall's pressure with its ±σ whisker, and the mean as a dashed line."""
        painter.setFont(bold)
        painter.drawText(QRectF(8, y, self.width() - 16, 18), Qt.AlignmentFlag.AlignLeft,
                         f"pressure on each wall ({d['unit']}), whisker ±σ")  # fmt: skip
        painter.setFont(QFont(bold.family(), bold.pointSize()))
        y += 22
        left, right = 112.0, self.width() - 150.0
        top = 1.15 * max(w["value"] + w["error"] for w in d["walls"])

        def map_x(value):
            return left + (right - left) * value / top

        for wall in d["walls"]:
            painter.setPen(INK)
            painter.drawText(QRectF(8, y, left - 14, 18), Qt.AlignmentFlag.AlignRight, wall["name"])
            painter.setPen(QPen(MEASURED, 1.0))
            painter.setBrush(QBrush(BAR))
            painter.drawRect(QRectF(QPointF(left, y + 2), QPointF(map_x(wall["value"]), y + 16)))
            painter.setPen(QPen(INK, 1.6))
            centre = y + 9
            low, high = map_x(wall["value"] - wall["error"]), map_x(wall["value"] + wall["error"])
            painter.drawLine(QPointF(low, centre), QPointF(high, centre))
            for x in (low, high):
                painter.drawLine(QPointF(x, centre - 4), QPointF(x, centre + 4))
            painter.drawText(QRectF(right + 8, y, 150, 18), Qt.AlignmentFlag.AlignLeft,
                             f"{number(wall['value'], 4)} ± {number(wall['error'], 2)}")  # fmt: skip
            y += 22
        painter.setPen(QPen(QColor(CURVE), 1.4, Qt.PenStyle.DashLine))
        painter.drawLine(QPointF(map_x(d["mean"]), y - 22 * len(d["walls"]) + 1),
                         QPointF(map_x(d["mean"]), y))  # fmt: skip
        painter.setPen(INK)
        painter.drawText(QRectF(8, y, self.width() - 16, 18), Qt.AlignmentFlag.AlignLeft,
                         f"dashed: the mean {number(d['mean'], 5)} ± {number(d['mean_error'], 2)} "
                         f"{d['unit']}, impulse per {'length' if d['axes'] == 2 else 'area'} "
                         "and time")  # fmt: skip
        y += 20
        line = QRectF(8, y, self.width() - 16, 18)
        painter.drawText(line, Qt.AlignmentFlag.AlignLeft, _blocks(d))
        return y + 22

    def _z(self, painter, z, y, bold):
        """Z = P V / (N k T) measured with its error, beside the model's value and the ideal 1."""
        painter.setFont(bold)
        painter.setPen(INK)
        painter.drawText(QRectF(8, y, self.width() - 16, 18), Qt.AlignmentFlag.AlignLeft,
                         f"Z = P V / (N k T) at {z['where']}, packing {number(z['packing'], 4)}")  # fmt: skip
        painter.setFont(QFont(bold.family(), bold.pointSize()))
        y += 32
        values = [1.0, z["model_value"], z["value"] - z["error"], z["value"] + z["error"]]
        low, high = min(values), max(values)
        pad = 0.15 * (high - low) or 0.1
        low, high = low - pad, high + pad
        left, right = 24.0, self.width() - 24.0

        def map_x(value):
            return left + (right - left) * (value - low) / (high - low)

        painter.setPen(QPen(INK, 1.0))
        painter.drawLine(QPointF(left, y), QPointF(right, y))
        for value in ticks(low, high, 6):
            painter.drawLine(QPointF(map_x(value), y), QPointF(map_x(value), y + 4))
            painter.drawText(QRectF(map_x(value) - 30, y + 5, 60, 16),
                             Qt.AlignmentFlag.AlignCenter, number(value, 4))  # fmt: skip
        painter.setPen(QPen(MEASURED, 2.4))  # the measured Z with its error
        painter.drawLine(QPointF(map_x(z["value"] - z["error"]), y), QPointF(map_x(z["value"] + z["error"]), y))
        painter.setBrush(QBrush(MEASURED))
        painter.drawEllipse(QPointF(map_x(z["value"]), y), 4.5, 4.5)
        painter.setPen(QPen(QColor(CURVE), 2.0))  # the equation of state's Z
        painter.setBrush(QBrush(QColor(CURVE)))
        x = map_x(z["model_value"])
        painter.drawPolygon(QPolygonF([QPointF(x, y - 7), QPointF(x + 6, y), QPointF(x, y + 7),
                                       QPointF(x - 6, y)]))  # fmt: skip
        painter.setPen(QPen(INK, 1.6, Qt.PenStyle.DashLine))  # the ideal gas's 1
        painter.drawLine(QPointF(map_x(1.0), y - 12), QPointF(map_x(1.0), y + 12))
        painter.setPen(INK)
        painter.drawText(
            QRectF(8, y + 26, self.width() - 16, 36), Qt.AlignmentFlag.AlignLeft | Qt.TextFlag.TextWordWrap,
            f"measured {number(z['value'], 4)} ± {number(z['error'], 2)} (circle); {z['model']} "
            f"{number(z['model_value'], 4)} (diamond): {z['verdict']}; the ideal gas's 1 "
            f"(dashed): {z['ideal_verdict']}")  # fmt: skip
