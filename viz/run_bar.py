"""The run bar under the view: reset, play or pause, one step, run to the stop; the clock; the
playing speed; the step; the stop; and, at its end, a flag naming a law the run breaks.

Every control's width is set by a count of characters, so the bar keeps its size as the clock
and the stop's text change, and the window around it never lays itself out again during a run.
The bar fits a scene column of about 800 pixels: the stop's drop-down takes the room left over.
"""

import math

from PySide6.QtCore import QSize, Qt
from PySide6.QtWidgets import (
    QComboBox,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QToolButton,
    QWidget,
)

from viz.formatting import number
from viz.icons import dots, icon
from viz.paper import PAPER
from viz.widgets import sized

SPEEDS = (
    ("0.1×", 0.1), ("0.25×", 0.25), ("0.5×", 0.5), ("1×", 1.0), ("2×", 2.0), ("5×", 5.0),
    ("10×", 10.0), ("100×", 100.0), ("fastest", None),
)  # fmt: skip
NORMAL_SPEED = 3  # 1×, the speed first chosen
SHORTEST_PLAY_S, LONGEST_PLAY_S = 2.0, 40.0  # s of play a run to its stop takes at the speed first chosen
FITTED_PLAY_S = 10.0  # s of play a run takes at a speed fitted to it, before rounding to 1, 2 or 5 times a power of ten


def fitting_speed(horizon):
    """The speed a run of `horizon` simulated seconds is first played at: 1× where the run then takes 2 to 40 s of
    play, and otherwise 1, 2 or 5 times a power of ten that plays it in about 10 s (4 to 25 s)."""
    if not horizon > 0.0 or not math.isfinite(horizon) or SHORTEST_PLAY_S <= horizon <= LONGEST_PLAY_S:
        return 1.0
    exponent = math.floor(math.log10(horizon / FITTED_PLAY_S))
    mantissa = horizon / FITTED_PLAY_S / 10.0**exponent  # 1 to 10
    nice = min((1.0, 2.0, 5.0, 10.0), key=lambda m: abs(math.log(mantissa / m)))
    return float(f"{nice * 10.0**exponent:.0e}")


def speed_text(speed):
    """A speed as the drop-down writes it: "0.25×", "2e-6×", "5000×"."""
    text = f"{speed:g}".replace("e-0", "e-").replace("e+0", "e").replace("e+", "e")
    return f"{text}×"


def _button(name, text, tooltip):
    button = QPushButton(icon(name), text)
    button.setToolTip(tooltip)
    button.setIconSize(QSize(16, 16))
    button.setFocusPolicy(Qt.FocusPolicy.NoFocus)  # Space stays the window's Play
    if not text:
        button.setObjectName("Icon")  # an icon alone: a narrower button
    return button


def _by_characters(combo, count):
    """A drop-down as wide as `count` characters, whatever its items say."""
    combo.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon)
    combo.setMinimumContentsLength(count)


def _label(text):
    label = QLabel(text)
    label.setObjectName("Caption")
    return label


class Flag(QToolButton):
    """A few words in red at the end of the bar; it gives up its room before any control."""

    def minimumSizeHint(self):
        return QSize(0, super().minimumSizeHint().height())


def law_flag(laws):
    """The flag's text and tooltip for the laws as readings.laws reads them; empty when the run
    keeps every law the environment promises."""
    broken = [law["law"] for law in laws if law["verdict"] == "BROKEN"]
    if not broken:
        return "", ""
    names = ", ".join(broken)
    return (
        f"{names[0].upper()}{names[1:]}: BROKEN",
        f"The environment promises {names} kept, and the run breaks it (A5.16). Click to see "
        "the Laws.",
    )


class RunBar(QFrame):
    """The clock's controls, each passing its press to the window."""

    def __init__(self, sandbox):
        super().__init__()
        self.setObjectName("RunBar")
        self.sandbox = sandbox
        self.reset_button = _button("reset", "", "Reset to the start (R)")
        self.play_button = _button("play", "Play", "Play or pause (Space)")
        self.play_button.setObjectName("Primary")
        self.play_button.setCheckable(True)
        self.play_button.setFixedWidth(82)
        self.step_button = _button("step", "", "Take one step (→)")
        self.run_button = _button("run", "", "Run to the scene's stop (Ctrl+R)")
        self.clock = sized(QLabel("t = 0 s"), points=2, bold=True)
        self.clock.setFixedWidth(
            self.clock.fontMetrics().horizontalAdvance("t = 0.0000000e+00 s") + 8
        )
        self.clock.setToolTip("The scene's clock")
        self.speed = QComboBox()
        for text, value in SPEEDS:
            self.speed.addItem(text, value)
        self.speed.setCurrentIndex(NORMAL_SPEED)
        _by_characters(self.speed, 7)
        self.speed.setToolTip("Simulated seconds per second of play ([ slower, ] faster); fastest jumps through a recorded run, or steps as quickly as the frame allows")
        self.step_size = QLineEdit()
        self.step_size.setFixedWidth(self.step_size.fontMetrics().horizontalAdvance("1.04397e-10") + 26)  # a step
        # of 0.1 ns reads whole: in 64 px it read "1.04397", its power of ten cut off
        self.step_size.setToolTip("The step dt, in seconds: the clock's advance in one step")
        self.stop = QComboBox()
        _by_characters(self.stop, 12)
        self.stop.setMaximumWidth(340)
        self.stop.setToolTip("When the scene stops: at a time, or when a watch is answered")
        self.stop_time = QLineEdit()
        self.stop_time.setFixedWidth(84)
        self.stop_time.setPlaceholderText("time")
        layout = QHBoxLayout(self)
        layout.setContentsMargins(10, 5, 10, 5)
        layout.setSpacing(6)
        for widget in (self.reset_button, self.play_button, self.step_button):
            layout.addWidget(widget)
        layout.addSpacing(10)
        layout.addWidget(self.clock)
        for text, widget in (("speed", self.speed), ("step", self.step_size)):
            layout.addWidget(_label(text))
            layout.addWidget(widget)
        layout.addWidget(_label("s"))
        layout.addStretch(1)
        # the stop and the run to it: one click away behind the bar's last button
        self.extras = QWidget()
        more = QHBoxLayout(self.extras)
        more.setContentsMargins(0, 0, 0, 0)
        more.setSpacing(6)
        more.addWidget(self.run_button)
        more.addWidget(_label("stop"))
        more.addWidget(self.stop, 1)
        self.stop_unit = _label("s")
        more.addWidget(self.stop_time)
        more.addWidget(self.stop_unit)
        self.extras.hide()
        layout.addWidget(self.extras, 3)
        self.flag = Flag()
        self.flag.setObjectName("Flag")
        self.flag.hide()
        layout.addWidget(self.flag)
        self.fit_button = _button("fit", "Fit", "Fit the scene in the view (F)")
        self.fit_button.clicked.connect(lambda: self.sandbox.fit_action.trigger())
        layout.addWidget(self.fit_button)
        self.more_button = QToolButton()
        self.more_button.setText("Stop \u25B8")
        self.more_button.setCheckable(True)
        self.more_button.setToolTip("Choose when the scene stops, and run to the stop (Ctrl+R)")
        self.more_button.toggled.connect(self._more_toggled)
        layout.addWidget(self.more_button)
        self.flag.clicked.connect(self.sandbox.show_laws)
        self.reset_button.clicked.connect(self.sandbox.reset)
        self.step_button.clicked.connect(self.sandbox.step_once)
        self.play_button.toggled.connect(
            lambda on: self.sandbox.play() if on else self.sandbox.pause()
        )
        self.run_button.clicked.connect(self.sandbox.run_to_stop)
        self.speed.currentIndexChanged.connect(
            lambda _: self.sandbox.set_speed(self.speed.currentData())
        )
        self.step_size.editingFinished.connect(
            lambda: self.sandbox.set_step_size(self.step_size.text())
        )
        self.stop.activated.connect(self._stop_chosen)
        self.stop_time.editingFinished.connect(self._stop_time_entered)
        self._watches = []

    def _more_toggled(self, on):
        self.extras.setVisible(on)
        self.more_button.setText("Stop \u25BE" if on else "Stop \u25B8")

    def show_speed(self, speed):
        """Choose `speed` in the drop-down, adding it in its place among the others where it is none of them; the
        window's speed follows the choice. A speed added for an earlier run, and none of the list's, is taken out."""
        listed = [value for _, value in SPEEDS]
        for index in reversed(range(self.speed.count())):
            value = self.speed.itemData(index)
            if value not in listed and abs(value - speed) > 1e-9 * speed:
                self.speed.removeItem(index)
        for index in range(self.speed.count()):
            value = self.speed.itemData(index)
            if value is not None and abs(value - speed) <= 1e-9 * speed:
                self.speed.setCurrentIndex(index)
                return
        index = next((i for i in range(self.speed.count())
                      if self.speed.itemData(i) is None or self.speed.itemData(i) > speed), self.speed.count())  # fmt: skip
        self.speed.insertItem(index, speed_text(speed), speed)
        self.speed.setCurrentIndex(index)

    def change_speed(self, by):
        """A step faster (by = 1) or slower (by = -1) along the list of speeds."""
        index = min(max(self.speed.currentIndex() + by, 0), self.speed.count() - 1)
        self.speed.setCurrentIndex(index)

    def show_time(self, seconds):
        """The clock alone, while a recorded run plays: the rest of the bar is as the last refresh left it."""
        self.clock.setText(f"t = {number(seconds, 8)} s")

    def refresh(self, snapshot, watch_rows, playing):
        self.clock.setText(f"t = {number(snapshot['time']['value'], 8)} s")
        text, tip = law_flag(snapshot["laws"])
        self.flag.setText(text)
        self.flag.setToolTip(tip)
        self.flag.setVisible(bool(text))
        if not self.step_size.hasFocus():
            self.step_size.setText(number(snapshot["step_size"]["value"], 10))
            self.step_size.setCursorPosition(0)
        self.play_button.blockSignals(True)
        self.play_button.setChecked(playing)
        self.play_button.setText("Pause" if playing else "Play")
        self.play_button.setIcon(icon("pause" if playing else "play", PAPER))
        self.play_button.blockSignals(False)
        self._watches = [row["watch"] for row in watch_rows]
        self.stop.blockSignals(True)
        self.stop.clear()
        self.stop.addItem("none")
        self.stop.addItem("at a time")
        colours = {body["id"]: body["color"] for body in snapshot["objects"]}
        for row in watch_rows:
            marks = dots(colours.get(i, "#ffffff") for i in row["object_ids"])
            self.stop.addItem(marks, f"when {row['label']}")
        stop = snapshot["stop"]
        if stop.startswith("at t ="):
            self.stop.setCurrentIndex(1)
            if not self.stop_time.hasFocus():
                self.stop_time.setText(stop.removeprefix("at t =").split()[0])
                self.stop_time.setCursorPosition(0)  # a long time shows its start
        else:
            stops = [i for i, row in enumerate(watch_rows) if row["is_stop"]]
            self.stop.setCurrentIndex(2 + stops[0] if stops else 0)
        self.stop.setToolTip(f"The scene stops {stop}" if stop != "none" else "No stop chosen")
        self.stop.blockSignals(False)
        at_a_time = self.stop.currentIndex() == 1
        self.stop_time.setEnabled(at_a_time)
        self.stop_time.setVisible(at_a_time)
        self.stop_unit.setVisible(at_a_time)

    def _stop_chosen(self, index):
        if index == 0:
            self.sandbox.clear_stop()
        elif index == 1:
            for widget in (self.stop_time, self.stop_unit):
                widget.setVisible(True)
            self.stop_time.setEnabled(True)
            self.stop_time.setFocus()
        else:
            self.sandbox.set_stop_watch(self._watches[index - 2])

    def _stop_time_entered(self):
        if self.stop.currentIndex() == 1 and self.stop_time.text().strip():
            self.sandbox.set_stop_time(self.stop_time.text())
