"""The sandbox's panels. Each shows what the simulation reads out and passes
every edit to the window (`self.sandbox`), which makes the Scene's own call
and refreshes everything: the Objects list, the Inspector of one body, the
Watches, the time bar, the Readings and Events tables, the motion of one body
seen from another, and the Assumptions.

On a line every value is one number with its range. In a scene of two or
three axes a position, a velocity and an acceleration are vectors: each is
typed and read component by component, every component with its own range,
beside its length. A body with a mass (Tier 2) is added with its mass; its
forces are typed as vectors of newtons, and its acceleration is read out: the
one its forces give."""

from PySide6.QtCore import QSize, Qt
from PySide6.QtGui import QColor
from PySide6.QtWidgets import (
    QAbstractItemView,
    QColorDialog,
    QComboBox,
    QFormLayout,
    QFrame,
    QGridLayout,
    QGroupBox,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QPushButton,
    QScrollArea,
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
    body_label,
    component_figure,
    component_names,
    components_range_text,
    components_text,
    figure_text,
    is_vector,
    number,
    range_text,
    unit_symbol,
    verdict_text,
)

_ID = Qt.ItemDataRole.UserRole
VERDICT_COLOURS = {True: "#1b7f3b", False: "#b3261e", None: "#8a6d00"}
BENT_COLOUR = "#6a3d9a"  # an assumption the scene's universe bends (A0.41)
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


def _unit_label(role):
    """The unit of a field for `role`, as the sandbox writes it: N for a force."""
    return QLabel(unit_symbol(UNIT_SYMBOLS[role]))


def _with_unit(field, role):
    row = QWidget()
    layout = QHBoxLayout(row)
    layout.setContentsMargins(0, 0, 0, 0)
    layout.addWidget(field, 1)
    layout.addWidget(_unit_label(role))
    return row


def _direction_row(length, angles, labels, role, button):
    """A vector typed as its length, in the unit of `role`, with `button` beside
    it, and its direction below, one or two angles in degrees, each after its
    label. Returns the row and the second angle's widgets, which only a scene
    of three axes shows."""
    row = QWidget()
    grid = QGridLayout(row)
    grid.setContentsMargins(0, 0, 0, 0)
    grid.setHorizontalSpacing(3)
    grid.addWidget(length, 0, 0, 1, 2)
    grid.addWidget(_unit_label(role), 0, 2)
    grid.addWidget(button, 0, 3, 1, 3)
    second_degrees = QLabel("°")
    for column, widget in enumerate(
        (labels[0], angles[0], QLabel("°"), labels[1], angles[1], second_degrees)
    ):
        grid.addWidget(widget, 1, column)
    return row, [labels[1], angles[1], second_degrees]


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
    layout.addWidget(_unit_label(role))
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


SHAPE_CHOICES = (
    (None, "a point"),
    ("disc", "a disc"),
    ("box", "a box"),
    ("rod", "a rod"),
    ("dumbbell", "a dumbbell"),
)  # the shapes a new body with a mass may have (Tier 6)


class ObjectsPanel(QWidget):
    """Every body in the scene; Add and Remove. In a scene of two or three axes
    a body with a mass (Tier 2) is added too, from the name, mass, position and
    velocity typed below the list (A2.17); the list gives each such body's mass
    beside its name."""

    def __init__(self, sandbox):
        super().__init__()
        self.sandbox = sandbox
        self.axes = None
        self.list = QListWidget()
        self.add_button = QPushButton("Add body")
        self.add_button.setToolTip("A body whose acceleration is given, as at Tiers 0 and 1")
        self.remove_button = QPushButton("Remove")
        buttons = QHBoxLayout()
        buttons.addWidget(self.add_button)
        buttons.addWidget(self.remove_button)
        self.massive_box = QGroupBox("A body with a mass, moved by forces")
        self.new_name = _field("name")
        self.new_mass = _field("mass")
        self.new_mass.setText("1")
        position_row, third_x, self.new_position = _components_row("x", "position")
        velocity_row, third_v, self.new_velocity = _components_row("v", "velocity")
        for field in self.new_position + self.new_velocity:
            field.setText("0")
        self._third_axis = third_x + third_v
        self.new_shape = QComboBox()
        for kind, text in SHAPE_CHOICES:
            self.new_shape.addItem(text, kind)
        self.new_shape.setToolTip(
            "A point, as at Tiers 2 to 5, or a rigid body that turns (Tier 6, a plane only): "
            "a disc of a radius, a box of a width and a height, a rod of a length, a dumbbell "
            "of a length"
        )
        self.new_size = _field("radius or width")
        self.new_height = _field("height")
        shape_row = QHBoxLayout()
        shape_row.addWidget(self.new_shape, 2)
        shape_row.addWidget(_with_unit(self.new_size, "position"), 2)
        shape_row.addWidget(_with_unit(self.new_height, "position"), 2)
        self.add_massive_button = QPushButton("Add body with mass")
        self.add_massive_button.setToolTip(
            "A body with this mass, at this position, moving at this velocity: its forces "
            "and the scene's field move it (Tier 2)"
        )
        naming = QHBoxLayout()
        naming.addWidget(self.new_name, 3)
        naming.addSpacing(4)
        naming.addWidget(QLabel("mass"))
        naming.addWidget(_with_unit(self.new_mass, "mass"), 2)
        form = QFormLayout(self.massive_box)
        form.setContentsMargins(6, 2, 6, 4)
        form.setVerticalSpacing(3)
        form.addRow("Name", naming)
        form.addRow("Position", position_row)
        form.addRow("Velocity", velocity_row)
        form.addRow("Shape", shape_row)
        self.add_static_button = QPushButton("Add static body")
        self.add_static_button.setToolTip(
            "A floor or a wall that never moves (Tier 7, a plane only): a box of this width "
            "and height, or a disc of this radius, at this position, with this name; the mass "
            "and the velocity are not used, and the scene's bodies meet it in contact mode"
        )
        adding = QHBoxLayout()
        adding.addWidget(self.add_massive_button)
        adding.addWidget(self.add_static_button)
        form.addRow(adding)
        self.list.setMinimumHeight(44)  # in two or three axes the form below takes the room
        layout = QVBoxLayout(self)
        layout.addWidget(self.list, 1)
        layout.addLayout(buttons)
        layout.addWidget(self.massive_box)
        self.add_button.clicked.connect(lambda: self.sandbox.add_object())
        self.add_massive_button.clicked.connect(self._add_massive)
        self.add_static_button.clicked.connect(self._add_static)
        self.remove_button.clicked.connect(self._remove)
        self.list.currentItemChanged.connect(self._picked)
        self._show_axes(1)

    def _show_axes(self, axes):
        """A body with a mass is added only in two or three axes (A2.17)."""
        if axes == self.axes:
            return
        self.axes = axes
        self.massive_box.setVisible(axes > 1)
        for widget in self._third_axis:
            widget.setVisible(axes == 3)
        self.new_shape.setEnabled(axes == 2)  # a rigid body turns in a plane (A6.9)
        self.add_static_button.setEnabled(axes == 2)  # a static body lies in a plane (A7.12)
        if axes != 2:
            self.new_shape.setCurrentIndex(0)

    def refresh(self, bodies, selected, axes=1):
        self._show_axes(axes)
        self.list.blockSignals(True)
        self.list.clear()
        for body in bodies:
            item = QListWidgetItem(body_label(body))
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

    def _add_massive(self):
        axes = self.axes
        name = self.new_name.text().strip() or None
        x = [field.text() for field in self.new_position[:axes]]
        v = [field.text() for field in self.new_velocity[:axes]]
        kind = self.new_shape.currentData()
        if kind is None:
            self.sandbox.add_body(name, self.new_mass.text(), x, v)
        else:
            self.sandbox.add_rigid_body(
                name, self.new_mass.text(), x, v, kind, self.new_size.text(), self.new_height.text()
            )

    def _add_static(self):
        x = [field.text() for field in self.new_position[: self.axes]]
        kind = "disc" if self.new_shape.currentData() == "disc" else "box"
        name = self.new_name.text().strip() or None
        self.sandbox.add_static_body(name, x, kind, self.new_size.text(), self.new_height.text())


class _UpAndDown(QScrollArea):
    """A scroll area that scrolls up and down only: as wide as its content needs,
    so a dock holding it is too, as the content alone would make it."""

    def __init__(self, content):
        super().__init__()
        self.setWidgetResizable(True)
        self.setFrameShape(QFrame.Shape.NoFrame)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.setWidget(content)

    def minimumSizeHint(self):
        wide = self.widget().minimumSizeHint().width() + self.verticalScrollBar().sizeHint().width()
        return QSize(wide, super().minimumSizeHint().height())

    def sizeHint(self):
        """The content's own: given the room, the area shows it all, unscrolled."""
        hint = self.widget().sizeHint()
        return QSize(hint.width() + self.verticalScrollBar().sizeHint().width(), hint.height())


class _Squeezable(QWidget):
    """A scroll area's content that, at a given width, asks only for its least
    height: its tables give up room before the area scrolls, as they would in a
    dock of their own."""

    def heightForWidth(self, width):
        return self.layout().totalMinimumHeightForWidth(width)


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
    the calculator.

    A body with a mass (Tier 2) has its mass in place of acceleration fields:
    its acceleration is the one its forces give, read out, with no field to type it
    (A2.11). Its mass is chosen before a run; typed mid-run, the scene refuses
    it and the status bar says why (A2.16). Its Forces section lists each
    named force on it, its weight m g and the net force, every component with
    its range, beside each one's length. Below the list a named force is set,
    ended or scheduled: typed by its components or as a length and its
    angles; on the body alone, or as a pair, on it and, equal and opposite,
    on another body with a mass (A2.15); now, or at a moment to come (A2.12).
    Its scheduled changes are changes of force. The Inspector scrolls when
    the dock is too short for it.

    A body with a mass may have a radius (Tier 4), typed in metres before a
    run, blank for a point; with one it collides, if the scene's bodies
    collide. Its momentum, m v, is read out beside its acceleration."""

    ROLES = (("x", "position"), ("v", "velocity"), ("a", "acceleration"))

    def __init__(self, sandbox):
        super().__init__()
        self.sandbox = sandbox
        self.axes = None
        self.massive = None
        self.heading = QLabel("No body selected.")
        self.heading.setWordWrap(True)
        self.name = _field()
        self.colour = QPushButton("Colour...")
        self.mass = _field("mass")
        self.mass.setToolTip("Chosen before a run (A2.1): mid-run the scene refuses a new mass")
        self._mass_row = _with_unit(self.mass, "mass")
        self.radius = _field("blank: a point")
        self.radius.setToolTip(
            "Its radius, chosen before a run (A4.8): with one it collides when the scene's "
            "bodies collide; blank, it is a point and passes through every body"
        )
        self._radius_row = _with_unit(self.radius, "position")
        self.momentum = QLabel()
        self.momentum.setToolTip("Its momentum, p = m v (A4.1), read out")
        self.caused = QLabel()
        self.caused.setToolTip(
            "The acceleration its forces give, F/m: read out, with no field to type it (A2.11)"
        )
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
        self._direction_row, self._second_angle = _direction_row(
            self.speed, self.angles, self.angle_labels, "velocity", self.set_direction
        )
        self.values = _table(["quantity", "value ± range"])
        self.note = QLabel()
        self.note.setWordWrap(True)
        self.form = QFormLayout()
        self.form.addRow("Name", self.name)
        self.form.addRow("Colour", self.colour)
        self.form.addRow("Mass", self._mass_row)
        self.form.addRow("Radius", self._radius_row)
        self._line_rows = []
        for symbol, role in self.ROLES:
            row = _with_unit(self.fields[symbol], role)
            self.form.addRow(f"{role.capitalize()} {symbol}", row)
            self._line_rows.append(row)
        for symbol, role in self.ROLES:
            self.form.addRow(role.capitalize(), self._component_rows[symbol])
            if symbol == "v":
                self.form.addRow("Speed, direction", self._direction_row)
        self.form.addRow("Acceleration", self.caused)
        self.form.addRow("Momentum", self.momentum)
        self._build_forces()
        self._build_turning()
        self.schedule_title = QLabel("Scheduled changes of acceleration")
        self.schedule = _table(["at t", "acceleration becomes"])
        self.when = _field("time")
        self.becomes = _field("acceleration")
        self._becomes_row = _with_unit(self.becomes, "acceleration")
        self._becomes_vector, third, self.becomes_components = _components_row("a", "acceleration")
        self._third_axis += third
        self.add_change = QPushButton("Schedule")
        self.remove_change = QPushButton("Remove change")
        self._adding = QWidget()
        adding = QHBoxLayout(self._adding)
        adding.setContentsMargins(0, 0, 0, 0)
        adding.addWidget(_with_unit(self.when, "time"))
        adding.addWidget(self._becomes_row)
        adding.addWidget(self.add_change)
        content = _Squeezable()
        layout = QVBoxLayout(content)
        layout.addWidget(self.heading)
        layout.addLayout(self.form)
        layout.addWidget(self.forces_box)  # a body with a mass's: first after its fields
        layout.addWidget(self.turning_box)  # a rigid body's (Tier 6)
        layout.addWidget(self.values, 1)
        layout.addWidget(self.note)
        layout.addWidget(self.schedule_title)
        layout.addWidget(self.schedule, 1)
        layout.addWidget(self._becomes_vector)
        layout.addWidget(self._adding)
        layout.addWidget(self.remove_change)
        self.scroll = _UpAndDown(content)
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.addWidget(self.scroll)
        self.name.editingFinished.connect(self._rename)
        self.colour.clicked.connect(self._recolour)
        self.mass.editingFinished.connect(self._edit_mass)
        self.radius.editingFinished.connect(self._edit_radius)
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
        self.forces.cellClicked.connect(self._force_picked)
        self.set_force_button.clicked.connect(self._set_force)
        self.set_force_by_angles.clicked.connect(self._set_force_by_angles)
        for field in (self.force_length, *self.force_angles):
            field.returnPressed.connect(self._set_force_by_angles)
        self.end_force_button.clicked.connect(self._end_force)
        self._changes = []
        self._force_rows = []
        self._show_axes(1)
        self._show_massive(False)

    def _build_turning(self):
        """The Turning section of a rigid body (Tier 6): its angle and spin, typed,
        and the fields that set or end a named torque."""
        self.turning_box = QGroupBox("Turning (a rigid body)")
        self.angle = _field("rad")
        self.angle.setToolTip("Its angle, radians counterclockwise from x: at t = 0 its start")
        self.spin = _field("rad/s")
        self.spin.setToolTip("Its angular velocity, rad/s, counterclockwise positive")
        self.torque_name = _field("name: motor, brake...")
        self.torque_value = _field("N m")
        self.torque_value.setToolTip("A torque in newton metres, counterclockwise positive")
        self.set_torque_button = QPushButton("Set torque")
        self.end_torque_button = QPushButton("End torque")
        form = QFormLayout(self.turning_box)
        form.addRow("Angle θ (rad)", self.angle)
        form.addRow("Spin ω (rad/s)", self.spin)
        form.addRow("Torque name", self.torque_name)
        form.addRow("Torque (N m)", self.torque_value)
        buttons = QHBoxLayout()
        buttons.addWidget(self.set_torque_button)
        buttons.addWidget(self.end_torque_button)
        form.addRow(buttons)
        self.angle.editingFinished.connect(
            lambda: self._turning_edit(self.angle, self.sandbox.apply_orientation)
        )
        self.spin.editingFinished.connect(
            lambda: self._turning_edit(self.spin, self.sandbox.apply_omega)
        )
        self.set_torque_button.clicked.connect(
            lambda: self.sandbox.set_torque(
                self.sandbox.selected, self.torque_name.text(), self.torque_value.text()
            )
        )
        self.end_torque_button.clicked.connect(
            lambda: self.sandbox.set_torque(self.sandbox.selected, self.torque_name.text(), None)
        )
        self.turning_box.hide()

    def _turning_edit(self, field, apply):
        if self.sandbox.selected is None or field.text() == self._shown.get(field):
            return
        if not apply(self.sandbox.selected, field.text()):
            field.setText(self._shown.get(field, ""))

    def _show_turning(self, body):
        turning = body.get("turning") if body is not None else None
        self.turning_box.setVisible(turning is not None)
        if turning is None:
            return
        for field, key in ((self.angle, "orientation"), (self.spin, "omega")):
            if not field.hasFocus():
                self._shown[field] = number(turning[key]["value"], 10)
                field.setText(self._shown[field])

    def _build_forces(self):
        """The Forces section of a body with a mass: its forces now, and the
        fields that set, end or schedule a named force."""
        self.forces_box = QWidget()
        self.forces = _table(["force", "components", "length"])
        self.forces.setMinimumHeight(110)
        self.forces.setToolTip("Click a named force to edit it below")
        self.force_name = _field("name: push, wind...")
        self.force_partner = QComboBox()
        self.force_partner.setToolTip(
            "On this body alone, or as a pair (A2.15): the force on this body and, equal and "
            "opposite, on the other"
        )
        self._force_components_row, third, self.force_components = _components_row("F", "force")
        self._third_axis += third
        self.force_length = _field("length")
        self.force_angles = [_field("degrees"), _field("degrees")]
        self.force_angle_labels = [QLabel(), QLabel()]
        self.set_force_by_angles = QPushButton("Set")
        self.set_force_by_angles.setToolTip("Set the force as this length and direction")
        self._force_direction_row, second = _direction_row(
            self.force_length,
            self.force_angles,
            self.force_angle_labels,
            "force",
            self.set_force_by_angles,
        )
        self._second_angle += second
        self.force_when = _field("now")
        self.force_when.setToolTip(
            "Empty: the change is made now. A moment to come: it is scheduled for then (A2.12)"
        )
        self.set_force_button = QPushButton("Set force")
        self.set_force_button.setToolTip("Set the force as these components")
        self.end_force_button = QPushButton("End force")
        form = QFormLayout()
        form.addRow("Name", self.force_name)
        form.addRow("Acting on", self.force_partner)
        form.addRow("Components", self._force_components_row)
        form.addRow("Length, direction", self._force_direction_row)
        form.addRow("At t", _with_unit(self.force_when, "time"))
        buttons = QHBoxLayout()
        buttons.addWidget(self.set_force_button)
        buttons.addWidget(self.end_force_button)
        title = QLabel("<b>Forces</b> on it now")
        title.setToolTip("Each named force, its weight m g in the scene's field, and the net force")
        box = QVBoxLayout(self.forces_box)
        box.setContentsMargins(0, 4, 0, 4)
        box.addWidget(title)
        box.addWidget(self.forces, 1)
        box.addLayout(form)
        box.addLayout(buttons)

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
            for labels in (self.angle_labels, self.force_angle_labels):
                labels[0].setText(first)
                labels[1].setText(second)
            self._direction_row.setToolTip(f"The velocity as a speed and its direction: {hint}")
            self._force_direction_row.setToolTip(
                f"The force as its length and its direction: {hint}"
            )
        self.scroll.updateGeometry()

    def _show_massive(self, massive):
        """The fields of a body with a mass, whose forces move it, or of one whose
        acceleration is given."""
        if massive == self.massive:
            return
        self.massive = massive
        vector = self.axes > 1
        self.form.setRowVisible(self._component_rows["a"], vector and not massive)
        self.form.setRowVisible(self._mass_row, massive)
        self.form.setRowVisible(self._radius_row, massive and vector)
        self.form.setRowVisible(self.caused, massive)
        self.form.setRowVisible(self.momentum, massive)
        self.forces_box.setVisible(massive)
        self._adding.setVisible(not massive)
        self._becomes_vector.setVisible(vector and not massive)
        changed = "force" if massive else "acceleration"
        self.schedule_title.setText(f"Scheduled changes of {changed}")
        _set_headings(self.schedule, ["at t", f"{changed} becomes"])
        self.scroll.updateGeometry()

    def refresh(self, body, at_start, schedule_rows, axes=1, bodies=()):
        """Show `body`, a snapshot's record, or none; `bodies`, every body in the
        snapshot, gives those a force may be paired with."""
        if axes != self.axes:
            self.massive = None  # the axes' rows are shown afresh: so are a mass's
        self._show_axes(axes)
        self._show_massive(body is not None and "mass" in body)
        enabled = body is not None
        for widget in (
            self.name,
            self.colour,
            self.mass,
            self.radius,
            *self.fields.values(),
            *self.components.values(),
            self.speed,
            *self.angles,
            self.set_direction,
            self.when,
            self.becomes,
            *self.becomes_components,
            self.add_change,
            self.force_name,
            self.force_partner,
            *self.force_components,
            self.force_length,
            *self.force_angles,
            self.set_force_by_angles,
            self.force_when,
            self.set_force_button,
            self.end_force_button,
        ):
            widget.setEnabled(enabled)
        if body is None:
            self.heading.setText("No body selected: pick one in Objects, or add one.")
            self.schedule.setRowCount(0)
            self.values.setRowCount(0)
            self.forces.setRowCount(0)
            self._force_rows = []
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
        if self.massive:
            self._show_mass(body)
            self._show_forces(body, bodies)
        self._show_turning(body)
        self.note.setText(
            "At t = 0 an edit sets this body's start."
            if at_start
            else "Mid-run, an edit changes the motion from this moment on; Reset discards it."
        )
        self._changes = [row["change"] for row in schedule_rows]
        self.schedule.setRowCount(len(schedule_rows))
        for row, change in enumerate(schedule_rows):
            _set_row(self.schedule, row, [figure_text(change["time"]), _change_text(change)])

    def _show_mass(self, body):
        """A body with a mass: its mass, in its field unless it is being typed, and
        the acceleration its forces give."""
        if not self.mass.hasFocus():
            self._shown[self.mass] = number(body["mass"]["value"], 10)
            self.mass.setText(self._shown[self.mass])
        self.mass.setToolTip(
            f"m = {figure_text(body['mass'], 12)}: chosen before a run (A2.1); mid-run the scene "
            "refuses a new mass"
        )
        self.caused.setText(f"{figure_text(body['a'], 6)}  (F/m)")
        self.momentum.setText(f"{figure_text(body['momentum'], 6)}  (m v)")
        if not self.radius.hasFocus():
            shown = "" if "radius" not in body else number(body["radius"]["value"], 10)
            self._shown[self.radius] = shown
            self.radius.setText(shown)

    def _show_forces(self, body, bodies):
        """The body's forces now, as the simulation reads them out: each named
        force, its weight in the scene's field and the net force; and the other
        bodies with a mass it may be paired with."""
        rows = [("force", name, figure) for name, figure in body["forces"].items()]
        rows += [("pull", f"pull of {name}", f) for name, f in body.get("pulls", {}).items()]
        rows += [
            ("undefined", f"pull of {name}", reason)
            for name, reason in body.get("undefined_pulls", {}).items()
        ]  # A5.17: the law has no value here
        rows += [("weight", "weight m g", body["weight"]), ("net", "net force", body["net_force"])]
        self._force_rows = rows
        self.forces.setRowCount(len(rows))
        quiet = self.palette().placeholderText().color()
        for row, (kind, name, figure) in enumerate(rows):
            if kind == "undefined":
                texts = [name, f"undefined here: {figure}", "-"]
            elif figure is None:
                texts = [name, "none (no field)", "-"]
            else:
                texts = [name, figure_text(figure, 8), figure_text(figure["magnitude"], 8)]
            _set_row(self.forces, row, texts)
            for column in range(len(texts)):
                item = self.forces.item(row, column)
                font = item.font()
                font.setItalic(kind != "force")
                item.setFont(font)
                item.setForeground(quiet if kind != "force" else self.palette().text().color())
        partners = [("this body alone", None)] + [
            (f"it and, opposite, {other['name']}", other["id"])
            for other in bodies
            if "mass" in other and other["id"] != body["id"]
        ]
        offered = [
            (self.force_partner.itemText(i), self.force_partner.itemData(i))
            for i in range(self.force_partner.count())
        ]
        if offered != partners:  # rebuilt only when it changes, so an open list stays open
            chosen = self.force_partner.currentData()
            self.force_partner.blockSignals(True)
            self.force_partner.clear()
            for text, object_id in partners:
                self.force_partner.addItem(text, object_id)
            ids = [object_id for _, object_id in partners]
            self.force_partner.setCurrentIndex(ids.index(chosen) if chosen in ids else 0)
            self.force_partner.blockSignals(False)

    def _show_values(self, body, axes):
        """Every component with its range, each vector's length; for a body with a
        mass, its mass, weight and net force; the calculator's position and
        velocity, the telemetry, and the agreement with the calculator."""
        rows = []
        for symbol, _ in self.ROLES:
            for axis, name in enumerate(component_names(symbol, axes)):
                rows.append((name, figure_text(component_figure(body[symbol], axis), 12)))
            rows.append((LENGTH_NAMES[symbol], figure_text(body[symbol]["magnitude"], 12)))
        if "mass" in body:
            weight = body["weight"]
            rows += [
                ("mass m", figure_text(body["mass"], 12)),
                ("weight m g", "none: no field" if weight is None else figure_text(weight, 12)),
                ("net force F", figure_text(body["net_force"], 12)),
                ("length |F|", figure_text(body["net_force"]["magnitude"], 12)),
            ]
        none = "none: no closed form under gravitation"
        for key, label in (("calculator_x", "position"), ("calculator_v", "velocity")):
            shown = none if body[key] is None else figure_text(body[key], 12)
            rows.append((f"calculator {label}", shown))
        for name, figure in body["telemetry"].items():
            rows.append((f"telemetry: {name}", figure_text(figure, 12)))
        if "momentum" in body:
            rows.append(("momentum p = m v", figure_text(body["momentum"], 12)))
        turning = body.get("turning")
        if turning is not None:
            angle = turning["orientation"]
            rows += [
                ("shape", turning["shape"]),
                (
                    "angle θ",
                    f"{figure_text(angle, 10, 'rad')}  "
                    f"({number(angle['value'] * 57.29577951308232, 6)}°)",
                ),
                ("spin ω", figure_text(turning["omega"], 10, "rad/s")),
                ("angular acceleration α = τ/I", figure_text(turning["alpha"], 10, "rad/s²")),
                ("moment of inertia I", figure_text(turning["inertia"], 10)),
            ]
            rows += [
                (f"torque {name}", figure_text(tau, 10, "N m"))
                for name, tau in turning["torques"].items()
            ]
            rows += [
                ("angular momentum I ω", figure_text(turning["angular_momentum"], 10)),
                ("rotational energy ½ I ω²", figure_text(turning["rotational_energy"], 10)),
                ("calculator angle", figure_text(turning["calculator_orientation"], 10, "rad")),
                ("calculator spin", figure_text(turning["calculator_omega"], 10, "rad/s")),
            ]
        verdict = {True: "yes", False: "NO", None: "-: nothing to agree with"}[body["agrees"]]
        rows.append(("agrees with the calculator", verdict))
        self.values.setRowCount(len(rows))
        for row, texts in enumerate(rows):
            _set_row(self.values, row, list(texts))
        self.values.item(len(rows) - 1, 1).setForeground(QColor(VERDICT_COLOURS[body["agrees"]]))

    def value_rows(self):
        """The readout below the fields, as text: [quantity, value ± range]."""
        return _rows(self.values)

    def force_rows(self):
        """The Forces table, as text: [force, components with their ranges, length]."""
        return _rows(self.forces)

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

    def _edit_mass(self):
        """A mass typed: applied unless unchanged; refused, the field shows the
        body's mass again."""
        if self.sandbox.selected is None or self.mass.text() == self._shown.get(self.mass):
            return
        if not self.sandbox.apply_mass(self.sandbox.selected, self.mass.text()):
            self.mass.setText(self._shown.get(self.mass, ""))

    def _edit_radius(self):
        """A radius typed, or cleared for a point: applied unless unchanged; refused,
        the field shows the body's radius again."""
        if self.sandbox.selected is None or self.radius.text() == self._shown.get(self.radius):
            return
        if not self.sandbox.apply_radius(self.sandbox.selected, self.radius.text()):
            self.radius.setText(self._shown.get(self.radius, ""))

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

    def _force_picked(self, row, _column):
        """A named force clicked in the table: its name and components, to edit."""
        if 0 <= row < len(self._force_rows) and self._force_rows[row][0] == "force":
            _, name, figure = self._force_rows[row]
            self.force_name.setText(name)
            for field, part in zip(self.force_components, figure["components"]):
                field.setText(number(part["value"], 10))
                field.setCursorPosition(0)

    def _force_call(self):
        """What every force edit names: the body, the force's name, the body it is
        paired with (None for none), and the moment typed (empty for now)."""
        return dict(
            object_id=self.sandbox.selected,
            name=self.force_name.text(),
            partner=self.force_partner.currentData(),
            when=self.force_when.text(),
        )

    def _set_force(self):
        if self.sandbox.selected is not None and self.axes > 1:
            texts = [field.text() for field in self.force_components[: self.axes]]
            self.sandbox.set_force(texts=texts, **self._force_call())

    def _set_force_by_angles(self):
        if self.sandbox.selected is not None and self.axes > 1:
            self.sandbox.set_force_by_angles(
                length=self.force_length.text(),
                angles=[field.text() for field in self.force_angles[: self.axes - 1]],
                **self._force_call(),
            )

    def _end_force(self):
        if self.sandbox.selected is not None and self.axes > 1:
            self.sandbox.end_force(**self._force_call())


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
    with its range, and its length beside it. Once a body has a mass or the
    scene a field (Tier 2), each body with a mass has its mass, the net
    force on it and its momentum in columns of their own, and the field g
    heads the table. A body pulled by the others' gravitation (Tier 5) has no
    calculator: its calculator columns read "none" and its agreement "-".
    Beneath the clock, the bodies with a mass as one system: their total
    momentum and mechanical energy now, each beside its start and whether it
    is kept within its range (readings.system)."""

    HEADINGS = ["Body", "x", "v", "a", "calculator x", "calculator v", "agrees"]

    def __init__(self):
        super().__init__()
        self.clock = QLabel()
        self.system = QLabel()
        self.system.setWordWrap(True)
        self.table = _table(self.HEADINGS)
        layout = QVBoxLayout(self)
        layout.addWidget(self.clock)
        layout.addWidget(self.system)
        layout.addWidget(self.table, 1)

    @classmethod
    def headings(cls, axes, masses=False):
        """The columns for a scene of `axes` axes: on a line, HEADINGS; in two or
        three axes, the vectors named by their components, then their lengths;
        with `masses`, then each body's mass and the net force on it."""
        if axes == 1:
            return list(cls.HEADINGS)
        position = f"({', '.join(component_names('x', axes))})"
        velocity = f"({', '.join(component_names('v', axes))})"
        found = [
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
        if masses:
            found += ["mass", f"net force ({', '.join(component_names('F', axes))})", "length |F|"]
            found += [f"momentum ({', '.join(component_names('p', axes))})"]
        return found

    def refresh(self, snapshot):
        axes = snapshot["axes"]
        bodies = snapshot["objects"]
        masses = any("mass" in body for body in bodies)
        field = ""
        if axes > 1 and (masses or snapshot["gravity"] is not None):
            gravity = snapshot["gravity"]
            field = (
                "    field g: none" if gravity is None else f"    field g = {figure_text(gravity)}"
            )
        how = ""
        if axes > 1 and masses:
            collide = {None: "bodies pass through", "elastic": "elastic collisions",
                       "stick": "colliding bodies stick",
                       "contact": "shapes meet at contact points"}[snapshot["collision_kind"]]  # fmt: skip
            pulls = "    gravitation between bodies" if snapshot["gravitation"] else ""
            how = f"    {snapshot['integrator']}    {collide}{pulls}"
        self.clock.setText(
            f"t = {figure_text(snapshot['time'], 9)}    "
            f"step = {figure_text(snapshot['step_size'])}    "
            f"stop: {snapshot['stop']}{field}{how}"
        )
        self.system.setText(system_text(snapshot["system"]))
        self.system.setVisible(snapshot["system"] is not None)
        _set_headings(self.table, self.headings(axes, masses))
        self.table.setRowCount(len(bodies))
        for row, body in enumerate(bodies):
            texts = [body["name"]] + [figure_text(body[key], 9) for key in ("x", "v", "a")]
            for key in ("calculator_x", "calculator_v"):
                calculated = body[key] is not None
                texts.append(figure_text(body[key], 9) if calculated else "none: no closed form")
            texts.append({True: "yes", False: "NO", None: "-"}[body["agrees"]])
            if axes > 1:
                texts += [figure_text(body[key]["magnitude"], 9) for key in ("x", "v", "a")]
            if masses and "mass" in body:
                net = body["net_force"]
                texts += [figure_text(body["mass"], 9), figure_text(net, 9)]
                texts.append(figure_text(net["magnitude"], 9))
                texts.append(figure_text(body["momentum"], 9))
            elif masses:
                texts += ["-", "-", "-", "-"]
            _set_row(self.table, row, texts)
            self.table.item(row, 0).setForeground(QColor(body["color"]).darker(115))

    def rows(self):
        return _rows(self.table)


def system_text(system):
    """The bodies with a mass as one system, in a line or two: their total
    momentum and mechanical energy now, each beside its start, and whether it
    is kept within its range; where the ranges cannot decide the energy, the
    run's own nominal energy beside its start."""
    if system is None:
        return ""
    kept = {True: "kept", False: "CHANGED", None: "undecided"}
    momentum = (
        f"The system ({system['bodies']} {'body' if system['bodies'] == 1 else 'bodies'} with a "
        f"mass): momentum "
        f"{figure_text(system['momentum'], 7)}, at the start "
        f"{figure_text(system['momentum_start'], 7)}: {kept[system['momentum_kept']]}."
    )
    if system["mechanical"] is not None and system["mechanical_start"] is not None:
        energy = (
            f" Mechanical energy {figure_text(system['mechanical'], 9)}, at the start "
            f"{figure_text(system['mechanical_start'], 9)}: {kept[system['energy_kept']]}."
        )
    else:
        energy = (
            " Mechanical energy: the ranges are too wide to decide it; the run's own, "
            f"{figure_text(system['mechanical_nominal'], 9)}, began at "
            f"{figure_text(system['mechanical_nominal_start'], 9)}."
        )
    return momentum + energy


class CollisionsPanel(QWidget):
    """Every collision so far (Tier 4), as readings.collision_rows reads them:
    when, which two bodies, how, their velocities before and after, the pair's
    momentum and kinetic energy before and after, and whether each was kept.
    Momentum is kept in every collision; kinetic energy in an elastic one, and
    lost in one where the bodies stick."""

    HEADINGS = [
        "t", "bodies", "kind", "velocities before", "velocities after",
        "momentum before", "momentum after", "kinetic before", "kinetic after",
        "momentum kept", "kinetic energy kept",
    ]  # fmt: skip

    def __init__(self):
        super().__init__()
        self.heading = QLabel()
        self.heading.setWordWrap(True)
        self.table = _table(self.HEADINGS)
        layout = QVBoxLayout(self)
        layout.addWidget(self.heading)
        layout.addWidget(self.table, 1)

    def refresh(self, snapshot):
        rows, kind = snapshot["collisions"], snapshot["collision_kind"]
        how = {None: "Bodies pass through one another: choose how they collide in the toolbar.",
               "elastic": "Bodies with a radius collide elastically: momentum and kinetic "
                          "energy are both kept.",
               "stick": "Bodies with a radius stick when they collide: momentum is kept, and "
                        "kinetic energy is lost.",
               "contact": "Shapes meet at contact points (Tier 7): the Contacts panel lists "
                          "each contact."}[kind]  # fmt: skip
        self.heading.setText(f"{how} {len(rows)} collision{'s' if len(rows) != 1 else ''} so far.")
        self.table.setRowCount(len(rows))
        for row, found in enumerate(rows):
            yes = {True: "yes", False: "no"}
            _set_row(
                self.table,
                row,
                [
                    figure_text(found["time"], 7),
                    " and ".join(found["bodies"]),
                    found["kind"],
                    "; ".join(figure_text(v, 5) for v in found["velocities_before"]),
                    "; ".join(figure_text(v, 5) for v in found["velocities_after"]),
                    figure_text(found["momentum_before"], 7),
                    figure_text(found["momentum_after"], 7),
                    figure_text(found["kinetic_before"], 7),
                    figure_text(found["kinetic_after"], 7),
                    yes[found["momentum_kept"]],
                    yes[found["energy_kept"]],
                ],
            )

    def rows(self):
        return _rows(self.table)


class ContactsPanel(QWidget):
    """Every contact so far (Tier 7), island by island, as readings.contact_rows reads
    them: when, which bodies, each point's place, normal and impulse, whether the
    contact's ranges are proven, and each law it had to keep and kept (A7.17)."""

    HEADINGS = [
        "t", "bodies", "points", "normals", "impulses", "proven", "momentum",
        "angular momentum", "kinetic energy",
    ]  # fmt: skip

    def __init__(self):
        super().__init__()
        self.heading = QLabel()
        self.heading.setWordWrap(True)
        self.table = _table(self.HEADINGS)
        layout = QVBoxLayout(self)
        layout.addWidget(self.heading)
        layout.addWidget(self.table, 1)

    @staticmethod
    def _law(row, law):
        before, after = row["before"][law], row["after"][law]
        verdict = "kept" if row["kept"][law] else "changed"
        must = ", as it must" if row["expected"][law] else ""
        return f"{figure_text(before, 6)} to {figure_text(after, 6)}: {verdict}{must}"

    def refresh(self, rows, restitution):
        self.heading.setText(
            f"Shapes meet at contact points with e = {figure_text(restitution, 4)} unless a pair "
            f"has its own. {len(rows)} contact{'s' if len(rows) != 1 else ''} so far; each is "
            "solved after its step and checked against the laws it must keep."
        )
        self.table.setRowCount(len(rows))
        for row, found in enumerate(rows):
            points = found["points"]
            proven = "proven" if found["proven"] else "estimated: " + "; ".join(found["reasons"])
            _set_row(
                self.table,
                row,
                [
                    figure_text(found["time"], 7),
                    " and ".join(found["bodies"]),
                    "; ".join(figure_text(point["position"], 5) for point in points),
                    "; ".join(figure_text(point["normal"], 4) for point in points),
                    "; ".join(figure_text(point["impulse"], 6) for point in points),
                    proven,
                    self._law(found, "momentum"),
                    self._law(found, "angular momentum"),
                    self._law(found, "energy"),
                ],
            )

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
        self._items, self._flags, self._flagged = {}, None, set()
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
            self._items[entry["id"]] = item
        self.expandAll()
        self.header().setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)

    def mark_bent(self, rows):
        """A0.41: each assumption the scene's universe bends in purple, its tooltip leading
        with this universe's rule; every other row as it was."""
        for row in rows:
            item = self._items.get(row["id"])
            if item is None:
                continue
            base = item.data(0, Qt.ItemDataRole.UserRole) or item.toolTip(0)
            item.setData(0, Qt.ItemDataRole.UserRole, base)
            if row["bent"]:
                item.setForeground(0, QColor(BENT_COLOUR))
                item.setToolTip(0, f"Bent in this universe: {row['rule']}\n\n{base}")
            else:  # red where a refusal flagged it, else black (A0.39)
                flagged = item.data(0, Qt.ItemDataRole.UserRole + 1) == "flagged"
                item.setForeground(0, QColor(VERDICT_COLOURS[False] if flagged else "#000000"))
                item.setToolTip(0, base)

    def flag(self, ids, when, message):
        """A0.39: a refusal or a failed check, flagged: a row under "Flagged" at the
        top with the moment, the assumptions and the reason, and each assumption's
        own row in red. The same flag twice is shown once."""
        key = (tuple(ids), when, message)
        if key in self._flagged:
            return
        self._flagged.add(key)
        if self._flags is None:
            self._flags = QTreeWidgetItem(["Flagged", "refusals and failed checks, newest first"])
            self.insertTopLevelItem(0, self._flags)
        row = QTreeWidgetItem(
            [f"t = {when}  {', '.join(ids)}" if when else ", ".join(ids), message]
        )
        row.setToolTip(1, message)
        row.setForeground(0, QColor(VERDICT_COLOURS[False]))
        self._flags.insertChild(0, row)
        self._flags.setExpanded(True)
        for found in ids:
            item = self._items.get(found)
            if item is not None:
                item.setData(0, Qt.ItemDataRole.UserRole + 1, "flagged")
                item.setForeground(0, QColor(VERDICT_COLOURS[False]))
                item.setToolTip(0, f"Flagged at t = {when}: {message}\n\n" + item.toolTip(0))

    def flags(self):
        """The flagged rows, newest first, as text: [moment and ids, reason]."""
        if self._flags is None:
            return []
        return [
            [self._flags.child(i).text(0), self._flags.child(i).text(1)]
            for i in range(self._flags.childCount())
        ]
