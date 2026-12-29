"""The view of a scene's statistical systems: one panel for each.

A heat engine shows its P-V diagram, the run's path drawn over the quasi-static cycle, and a
histogram of its molecules' velocities along the axis beside Maxwell and Boltzmann's curve at
the gas's temperature. A lattice of spins shows its spins, up dark and down light, and its
averages. Every number is read from simulation.system_readings; the view computes no physics.
"""

from PySide6.QtCore import QPointF, QRectF, Qt, Signal
from PySide6.QtGui import QColor, QPainter, QPainterPath, QPen
from PySide6.QtWidgets import QMenu, QWidget

from viz.views import dye_grid_view, flow_view, optics_view, spin_view, wave_bench_view
from viz.chrome.formatting import number

MARGIN = 46


class SystemsView(QWidget):
    """Panels side by side, one per system, from the readings' plain rows. On an optical
    table a ray's source or an element is dragged, and a right click offers the what-ifs."""

    optics_dragged = Signal(str, str, str, float, float)  # table, "ray"/"element", name, x, y
    optics_what_if = Signal(str, str, bool)  # table, what-if, on
    bench_probed = Signal(str, str, float)  # wave bench, experiment, place in metres
    bench_what_if = Signal(str, str, bool)  # wave bench, what-if, on

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(360, 300)
        self._rows = []
        self._dragging = None  # (table, kind, name, the point grabbed, its place at the grab)
        self._probing = False  # a press on a wave bench's plot is held

    def overlay_shown(self):
        """A system's panel carries no field overlay."""
        return False

    def show_state(self, rows):
        """rows: system_readings rows, each a heat engine's, a spin lattice's or a spin system's."""
        self._rows = list(rows)
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        palette = self.palette()
        painter.fillRect(self.rect(), palette.base())
        ink = palette.text().color()
        if not self._rows:
            painter.setPen(ink)
            painter.drawText(self.rect(), Qt.AlignmentFlag.AlignCenter, "No systems in the scene")
            painter.end()
            return
        width = self.width() / len(self._rows)
        for k, row in enumerate(self._rows):
            box = QRectF(k * width, 0, width, self.height())
            if row["kind"] == "heat engine":
                self._engine(painter, box, row, ink)
            elif row["kind"] == "spin lattice":
                self._lattice(painter, box, row, ink)
            elif row["kind"] == "optical table":
                optics_view.paint_table(painter, box, row, ink)
            elif row["kind"] == "wave bench":
                wave_bench_view.paint_bench(painter, box, row, ink)
            elif row["kind"] == "fluid":
                self._fluid(painter, box, row, ink)
            elif row["kind"] == "dye grid":
                dye_grid_view.paint_grid(painter, box, row, ink)
            elif row["kind"] == "flow":
                flow_view.paint_flow(painter, box, row, ink)
            elif row["kind"] == "spin beam":
                spin_view.paint_beam(painter, box, row, ink)
            elif row["kind"] == "spin pairs":
                spin_view.paint_pairs(painter, box, row, ink)
            else:
                self._counted(painter, box, row, ink)
        painter.end()

    # --- an optical table: drags and what-ifs ------------------------------------------

    def _panel(self, point):
        if not self._rows:
            return None, None
        width = self.width() / len(self._rows)
        k = min(int(point.x() // width), len(self._rows) - 1)
        return self._rows[k], QRectF(k * width, 0, width, self.height())

    def _probe(self, event):
        """A press or drag on a wave bench's plot places that experiment's probe."""
        row, box = self._panel(event.position())
        if row is None or row["kind"] != "wave bench":
            return False
        hit = wave_bench_view.probe_hit(row, box, event.position())
        if hit is not None:
            self.bench_probed.emit(row["name"], hit[0], hit[1])
        return True

    def mousePressEvent(self, event):
        if self._probe(event):
            self._probing = True
            return
        row, box = self._panel(event.position())
        if row is None or row["kind"] != "optical table" or row.get("road"):
            return
        near = [(abs(p.x() - event.position().x()) + abs(p.y() - event.position().y()), kind,
                 name) for kind, name, p in optics_view.handles(row, box)]  # fmt: skip
        if near and min(near)[0] < 14:
            _, kind, name = min(near)
            grabbed = optics_view.table_point(row, box, event.position())
            if kind.startswith("fermat"):
                which = kind.split()[1]
                at = next(item for item in row["fermat"] if item["name"] == name)
                place = at[which]
            else:
                items = row["rays"] if kind == "ray" else row["elements"]
                at = next(item for item in items if item["name"] == name)
                place = at["start"] if kind == "ray" else at["centre"]
            self._dragging = (row["name"], kind, name, grabbed, place, box)

    def mouseMoveEvent(self, event):
        if self._probing:
            self._probe(event)
            return
        if self._dragging is None:
            return
        table, kind, name, grabbed, place, box = self._dragging
        row = next(r for r in self._rows if r["name"] == table)
        x, y = optics_view.table_point(row, box, event.position())
        self.optics_dragged.emit(table, kind, name, place[0] + x - grabbed[0],
                                 place[1] + y - grabbed[1])  # fmt: skip

    def mouseReleaseEvent(self, event):
        self._dragging = None
        self._probing = False

    def contextMenuEvent(self, event):
        row, _ = self._panel(event.pos())
        if row is not None and row["kind"] == "wave bench":
            menu = QMenu(self)
            action = menu.addAction("What if a reflection had no half-wave flip")
            action.setCheckable(True)
            action.setChecked("no half-wave flip" in row["what ifs"])
            action.setToolTip("Give every film's two reflections the positive sign of their "
                              "coefficients; the readings flag it")  # fmt: skip
            action.triggered.connect(
                lambda on, b=row["name"]: self.bench_what_if.emit(b, "no half-wave flip", on)
            )
            menu.exec(event.globalPos())
            return
        if row is None or row["kind"] != "optical table":
            return
        menu = QMenu(self)
        for what, label in (("colourless", "What if light had no colours"),
                            ("negative index", "What if an index could be negative")):  # fmt: skip
            action = menu.addAction(label)
            action.setCheckable(True)
            action.setChecked(what in row["what ifs"])
            action.setToolTip("Bend this law on the table; the readings flag it")
            action.triggered.connect(
                lambda on, w=what, t=row["name"]: self.optics_what_if.emit(t, w, on)
            )
        menu.exec(event.globalPos())

    # --- a heat engine -------------------------------------------------------------------

    def _engine(self, painter, box, row, ink):
        painter.setPen(ink)
        title = QRectF(box.left() + 6, box.top() + 4, box.width() - 12, 34)
        eta = row["finished"][-1]["efficiency"] if row["finished"] else None
        mean = "" if row["average"] is None else (
            f", mean {number(row['average'][0], 4)} ± {number(row['average'][1], 2)}"
        )  # fmt: skip
        last = "none yet" if eta is None else number(eta, 4)
        painter.drawText(title, Qt.AlignmentFlag.AlignLeft | Qt.TextFlag.TextWordWrap,
                         f"{row['name']}: {row['turns']} turns, last efficiency {last}{mean}; "
                         f"quasi-static {number(row['quasi-static efficiency'][0], 4)}")  # fmt: skip
        diagram = QRectF(box.left() + MARGIN, box.top() + 44, box.width() - MARGIN - 10,
                         0.58 * box.height() - 50)  # fmt: skip
        ideal = [(v * 1e6, p) for v, p in row["ideal path"]]
        run = [(v * 1e6, p) for v, p in row["path"]]
        points = ideal + run
        xs, ys = [x for x, _ in points], [y for _, y in points]
        frame = (min(xs), max(xs), 0.0, max(ys) * 1.05 or 1.0)
        self._axes(painter, diagram, frame, ink, "L (µm)", "F on the piston (N)")
        quiet = QColor(ink)
        quiet.setAlpha(90)
        self._line(painter, diagram, frame, ideal, QPen(quiet, 2, Qt.PenStyle.DashLine))
        self._line(painter, diagram, frame, run[-400:], QPen(QColor(30, 60, 160), 1))
        hist = QRectF(diagram.left(), diagram.bottom() + 40, diagram.width(),
                      box.bottom() - diagram.bottom() - 72)  # fmt: skip
        self._histogram(painter, hist, row["velocities"], ink)

    def _histogram(self, painter, box, histogram, ink):
        counts, expected, edges = histogram["counts"], histogram["expected"], histogram["edges"]
        top = max(max(counts), max(expected), 1.0) * 1.1
        frame = (edges[0], edges[-1], 0.0, top)
        self._axes(painter, box, frame, ink, "v along the axis (m/s)", "molecules")
        fill = QColor(30, 60, 160, 90)
        for k, count in enumerate(counts):
            a = self._map(box, frame, edges[k], count)
            b = self._map(box, frame, edges[k + 1], 0.0)
            painter.fillRect(QRectF(a, b), fill)
        centres = [0.5 * (edges[k] + edges[k + 1]) for k in range(len(counts))]
        curve = list(zip(centres, expected))
        self._line(painter, box, frame, curve, QPen(ink, 1.5))

    # --- a van der Waals fluid -----------------------------------------------------------

    def _fluid(self, painter, box, row, ink):
        painter.setPen(ink)
        share = "" if row["liquid share"] is None else f", liquid {number(row['liquid share'], 3)}"
        text = (f"{row['name']}: T/T_c = {number(row['t'], 4)}, V/V_c = {number(row['v'], 4)}, "
                f"P/P_c = {number(row['p'], 4)}{share}")  # fmt: skip
        painter.drawText(QRectF(box.left() + 6, box.top() + 4, box.width() - 12, 34),
                         Qt.AlignmentFlag.AlignLeft | Qt.TextFlag.TextWordWrap, text)  # fmt: skip
        area = QRectF(box.left() + MARGIN, box.top() + 44, box.width() - MARGIN - 10,
                      box.height() - 90)  # fmt: skip
        frame = (0.4, 4.4, 0.0, 2.0)
        self._axes(painter, area, frame, ink, "V/V_c", "P/P_c")
        quiet = QColor(ink)
        quiet.setAlpha(90)
        inside = [(v, p) for v, p in row["dome"] if frame[0] <= v <= frame[1]]
        self._line(painter, area, frame, inside, QPen(quiet, 1, Qt.PenStyle.DotLine))
        loop = [(v, p) for v, p in row["loop"] if frame[2] - 0.5 <= p <= frame[3]]
        self._line(painter, area, frame, loop, QPen(quiet, 1, Qt.PenStyle.DashLine))
        self._line(painter, area, frame, row["isotherm"], QPen(ink, 1.5))
        self._line(painter, area, frame, row["path"], QPen(QColor(30, 60, 160), 2))
        painter.setBrush(QColor(30, 60, 160))
        painter.drawEllipse(self._map(area, frame, row["v"], row["p"]), 4, 4)
        painter.setBrush(Qt.BrushStyle.NoBrush)

    # --- a counted system: solids, urns, a ring ------------------------------------------

    def _counted(self, painter, box, row, ink):
        painter.setPen(ink)
        averages = "; ".join(
            f"mean {key} {number(mean, 5)} ± {number(error, 2)}"
            for key, (mean, error) in row["averages"].items()
        )
        text = f"{row['name']}: tick {row['ticks']}, state {number(row['state now'], 5)}"
        painter.drawText(QRectF(box.left() + 6, box.top() + 4, box.width() - 12, 34),
                         Qt.AlignmentFlag.AlignLeft | Qt.TextFlag.TextWordWrap,
                         f"{text}; {averages}" if averages else text)  # fmt: skip
        history = row["history"]
        ticks = history["tick"]
        upper = QRectF(box.left() + MARGIN, box.top() + 44, box.width() - MARGIN - 10,
                       0.5 * box.height() - 60)  # fmt: skip
        lower = QRectF(upper.left(), upper.bottom() + 40, upper.width(),
                       box.bottom() - upper.bottom() - 72)  # fmt: skip
        quiet = QColor(ink)
        quiet.setAlpha(110)
        labels = row.get("labels", ("macrostate", "ln W"))
        for area, key, label in ((upper, "state", labels[0]), (lower, "log count", labels[1])):
            values = history[key]
            extra = [p for p in history["prediction"] if p is not None] if key == "state" else []
            low, high = min(values + extra), max(values + extra)
            frame = (ticks[0], max(ticks[-1], ticks[0] + 1), low, high if high > low else low + 1)
            self._axes(painter, area, frame, ink, "tick", label)
            self._line(painter, area, frame, list(zip(ticks, values)), QPen(QColor(30, 60, 160), 1))
            if extra:
                curve = [(t, p) for t, p in zip(ticks, history["prediction"]) if p is not None]
                self._line(painter, area, frame, curve, QPen(quiet, 2, Qt.PenStyle.DashLine))

    # --- a lattice of spins --------------------------------------------------------------

    def _lattice(self, painter, box, row, ink):
        painter.setPen(ink)
        text = (f"{row['name']}: t = {number(row['temperature'], 5)}, sweep {row['sweeps']}, "
                f"m = {number(row['magnetization now'], 4)}")  # fmt: skip
        painter.drawText(QRectF(box.left() + 6, box.top() + 4, box.width() - 12, 34),
                         Qt.AlignmentFlag.AlignLeft | Qt.TextFlag.TextWordWrap, text)  # fmt: skip
        grid = row.get("grid") or []
        if not grid:
            return
        side = min(box.width() - 12, box.height() - 50) / max(len(grid), len(grid[0]))
        for r, line in enumerate(grid):
            for c, spin in enumerate(line):
                shade = QColor(40, 40, 40) if spin > 0 else QColor(235, 235, 235)
                painter.fillRect(QRectF(box.left() + 6 + c * side, box.top() + 44 + r * side,
                                        side, side), shade)  # fmt: skip

    # --- drawing -------------------------------------------------------------------------

    @staticmethod
    def _map(box, frame, x, y):
        x0, x1, y0, y1 = frame
        u = box.left() + (x - x0) / ((x1 - x0) or 1.0) * box.width()
        v = box.bottom() - (y - y0) / ((y1 - y0) or 1.0) * box.height()
        return QPointF(u, v)

    def _axes(self, painter, box, frame, ink, x_label, y_label):
        painter.setPen(QPen(ink, 1))
        painter.drawRect(box)
        x0, x1, y0, y1 = frame
        painter.drawText(QPointF(box.left(), box.bottom() + 14), number(x0, 3))
        painter.drawText(QPointF(box.right() - 40, box.bottom() + 14), number(x1, 3))
        painter.drawText(QPointF(box.left() + box.width() / 2 - 40, box.bottom() + 28), x_label)
        painter.drawText(QPointF(box.left() - MARGIN + 2, box.top() + 10), number(y1, 3))
        painter.drawText(QPointF(box.left() - MARGIN + 2, box.bottom()), number(y0, 3))
        painter.drawText(QPointF(box.left() + 4, box.top() + 14), y_label)

    def _line(self, painter, box, frame, points, pen):
        if len(points) < 2:
            return
        path = QPainterPath(self._map(box, frame, *points[0]))
        for x, y in points[1:]:
            path.lineTo(self._map(box, frame, x, y))
        painter.setPen(pen)
        painter.drawPath(path)
