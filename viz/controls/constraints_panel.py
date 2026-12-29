"""The Constraints section (Tier 8): every setting of the constraint solve, a control each.

The solver (A8.20), the error frame, in which an island of joints carries its error (A8.22),
warm starting (A8.6) and the passes a step (A7.7); the position correction with Baumgarte's
fraction and a contact's slop (A8.7); each body's surface and each pair of surfaces' coefficients
of static and kinetic friction, chosen or measured (A8.3, A8.16); and the joints, added between
two bodies or a body and a fixed place, and taken away (A8.15). The section joins the Environment
before its Laws (viz.additions). Every control is one of the Scene's own calls, made through the
window (viz.scene_calls); every value shown is the simulation's (readings.constraint_settings).
The solver, its memory and passes, the error frame, the correction, the surfaces and the friction
are chosen before a run (Reset to change them); a joint is added or taken away at any moment.

A setting that is a drop-down over one Scene call taking one key joins as one entry of CHOICES,
with the window's call of the same name in viz.scene_calls and its key in
readings.constraint_settings. The solver and the error frame are such entries.
"""

from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
)

from simulation.epistemic import inputs
from viz.chrome.formatting import figure_text, number
from viz.chrome.icons import dot
from viz.chrome.widgets import Section, caption, components_row, field

BEFORE_A_RUN = "Chosen before a run: Reset to change it"
# (title, the window's call, key in readings.constraint_settings, tooltip, [(key, text)])
CHOICES = (
    (
        "Solver",
        "set_solver",
        "solver",
        "Whose solver the contacts and joints are solved by, chosen before a run (A8.20)",
        [
            ("tier 7", "Tier 7: sequential impulses, no memory, no joints, no friction"),
            ("tier 8", "Tier 8: joints, friction and a memory"),
        ],
    ),
    (
        "Error frame",
        "set_error_frame",
        "error_frame",
        "How an island of bodies held at their centres by distance joints carries its error, "
        "chosen before a run (A8.22)",
        [
            ("lohner", "Lohner: in a frame turned by a QR factorisation each step, the default"),
            ("axes", "Axes: a box per axis, which wraps a turning error"),
        ],
    ),
)
CORRECTIONS = (
    ("none", "None: bodies keep the overlap the solve leaves"),
    ("projection", "Projection: moved back onto the constraint after the solve"),
    ("baumgarte", "Baumgarte: a push added to the velocity solve's target"),
)
JOINTS = (
    ("distance", "Distance: two points held a length apart"),
    ("rope", "Rope: a distance joint that pulls and cannot push"),
    ("revolute", "Revolute: a pin about which the bodies turn freely"),
    ("pulley", "Pulley: a string over a wheel on a fixed axle, between two bodies"),
)
FIXED = "a fixed place"
FROM_DATA = "typed"
SOLVER_NOTE = (
    "Tier 8 solves joints and friction together and remembers. A joint, a surface, a friction "
    "row, a position correction or a count of passes chooses it, warm started."
)


def _combo(pairs, tooltip="", editable=False):
    combo = QComboBox()
    combo.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon)
    combo.setMinimumContentsLength(10)
    combo.setEditable(editable)
    for key, text in pairs:
        combo.addItem(text, key)
    combo.setToolTip(tooltip)
    return combo


def _row(*widgets):
    row = QHBoxLayout()
    row.setSpacing(6)
    for widget in widgets:
        row.addWidget(widget, 0 if isinstance(widget, (QLabel, QPushButton)) else 1)
    return row


def _short(line):
    line.setMaximumWidth(80)
    return line


def _bodies(combo, rows, first=None):
    """Offer each body (id, name, colour) in `combo`, keeping the choice made."""
    chosen = combo.currentData()
    combo.clear()
    if first:
        combo.addItem(first, None)
    for object_id, name, colour in rows:
        combo.addItem(dot(colour), name, object_id)
    found = combo.findData(chosen)
    combo.setCurrentIndex(found if found >= 0 else 0)


class ConstraintsSection(Section):
    """The solver and its settings, the surfaces and their friction, and the joints."""

    def __init__(self, sandbox):
        super().__init__("Constraints", expanded=False)
        self.sandbox = sandbox
        self.choices = {}  # a CHOICES entry's window call: its drop-down
        self._bodies = None
        self._names = None
        self._joint_names = None
        self._surface_of = {}
        self.add(caption(SOLVER_NOTE))
        self._build_solver()
        self._build_correction()
        self._build_surfaces()
        self._build_friction()
        self._build_joints()
        self._before_a_run = [
            self.warm, self.iterations, self.iterations_button, self.correction, self.beta,
            self.slop, self.correction_button, self.body_surface, self.surface,
            self.surface_button, self.first_surface, self.second_surface, self.static,
            self.kinetic, self.static_data, self.kinetic_data, self.friction_button,
            self.friction_clear,
        ] + list(self.choices.values())  # fmt: skip
        self._tips = {widget: widget.toolTip() for widget in self._before_a_run}

    # --- building -----------------------------------------------------------------------

    def _build_solver(self):
        form = QFormLayout()
        form.setContentsMargins(0, 4, 0, 0)
        for title, call, _, tip, pairs in CHOICES:
            combo = _combo(pairs, tip)
            combo.activated.connect(
                lambda index, c=combo, name=call: getattr(self.sandbox, name)(c.itemData(index))
            )
            self.choices[call] = combo
            form.addRow(title, combo)
        self.warm = QCheckBox("Warm starting: each solve starts from the step before's impulse")
        self.warm.setToolTip(
            "Tier 8's memory: a persistent contact or joint starts each solve from its last "
            "impulse, and its force acts through the next step (A8.6)"
        )
        self.warm.clicked.connect(lambda on: self.sandbox.set_warm_starting(on))
        self.iterations = _short(field("passes"))
        self.iterations.setToolTip(
            "How many passes the solver makes a step: a whole number, at least one (A7.7)"
        )
        self.iterations_button = QPushButton("Set")
        self.iterations_button.clicked.connect(
            lambda: self.sandbox.set_iterations(self.iterations.text())
        )
        self.iterations.returnPressed.connect(self.iterations_button.click)
        form.addRow("Passes a step", _row(self.iterations, self.iterations_button))
        self.add(form)
        self.add(self.warm)

    def _build_correction(self):
        self.correction = _combo(
            CORRECTIONS, "How bodies are moved back onto their constraints (A8.7)"
        )
        self.beta = _short(field("β"))
        self.beta.setToolTip("Baumgarte's fraction, above 0 and at most 1 (A8.7)")
        self.slop = _short(field("m"))
        self.slop.setToolTip("The overlap a contact keeps, in metres, at least zero (A8.7)")
        self.correction_button = QPushButton("Set")
        self.correction_button.setToolTip("Set the correction with this fraction and slop")
        self.correction.activated.connect(
            lambda index: self.sandbox.set_position_correction(self.correction.itemData(index))
        )
        self.correction_button.clicked.connect(
            lambda: self.sandbox.set_position_correction(
                self.correction.currentData(), self.beta.text(), self.slop.text()
            )
        )
        form = QFormLayout()
        form.setContentsMargins(0, 4, 0, 0)
        form.addRow("Position correction", self.correction)
        form.addRow(
            "Fraction β",
            _row(self.beta, QLabel("slop, m"), self.slop, self.correction_button),
        )
        self.add(form)

    def _build_surfaces(self):
        self.body_surface = _combo([], "The body whose surface is set")
        self.surface = _combo(
            [], "The body's surface, a name such as mild steel; blank takes it away (A8.16)",
            editable=True,
        )  # fmt: skip
        self.surface_button = QPushButton("Set")
        self.surface_button.setToolTip("Give the body this surface")
        self.surface_button.clicked.connect(
            lambda: self.sandbox.set_surface(
                self.body_surface.currentData(), self.surface.currentText()
            )
        )
        self.surface.lineEdit().returnPressed.connect(self.surface_button.click)
        self.body_surface.activated.connect(lambda _: self._show_body_surface())
        self.surfaces_note = caption()
        form = QFormLayout()
        form.setContentsMargins(0, 4, 0, 0)
        form.addRow("Surface of", self.body_surface)
        form.addRow("is", _row(self.surface, self.surface_button))
        self.add(form)
        self.add(self.surfaces_note)

    def _build_friction(self):
        self.first_surface = _combo([], "The first surface of the pair", editable=True)
        self.second_surface = _combo([], "The second surface of the pair", editable=True)
        self.static = _short(field("μ static"))
        self.kinetic = _short(field("μ kinetic"))
        data = [(FROM_DATA, FROM_DATA)] + [(label, label) for label in inputs.friction_rows()]
        tip = "Typed, or a measured coefficient with its source (A8.16)"
        self.static_data, self.kinetic_data = _combo(data, tip), _combo(data, tip)
        self.static_data.activated.connect(
            lambda _: self._data_chosen(self.static, self.static_data)
        )
        self.kinetic_data.activated.connect(
            lambda _: self._data_chosen(self.kinetic, self.kinetic_data)
        )
        self.rest_law = QCheckBox("Static μ grows with the time at rest (Coulomb's oak, A8.24)")
        self.rest_law.setToolTip(
            "Typed kinetic μ is μ_0, typed static μ is μ_∞, the time scale 0.943 s; both typed"
        )
        self.friction_button = QPushButton("Set")
        self.friction_button.setToolTip("Give this pair of surfaces these coefficients")
        self.friction_clear = QPushButton("Clear")
        self.friction_clear.setToolTip("Take this pair's row away: the pair is frictionless")
        self.friction_button.clicked.connect(self._friction_set)
        self.friction_clear.clicked.connect(self._friction_cleared)
        form = QFormLayout()
        form.setContentsMargins(0, 4, 0, 0)
        form.addRow(
            "Friction between", _row(self.first_surface, QLabel("and"), self.second_surface)
        )
        form.addRow("Static μ", _row(self.static, self.static_data))
        form.addRow("Kinetic μ", _row(self.kinetic, self.kinetic_data))
        form.addRow("Rest", self.rest_law)
        form.addRow("", _row(self.friction_button, self.friction_clear))
        self.friction_note = caption()
        self.add(form)
        self.add(self.friction_note)

    def _build_joints(self):
        self.kind = _combo(JOINTS, "The kind of joint (A8.15)")
        self.first = _combo([], "The body the joint holds")
        self.second = _combo([], "The other body, or a fixed place")
        self.anchor_row, third, self.anchor_first = components_row("p", "position")
        for widget in third:
            widget.setVisible(False)
        self.anchor_second_row, third, self.anchor_second = components_row("q", "position")
        for widget in third:
            widget.setVisible(False)
        for line in self.anchor_first + self.anchor_second:
            line.setToolTip(
                "A place in the scene, now; blank, the body's centre (a fixed place is typed)"
            )
        self.length = _short(field("now"))
        self.length.setToolTip("The length in metres; blank, the distance they are apart now")
        self.axle_row, third, self.axle = components_row("c", "position")
        for widget in third:
            widget.setVisible(False)
        for line in self.axle:
            line.setToolTip("A pulley's axle, the wheel's centre: a fixed place, typed (A8.26)")
        self.radius = _short(field("m"))
        self.radius.setToolTip("A pulley's wheel radius in metres (A8.26)")
        self.wheel_mass = _short(field("ideal"))
        self.wheel_mass.setToolTip(
            "A pulley's wheel mass in kilograms, a disc pinned at the axle (A8.27); blank, an "
            "ideal wheel of no inertia (A8.26)"
        )
        self.add_button = QPushButton("Add joint")
        self.add_button.clicked.connect(self._joint_added)
        self.chosen_joint = _combo([], "The joint to take away")
        self.remove_button = QPushButton("Remove")
        self.remove_button.setToolTip("Take the chosen joint away, at any moment (A8.15)")
        self.remove_button.clicked.connect(
            lambda: self.sandbox.remove_joint(self.chosen_joint.currentData())
        )
        self.joints_note = caption()
        form = QFormLayout()
        form.setContentsMargins(0, 4, 0, 0)
        form.addRow("Joint", self.kind)
        form.addRow("Holds", _row(self.first, QLabel("and"), self.second))
        form.addRow("Anchor", self.anchor_row)
        form.addRow("Other anchor", self.anchor_second_row)
        form.addRow("Axle", self.axle_row)
        form.addRow("Wheel", _row(QLabel("radius, m"), self.radius, QLabel("mass, kg"),
                                  self.wheel_mass))  # fmt: skip
        form.addRow("Length, m", _row(self.length, self.add_button))
        form.addRow("Joints", _row(self.chosen_joint, self.remove_button))
        self.kind.activated.connect(lambda _: self._show_kind())
        self._show_kind()
        self.add(form)
        self.add(self.joints_note)

    # --- the controls -------------------------------------------------------------------

    def _data_chosen(self, line, combo):
        """A measured coefficient replaces the typed one: the typed field waits."""
        measured = combo.currentData() != FROM_DATA
        line.setEnabled(not measured)
        if measured:
            line.clear()

    @staticmethod
    def _label(combo):
        return "" if combo.currentData() == FROM_DATA else combo.currentData()

    def _friction_set(self):
        self.sandbox.set_friction(
            self.first_surface.currentText(), self.second_surface.currentText(),
            self.static.text(), self.kinetic.text(),
            self._label(self.static_data), self._label(self.kinetic_data),
            rest_law=self.rest_law.isChecked(),
        )  # fmt: skip

    def _friction_cleared(self):
        self.sandbox.set_friction(
            self.first_surface.currentText(), self.second_surface.currentText(), "", ""
        )

    def _joint_added(self):
        kind = self.kind.currentData()
        self.sandbox.add_joint(
            kind, self.first.currentData(), self.second.currentData(),
            [line.text() for line in self.anchor_first[:2]],
            None if kind == "revolute" else [line.text() for line in self.anchor_second[:2]],
            "" if kind == "revolute" else self.length.text(),
            [line.text() for line in self.axle[:2]], self.radius.text(), self.wheel_mass.text(),
        )  # fmt: skip

    def _show_kind(self):
        """A revolute joint has one pivot and no length; a pulley alone has a wheel."""
        revolute = self.kind.currentData() == "revolute"
        pulley = self.kind.currentData() == "pulley"
        self.anchor_second_row.setEnabled(not revolute)
        self.length.setEnabled(not revolute)
        for widget in (self.axle_row, self.radius, self.wheel_mass):
            widget.setEnabled(pulley)

    def _show_body_surface(self):
        self.surface.setCurrentText(self._surface_of.get(self.body_surface.currentData()) or "")

    # --- reading the scene --------------------------------------------------------------

    def refresh(self, snapshot, found):
        """Show the settings as readings.constraint_settings (`found`) reads them."""
        at_start = snapshot["time"]["value"] == 0.0 and not snapshot["events"]
        for call, combo in self.choices.items():
            key = next(c[2] for c in CHOICES if c[1] == call)
            combo.setCurrentIndex(combo.findData(found[key]))
        self.warm.setChecked(found["warm_starting"])
        if not self.iterations.hasFocus():
            self.iterations.setText(str(found["iterations"]))
        self.correction.setCurrentIndex(self.correction.findData(found["correction"]))
        for line, key in ((self.beta, "fraction"), (self.slop, "slop")):
            if not line.hasFocus():
                line.setText(number(found[key]["value"], 10))
        for widget in self._before_a_run:
            widget.setEnabled(at_start)
            widget.setToolTip(self._tips[widget] if at_start else BEFORE_A_RUN)
        if at_start:
            self._data_chosen(self.static, self.static_data)
            self._data_chosen(self.kinetic, self.kinetic_data)
        self._offer(snapshot, found)
        self._show_notes(found)

    def _offer(self, snapshot, found):
        colours = {b["id"]: b["color"] for b in snapshot["objects"]}
        rows = [(b["id"], b["name"], colours.get(b["id"], "#ffffff")) for b in found["bodies"]]
        if rows != self._bodies:
            self._bodies = rows
            for combo in (self.body_surface, self.first):
                _bodies(combo, rows)
            _bodies(self.second, rows, first=FIXED)
        self._surface_of = {b["id"]: b["surface"] for b in found["bodies"]}
        if found["surface_names"] != self._names:
            self._names = found["surface_names"]
            for combo in (self.first_surface, self.second_surface, self.surface):
                typed = combo.currentText()
                combo.clear()
                combo.addItems(self._names)
                combo.setCurrentText(typed)
        names = [joint["name"] for joint in found["joints"]]
        if names != self._joint_names:
            self._joint_names = names
            self.chosen_joint.clear()
            for name in names:
                self.chosen_joint.addItem(name, name)

    def _show_notes(self, found):
        self.surfaces_note.setText(
            "; ".join(f"{b['name']}: {b['surface'] or 'no surface'}" for b in found["bodies"])
            or "No body with an outline to give a surface."
        )
        rows = []
        for row in found["friction"]:
            first, second = row["surfaces"]
            rows.append(
                f"{first} on {second}: μ static {figure_text(row['static'], 4)} "
                f"({row['static_origin']}), μ kinetic {figure_text(row['kinetic'], 4)} "
                f"({row['kinetic_origin']})"
            )
        for row in found["friction"]:
            law = row.get("repose")
            if law and law["form"] == "saturating":
                first, second = row["surfaces"]
                rows.append(
                    f"{first} on {second} rests: μ(t) = μ_∞ − (μ_∞ − μ_0) e^(−t/τ), μ_0 "
                    f"{law['mu0']:.4g}, μ_∞ {law['mu_inf']:.4g}, τ {law['tau']:.4g} s"
                )
        for pair in found.get("resting", []):
            first, second = pair["bodies"]
            rows.append(
                f"{first} and {second} have rested {pair['rest']:.4g} s (A8.24)"
            )
        self.friction_note.setText(
            "; ".join(rows) or "No pair has a row: every pair is frictionless (A8.16)."
        )
        joints = []
        for joint in found["joints"]:
            length = "" if joint["length"] is None else f", {figure_text(joint['length'], 4)}"
            joints.append(
                f"{joint['name']}: {joint['kind']}, {joint['first']} and "
                f"{joint['second'] or FIXED}{length}"
            )
        self.joints_note.setText("; ".join(joints) or "No joints.")
        count = len(found["joints"])
        self.set_summary(
            f"{found['solver']}, {found['iterations']} passes"
            + (", warm" if found["warm_starting"] else "")
            + f", {count} joint{'' if count == 1 else 's'}"
        )
