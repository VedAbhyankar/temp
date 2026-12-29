"""The Inspector: the selected body, everything about it in one place, in sections that fold.

At the top its colour and name. Motion: its position, velocity and acceleration, typed directly;
in two or three axes component by component, an edit of one component keeping the others
exactly, and the velocity also as a speed and its direction. A body with a mass (Tier 2) has its
acceleration read out (the one its forces give, A2.11) and its momentum (Tier 4); Mass and size
gives its mass, chosen before a run (A2.16), and its radius (A4.8). Forces, Turning (Tier 6) and
Scheduled changes follow, and last, folded, every value with its range, the calculator's
position and velocity, the telemetry and whether the body agrees with its calculator. A static
body (Tier 7) never moves: it shows its place and its shape, and no velocity or acceleration.
"""

from PySide6.QtCore import QSize
from PySide6.QtGui import QColor
from PySide6.QtWidgets import (
    QColorDialog,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QToolButton,
    QVBoxLayout,
    QWidget,
)

from viz.controls.body_editors import (
    DIRECTION_HINTS,
    ForcesEditor,
    ScheduleEditor,
    TurningEditor,
)
from viz.chrome.formatting import component_figure, component_names, figure_text, number
from viz.chrome.icons import dot
from viz.chrome.widgets import (
    VERDICT_COLOURS,
    Section,
    Squeezable,
    UpAndDown,
    caption,
    components_row,
    direction_row,
    field,
    fit_rows,
    rows,
    set_row,
    sized,
    table,
    with_unit,
)

LENGTH_NAMES = {"x": "length |x|", "v": "speed |v|", "a": "length |a|"}
DEGREES_PER_RADIAN = 57.29577951308232


class InspectorPanel(QWidget):
    """The selected body's sections; each edit is passed to the window (`self.sandbox`)."""

    ROLES = (("x", "position"), ("v", "velocity"), ("a", "acceleration"))

    def __init__(self, sandbox):
        super().__init__()
        self.sandbox = sandbox
        self.axes = None
        self.massive = None
        self.static = None
        self._shown = {}  # field -> the text last shown in it
        self.heading = caption("No body selected: click one in the view or the list, or add one.")
        self._build_header()
        self._build_motion()
        self._build_mass()
        self.forces_editor = ForcesEditor(sandbox)
        self.forces_section = Section("Forces")
        self.forces_section.add(self.forces_editor)
        self.turning_editor = TurningEditor(sandbox)
        self.turning_section = Section("Turning, a rigid body")
        self.turning_section.add(self.turning_editor)
        self.schedule_editor = ScheduleEditor(sandbox)
        self.schedule_section = Section("Scheduled changes", expanded=False)
        self.schedule_section.add(self.schedule_editor)
        self.values = table(["quantity", "value ± range"])
        self.values_section = Section("Every value, with its range", expanded=False)
        self.values_section.add(self.values)
        content = Squeezable()
        layout = QVBoxLayout(content)
        layout.setContentsMargins(6, 4, 6, 8)
        layout.setSpacing(2)
        layout.addWidget(self.heading)
        layout.addWidget(self.header)
        for section in (
            self.motion_section,
            self.mass_section,
            self.forces_section,
            self.turning_section,
            self.schedule_section,
            self.values_section,
        ):
            layout.addWidget(section)  # fmt: skip
        layout.addStretch(1)
        self.scroll = UpAndDown(content)
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.addWidget(self.scroll)
        self._show_axes(1)
        self._show_massive(False)
        self._show_static(False)
        self._sections_shown(None)

    # --- building ---------------------------------------------------------------------

    def _build_header(self):
        """The body's colour, as a button that recolours it, and its name, typed."""
        self.header = QWidget()
        self.colour = QToolButton()
        self.colour.setIconSize(QSize(18, 18))
        self.colour.setToolTip("Its colour, the same everywhere it is drawn: click to change it")
        self.name = sized(field("name"), points=2, bold=True)
        self.name.setToolTip("Its name: type a new one")
        self.identity = caption(wrap=False)
        row = QHBoxLayout(self.header)
        row.setContentsMargins(4, 4, 4, 6)
        row.addWidget(self.colour)
        row.addWidget(self.name, 1)
        row.addWidget(self.identity)
        self.name.editingFinished.connect(self._rename)
        self.colour.clicked.connect(self._recolour)

    def _build_motion(self):
        """Position, velocity and acceleration: one field each on a line, one per component in
        two or three axes; the velocity also as a speed and its direction."""
        self.fields = {symbol: field() for symbol, _ in self.ROLES}
        self.components = {}  # (symbol, axis) -> the field for that component
        self._component_rows, self._third_axis = {}, []
        for symbol, role in self.ROLES:
            row, third, fields = components_row(symbol, role)
            self._component_rows[symbol] = row
            self._third_axis += third
            for axis, line in enumerate(fields):
                self.components[symbol, axis] = line
        self.speed = field("speed")
        self.angles = [field("degrees"), field("degrees")]
        self.angle_labels = [QLabel(), QLabel()]
        self.set_direction = QPushButton("Set")
        self._direction_row, self._second_angle = direction_row(
            self.speed, self.angles, self.angle_labels, "velocity", self.set_direction
        )
        self.caused = QLabel()
        self.caused.setToolTip(
            "The acceleration its forces give, F/m: read out, with no field to type it (A2.11)"
        )
        self.momentum = QLabel()
        self.momentum.setToolTip("Its momentum, p = m v (A4.1), read out")
        for label in (self.caused, self.momentum):
            label.setWordWrap(True)  # a vector with its ranges is long: it wraps in the panel
        self.form = QFormLayout()
        self.form.setContentsMargins(0, 0, 0, 0)
        self.form.setVerticalSpacing(5)
        self._line_rows = []
        for symbol, role in self.ROLES:
            row = with_unit(self.fields[symbol], role)
            self.form.addRow(f"{role.capitalize()} {symbol}", row)
            self._line_rows.append(row)
        for symbol, role in self.ROLES:
            self.form.addRow(role.capitalize(), self._component_rows[symbol])
            if symbol == "v":
                self.form.addRow("Speed, direction", self._direction_row)
        self.form.addRow("Acceleration", self.caused)
        self.form.addRow("Momentum", self.momentum)
        self.note = caption()
        self.static_note = caption()
        self.left_out_note = caption()  # a space of four axes: z and w, as numbers (A1.14)
        self.motion_section = Section("Motion")
        self.motion_section.add(self.form)
        self.motion_section.add(self.static_note)
        self.motion_section.add(self.left_out_note)
        self.motion_section.add(self.note)
        for symbol, role in self.ROLES:
            self.fields[symbol].editingFinished.connect(lambda s=symbol, r=role: self._edit(s, r))
            for axis in range(3):
                self.components[symbol, axis].editingFinished.connect(
                    lambda s=symbol, r=role, k=axis: self._edit_component(s, r, k)
                )
        self.set_direction.clicked.connect(self._direct)
        for line in (self.speed, *self.angles):
            line.returnPressed.connect(self._direct)

    def _build_mass(self):
        """A body with a mass: its mass and its radius."""
        self.mass = field("mass")
        self.mass.setToolTip("Chosen before a run (A2.1): mid-run the scene refuses a new mass")
        self.radius = field("blank: a point")
        self.radius.setToolTip(
            "Its radius, chosen before a run (A4.8): with one it collides when the scene's "
            "bodies collide; blank, it is a point and passes through every body"
        )
        self._radius_row = with_unit(self.radius, "position")
        form = QFormLayout()
        form.setContentsMargins(0, 0, 0, 0)
        form.addRow("Mass", with_unit(self.mass, "mass"))
        form.addRow("Radius", self._radius_row)
        self._mass_form = form
        self.mass_section = Section("Mass and size")
        self.mass_section.add(form)
        self.mass.editingFinished.connect(self._edit_mass)
        self.radius.editingFinished.connect(self._edit_radius)

    # --- what a scene of these axes and a body of this kind call for -----------------

    def _show_axes(self, axes):
        """One field per value on a line, one per component in two or three axes."""
        if axes == self.axes:
            return
        self.axes = axes
        vector = axes > 1
        for row in self._line_rows:
            self.form.setRowVisible(row, axes == 1)
        for row in self._component_rows.values():
            self.form.setRowVisible(row, vector)
        self.form.setRowVisible(self._direction_row, vector)
        for widget in self._third_axis + self._second_angle:
            widget.setVisible(axes == 3)
        self.forces_editor.show_axes(axes)
        if vector:
            first, second, hint = DIRECTION_HINTS[axes]
            self.angle_labels[0].setText(first)
            self.angle_labels[1].setText(second)
            self._direction_row.setToolTip(f"The velocity as a speed and its direction: {hint}")

    def _show_massive(self, massive):
        """The rows of a body with a mass, whose forces move it, or of one whose acceleration is
        given."""
        if massive == self.massive:
            return
        self.massive = massive
        vector = self.axes > 1
        self.form.setRowVisible(self._component_rows["a"], vector and not massive)
        self.form.setRowVisible(self.caused, massive)
        self.form.setRowVisible(self.momentum, massive)
        self._mass_form.setRowVisible(self._radius_row, vector)
        self.schedule_editor.show_kind(self.axes, massive)
        changed = "force" if massive else "acceleration"
        self.schedule_section.header.setText(f"Scheduled changes of {changed}")

    def _show_static(self, static):
        """A static body (Tier 7) has a place and no motion: its velocity and acceleration
        rows give way to a line naming its shape."""
        if static == self.static:
            return
        self.static = static
        vector = self.axes > 1
        for symbol in ("v", "a"):
            self.form.setRowVisible(self._component_rows[symbol], vector and not static)
        self.form.setRowVisible(self._direction_row, vector and not static)
        if not static:
            self.form.setRowVisible(self._component_rows["a"], vector and not self.massive)
        self.static_note.setVisible(static)
        self.motion_section.header.setText("Place" if static else "Motion")

    def _sections_shown(self, body):
        """The sections a body of this kind has; none without a body."""
        has = body is not None
        self.heading.setVisible(not has)
        self.header.setVisible(has)
        self.motion_section.setVisible(has)
        self.mass_section.setVisible(has and bool(self.massive))
        self.forces_section.setVisible(has and bool(self.massive))
        self.turning_section.setVisible(has and body.get("turning") is not None)
        self.schedule_section.setVisible(has and "static" not in body)
        self.values_section.setVisible(has and self.axes > 1)

    # --- reading the body -------------------------------------------------------------

    def refresh(self, body, at_start, schedule_rows, axes=1, bodies=()):
        """Show `body`, a snapshot's record, or none; `bodies`, every body in the snapshot,
        gives those a force may be paired with."""
        massive = body is not None and "mass" in body
        if axes != self.axes or massive != self.massive:
            self.massive = self.static = None  # the rows are shown afresh
        self._show_axes(axes)
        self._show_massive(massive)
        self._show_static(body is not None and "static" in body)
        self._sections_shown(body)
        if body is None:
            self.schedule_editor.refresh([])
            self.values.setRowCount(0)
            self.forces_editor.clear()
            return
        self.colour.setIcon(dot(body["color"], 18))
        self.identity.setText(body["id"])
        if not self.name.hasFocus():
            self.name.setText(body["name"])
        self._show_motion(body, axes)
        if self.massive:
            self._show_mass(body)
            self.forces_editor.refresh(body, bodies)
            shaped = body.get("turning") is not None  # a rigid body meets by its outline
            self._mass_form.setRowVisible(self._radius_row, axes > 1 and not shaped)
        if body.get("turning") is not None:
            self.turning_editor.refresh(body["turning"])
        if "static" in body:
            static = body["static"]
            self.static_note.setText(
                f"A static body: {static['shape']}, at θ = "
                f"{figure_text(static['orientation'], 6, 'rad')}. It never moves; the scene's "
                "bodies meet it at contact points (A7.12)."
            )
        self.note.setText(
            "At t = 0 an edit sets this body's start."
            if at_start
            else "Mid-run, an edit changes the motion from this moment on; Reset discards it."
        )
        self.schedule_editor.refresh(schedule_rows)
        count = len(schedule_rows)
        self.schedule_section.set_summary(f"{count} change{'s' if count != 1 else ''}")
        if axes > 1:
            self._show_values(body, axes)

    def _show_motion(self, body, axes):
        """The fields, each with the value shown unless it is being typed in."""
        self.left_out_note.setVisible(axes == 4)
        if axes == 1:
            for symbol, _ in self.ROLES:
                if not self.fields[symbol].hasFocus():
                    self.fields[symbol].setText(number(body[symbol]["value"], 10))
                    self.fields[symbol].setToolTip(figure_text(body[symbol], 12))
            return
        for symbol, _ in self.ROLES:
            for axis, name in enumerate(component_names(symbol, axes)[:3]):  # w: see below
                line = self.components[symbol, axis]
                part = component_figure(body[symbol], axis)
                if not line.hasFocus():
                    self._shown[line] = number(part["value"], 10)
                    line.setText(self._shown[line])
                    line.setCursorPosition(0)  # a narrow field shows a number's start
                line.setToolTip(f"{name} = {figure_text(part, 12)}")
        if axes == 4:  # the axes a projection leaves out, read as numbers (A1.14)
            parts = []
            for symbol, _ in self.ROLES:
                names = component_names(symbol, axes)
                for axis in (2, 3):
                    value = component_figure(body[symbol], axis)["value"]
                    parts.append(f"{names[axis]} = {number(value, 6)}")
            self.left_out_note.setText("Left out of the plane's drawing: " + "; ".join(parts))

    def _show_mass(self, body):
        """A body with a mass: its mass, its radius, and the acceleration its forces give."""
        if not self.mass.hasFocus():
            self._shown[self.mass] = number(body["mass"]["value"], 10)
            self.mass.setText(self._shown[self.mass])
        self.mass.setToolTip(
            f"m = {figure_text(body['mass'], 12)}: chosen before a run (A2.1); mid-run the scene "
            "refuses a new mass"
        )
        self.mass_section.set_summary(figure_text(body["mass"], 6))
        self.caused.setText(f"{figure_text(body['a'], 6, ranges=False)}  (F/m)")
        self.caused.setToolTip(
            f"a = {figure_text(body['a'], 12)}: the acceleration its forces give, F/m, read out "
            "(A2.11)"
        )
        self.momentum.setText(f"{figure_text(body['momentum'], 6, ranges=False)}  (m v)")
        self.momentum.setToolTip(f"p = m v = {figure_text(body['momentum'], 12)} (A4.1)")
        if not self.radius.hasFocus():
            shown = "" if "radius" not in body else number(body["radius"]["value"], 10)
            self._shown[self.radius] = shown
            self.radius.setText(shown)

    def _show_values(self, body, axes):
        """Every component with its range, each vector's length; for a body with a mass, its
        mass, weight and net force; the calculator's position and velocity, the telemetry, a
        rigid body's turning, and the agreement with the calculator."""
        found = []
        for symbol, _ in self.ROLES:
            for axis, name in enumerate(component_names(symbol, axes)):
                found.append((name, figure_text(component_figure(body[symbol], axis), 12)))
            found.append((LENGTH_NAMES[symbol], figure_text(body[symbol]["magnitude"], 12)))
        if "mass" in body:
            weight = body["weight"]
            found += [
                ("mass m", figure_text(body["mass"], 12)),
                ("weight m g", "none: no field" if weight is None else figure_text(weight, 12)),
                ("net force F", figure_text(body["net_force"], 12)),
                ("length |F|", figure_text(body["net_force"]["magnitude"], 12)),
            ]
        none = "none: no closed form under gravitation"
        for key, label in (("calculator_x", "position"), ("calculator_v", "velocity")):
            found.append(
                (f"calculator {label}", none if body[key] is None else figure_text(body[key], 12))
            )
        for name, figure in body["telemetry"].items():
            found.append((f"telemetry: {name}", figure_text(figure, 12)))
        if "momentum" in body:
            found.append(("momentum p = m v", figure_text(body["momentum"], 12)))
        found += self._turning_values(body.get("turning"))
        verdict = {True: "yes", False: "NO", None: "-: nothing to agree with"}[body["agrees"]]
        found.append(("agrees with the calculator", verdict))
        self.values.setRowCount(len(found))
        for row, texts in enumerate(found):
            set_row(self.values, row, list(texts))
        fit_rows(self.values, most=40)
        colour = QColor(VERDICT_COLOURS[body["agrees"]])
        self.values.item(len(found) - 1, 1).setForeground(colour)
        self.values_section.set_summary(f"agrees: {verdict.split(':')[0]}", colour.name())

    @staticmethod
    def _turning_values(turning):
        if turning is None:
            return []
        angle = turning["orientation"]
        degrees = number(angle["value"] * DEGREES_PER_RADIAN, 6)
        found = [
            ("shape", turning["shape"]),
            ("angle θ", f"{figure_text(angle, 10, 'rad')}  ({degrees}°)"),
            ("spin ω", figure_text(turning["omega"], 10, "rad/s")),
            ("angular acceleration α = τ/I", figure_text(turning["alpha"], 10, "rad/s²")),
            ("moment of inertia I", figure_text(turning["inertia"], 10)),
        ]
        found += [(f"torque {name}", figure_text(tau, 10, "N m"))
                  for name, tau in turning["torques"].items()]  # fmt: skip
        return found + [
            ("angular momentum I ω", figure_text(turning["angular_momentum"], 10)),
            ("rotational energy ½ I ω²", figure_text(turning["rotational_energy"], 10)),
            ("calculator angle", figure_text(turning["calculator_orientation"], 10, "rad")),
            ("calculator spin", figure_text(turning["calculator_omega"], 10, "rad/s")),
        ]

    def value_rows(self):
        """The values with their ranges, as text: [quantity, value ± range]."""
        return rows(self.values)

    # --- edits ------------------------------------------------------------------------

    def _rename(self):
        if self.sandbox.selected is not None and self.name.text().strip():
            self.sandbox.rename(self.sandbox.selected, self.name.text().strip())

    def _recolour(self):
        if self.sandbox.selected is None:
            return
        colour = QColorDialog.getColor(parent=self)
        if colour.isValid():
            self.sandbox.recolour(self.sandbox.selected, colour.name())

    def _edit(self, symbol, role):
        if self.sandbox.selected is not None:
            self.sandbox.apply_field(self.sandbox.selected, role, self.fields[symbol].text())

    def _edit_component(self, symbol, role, axis):
        """A component typed: applied unless the field still holds the text it showed, so
        leaving a field untouched never rounds its component to the digits shown."""
        line = self.components[symbol, axis]
        if self.sandbox.selected is None or line.text() == self._shown.get(line):
            return
        self.sandbox.apply_component(self.sandbox.selected, role, axis, line.text())

    def _edit_mass(self):
        """A mass typed: applied unless unchanged; refused, the field shows the body's mass
        again."""
        if self.sandbox.selected is None or self.mass.text() == self._shown.get(self.mass):
            return
        if not self.sandbox.apply_mass(self.sandbox.selected, self.mass.text()):
            self.mass.setText(self._shown.get(self.mass, ""))

    def _edit_radius(self):
        """A radius typed, or cleared for a point: applied unless unchanged; refused, the field
        shows the body's radius again."""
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
                [line.text() for line in self.angles[: self.axes - 1]],
            )
