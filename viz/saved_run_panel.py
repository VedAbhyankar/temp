"""A preset's saved run, played (decision 6 of docs/plans/decisions.md).

A preset whose full run takes longer than a preset may keeps a short live run and ships its full
run saved (simulation.presets.saved_runs). The Saved run page plays it: Play runs its frames on
the page's own clock at the speed chosen, the slider picks any frame, and the page reads out the
clock, each body's position and velocity and the system's energy and angular momentum, each with
its range, at the frame shown, beside the readings kept at the moments the explainer quotes. Its
heading names the run's seed and the code that made it. A run saved by code since changed (its
content hash differs) is not played: the page says so and names the command that saves it again.
SavedRunOverlay draws each body's saved path up to the frame shown, and a ring where it is then,
over the plane; the live scene is left as it is.

Reading only: every number is the saved run's, recorded by the simulation.
"""

from PySide6.QtCore import QPointF, Qt, QTimer
from PySide6.QtGui import QColor, QPen
from PySide6.QtWidgets import (
    QComboBox,
    QHBoxLayout,
    QLabel,
    QPlainTextEdit,
    QPushButton,
    QSlider,
    QVBoxLayout,
    QWidget,
)

from simulation.presets import saved_runs
from viz.formatting import figure_text

TICK_MS = 50  # the page's clock
SPEEDS = (("1 s a second", 1.0), ("5 s a second", 5.0), ("20 s a second", 20.0))
RING = 6.0  # pixels: the radius of the ring at a body's saved place
PATH_COLOUR = QColor(70, 70, 160)


def _figure(pair, unit):
    """A frame's [value, range], or one per component, as a figure for figure_text."""
    if pair is None:
        return None
    if isinstance(pair[0], list):
        return {
            "unit": unit,
            "axes": len(pair),
            "components": [{"value": v, "radius": r} for v, r in pair],
        }
    return {"value": pair[0], "radius": pair[1], "unit": unit}


def frame_lines(frame):
    """A saved frame in words: the clock, each body, the system's energy and angular momentum."""
    lines = [f"t = {frame['t']:.6g} s"]
    for name in frame["x"]:
        x = figure_text(_figure(frame["x"][name], "m"))
        v = figure_text(_figure(frame["v"][name], "m/s"))
        lines.append(f"{name}: x = {x}, v = {v}")
    if frame["energy"] is not None:
        lines.append(f"energy {figure_text(_figure(frame['energy'], 'J'))}")
    if frame["angular_momentum"] is not None:
        found = _figure(frame["angular_momentum"], "kg m^2/s")
        lines.append(f"angular momentum {figure_text(found)}")
    return lines


def moment_lines(moment):
    """The readings kept at a moment, in words, as tools/run_preset.py --saved prints them."""
    lines = [f"{moment['label']}: t = {figure_text(moment['time'], 8)}"]
    for body in moment["bodies"]:
        lines.append(
            f"  {body['name']}: x = {figure_text(body['x'])}, v = {figure_text(body['v'])}"
        )
    for key in ("mechanical", "angular_momentum"):
        found = moment["system"].get(key)
        if found is not None:
            start = figure_text(moment["system"][f"{key}_start"])
            lines.append(f"  system {key}: {figure_text(found)} (start {start})")
    for law in moment["laws"]:
        lines.append(f"  law {law['law']}: {law['verdict']}")
    return lines


class SavedRunPanel(QWidget):
    """Plays the saved run of the preset shown; `found` is the run, or None."""

    def __init__(self, changed=lambda: None):
        super().__init__()
        self.found = None
        self.refusal = ""  # why a preset's saved run is not played, shown on the page
        self.sizing = None  # the saved run the preview reads its extents from, played or not
        self.index = 0
        self.changed = changed  # called when the frame shown changes, to redraw the views
        self.heading = QLabel()
        self.heading.setWordWrap(True)
        self.play_button = QPushButton("Play the saved run")
        self.play_button.clicked.connect(self.toggle)
        self.speed = QComboBox()
        for text, value in SPEEDS:
            self.speed.addItem(text, value)
        self.speed.setCurrentIndex(1)
        self.slider = QSlider(Qt.Orientation.Horizontal)
        self.slider.valueChanged.connect(self.show_frame)
        self.now = QPlainTextEdit()
        self.now.setReadOnly(True)
        self.moments = QPlainTextEdit()
        self.moments.setReadOnly(True)
        row = QHBoxLayout()
        row.addWidget(self.play_button)
        row.addWidget(self.speed)
        row.addWidget(self.slider, 1)
        layout = QVBoxLayout(self)
        layout.addWidget(self.heading)
        layout.addLayout(row)
        layout.addWidget(self.now, 1)
        layout.addWidget(QLabel("Kept at the moments the explainer quotes:"))
        layout.addWidget(self.moments, 2)
        self._timer = QTimer(self)
        self._timer.setInterval(TICK_MS)
        self._timer.timeout.connect(self._tick)
        self._played = 0.0

    def show_run(self, preset):
        """Load the saved run of `preset`, or none; shown from its first frame."""
        self.pause()
        self.found = self.sizing = None
        refusal = ""
        if preset is not None and preset.saved is not None:
            self.found = saved_runs.load(preset.key)
            if self.found is None:
                refusal = (f"{preset.key}'s saved run is not in the repository: run "
                           f"python tools/run_preset.py {preset.key} --record.")  # fmt: skip
            self.sizing = self.found  # read for the preview's extents, played or not
            if self.found is not None and not saved_runs.made_by_this_code(self.found):
                # A run saved by code since changed is not played: its readings may not be
                # this code's. The page says so and names the command that saves it again.
                refusal = f"Not played: the {saved_runs.provenance(self.found)}."
                self.found = None
        self.refusal = refusal
        if self.found is None:
            self.heading.setText(refusal)
            self.slider.setRange(0, 0)
            self.now.setPlainText("")
            self.moments.setPlainText("")
            self.changed()
            return
        self.heading.setText(
            f"The full run, {self.found['stop']} s, computed once and saved: "
            f"{saved_runs.provenance(self.found)}. The live scene stops sooner, to run within "
            "two minutes; this page plays the saved one."
        )
        self.moments.setPlainText(
            "\n".join(line for m in self.found["moments"] for line in moment_lines(m))
        )
        self.slider.blockSignals(True)
        self.slider.setRange(0, len(self.found["frames"]) - 1)
        self.slider.setValue(0)
        self.slider.blockSignals(False)
        self.show_frame(0)

    @property
    def offered(self):
        """Whether the page is shown: a saved run to play, or the reason one is not played."""
        return self.found is not None or bool(self.refusal)

    @property
    def frame(self):
        return None if self.found is None else self.found["frames"][self.index]

    def show_frame(self, index):
        if self.found is None:
            return
        self.index = max(0, min(index, len(self.found["frames"]) - 1))
        self._played = self.found["frames"][self.index]["t"]
        if self.slider.value() != self.index:
            self.slider.blockSignals(True)
            self.slider.setValue(self.index)
            self.slider.blockSignals(False)
        self.now.setPlainText("\n".join(frame_lines(self.frame)))
        self.changed()

    @property
    def playing(self):
        return self._timer.isActive()

    def toggle(self):
        self.pause() if self.playing else self.play()

    def play(self):
        if self.found is None:
            return
        if self.index >= len(self.found["frames"]) - 1:
            self.show_frame(0)
        self._timer.start()
        self.play_button.setText("Pause")

    def pause(self):
        self._timer.stop()
        self.play_button.setText("Play the saved run")

    def _tick(self):
        self._played += self.speed.currentData() * TICK_MS / 1000.0
        frames = self.found["frames"]
        index = self.index
        while index + 1 < len(frames) and frames[index + 1]["t"] <= self._played:
            index += 1
        played = self._played
        self.show_frame(index)
        self._played = played
        if index >= len(frames) - 1:
            self.pause()


class SavedRunOverlay:
    """Each body's saved path to the frame shown, and a ring where it is then (plane view)."""

    def __init__(self, panel):
        self.panel = panel

    def show_state(self, snapshot):
        pass

    def points(self):
        """Every saved place, so that a fitted view holds the whole saved run."""
        found = self.panel.found
        if found is None:
            return []
        return [
            [c[0] for c in frame["x"][name]] for frame in found["frames"] for name in frame["x"]
        ]

    def paint(self, painter, projection, view):
        found = self.panel.found
        if found is None:
            return
        frames = found["frames"][: self.panel.index + 1]
        ink = view.palette().text().color()
        for name in frames[0]["x"]:
            screen = [
                QPointF(*projection.to_screen(*(c[0] for c in frame["x"][name])))
                for frame in frames
            ]
            painter.setPen(QPen(PATH_COLOUR, 1.4, Qt.PenStyle.DotLine))
            for start, end in zip(screen, screen[1:]):
                painter.drawLine(start, end)
            painter.setPen(QPen(PATH_COLOUR, 2.0))
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.drawEllipse(screen[-1], RING, RING)
            painter.setPen(ink)
            painter.drawText(
                screen[-1] + QPointF(RING + 3.0, RING + 12.0), f"{name}, saved"
            )  # below its live label
