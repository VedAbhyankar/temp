"""The panels that guide: Presets (a named scene, loaded whole), the Explainer
(its walkthrough, the paragraph for the present moment marked as the clock
passes it), Compare (the scene run again at other step sizes), and the time
bar (step, play, run to the stop, the step size, the stop, the clock)."""

import re

from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QTextBlockFormat, QTextCursor
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QPushButton,
    QTextBrowser,
    QVBoxLayout,
    QWidget,
)

from viz.formatting import figure_text, number, range_text, verdict_text
from viz.panels import _table, _set_row

_KEY = Qt.ItemDataRole.UserRole
# A paragraph opening on a moment: "At t = 2.021 s, ...", "At t = 343 200 s, ...", "At t = 87.9 days, ..."
_MOMENT = re.compile(r"(?:(?:At|From) )?t = (\d{1,3}(?: \d{3})+|\d+)(\.\d+)?(?: (s|min|h|hours?|days?|years?)\b)?")
_SECONDS_IN = {"s": 1.0, "min": 60.0, "h": 3600.0, "hour": 3600.0, "hours": 3600.0}
_SECONDS_IN.update({"day": 86400.0, "days": 86400.0, "year": 31557600.0, "years": 31557600.0})
_NOW_COLOUR = "#fff3b0"
SPEEDS = (
    ("0.1×", 0.1), ("0.25×", 0.25), ("0.5×", 0.5), ("1×", 1.0), ("2×", 2.0), ("5×", 5.0),
    ("10×", 10.0), ("100×", 100.0), ("as fast as it can", None),
)  # fmt: skip


class PresetsPanel(QWidget):
    """Every preset, by tier; highlighting one shows its explainer, Load builds it."""

    def __init__(self, sandbox, presets):
        super().__init__()
        self.sandbox = sandbox
        self.list = QListWidget()
        for preset in presets:
            item = QListWidgetItem(f"Tier {preset.tier}: {preset.name}")
            item.setData(_KEY, preset.key)
            item.setToolTip(preset.description)
            self.list.addItem(item)
        self.description = QLabel()
        self.description.setWordWrap(True)
        self.load_button = QPushButton("Load (replaces the current scene)")
        layout = QVBoxLayout(self)
        layout.addWidget(self.list, 1)
        layout.addWidget(self.description)
        layout.addWidget(self.load_button)
        self._presets = {preset.key: preset for preset in presets}
        self.list.currentItemChanged.connect(self._highlighted)
        self.list.itemDoubleClicked.connect(lambda item: self.sandbox.load_preset(item.data(_KEY)))
        self.load_button.clicked.connect(self._load)

    def _highlighted(self, item, _previous):
        if item is None:
            return
        preset = self._presets[item.data(_KEY)]
        self.description.setText(preset.description)
        self.sandbox.explainer.show_preset(preset)

    def _load(self):
        item = self.list.currentItem()
        if item is not None:
            self.sandbox.load_preset(item.data(_KEY))

    def select(self, key):
        for row in range(self.list.count()):
            if self.list.item(row).data(_KEY) == key:
                self.list.setCurrentRow(row)


def moment_opening(text):
    """The moment in seconds a paragraph opens on, "At t = 2.021 s, ...", or None.

    Digits grouped by spaces are one number (343 200); a unit after it (min, h,
    days, years, the Julian year of 365.25 days) is turned into seconds."""
    found = _MOMENT.match(text.strip())
    if found is None:
        return None
    whole, fraction, unit = found.groups()
    return float(whole.replace(" ", "") + (fraction or "")) * _SECONDS_IN[unit or "s"]


def moment_index(openings, time):
    """The paragraph for the moment on the clock: of those opening on a moment,
    the latest the clock has reached; None before the first."""
    best = None
    for index, start in enumerate(openings):
        if start is not None and start <= time + 1e-9 and (best is None or start > openings[best]):
            best = index
    return best


class ExplainerPanel(QWidget):
    """A preset's walkthrough. As the clock moves, the paragraph that speaks of
    the moment on it is marked and scrolled into view."""

    def __init__(self):
        super().__init__()
        self.browser = QTextBrowser()
        self.browser.setOpenExternalLinks(True)
        self.browser.setPlainText(
            "Highlight a preset in the Presets panel to read what it shows and why."
        )
        layout = QVBoxLayout(self)
        layout.addWidget(self.browser)
        self._preset, self._openings, self._marked = None, [], None

    def clear(self, text="A scene built by hand has no walkthrough: its readings tell its story."):
        """Show no preset's walkthrough: a scene built by hand has none."""
        self.browser.setPlainText(text)
        self._preset, self._openings, self._marked = None, [], None

    def show_preset(self, preset):
        self.browser.setMarkdown(
            f"## {preset.name}\n\n{preset.description}\n\n{preset.explainer}"
        )
        self._preset, self._marked = preset, None
        document = self.browser.document()
        self._openings = [
            moment_opening(document.findBlockByNumber(n).text())
            for n in range(document.blockCount())
        ]

    def set_time(self, time, preset=None):
        if self._preset is None or (preset is not None and preset is not self._preset):
            return
        index = moment_index(self._openings, time)
        if index == self._marked:
            return
        document = self.browser.document()
        if self._marked is not None:
            self._paint(document.findBlockByNumber(self._marked), marked=False)
        self._marked = index
        if index is None:
            return
        self._paint(document.findBlockByNumber(index), marked=True)
        self._scroll_to_marked()

    def _scroll_to_marked(self):
        if self._marked is not None:
            document = self.browser.document()
            top = (
                document.documentLayout()
                .blockBoundingRect(document.findBlockByNumber(self._marked))
                .top()
            )
            self.browser.verticalScrollBar().setValue(max(0, int(top) - 8))

    def showEvent(self, event):
        super().showEvent(event)
        self._scroll_to_marked()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._scroll_to_marked()

    @staticmethod
    def _paint(block, marked):
        style = QTextBlockFormat(block.blockFormat())
        if marked:
            style.setBackground(QColor(_NOW_COLOUR))
        else:
            style.clearBackground()
        QTextCursor(block).setBlockFormat(style)

    def marked_text(self):
        if self._marked is None:
            return ""
        return self.browser.document().findBlockByNumber(self._marked).text()


class ComparePanel(QWidget):
    """The scene, from its start, run at several step sizes to its stop: the
    spec's halving-the-step scenario for any scene.

    In a field (Tier 3), each body with a mass also has its mechanical energy
    at the start and at the end of each run read out, and the change between
    their nominal values: with its weight the only force on it, a change that
    is forward Euler's drift, shrinking with the step, a hundredth as large at
    a hundredth of the step. The last column compares each run's change with
    the change at the smallest step."""

    HEADINGS = [
        "step",
        "stopped at",
        "event",
        "noticed at",
        "proven window",
        "calculator",
        "verdict",
    ]
    ERROR_HEADINGS = [
        "step",
        "body",
        "position error at the end",
        "declared",
        "× the smallest step's",
    ]
    DRIFT_HEADINGS = [
        "step",
        "body",
        "E at the start",
        "E at the end",
        "change (nominal)",
        "× the smallest step's",
    ]

    def __init__(self, sandbox):
        super().__init__()
        self.sandbox = sandbox
        self.sizes = QLineEdit()
        self.sizes.setPlaceholderText("step sizes in s, e.g. 0.1, 0.05")
        self.run_button = QPushButton("Run comparison")
        self.overlay = QCheckBox("Draw the runs on the position graph")
        self.overlay.setChecked(True)
        self.table = _table(self.HEADINGS)
        self.error_title = QLabel(
            "Each body's simulated position less the calculator's at the end of each run, "
            "on the axis where it is largest, beside the error the steps declared: forward "
            "Euler's error, in proportion to the step."
        )
        self.error_title.setWordWrap(True)
        self.errors = _table(self.ERROR_HEADINGS)
        self.drift_title = QLabel(
            "Mechanical energy at the end of each run less at its start, nominal: with the "
            "weight the only force on a body, the change is the integrator's drift."
        )
        self.drift_title.setWordWrap(True)
        self.drift = _table(self.DRIFT_HEADINGS)
        top = QHBoxLayout()
        top.addWidget(self.sizes, 1)
        top.addWidget(QLabel("s"))
        top.addWidget(self.run_button)
        layout = QVBoxLayout(self)
        layout.addLayout(top)
        layout.addWidget(self.overlay)
        layout.addWidget(self.table, 1)
        layout.addWidget(self.error_title)
        layout.addWidget(self.errors, 1)
        layout.addWidget(self.drift_title)
        layout.addWidget(self.drift, 1)
        self.run_button.clicked.connect(lambda: self.sandbox.compare(self.sizes.text()))
        self.overlay.toggled.connect(lambda _: self.sandbox.refresh())
        self.show_drifts([])
        self.show_errors([])

    def show_errors(self, errors):
        """Each run's position error at its end, for each body: [{"step", "body",
        "error", "declared"}], step a figure, the others numbers in metres; none
        hides the table."""
        self.error_title.setVisible(bool(errors))
        self.errors.setVisible(bool(errors))
        smallest = {}
        for error in errors:
            known = smallest.get(error["body"])
            if known is None or error["step"]["value"] < known["step"]["value"]:
                smallest[error["body"]] = error
        self.errors.setRowCount(len(errors))
        for index, error in enumerate(errors):
            reference = smallest[error["body"]]["error"]
            ratio = "-" if reference == 0.0 else f"{number(error['error'] / reference, 4)}×"
            texts = [
                figure_text(error["step"]),
                error["body"],
                f"{number(error['error'], 6)} m",
                f"± {number(error['declared'], 6)} m",
                ratio,
            ]
            _set_row(self.errors, index, texts)

    def error_rows(self):
        return [
            [self.errors.item(r, c).text() for c in range(self.errors.columnCount())]
            for r in range(self.errors.rowCount())
        ]

    def show_drifts(self, drifts):
        """Each run's mechanical energy at its start and end, for each body with a
        mass: [{"step", "body", "start", "end", "change"}], figures but for the
        change, a number of joules; none hides the table."""
        self.drift_title.setVisible(bool(drifts))
        self.drift.setVisible(bool(drifts))
        smallest = {}
        for drift in drifts:
            known = smallest.get(drift["body"])
            if known is None or drift["step"]["value"] < known["step"]["value"]:
                smallest[drift["body"]] = drift
        self.drift.setRowCount(len(drifts))
        for index, drift in enumerate(drifts):
            reference = smallest[drift["body"]]["change"]
            ratio = "-" if reference == 0.0 else f"{number(drift['change'] / reference, 4)}×"
            sign = "+" if drift["change"] >= 0.0 else "−"
            texts = [
                figure_text(drift["step"]),
                drift["body"],
                figure_text(drift["start"], 8),
                figure_text(drift["end"], 8),
                f"{sign}{number(abs(drift['change']), 6)} J",
                ratio,
            ]
            _set_row(self.drift, index, texts)

    def drift_rows(self):
        return [
            [self.drift.item(r, c).text() for c in range(self.drift.columnCount())]
            for r in range(self.drift.rowCount())
        ]

    def show_runs(self, runs):
        rows = []
        for run in runs:
            events = run["events"] or [None]
            for event in events:
                rows.append(
                    [
                        figure_text(run["step_size"]),
                        figure_text(run["time"], 7) + ("" if run["stopped"] else " (limit)"),
                        "-" if event is None else event["watch"],
                        "-" if event is None else figure_text(event["noticed"], 7),
                        "-" if event is None else range_text(event["window"], 7),
                        "-" if event is None else figure_text(event["calculator"], 9),
                        "-" if event is None else verdict_text(event["validated"]),
                    ]
                )
        self.table.setRowCount(len(rows))
        for index, texts in enumerate(rows):
            _set_row(self.table, index, texts)

    def rows(self):
        return [
            [self.table.item(r, c).text() for c in range(self.table.columnCount())]
            for r in range(self.table.rowCount())
        ]


class TimeBar(QWidget):
    """Reset, Step, Play, Run to the stop; the playing speed; the step size; the
    stop; and the clock."""

    def __init__(self, sandbox):
        super().__init__()
        self.sandbox = sandbox
        self.reset_button = QPushButton("Reset")
        self.step_button = QPushButton("Step")
        self.play_button = QPushButton("Play")
        self.play_button.setCheckable(True)
        self.run_button = QPushButton("Run to stop")
        self.speed = QComboBox()
        for text, value in SPEEDS:
            self.speed.addItem(text, value)
        self.speed.setCurrentIndex(3)
        self.step_size = QLineEdit()
        self.step_size.setFixedWidth(80)
        self.stop = QComboBox()
        self.stop_time = QLineEdit()
        self.stop_time.setFixedWidth(70)
        self.stop_time.setPlaceholderText("time")
        self.clock = QLabel("t = 0 s")
        self.clock.setMinimumWidth(170)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(4, 2, 4, 2)
        for widget in (self.reset_button, self.step_button, self.play_button, self.run_button):
            layout.addWidget(widget)
        layout.addWidget(QLabel("speed"))
        layout.addWidget(self.speed)
        layout.addWidget(QLabel("step"))
        layout.addWidget(self.step_size)
        layout.addWidget(QLabel("s   stop"))
        layout.addWidget(self.stop)
        layout.addWidget(self.stop_time)
        layout.addWidget(QLabel("s"))
        layout.addWidget(self.clock, 1)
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

    def refresh(self, snapshot, watch_rows, playing):
        self.clock.setText(f"t = {number(snapshot['time']['value'], 8)} s")
        if not self.step_size.hasFocus():
            self.step_size.setText(number(snapshot["step_size"]["value"], 10))
        self.play_button.blockSignals(True)
        self.play_button.setChecked(playing)
        self.play_button.setText("Pause" if playing else "Play")
        self.play_button.blockSignals(False)
        self._watches = [row["watch"] for row in watch_rows]
        self.stop.blockSignals(True)
        self.stop.clear()
        self.stop.addItem("none")
        self.stop.addItem("at a time")
        for row in watch_rows:
            self.stop.addItem(f"when {row['label']}")
        stop = snapshot["stop"]
        if stop.startswith("at t ="):
            self.stop.setCurrentIndex(1)
        else:
            stops = [i for i, row in enumerate(watch_rows) if row["is_stop"]]
            self.stop.setCurrentIndex(2 + stops[0] if stops else 0)
        self.stop.blockSignals(False)
        self.stop_time.setEnabled(self.stop.currentIndex() == 1)

    def _stop_chosen(self, index):
        if index == 0:
            self.sandbox.clear_stop()
        elif index == 1:
            self.stop_time.setEnabled(True)
            self.stop_time.setFocus()
        else:
            self.sandbox.set_stop_watch(self._watches[index - 2])

    def _stop_time_entered(self):
        if self.stop.currentIndex() == 1 and self.stop_time.text().strip():
            self.sandbox.set_stop_time(self.stop_time.text())
