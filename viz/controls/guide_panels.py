"""The panels that guide: the Explainer, a preset's walkthrough with the paragraph for the
moment on the clock marked as the clock passes it, and Compare, the scene run again at other
step sizes."""

import re

from PySide6.QtCore import QUrl
from PySide6.QtGui import QColor, QDesktopServices, QTextBlockFormat, QTextCursor
from PySide6.QtWidgets import (
    QCheckBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from viz.chrome.formatting import figure_text, number, range_text, verdict_text
from viz.chrome.icons import dot
from viz.chrome.markdown_page import Reader
from viz.controls.program_section import explainer_with_program
from viz.chrome.widgets import UpAndDown, caption, rows, set_row, table

# A paragraph opening on a moment: "At t = 2.021 s, ...", "At t = 343 200 s, ...", "At t = 87.9 days, ..."
_MOMENT = re.compile(r"(?:(?:At|From) )?t = (\d{1,3}(?: \d{3})+|\d+)(\.\d+)?(?: (s|min|h|hours?|days?|years?)\b)?")
_SECONDS_IN = {"s": 1.0, "min": 60.0, "h": 3600.0, "hour": 3600.0, "hours": 3600.0}
_SECONDS_IN.update({"day": 86400.0, "days": 86400.0, "year": 31557600.0, "years": 31557600.0})
_NOW_COLOUR = "#fff3b0"
NO_PRESET = (
    "## The guide\n\nLoad a preset (press P) and its walkthrough appears here: the question it "
    "asks, the calculator's answer, and what the scene shows at each moment, the paragraph for "
    "the moment on the clock marked as the run passes it."
)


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
    """The paragraph for the moment on the clock.

    Of the paragraphs opening on a moment, the latest the clock has reached; None before the
    first.
    """
    best = None
    for index, start in enumerate(openings):
        if start is not None and start <= time + 1e-9 and (best is None or start > openings[best]):
            best = index
    return best


class ExplainerPanel(QWidget):
    """A preset's walkthrough; the paragraph for the moment on the clock is marked and scrolled
    into view."""

    def __init__(self):
        super().__init__()
        self.browser = Reader()
        self.browser.anchorClicked.connect(self._follow)
        self.browser.show_markdown(NO_PRESET)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self.browser)
        self._preset, self._openings, self._marked = None, [], None

    def clear(self, text="A scene built by hand has no walkthrough: its readings tell its story."):
        """Show no preset's walkthrough: a scene built by hand has none."""
        self.browser.show_markdown(f"## A scene of your own\n\n{text}")
        self._preset, self._openings, self._marked = None, [], None

    def show_preset(self, preset):
        self.browser.show_markdown(
            f"## {preset.name}\n\n{preset.description}\n\n{explainer_with_program(preset)}"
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
            block = document.findBlockByNumber(self._marked)
            top = document.documentLayout().blockBoundingRect(block).top()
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

    @staticmethod
    def _follow(url):
        """A web address in a walkthrough opens in the web browser."""
        if url.scheme() in ("http", "https"):
            QDesktopServices.openUrl(QUrl(url))

    def marked_text(self):
        if self._marked is None:
            return ""
        return self.browser.document().findBlockByNumber(self._marked).text()


def _ratio(value, reference):
    return "-" if reference == 0.0 else f"{number(value / reference, 4)}×"


class ComparePanel(QWidget):
    """The scene, from its start, run at several step sizes to its stop: the spec's
    halving-the-step scenario for any scene.

    Each body's position error at the end of each run is read out beside the error the steps
    declared. In a field (Tier 3), each body with a mass has its mechanical energy at the start
    and at the end of each run read out, and the change: forward Euler's drift, shrinking with
    the step. The last column of each compares a run with the run at the smallest step.
    """

    HEADINGS = ["step", "stopped at", "event", "noticed at", "proven window", "calculator",
                "verdict"]  # fmt: skip
    ERROR_HEADINGS = ["step", "body", "position error at the end", "declared",
                      "× the smallest step's"]  # fmt: skip
    DRIFT_HEADINGS = ["step", "body", "E at the start", "E at the end", "change (nominal)",
                      "× the smallest step's"]  # fmt: skip

    def __init__(self, sandbox):
        super().__init__()
        self.sandbox = sandbox
        self.sizes = QLineEdit()
        self.sizes.setPlaceholderText("step sizes in s, e.g. 0.1, 0.05")
        self.run_button = QPushButton("Run comparison")
        self.run_button.setObjectName("Primary")
        self.overlay = QCheckBox("Draw the runs on the position graph")
        self.overlay.setChecked(True)
        self.table = table(self.HEADINGS)
        self.error_title = caption(
            "Each body's simulated position less the calculator's at the end of each run, on the "
            "axis where it is largest, beside the error the steps declared: forward Euler's "
            "error, in proportion to the step."
        )
        self.errors = table(self.ERROR_HEADINGS)
        self.drift_title = caption(
            "Mechanical energy at the end of each run less at its start, nominal: with the "
            "weight the only force on a body, the change is the integrator's drift."
        )
        self.drift = table(self.DRIFT_HEADINGS)
        for found in (self.table, self.errors, self.drift):
            found.setMinimumHeight(90)
        top = QHBoxLayout()
        top.addWidget(QLabel("Run the scene from its start at the step sizes"))
        top.addWidget(self.sizes, 1)
        top.addWidget(QLabel("s"))
        top.addWidget(self.run_button)
        top.addWidget(self.overlay)
        content = QWidget()
        layout = QVBoxLayout(content)
        layout.setContentsMargins(8, 6, 8, 8)
        layout.addLayout(top)
        layout.addWidget(self.table, 1)
        layout.addWidget(self.error_title)
        layout.addWidget(self.errors, 1)
        layout.addWidget(self.drift_title)
        layout.addWidget(self.drift, 1)
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.addWidget(UpAndDown(content))
        self.run_button.clicked.connect(lambda: self.sandbox.compare(self.sizes.text()))
        self.sizes.returnPressed.connect(lambda: self.sandbox.compare(self.sizes.text()))
        self.overlay.toggled.connect(lambda _: self.sandbox.refresh())
        self.show_drifts([])
        self.show_errors([])

    @staticmethod
    def _smallest(entries):
        """For each body, its entry at the smallest step."""
        smallest = {}
        for entry in entries:
            known = smallest.get(entry["body"])
            if known is None or entry["step"]["value"] < known["step"]["value"]:
                smallest[entry["body"]] = entry
        return smallest

    def show_errors(self, errors):
        """Each run's position error at its end, for each body: [{"step", "body", "error",
        "declared"}], step a figure, the others numbers in metres; none hides the table."""
        self.error_title.setVisible(bool(errors))
        self.errors.setVisible(bool(errors))
        smallest = self._smallest(errors)
        self.errors.setRowCount(len(errors))
        for index, error in enumerate(errors):
            texts = [
                figure_text(error["step"]),
                error["body"],
                f"{number(error['error'], 6)} m",
                f"± {number(error['declared'], 6)} m",
                _ratio(error["error"], smallest[error["body"]]["error"]),
            ]
            set_row(self.errors, index, texts)
            if "color" in error:
                self.errors.item(index, 1).setIcon(dot(error["color"]))

    def error_rows(self):
        return rows(self.errors)

    def show_drifts(self, drifts):
        """Each run's mechanical energy at its start and end, for each body with a mass:
        [{"step", "body", "start", "end", "change"}], figures but for the change, a number of
        joules; none hides the table."""
        self.drift_title.setVisible(bool(drifts))
        self.drift.setVisible(bool(drifts))
        smallest = self._smallest(drifts)
        self.drift.setRowCount(len(drifts))
        for index, drift in enumerate(drifts):
            sign = "+" if drift["change"] >= 0.0 else "−"
            texts = [
                figure_text(drift["step"]),
                drift["body"],
                figure_text(drift["start"], 8),
                figure_text(drift["end"], 8),
                f"{sign}{number(abs(drift['change']), 6)} J",
                _ratio(drift["change"], smallest[drift["body"]]["change"]),
            ]
            set_row(self.drift, index, texts)
            if "color" in drift:
                self.drift.item(index, 1).setIcon(dot(drift["color"]))

    def drift_rows(self):
        return rows(self.drift)

    def show_runs(self, runs):
        found = []
        for run in runs:
            for event in run["events"] or [None]:
                found.append(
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
        self.table.setRowCount(len(found))
        for index, texts in enumerate(found):
            set_row(self.table, index, texts)

    def rows(self):
        return rows(self.table)
