"""The Inspector's editors of what acts on a body over time: its forces, its turning and its
scheduled changes.

Each shows what the simulation reads out and passes every edit to the window, which makes the
Scene's own call. A named force is typed by its components or as a length and its angles, on
the body alone or as an equal and opposite pair with another body with a mass (A2.15), now or
at a moment to come (A2.12). A rigid body's angle, spin and named torques are typed (Tier 6).
A scheduled change adds to an acceleration (a body without a mass), or sets a named force, at
a moment.
"""

from PySide6.QtWidgets import (
    QComboBox,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from viz.chrome.formatting import figure_text, number
from viz.chrome.icons import dot, dots
from viz.chrome.widgets import (
    Section,
    components_row,
    direction_row,
    field,
    fit_rows,
    rows,
    set_headings,
    set_row,
    table,
    with_unit,
)

DIRECTION_HINTS = {
    2: ("at", "", "degrees above the x axis, toward y"),
    3: ("elevation", "azimuth", "degrees above the level; degrees turned from x toward z"),
    4: ("at", "", "degrees above the x axis, toward y: in the plane the projection draws (A1.14)"),
}


def _form():
    form = QFormLayout()
    form.setContentsMargins(0, 0, 0, 0)
    form.setVerticalSpacing(5)
    return form


class ForcesEditor(QWidget):
    """The forces on a body with a mass now, and the fields that set, end or schedule one."""

    def __init__(self, sandbox):
        super().__init__()
        self.sandbox = sandbox
        self.axes = 2
        self.forces = table(["force", "components", "length"])
        self.forces.setToolTip(
            "Each named force, its weight m g in the scene's field, and the net force, each "
            "value's range on hovering it. Click a named force to edit it."
        )
        self.force_name = field("name: push, wind...")
        self.force_partner = QComboBox()
        self.force_partner.setSizeAdjustPolicy(
            QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon
        )
        self.force_partner.setMinimumContentsLength(16)  # a long name gives way to the panel
        self.force_partner.setToolTip(
            "On this body alone, or as a pair (A2.15): the force on this body and, equal and "
            "opposite, on the other"
        )
        row, self.third_axis, self.force_components = components_row("F", "force")
        self._components_row = row
        self.force_length = field("length")
        self.force_angles = [field("degrees"), field("degrees")]
        self.force_angle_labels = [QLabel(), QLabel()]
        self.set_force_by_angles = QPushButton("Set")
        self.set_force_by_angles.setToolTip("Set the force as this length and direction")
        self._direction_row, self.second_angle = direction_row(
            self.force_length, self.force_angles, self.force_angle_labels, "force",
            self.set_force_by_angles,
        )  # fmt: skip
        self.force_when = field("now")
        self.force_when.setToolTip(
            "Empty: the change is made now. A moment to come: it is scheduled for then (A2.12)"
        )
        self.set_force_button = QPushButton("Set force")
        self.set_force_button.setToolTip("Set the force as these components")
        self.end_force_button = QPushButton("End force")
        form = _form()
        form.addRow("Name", self.force_name)
        form.addRow("Acting on", self.force_partner)
        form.addRow("Components", self._components_row)
        form.addRow("Length, direction", self._direction_row)
        form.addRow("At t", with_unit(self.force_when, "time"))
        buttons = QHBoxLayout()
        buttons.addStretch(1)
        buttons.addWidget(self.end_force_button)
        buttons.addWidget(self.set_force_button)
        self.editing = Section("Set, end or schedule a force", expanded=False)
        self.editing.add(form)
        self.editing.add(buttons)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self.forces, 1)
        layout.addWidget(self.editing)
        self.forces.cellClicked.connect(self._picked)
        self.set_force_button.clicked.connect(self._set)
        self.set_force_by_angles.clicked.connect(self._set_by_angles)
        for line in (self.force_length, *self.force_angles):
            line.returnPressed.connect(self._set_by_angles)
        self.end_force_button.clicked.connect(self._end)
        self._rows = []

    def show_axes(self, axes):
        self.axes = axes
        for widget in self.third_axis + self.second_angle:
            widget.setVisible(axes == 3)
        if axes > 1:
            first, second, hint = DIRECTION_HINTS[axes]
            self.force_angle_labels[0].setText(first)
            self.force_angle_labels[1].setText(second)
            self._direction_row.setToolTip(f"The force as its length and its direction: {hint}")

    def refresh(self, body, bodies):
        """The body's forces now: each named force, the pulls on it, its weight in the scene's
        field and the net force; and the other bodies with a mass it may be paired with."""
        found = [("force", name, figure) for name, figure in body["forces"].items()]
        found += [("pull", f"pull of {name}", f) for name, f in body.get("pulls", {}).items()]
        found += [
            ("undefined", f"pull of {name}", reason)
            for name, reason in body.get("undefined_pulls", {}).items()
        ]  # A5.17: the law has no value here
        found += [("weight", "weight m g", body["weight"]), ("net", "net force", body["net_force"])]
        self._rows = found
        self.forces.setRowCount(len(found))
        quiet = self.palette().placeholderText().color()
        for row, (kind, name, figure) in enumerate(found):
            ranged = []  # each value with its range, in the cell's tooltip
            if kind == "undefined":
                texts = [name, f"undefined here: {figure}", "-"]
            elif figure is None:
                texts = [name, "none (no field)", "-"]
            else:
                parts = (figure, figure["magnitude"])
                texts = [name] + [figure_text(part, 8, ranges=False) for part in parts]
                ranged = [name] + [figure_text(part, 8) for part in parts]
            set_row(self.forces, row, texts)
            for column, text in enumerate(ranged):
                self.forces.item(row, column).setToolTip(text)
            for column in range(len(texts)):
                item = self.forces.item(row, column)
                font = item.font()
                font.setItalic(kind != "force")
                item.setFont(font)
                item.setForeground(quiet if kind != "force" else self.palette().text().color())
        fit_rows(self.forces)
        self._offer_partners(body, bodies)

    def _offer_partners(self, body, bodies):
        partners = [("this body alone", None)] + [
            (f"it and, opposite, {other['name']}", other["id"])
            for other in bodies
            if "mass" in other and other["id"] != body["id"]
        ]
        colours = {other["id"]: other["color"] for other in bodies}
        offered = [
            (self.force_partner.itemText(i), self.force_partner.itemData(i))
            for i in range(self.force_partner.count())
        ]
        if offered != partners:  # rebuilt only when it changes, so an open list stays open
            chosen = self.force_partner.currentData()
            self.force_partner.blockSignals(True)
            self.force_partner.clear()
            for text, object_id in partners:
                shown = [body["color"]] + ([colours[object_id]] if object_id else [])
                self.force_partner.addItem(dots(shown) if object_id else dot(body["color"]),
                                           text, object_id)  # fmt: skip
            ids = [object_id for _, object_id in partners]
            self.force_partner.setCurrentIndex(ids.index(chosen) if chosen in ids else 0)
            self.force_partner.blockSignals(False)

    def clear(self):
        self.forces.setRowCount(0)
        self._rows = []

    def rows(self):
        """The forces table, as text: [force, components, length]; each value's range is in
        its cell's tooltip."""
        return rows(self.forces)

    def _picked(self, row, _column):
        """A named force clicked in the table: its name and components, to edit."""
        if 0 <= row < len(self._rows) and self._rows[row][0] == "force":
            _, name, figure = self._rows[row]
            self.editing.set_expanded(True)
            self.force_name.setText(name)
            for line, part in zip(self.force_components, figure["components"]):
                line.setText(number(part["value"], 10))
                line.setCursorPosition(0)

    def _call(self):
        """What every force edit names: the body, the force's name, the body it is paired with
        (None for none), and the moment typed (empty for now)."""
        return dict(
            object_id=self.sandbox.selected,
            name=self.force_name.text(),
            partner=self.force_partner.currentData(),
            when=self.force_when.text(),
        )

    def _set(self):
        if self.sandbox.selected is not None and self.axes > 1:
            texts = [line.text() for line in self.force_components[: self.axes]]
            self.sandbox.set_force(texts=texts, **self._call())

    def _set_by_angles(self):
        if self.sandbox.selected is not None and self.axes > 1:
            self.sandbox.set_force_by_angles(
                length=self.force_length.text(),
                angles=[line.text() for line in self.force_angles[: self.axes - 1]],
                **self._call(),
            )

    def _end(self):
        if self.sandbox.selected is not None and self.axes > 1:
            self.sandbox.end_force(**self._call())


class TurningEditor(QWidget):
    """A rigid body's angle and spin, typed, and the fields that set or end a named torque."""

    def __init__(self, sandbox):
        super().__init__()
        self.sandbox = sandbox
        self.angle = field("rad")
        self.angle.setToolTip("Its angle, radians counterclockwise from x: at t = 0 its start")
        self.spin = field("rad/s")
        self.spin.setToolTip("Its angular velocity, rad/s, counterclockwise positive")
        self.torque_name = field("name: motor, brake...")
        self.torque_value = field("N m")
        self.torque_value.setToolTip("A torque in newton metres, counterclockwise positive")
        self.set_torque_button = QPushButton("Set torque")
        self.end_torque_button = QPushButton("End torque")
        form = _form()
        form.addRow("Angle θ (rad)", self.angle)
        form.addRow("Spin ω (rad/s)", self.spin)
        form.addRow("Torque name", self.torque_name)
        form.addRow("Torque (N m)", self.torque_value)
        buttons = QHBoxLayout()
        buttons.addStretch(1)
        buttons.addWidget(self.end_torque_button)
        buttons.addWidget(self.set_torque_button)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addLayout(form)
        layout.addLayout(buttons)
        self._shown = {}
        self.angle.editingFinished.connect(
            lambda: self._edit(self.angle, self.sandbox.apply_orientation)
        )
        self.spin.editingFinished.connect(lambda: self._edit(self.spin, self.sandbox.apply_omega))
        self.set_torque_button.clicked.connect(
            lambda: self.sandbox.set_torque(
                self.sandbox.selected, self.torque_name.text(), self.torque_value.text()
            )
        )
        self.end_torque_button.clicked.connect(
            lambda: self.sandbox.set_torque(self.sandbox.selected, self.torque_name.text(), None)
        )

    def _edit(self, line, apply):
        if self.sandbox.selected is None or line.text() == self._shown.get(line):
            return
        if not apply(self.sandbox.selected, line.text()):
            line.setText(self._shown.get(line, ""))

    def refresh(self, turning):
        for line, key in ((self.angle, "orientation"), (self.spin, "omega")):
            if not line.hasFocus():
                self._shown[line] = number(turning[key]["value"], 10)
                line.setText(self._shown[line])


def change_text(change):
    """What a scheduled change does: an addition to a body's acceleration, with its end and the
    total from its moment; or a named force (or its end)."""
    if change.get("kind") == "force":
        force = change["force"]
        return (
            f"{change['name']} ends"
            if force is None
            else f"{change['name']} = {figure_text(force)}"
        )
    ends = "" if change.get("until") is None else f" until {figure_text(change['until'])}"
    total = figure_text(change["total"])
    return f"adds {figure_text(change['acceleration'])}{ends}; total {total}"


class ScheduleEditor(QWidget):
    """A body's scheduled changes, earliest first; for a body without a mass, the fields that
    schedule a change of acceleration (a body with a mass schedules its forces above)."""

    def __init__(self, sandbox):
        super().__init__()
        self.sandbox = sandbox
        self.axes = 1
        self.schedule = table(["at t", "acceleration added"])
        self.when = field("time")
        self.until = field("optional")
        self.becomes = field("acceleration")
        self._becomes_row = with_unit(self.becomes, "acceleration")
        self.becomes_vector, self.third_axis, self.becomes_components = components_row(
            "a", "acceleration"
        )
        self.add_change = QPushButton("Add change")
        self.remove_change = QPushButton("Remove change")
        self.adding = QWidget()
        adding = QHBoxLayout(self.adding)
        adding.setContentsMargins(0, 0, 0, 0)
        adding.addWidget(QLabel("adds"))
        adding.addWidget(self._becomes_row)
        adding.addWidget(QLabel("from t ="))
        adding.addWidget(with_unit(self.when, "time"))
        adding.addWidget(QLabel("until t ="))
        adding.addWidget(with_unit(self.until, "time"))
        adding.addWidget(self.add_change)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self.schedule, 1)
        layout.addWidget(self.becomes_vector)
        layout.addWidget(self.adding)
        layout.addWidget(self.remove_change)
        self.add_change.clicked.connect(self._schedule)
        self.remove_change.clicked.connect(self._unschedule)
        self._changes = []

    def show_kind(self, axes, massive):
        """A change of acceleration typed on a line or by components; none for a body with a
        mass, whose forces are scheduled in Forces."""
        self.axes = axes
        vector = axes > 1
        self._becomes_row.setVisible(not vector)
        self.becomes_vector.setVisible(vector and not massive)
        self.adding.setVisible(not massive)
        for widget in self.third_axis:
            widget.setVisible(axes == 3)
        # a named force is set (A2.12); an acceleration is added to (A0.26)
        set_headings(self.schedule, ["at t", "force set" if massive else "acceleration added"])

    def refresh(self, schedule_rows):
        self._changes = [row["change"] for row in schedule_rows]
        self.schedule.setRowCount(len(schedule_rows))
        for row, change in enumerate(schedule_rows):
            set_row(self.schedule, row, [figure_text(change["time"]), change_text(change)])
        fit_rows(self.schedule, most=6)

    def _schedule(self):
        if self.sandbox.selected is None:
            return
        if self.axes == 1:
            becomes = self.becomes.text()
        else:
            becomes = [line.text() for line in self.becomes_components[: self.axes]]
        self.sandbox.schedule(self.sandbox.selected, self.when.text(), becomes, self.until.text())

    def _unschedule(self):
        row = self.schedule.currentRow()
        if 0 <= row < len(self._changes):
            self.sandbox.unschedule(self._changes[row])
