"""The run bar under the view: reset, play or pause, one step, run to the stop; the clock; the
playing speed; the step; the stop; and, at its end, the assumptions this universe bends, in
purple, and a flag naming a law the run breaks.

Every control's width is set by a count of characters, so the bar keeps its size as the clock
and the stop's text change, and the window around it never lays itself out again during a run.
The bar fits a scene column of about 800 pixels: the stop's drop-down takes the room left over.
"""

from PySide6.QtCore import QSize, Qt
from PySide6.QtWidgets import (
    QComboBox,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QSizePolicy,
    QToolButton,
)

from viz.formatting import number
from viz.icons import dots, icon
from viz.paper import PAPER
from viz.widgets import sized

SPEEDS = (
    ("0.1×", 0.1), ("0.25×", 0.25), ("0.5×", 0.5), ("1×", 1.0), ("2×", 2.0), ("5×", 5.0),
    ("10×", 10.0), ("100×", 100.0), ("as fast as it can", None),
)  # fmt: skip
NORMAL_SPEED = 3  # 1×, the speed first chosen
BENT_WIDTH = 300  # pixels the flag naming a bend may take; the tooltip has it whole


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

    def __init__(self):
        super().__init__()  # Preferred: the flag shrinks before the controls do
        self.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Fixed)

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
        _by_characters(self.speed, 4)
        self.speed.setToolTip("Simulated seconds per second of play ([ slower, ] faster)")
        self.step_size = QLineEdit()
        self.step_size.setFixedWidth(64)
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
        for widget in (self.reset_button, self.play_button, self.step_button, self.run_button):
            layout.addWidget(widget)
        layout.addSpacing(10)
        layout.addWidget(self.clock)
        for text, widget in (("speed", self.speed), ("step", self.step_size)):
            layout.addWidget(_label(text))
            layout.addWidget(widget)
        layout.addWidget(_label("s"))
        layout.addSpacing(8)
        layout.addWidget(_label("stop"))
        layout.addWidget(self.stop, 1)
        self.stop_unit = _label("s")
        layout.addWidget(self.stop_time)
        layout.addWidget(self.stop_unit)
        layout.addStretch(1)
        self.bent = Flag()  # A0.41: what this universe bends, in purple
        self.bent.setObjectName("Bent")
        self.bent.hide()
        self.bent.clicked.connect(self.sandbox.show_universe)
        layout.addWidget(self.bent)
        self.flag = Flag()
        self.flag.setObjectName("Flag")
        self.flag.hide()
        layout.addWidget(self.flag)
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

    def change_speed(self, by):
        """A step faster (by = 1) or slower (by = -1) along the list of speeds."""
        index = min(max(self.speed.currentIndex() + by, 0), self.speed.count() - 1)
        self.speed.setCurrentIndex(index)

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

    def show_bent(self, short, tip):
        """What the scene's universe bends (viz.universe_panel.bent_text); hidden in ours."""
        self.bent.setText(
            self.bent.fontMetrics().elidedText(short, Qt.TextElideMode.ElideRight, BENT_WIDTH)
        )
        self.bent.setToolTip(f"{tip}\n\nClick to open the Universe panel." if tip else "")
        self.bent.setVisible(bool(short))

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
