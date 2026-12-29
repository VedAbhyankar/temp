"""Watches and events side by side: the questions asked of the motion, and their answers.

A watch asks when a body reaches a position or a velocity, or when two bodies meet; in two or
three axes it names its axis. An event is a watch's answer: when the simulation noticed it, the
window it proves, the calculator's moment, and the verdict.
"""

from PySide6.QtCore import Qt
from PySide6.QtGui import QColor
from PySide6.QtWidgets import (
    QComboBox,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QPushButton,
    QSplitter,
    QVBoxLayout,
    QWidget,
)

from simulation.epistemic.inputs import UNIT_SYMBOLS
from simulation.observables.readings import AXIS_NAMES
from viz.chrome.formatting import (
    component_names,
    components_range_text,
    components_text,
    figure_text,
    is_vector,
    range_text,
    verdict_text,
)
from viz.chrome.icons import dot, dots
from viz.chrome.widgets import VERDICT_COLOURS, caption, field, rows, set_row, sized, table


class WatchesPanel(QWidget):
    """The questions asked of the motion, and which one the scene stops at.

    In a scene of two or three axes each question names its axis: when does the ball reach
    y = 0, when is v_y zero, when do the dart and the monkey line up along x?
    """

    KINDS = (
        ("reaches a position", "position"),
        ("reaches a velocity", "velocity"),
        ("meets", "meeting"),
    )

    def __init__(self, sandbox):
        super().__init__()
        self.sandbox = sandbox
        self.axes = 1
        self.list = QListWidget()
        self.list.setToolTip("Pick a watch to remove it, or to stop the run at its answer")
        self.kind = QComboBox()
        for text, kind in self.KINDS:
            self.kind.addItem(text, kind)
        self.first = QComboBox()
        self.second = QComboBox()
        self.axis = QComboBox()
        self.axis.setToolTip("The axis the question is asked along")
        self.value = field("value")
        self.unit = QLabel(UNIT_SYMBOLS["position"])
        self.unit.setObjectName("Unit")
        self.add_button = QPushButton("Add watch")
        self.remove_button = QPushButton("Remove")
        self.stop_button = QPushButton("Stop at this")
        self.stop_button.setToolTip("The scene stops when this watch is answered")
        self.form = QFormLayout()
        self.form.setContentsMargins(0, 0, 0, 0)
        self.form.addRow("Body", self.first)
        self.form.addRow("Question", self.kind)
        self.form.addRow("Axis", self.axis)
        value_row = QHBoxLayout()
        value_row.addWidget(self.value, 1)
        value_row.addWidget(self.unit)
        self.form.addRow("Value", value_row)
        self.form.addRow("Other body", self.second)
        self.form.setRowVisible(self.axis, False)
        buttons = QHBoxLayout()
        buttons.addWidget(self.stop_button)
        buttons.addWidget(self.remove_button)
        buttons.addStretch(1)
        asked = QVBoxLayout()
        asked.addWidget(sized(QLabel("Watches"), bold=True))
        asked.addWidget(self.list, 1)
        asked.addLayout(buttons)
        asking = QVBoxLayout()
        asking.addWidget(sized(QLabel("Ask a question"), bold=True))
        asking.addLayout(self.form)
        asking.addWidget(self.add_button, 0, Qt.AlignmentFlag.AlignRight)
        asking.addStretch(1)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(8, 6, 8, 8)
        layout.setSpacing(16)
        layout.addLayout(asked, 1)
        layout.addLayout(asking, 1)
        self.kind.currentIndexChanged.connect(self._kind_changed)
        self.add_button.clicked.connect(self._add)
        self.remove_button.clicked.connect(lambda: self._with_selected(self.sandbox.remove_watch))
        self.stop_button.clicked.connect(lambda: self._with_selected(self.sandbox.set_stop_watch))
        self._watches = []
        self._kind_changed()

    def refresh(self, watch_rows, bodies, axes=1):
        self._show_axes(axes)
        self._watches = [row["watch"] for row in watch_rows]
        current = self.list.currentRow()
        self.list.clear()
        colours = {body["id"]: body["color"] for body in bodies}
        for row in watch_rows:
            text = row["label"] + ("   (the scene stops here)" if row["is_stop"] else "")
            self.list.addItem(
                QListWidgetItem(dots(colours.get(i, "#ffffff") for i in row["object_ids"]), text)
            )
        if 0 <= current < self.list.count():
            self.list.setCurrentRow(current)
        for combo in (self.first, self.second):
            chosen = combo.currentData()
            combo.blockSignals(True)
            combo.clear()
            for body in bodies:
                combo.addItem(dot(body["color"]), body["name"], body["id"])
            index = combo.findData(chosen)
            combo.setCurrentIndex(
                index if index >= 0 else (1 if combo is self.second and len(bodies) > 1 else 0)
            )
            combo.blockSignals(False)

    def _show_axes(self, axes):
        """On a line no axis is asked for; in two or three axes, x, y (offered first: heights
        are most often watched) or z."""
        if axes == self.axes:
            return
        self.axes = axes
        self.axis.clear()
        if axes > 1:
            for axis, name in enumerate(AXIS_NAMES[:axes]):
                self.axis.addItem(name, axis)
            self.axis.setCurrentIndex(1)
        self.form.setRowVisible(self.axis, axes > 1)

    def _kind_changed(self):
        kind = self.kind.currentData()
        meeting = kind == "meeting"
        self.second.setEnabled(meeting)
        self.value.setEnabled(not meeting)
        self.unit.setText("" if meeting else UNIT_SYMBOLS[kind])

    def _add(self):
        kind = self.kind.currentData()
        ids = [self.first.currentData()] + (
            [self.second.currentData()] if kind == "meeting" else []
        )
        axis = self.axis.currentData() if self.axes > 1 else None
        self.sandbox.add_watch(kind, ids, self.value.text(), axis)

    def _with_selected(self, action):
        row = self.list.currentRow()
        if 0 <= row < len(self._watches):
            action(self._watches[row])


class EventsPanel(QWidget):
    """Every event noticed, and for the one picked each body's ranges over its window, axis by
    axis in two or three axes."""

    HEADINGS = ["Event", "#", "noticed at", "proven window", "calculator", "verdict"]

    def __init__(self):
        super().__init__()
        self.table = table(self.HEADINGS)
        self.details = caption("Select an event for each body's ranges over its window.")
        self.details.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 6, 8, 8)
        layout.addWidget(sized(QLabel("Events"), bold=True))
        layout.addWidget(self.table, 1)
        layout.addWidget(self.details)
        self.table.currentCellChanged.connect(lambda row, *_: self._show_details(row))
        self._events = []

    def refresh(self, events, colours=None):
        """Show the events; `colours`, each body's colour by its id, marks the bodies of each."""
        self._events = events
        colours = colours or {}
        self.table.setRowCount(len(events))
        for row, event in enumerate(events):
            texts = [
                event["watch"],
                str(event["number"]),
                figure_text(event["noticed"], 7),
                range_text(event["window"], 7),
                figure_text(event["calculator"], 9),
                verdict_text(event["validated"])
                + (f": {event['reason']}" if event["reason"] else ""),
            ]
            set_row(self.table, row, texts, self._describe(event))
            ids = [body["id"] for body in event["bodies"] if body["id"] in colours]
            self.table.item(row, 0).setIcon(dots(colours[i] for i in ids))
            self.table.item(row, 5).setForeground(QColor(VERDICT_COLOURS[event["validated"]]))
        if not events:
            self.details.setText("No events yet. Ask a question on the left, then run.")
        elif self.table.currentRow() < 0:
            self.details.setText(self._describe(events[-1]))

    @staticmethod
    def _describe(event):
        lines = [f"{event['watch']} (#{event['number']}): {verdict_text(event['validated'])}"]
        for body in event["bodies"]:
            if is_vector(body["x_noticed"]):
                lines.append(EventsPanel._describe_vectors(body))
                continue
            lines.append(
                f"{body['name']}: x over the window {range_text(body.get('x_window'), 8)}, "
                f"calculator {figure_text(body.get('calculator_x'), 9)}; v over the window "
                f"{range_text(body.get('v_window'), 8)}, "
                f"calculator {figure_text(body.get('calculator_v'), 9)}"
            )
        return "\n".join(lines)

    @staticmethod
    def _describe_vectors(body):
        """A body's ranges over an event's window and the calculator's state then, axis by axis."""
        axes = body["x_noticed"]["axes"]
        position, velocity = component_names("x", axes), component_names("v", axes)
        return (
            f"{body['name']}: position over the window "
            f"{components_range_text(body.get('x_window'), position, 8)}; "
            f"calculator {components_text(body.get('calculator_x'), position, 9)}; "
            f"velocity over the window {components_range_text(body.get('v_window'), velocity, 8)}; "
            f"calculator {components_text(body.get('calculator_v'), velocity, 9)}"
        )

    def _show_details(self, row):
        if 0 <= row < len(self._events):
            self.details.setText(self._describe(self._events[row]))

    def rows(self):
        return rows(self.table)


def events_page(watches, events):
    """The watches on the left and the events on the right, the line between them movable."""
    page = QSplitter(Qt.Orientation.Horizontal)
    page.addWidget(watches)
    page.addWidget(events)
    page.setStretchFactor(0, 2)
    page.setStretchFactor(1, 3)
    return page
