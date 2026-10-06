"""The sandbox's panels. Each shows what the simulation reads out and passes
every edit to the window (`self.sandbox`), which makes the Scene's own call
and refreshes everything: the Objects list, the Inspector of one body, the
Watches, the time bar, the Readings and Events tables, the motion of one body
seen from another, and the Assumptions.

On a line every value is one number with its range. In a scene of two or
three axes a position, a velocity and an acceleration are vectors: each is
typed and read component by component, every component with its own range,
beside its length."""

from PySide6.QtCore import Qt
from PySide6.QtGui import QColor
from PySide6.QtWidgets import (
    QAbstractItemView,
    QColorDialog,
    QComboBox,
    QFormLayout,
    QGridLayout,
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
from simulation.readings import AXIS_NAMES
from viz.formatting import (
    component_figure,
    component_names,
    components_range_text,
    components_text,
    figure_text,
    is_vector,
    number,
    range_text,
    verdict_text,
)

_ID = Qt.ItemDataRole.UserRole
VERDICT_COLOURS = {True: "#1b7f3b", False: "#b3261e", None: "#8a6d00"}
ROLE_TITLES = {"x": "position", "v": "velocity", "a": "acceleration"}
LENGTH_NAMES = {"x": "length |x|", "v": "speed |v|", "a": "length |a|"}
DIRECTION_HINTS = {
    2: ("at", "", "degrees above the x axis, toward y"),
    3: ("elevation", "azimuth", "degrees above the level; degrees turned from x toward z"),
}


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


def _components_row(stem, role):
    """A row of three fields, one per axis, each named, then the unit: the
    third is hidden in a scene of two axes. Returns the row, the third axis's
    widgets, and the fields."""
    row = QWidget()
    layout = QHBoxLayout(row)
    layout.setContentsMargins(0, 0, 0, 0)
    layout.setSpacing(3)
    fields, third = [], []
    for axis, name in enumerate(component_names(stem, 3)):
        label, field = QLabel(name), _field(name)
        field.setMinimumWidth(40)
        layout.addWidget(label)
        layout.addWidget(field, 1)
        fields.append(field)
        if axis == 2:
            third += [label, field]
    layout.addWidget(QLabel(UNIT_SYMBOLS[role]))
    return row, third, fields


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


def _set_headings(table, headings):
    """Give `table` these column headings, if it has others."""
    shown = [table.horizontalHeaderItem(c) for c in range(table.columnCount())]
    if [item.text() if item else "" for item in shown] != headings:
        table.setColumnCount(len(headings))
        table.setHorizontalHeaderLabels(headings)


def _rows(table):
    return [
        [table.item(r, c).text() for c in range(table.columnCount())]
        for r in range(table.rowCount())
    ]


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


def _change_text(change):
    """What a scheduled change sets: an acceleration, or a named force (or its end)."""
    if change.get("kind") == "force":
        force = change["force"]
        return (
            f"{change['name']} ends"
            if force is None
            else f"{change['name']} = {figure_text(force)}"
        )
    return figure_text(change["acceleration"])


class InspectorPanel(QWidget):
    """The selected body: its name, colour, position, velocity and acceleration,
    each typed directly, and its scheduled changes of acceleration.

    In a scene of two or three axes each of them is typed component by
    component, one field per axis, an edit of one component keeping the
    others exactly; the velocity may also be typed as a speed and its
    direction in degrees: one angle above the x axis in two axes, an
    elevation and an azimuth in three. Below the fields every component is
    read out with its range, beside each vector's length, the calculator's
    position and velocity, the body's telemetry and whether it agrees with
    the calculator."""

    ROLES = (("x", "position"), ("v", "velocity"), ("a", "acceleration"))

    def __init__(self, sandbox):
        super().__init__()
        self.sandbox = sandbox
        self.axes = None
        self.heading = QLabel("No body selected.")
        self.heading.setWordWrap(True)
        self.name = _field()
        self.colour = QPushButton("Colour...")
        self.fields = {symbol: _field() for symbol, _ in self.ROLES}
        self.components = {}  # (symbol, axis) -> the field for that component
        self._shown = {}  # field -> the text last shown in it
        self._component_rows, self._third_axis = {}, []
        for symbol, role in self.ROLES:
            row, third, fields = _components_row(symbol, role)
            self._component_rows[symbol] = row
            self._third_axis += third
            for axis, field in enumerate(fields):
                self.components[symbol, axis] = field
        self.speed = _field("speed")
        self.angles = [_field("degrees"), _field("degrees")]
        self.angle_labels = [QLabel(), QLabel()]
        self.set_direction = QPushButton("Set")
        self._direction_row = QWidget()
        grid = QGridLayout(self._direction_row)
        grid.setContentsMargins(0, 0, 0, 0)
        grid.setHorizontalSpacing(3)
        grid.addWidget(self.speed, 0, 0, 1, 2)
        grid.addWidget(QLabel(UNIT_SYMBOLS["velocity"]), 0, 2)
        grid.addWidget(self.set_direction, 0, 3, 1, 3)
        second_degrees = QLabel("°")
        for column, widget in enumerate(
            (self.angle_labels[0], self.angles[0], QLabel("°"), self.angle_labels[1],
             self.angles[1], second_degrees)
        ):  # fmt: skip
            grid.addWidget(widget, 1, column)
        self._second_angle = [self.angle_labels[1], self.angles[1], second_degrees]
        self.values = _table(["quantity", "value ± range"])
        self.note = QLabel()
        self.note.setWordWrap(True)
        self.form = QFormLayout()
        self.form.addRow("Name", self.name)
        self.form.addRow("Colour", self.colour)
        self._line_rows = []
        for symbol, role in self.ROLES:
            row = _with_unit(self.fields[symbol], role)
            self.form.addRow(f"{role.capitalize()} {symbol}", row)
            self._line_rows.append(row)
        for symbol, role in self.ROLES:
            self.form.addRow(role.capitalize(), self._component_rows[symbol])
            if symbol == "v":
                self.form.addRow("Speed, direction", self._direction_row)
        self.schedule = _table(["at t", "acceleration becomes"])
        self.when = _field("time")
        self.becomes = _field("acceleration")
        self._becomes_row = _with_unit(self.becomes, "acceleration")
        self._becomes_vector, third, self.becomes_components = _components_row("a", "acceleration")
        self._third_axis += third
        self.add_change = QPushButton("Schedule")
        self.remove_change = QPushButton("Remove change")
        adding = QHBoxLayout()
        adding.addWidget(_with_unit(self.when, "time"))
        adding.addWidget(self._becomes_row)
        adding.addWidget(self.add_change)
        layout = QVBoxLayout(self)
        layout.addWidget(self.heading)
        layout.addLayout(self.form)
        layout.addWidget(self.values, 1)
        layout.addWidget(self.note)
        layout.addWidget(QLabel("Scheduled changes of acceleration"))
        layout.addWidget(self.schedule, 1)
        layout.addWidget(self._becomes_vector)
        layout.addLayout(adding)
        layout.addWidget(self.remove_change)
        self.name.editingFinished.connect(self._rename)
        self.colour.clicked.connect(self._recolour)
        for symbol, role in self.ROLES:
            self.fields[symbol].editingFinished.connect(lambda s=symbol, r=role: self._edit(s, r))
            for axis in range(3):
                self.components[symbol, axis].editingFinished.connect(
                    lambda s=symbol, r=role, k=axis: self._edit_component(s, r, k)
                )
        self.set_direction.clicked.connect(self._direct)
        for field in (self.speed, *self.angles):
            field.returnPressed.connect(self._direct)
        self.add_change.clicked.connect(self._schedule)
        self.remove_change.clicked.connect(self._unschedule)
        self._changes = []
        self._show_axes(1)

    def _show_axes(self, axes):
        """The fields a scene of `axes` axes takes: one per value on a line, one per
        component in two or three axes."""
        if axes == self.axes:
            return
        self.axes = axes
        vector = axes > 1
        for row in self._line_rows:
            self.form.setRowVisible(row, not vector)
        for row in self._component_rows.values():
            self.form.setRowVisible(row, vector)
        self.form.setRowVisible(self._direction_row, vector)
        for widget in self._third_axis:
            widget.setVisible(axes == 3)
        for widget in self._second_angle:
            widget.setVisible(axes == 3)
        self.values.setVisible(vector)
        self._becomes_row.setVisible(not vector)
        self._becomes_vector.setVisible(vector)
        if vector:
            first, second, hint = DIRECTION_HINTS[axes]
            self.angle_labels[0].setText(first)
            self.angle_labels[1].setText(second)
            self._direction_row.setToolTip(f"The velocity as a speed and its direction: {hint}")

    def refresh(self, body, at_start, schedule_rows, axes=1):
        self._show_axes(axes)
        enabled = body is not None
        for widget in (
            self.name,
            self.colour,
            *self.fields.values(),
            *self.components.values(),
            self.speed,
            *self.angles,
            self.set_direction,
            self.when,
            self.becomes,
            *self.becomes_components,
            self.add_change,
        ):
            widget.setEnabled(enabled)
        if body is None:
            self.heading.setText("No body selected: pick one in Objects, or add one.")
            self.schedule.setRowCount(0)
            self.values.setRowCount(0)
            return
        self.heading.setText(f"<b>{body['name']}</b> ({body['id']})")
        if not self.name.hasFocus():
            self.name.setText(body["name"])
        if axes == 1:
            for symbol, _ in self.ROLES:
                if not self.fields[symbol].hasFocus():
                    self.fields[symbol].setText(number(body[symbol]["value"], 10))
                    self.fields[symbol].setToolTip(figure_text(body[symbol], 12))
        else:
            for symbol, _ in self.ROLES:
                for axis, name in enumerate(component_names(symbol, axes)):
                    field = self.components[symbol, axis]
                    part = component_figure(body[symbol], axis)
                    if not field.hasFocus():
                        self._shown[field] = number(part["value"], 10)
                        field.setText(self._shown[field])
                        field.setCursorPosition(0)  # a narrow field shows a number's start
                    field.setToolTip(f"{name} = {figure_text(part, 12)}")
            self._show_values(body, axes)
        self.note.setText(
            "At t = 0 an edit sets this body's start."
            if at_start
            else "Mid-run, an edit changes the motion from this moment on; Reset discards it."
        )
        self._changes = [row["change"] for row in schedule_rows]
        self.schedule.setRowCount(len(schedule_rows))
        for row, change in enumerate(schedule_rows):
            _set_row(self.schedule, row, [figure_text(change["time"]), _change_text(change)])

    def _show_values(self, body, axes):
        """Every component with its range, each vector's length, the calculator's
        position and velocity, the telemetry, and the agreement with the calculator."""
        rows = []
        for symbol, _ in self.ROLES:
            for axis, name in enumerate(component_names(symbol, axes)):
                rows.append((name, figure_text(component_figure(body[symbol], axis), 12)))
            rows.append((LENGTH_NAMES[symbol], figure_text(body[symbol]["magnitude"], 12)))
        rows.append(("calculator position", figure_text(body["calculator_x"], 12)))
        rows.append(("calculator velocity", figure_text(body["calculator_v"], 12)))
        for name, figure in body["telemetry"].items():
            rows.append((f"telemetry: {name}", figure_text(figure, 12)))
        rows.append(("agrees with the calculator", "yes" if body["agrees"] else "NO"))
        self.values.setRowCount(len(rows))
        for row, texts in enumerate(rows):
            _set_row(self.values, row, list(texts))
        self.values.item(len(rows) - 1, 1).setForeground(QColor(VERDICT_COLOURS[body["agrees"]]))

    def value_rows(self):
        """The readout below the fields, as text: [quantity, value ± range]."""
        return _rows(self.values)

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

    def _edit_component(self, symbol, role, axis):
        """A component typed: applied unless the field still holds the text it showed,
        so leaving a field untouched never rounds its component to the digits shown."""
        field = self.components[symbol, axis]
        if self.sandbox.selected is None or field.text() == self._shown.get(field):
            return
        self.sandbox.apply_component(self.sandbox.selected, role, axis, field.text())

    def _direct(self):
        if self.sandbox.selected is not None and self.axes and self.axes > 1:
            self.sandbox.apply_by_angles(
                self.sandbox.selected,
                "velocity",
                self.speed.text(),
                [field.text() for field in self.angles[: self.axes - 1]],
            )

    def _schedule(self):
        if self.sandbox.selected is None:
            return
        if self.axes == 1:
            becomes = self.becomes.text()
        else:
            becomes = [field.text() for field in self.becomes_components[: self.axes]]
        self.sandbox.schedule(self.sandbox.selected, self.when.text(), becomes)

    def _unschedule(self):
        row = self.schedule.currentRow()
        if 0 <= row < len(self._changes):
            self.sandbox.unschedule(self._changes[row])


class WatchesPanel(QWidget):
    """The questions asked of the motion: when does a body reach a position or a
    velocity, when do two bodies meet; and which one the scene stops at. In a
    scene of two or three axes each question names its axis: when does the
    ball reach y = 0, when is v_y zero, when do the dart and the monkey line
    up along x?"""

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
        self.kind = QComboBox()
        for text, kind in self.KINDS:
            self.kind.addItem(text, kind)
        self.first = QComboBox()
        self.second = QComboBox()
        self.axis = QComboBox()
        self.axis.setToolTip("The axis the question is asked along")
        self.value = _field("value")
        self.unit = QLabel(UNIT_SYMBOLS["position"])
        self.add_button = QPushButton("Add watch")
        self.remove_button = QPushButton("Remove")
        self.stop_button = QPushButton("Stop at this")
        self.form = QFormLayout()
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
        buttons.addWidget(self.remove_button)
        buttons.addWidget(self.stop_button)
        layout = QVBoxLayout(self)
        layout.addWidget(self.list, 1)
        layout.addLayout(buttons)
        layout.addLayout(self.form)
        layout.addWidget(self.add_button)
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

    def _show_axes(self, axes):
        """On a line no axis is asked for; in two or three axes, x, y (first offered:
        heights are most often watched) or z."""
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


class ReadingsPanel(QWidget):
    """Every body now: the simulation's x, v, a beside the calculator's x, v,
    each with its error range, and whether the ranges overlap. In two or
    three axes each vector is read component by component, every component
    with its range, and its length beside it."""

    HEADINGS = ["Body", "x", "v", "a", "calculator x", "calculator v", "agrees"]

    def __init__(self):
        super().__init__()
        self.clock = QLabel()
        self.table = _table(self.HEADINGS)
        layout = QVBoxLayout(self)
        layout.addWidget(self.clock)
        layout.addWidget(self.table, 1)

    @classmethod
    def headings(cls, axes):
        """The columns for a scene of `axes` axes: on a line, HEADINGS; in two or
        three axes, the vectors named by their components, then their lengths."""
        if axes == 1:
            return list(cls.HEADINGS)
        position = f"({', '.join(component_names('x', axes))})"
        velocity = f"({', '.join(component_names('v', axes))})"
        return [
            "Body",
            f"position {position}",
            f"velocity {velocity}",
            f"acceleration ({', '.join(component_names('a', axes))})",
            f"calculator {position}",
            f"calculator {velocity}",
            "agrees",
            LENGTH_NAMES["x"],
            LENGTH_NAMES["v"],
            LENGTH_NAMES["a"],
        ]

    def refresh(self, snapshot):
        self.clock.setText(
            f"t = {figure_text(snapshot['time'], 9)}    "
            f"step = {figure_text(snapshot['step_size'])}    "
            f"stop: {snapshot['stop']}"
        )
        axes = snapshot["axes"]
        _set_headings(self.table, self.headings(axes))
        bodies = snapshot["objects"]
        self.table.setRowCount(len(bodies))
        for row, body in enumerate(bodies):
            texts = [body["name"]] + [
                figure_text(body[key], 9) for key in ("x", "v", "a", "calculator_x", "calculator_v")
            ]
            texts.append("yes" if body["agrees"] else "NO")
            if axes > 1:
                texts += [figure_text(body[key]["magnitude"], 9) for key in ("x", "v", "a")]
            _set_row(self.table, row, texts)
            self.table.item(row, 0).setForeground(QColor(body["color"]).darker(115))

    def rows(self):
        return _rows(self.table)


class EventsPanel(QWidget):
    """Every event noticed: what was asked, when the simulation noticed it, the
    window it proves, the calculator's moment, and the verdict. Selecting an
    event gives each body's ranges over its window, axis by axis in two or
    three axes."""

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
        """A body's ranges over an event's window and the calculator's state then,
        axis by axis."""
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
        return _rows(self.table)


class RelativePanel(QWidget):
    """The motion of one body seen from another, now: the velocity of one minus
    the velocity of the other, and the same of their positions (the Galilean
    addition of velocities, Tier 1's), with the speed and the distance
    between them, every component with its range. The simulation reads it
    out; the panel only picks the two bodies. A line, Tier 0's, has none."""

    HEADINGS = ["quantity", "value ± range"]

    def __init__(self, sandbox):
        super().__init__()
        self.sandbox = sandbox
        self.of = QComboBox()
        self.seen_from = QComboBox()
        self.note = QLabel()
        self.note.setWordWrap(True)
        self.table = _table(self.HEADINGS)
        top = QHBoxLayout()
        top.addWidget(QLabel("The motion of"))
        top.addWidget(self.of, 1)
        top.addWidget(QLabel("seen from"))
        top.addWidget(self.seen_from, 1)
        layout = QVBoxLayout(self)
        layout.addLayout(top)
        layout.addWidget(self.note)
        layout.addWidget(self.table, 1)
        self.of.activated.connect(lambda _: self.sandbox.refresh())
        self.seen_from.activated.connect(lambda _: self.sandbox.refresh())

    def set_bodies(self, bodies, selected):
        """Offer every body; keep the two chosen while they remain, else follow the
        selected body, seen from the first other one."""
        ids = [body["id"] for body in bodies]
        of = self.of.currentData() if self.of.currentData() in ids else selected
        others = [i for i in ids if i != of]
        seen_from = self.seen_from.currentData()
        if seen_from not in others:
            seen_from = others[0] if others else None
        for combo, chosen in ((self.of, of), (self.seen_from, seen_from)):
            combo.blockSignals(True)
            combo.clear()
            for body in bodies:
                combo.addItem(body["name"], body["id"])
            combo.setCurrentIndex(combo.findData(chosen))
            combo.blockSignals(False)

    def pair(self):
        """(of, seen_from): the ids of the two bodies chosen, None where none is."""
        return self.of.currentData(), self.seen_from.currentData()

    def show_motion(self, seen, axes):
        """Show readings.relative's record `seen`, or why there is none."""
        vector = axes > 1
        self.of.setEnabled(vector)
        self.seen_from.setEnabled(vector)
        if not vector:
            self.note.setText("Relative motion is Tier 1's: it needs a scene of two or three axes.")
            self.table.setRowCount(0)
            return
        if seen is None:
            self.note.setText("Pick two different bodies.")
            self.table.setRowCount(0)
            return
        self.note.setText(
            "The first body's velocity minus the second's, and its position minus the second's."
        )
        rows = []
        for key, stem, length in (
            ("velocity", "v", "speed"),
            ("position", "x", "distance"),
        ):
            for axis, name in enumerate(component_names(stem, axes)):
                rows.append(
                    (f"relative {name}", figure_text(component_figure(seen[key], axis), 12))
                )
            rows.append((length, figure_text(seen[length], 12)))
        self.table.setRowCount(len(rows))
        for row, texts in enumerate(rows):
            _set_row(self.table, row, list(texts))

    def rows(self):
        return _rows(self.table)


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
