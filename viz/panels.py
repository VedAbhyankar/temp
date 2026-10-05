"""The sandbox's panels. Each shows what the simulation reads out and passes
every edit to the window (`self.sandbox`), which makes the Scene's own call
and refreshes everything: the Objects list, the Inspector of one body, the
Watches, the time bar, the Readings and Events tables, and the Assumptions."""

from PySide6.QtCore import Qt
from PySide6.QtGui import QColor
from PySide6.QtWidgets import (
    QAbstractItemView,
    QColorDialog,
    QComboBox,
    QFormLayout,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QTreeWidget,
    QTreeWidgetItem,
    QVBoxLayout,
    QWidget,
)

from simulation.inputs import UNIT_SYMBOLS
from viz.formatting import figure_text, number, range_text, verdict_text

_ID = Qt.ItemDataRole.UserRole
VERDICT_COLOURS = {True: "#1b7f3b", False: "#b3261e", None: "#8a6d00"}


def _field(placeholder=""):
    field = QLineEdit()
    field.setPlaceholderText(placeholder)
    return field


def _with_unit(field, role):
    row = QWidget()
    layout = QHBoxLayout(row)
    layout.setContentsMargins(0, 0, 0, 0)
    layout.addWidget(field, 1)
    layout.addWidget(QLabel(UNIT_SYMBOLS[role]))
    return row


def _table(headings):
    table = QTableWidget(0, len(headings))
    table.setHorizontalHeaderLabels(headings)
    table.verticalHeader().setVisible(False)
    table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
    table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
    table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)
    table.horizontalHeader().setStretchLastSection(True)
    return table


def _set_row(table, row, texts, tooltip=""):
    for column, text in enumerate(texts):
        item = table.item(row, column)
        if item is None:
            item = QTableWidgetItem()
            table.setItem(row, column, item)
        item.setText(text)
        item.setToolTip(tooltip or text)
    return table.item(row, 0)


class ObjectsPanel(QWidget):
    """Every body in the scene; Add and Remove."""

    def __init__(self, sandbox):
        super().__init__()
        self.sandbox = sandbox
        self.list = QListWidget()
        self.add_button = QPushButton("Add body")
        self.remove_button = QPushButton("Remove")
        buttons = QHBoxLayout()
        buttons.addWidget(self.add_button)
        buttons.addWidget(self.remove_button)
        layout = QVBoxLayout(self)
        layout.addWidget(self.list, 1)
        layout.addLayout(buttons)
        self.add_button.clicked.connect(lambda: self.sandbox.add_object())
        self.remove_button.clicked.connect(self._remove)
        self.list.currentItemChanged.connect(self._picked)

    def refresh(self, bodies, selected):
        self.list.blockSignals(True)
        self.list.clear()
        for body in bodies:
            item = QListWidgetItem(body["name"])
            item.setData(_ID, body["id"])
            item.setForeground(QColor(body["color"]).darker(115))
            self.list.addItem(item)
            if body["id"] == selected:
                self.list.setCurrentItem(item)
        self.list.blockSignals(False)
        self.remove_button.setEnabled(selected is not None)

    def _picked(self, item, _previous):
        if item is not None:
            self.sandbox.select(item.data(_ID))

    def _remove(self):
        if self.sandbox.selected is not None:
            self.sandbox.remove_object(self.sandbox.selected)


class InspectorPanel(QWidget):
    """The selected body: its name, colour, position, velocity and acceleration,
    each typed directly, and its scheduled changes of acceleration."""

    ROLES = (("x", "position"), ("v", "velocity"), ("a", "acceleration"))

    def __init__(self, sandbox):
        super().__init__()
        self.sandbox = sandbox
        self.heading = QLabel("No body selected.")
        self.heading.setWordWrap(True)
        self.name = _field()
        self.colour = QPushButton("Colour...")
        self.fields = {symbol: _field() for symbol, _ in self.ROLES}
        self.note = QLabel()
        self.note.setWordWrap(True)
        form = QFormLayout()
        form.addRow("Name", self.name)
        form.addRow("Colour", self.colour)
        for symbol, role in self.ROLES:
            form.addRow(f"{role.capitalize()} {symbol}", _with_unit(self.fields[symbol], role))
        self.schedule = _table(["at t", "acceleration becomes"])
        self.when = _field("time")
        self.becomes = _field("acceleration")
        self.add_change = QPushButton("Schedule")
        self.remove_change = QPushButton("Remove change")
        adding = QHBoxLayout()
        adding.addWidget(_with_unit(self.when, "time"))
        adding.addWidget(_with_unit(self.becomes, "acceleration"))
        adding.addWidget(self.add_change)
        layout = QVBoxLayout(self)
        layout.addWidget(self.heading)
        layout.addLayout(form)
        layout.addWidget(self.note)
        layout.addWidget(QLabel("Scheduled changes of acceleration"))
        layout.addWidget(self.schedule, 1)
        layout.addLayout(adding)
        layout.addWidget(self.remove_change)
        self.name.editingFinished.connect(self._rename)
        self.colour.clicked.connect(self._recolour)
        for symbol, role in self.ROLES:
            self.fields[symbol].editingFinished.connect(lambda s=symbol, r=role: self._edit(s, r))
        self.add_change.clicked.connect(self._schedule)
        self.remove_change.clicked.connect(self._unschedule)
        self._changes = []

    def refresh(self, body, at_start, schedule_rows):
        enabled = body is not None
        for widget in (
            self.name,
            self.colour,
            *self.fields.values(),
            self.when,
            self.becomes,
            self.add_change,
        ):
            widget.setEnabled(enabled)
        if body is None:
            self.heading.setText("No body selected: pick one in Objects, or add one.")
            self.schedule.setRowCount(0)
            return
        self.heading.setText(f"<b>{body['name']}</b> ({body['id']})")
        if not self.name.hasFocus():
            self.name.setText(body["name"])
        for symbol, _ in self.ROLES:
            if not self.fields[symbol].hasFocus():
                self.fields[symbol].setText(number(body[symbol]["value"], 10))
                self.fields[symbol].setToolTip(figure_text(body[symbol], 12))
        self.note.setText(
            "At t = 0 an edit sets this body's start."
            if at_start
            else "Mid-run, an edit changes the motion from this moment on; Reset discards it."
        )
        self._changes = [row["change"] for row in schedule_rows]
        self.schedule.setRowCount(len(schedule_rows))
        for row, change in enumerate(schedule_rows):
            _set_row(
                self.schedule,
                row,
                [figure_text(change["time"]), figure_text(change["acceleration"])],
            )

    def _rename(self):
        if self.sandbox.selected is not None and self.name.text().strip():
            self.sandbox.rename(self.sandbox.selected, self.name.text().strip())

    def _recolour(self):
        if self.sandbox.selected is None:
            return
        colour = QColorDialog.getColor()
        if colour.isValid():
            self.sandbox.recolour(self.sandbox.selected, colour.name())

    def _edit(self, symbol, role):
        if self.sandbox.selected is not None:
            self.sandbox.apply_field(self.sandbox.selected, role, self.fields[symbol].text())

    def _schedule(self):
        if self.sandbox.selected is not None:
            self.sandbox.schedule(self.sandbox.selected, self.when.text(), self.becomes.text())

    def _unschedule(self):
        row = self.schedule.currentRow()
        if 0 <= row < len(self._changes):
            self.sandbox.unschedule(self._changes[row])


class WatchesPanel(QWidget):
    """The questions asked of the motion: when does a body reach a position or a
    velocity, when do two bodies meet; and which one the scene stops at."""

    KINDS = (
        ("reaches a position", "position"),
        ("reaches a velocity", "velocity"),
        ("meets", "meeting"),
    )

    def __init__(self, sandbox):
        super().__init__()
        self.sandbox = sandbox
        self.list = QListWidget()
        self.kind = QComboBox()
        for text, kind in self.KINDS:
            self.kind.addItem(text, kind)
        self.first = QComboBox()
        self.second = QComboBox()
        self.value = _field("value")
        self.unit = QLabel(UNIT_SYMBOLS["position"])
        self.add_button = QPushButton("Add watch")
        self.remove_button = QPushButton("Remove")
        self.stop_button = QPushButton("Stop at this")
        form = QFormLayout()
        form.addRow("Body", self.first)
        form.addRow("Question", self.kind)
        value_row = QHBoxLayout()
        value_row.addWidget(self.value, 1)
        value_row.addWidget(self.unit)
        form.addRow("Value", value_row)
        form.addRow("Other body", self.second)
        buttons = QHBoxLayout()
        buttons.addWidget(self.remove_button)
        buttons.addWidget(self.stop_button)
        layout = QVBoxLayout(self)
        layout.addWidget(self.list, 1)
        layout.addLayout(buttons)
        layout.addLayout(form)
        layout.addWidget(self.add_button)
        self.kind.currentIndexChanged.connect(self._kind_changed)
        self.add_button.clicked.connect(self._add)
        self.remove_button.clicked.connect(lambda: self._with_selected(self.sandbox.remove_watch))
        self.stop_button.clicked.connect(lambda: self._with_selected(self.sandbox.set_stop_watch))
        self._watches = []
        self._kind_changed()

    def refresh(self, watch_rows, bodies):
        self._watches = [row["watch"] for row in watch_rows]
        current = self.list.currentRow()
        self.list.clear()
        for row in watch_rows:
            self.list.addItem(
                row["label"] + ("   (the scene stops here)" if row["is_stop"] else "")
            )
        if 0 <= current < self.list.count():
            self.list.setCurrentRow(current)
        for combo in (self.first, self.second):
            chosen = combo.currentData()
            combo.blockSignals(True)
            combo.clear()
            for body in bodies:
                combo.addItem(body["name"], body["id"])
            index = combo.findData(chosen)
            combo.setCurrentIndex(
                index if index >= 0 else (1 if combo is self.second and len(bodies) > 1 else 0)
            )
            combo.blockSignals(False)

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
        self.sandbox.add_watch(kind, ids, self.value.text())

    def _with_selected(self, action):
        row = self.list.currentRow()
        if 0 <= row < len(self._watches):
            action(self._watches[row])


class ReadingsPanel(QWidget):
    """Every body now: the simulation's x, v, a beside the calculator's x, v,
    each with its error range, and whether the ranges overlap."""

    HEADINGS = ["Body", "x", "v", "a", "calculator x", "calculator v", "agrees"]

    def __init__(self):
        super().__init__()
        self.clock = QLabel()
        self.table = _table(self.HEADINGS)
        layout = QVBoxLayout(self)
        layout.addWidget(self.clock)
        layout.addWidget(self.table, 1)

    def refresh(self, snapshot):
        self.clock.setText(
            f"t = {figure_text(snapshot['time'], 9)}    "
            f"step = {figure_text(snapshot['step_size'])}    "
            f"stop: {snapshot['stop']}"
        )
        bodies = snapshot["objects"]
        self.table.setRowCount(len(bodies))
        for row, body in enumerate(bodies):
            texts = [body["name"]] + [
                figure_text(body[key], 9) for key in ("x", "v", "a", "calculator_x", "calculator_v")
            ]
            texts.append("yes" if body["agrees"] else "NO")
            _set_row(self.table, row, texts)
            self.table.item(row, 0).setForeground(QColor(body["color"]).darker(115))

    def rows(self):
        return [
            [self.table.item(r, c).text() for c in range(self.table.columnCount())]
            for r in range(self.table.rowCount())
        ]


class EventsPanel(QWidget):
    """Every event noticed: what was asked, when the simulation noticed it, the
    window it proves, the calculator's moment, and the verdict."""

    HEADINGS = ["Event", "#", "noticed at", "proven window", "calculator", "verdict"]

    def __init__(self):
        super().__init__()
        self.table = _table(self.HEADINGS)
        self.details = QLabel("Select an event for each body's ranges over its window.")
        self.details.setWordWrap(True)
        self.details.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        layout = QVBoxLayout(self)
        layout.addWidget(self.table, 1)
        layout.addWidget(self.details)
        self.table.currentCellChanged.connect(lambda row, *_: self._show_details(row))
        self._events = []

    def refresh(self, events):
        self._events = events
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
            _set_row(self.table, row, texts, self._describe(event))
            self.table.item(row, 5).setForeground(QColor(VERDICT_COLOURS[event["validated"]]))
        if not events:
            self.details.setText("No events yet. Add a watch, then run.")
        elif self.table.currentRow() < 0:
            self.details.setText(self._describe(events[-1]))

    @staticmethod
    def _describe(event):
        lines = [f"{event['watch']} (#{event['number']}): {verdict_text(event['validated'])}"]
        for body in event["bodies"]:
            lines.append(
                f"{body['name']}: x over the window {range_text(body.get('x_window'), 8)}, "
                f"calculator {figure_text(body.get('calculator_x'), 9)}; v over the window "
                f"{range_text(body.get('v_window'), 8)}, "
                f"calculator {figure_text(body.get('calculator_v'), 9)}"
            )
        return "\n".join(lines)

    def _show_details(self, row):
        if 0 <= row < len(self._events):
            self.details.setText(self._describe(self._events[row]))

    def rows(self):
        return [
            [self.table.item(r, c).text() for c in range(self.table.columnCount())]
            for r in range(self.table.rowCount())
        ]


class AssumptionsPanel(QTreeWidget):
    """Every assumption the engine and the simulation hold, where each is
    enforced in code, and which test checks it."""

    def __init__(self, assumptions):
        super().__init__()
        self.setColumnCount(2)
        self.setHeaderLabels(["Assumption", "Statement"])
        self.setWordWrap(True)
        layers = {}
        for entry in assumptions:
            if entry["layer"] not in layers:
                layers[entry["layer"]] = QTreeWidgetItem([f"{entry['layer'].capitalize()}", ""])
                self.addTopLevelItem(layers[entry["layer"]])
            item = QTreeWidgetItem([f"{entry['id']}  {entry['title']}", entry["statement"]])
            item.setToolTip(1, entry["statement"])
            item.setToolTip(
                0,
                "Enforced by:\n  " + "\n  ".join(entry["enforced_by"])
                + "\nChecked by:\n  " + "\n  ".join(entry["checked_by"]),
            )  # fmt: skip
            layers[entry["layer"]].addChild(item)
        self.expandAll()
        self.header().setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
