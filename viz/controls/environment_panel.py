"""The Environment panel: each property of the scene's environment in a section of its own.

Newton's third law for the pushes between two bodies (A2.19); the planet the scene stands
on (its real pull, A5.27); a uniform field, an idealisation typed by hand (A2.14); gravitation
between the bodies (A5.8); the metric of space (A5.14); how bodies collide (A4.8) or meet at
contact points (A7.13), with the restitution of every pair and of one pair (A7.14,
viz.restitution_controls); the integrator (A5.7); and the laws, promised and watched (A5.16,
A5.22). Each section folds, its summary beside its title. A field's section also holds the
field's own controls: on or off at any moment, its formulation, the bodies it acts on, and a
turn on or off scheduled ahead (A5.15). A later tier's section joins before the Laws
(add_section, called by viz.additions). Every number and verdict is the simulation's
(readings.environment and readings.laws); every control is one of the Scene's own calls, made
through the window.
"""

from PySide6.QtGui import QColor
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QGridLayout,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from viz.chrome.formatting import figure_text
from viz.chrome.icons import dot
from viz.controls.restitution_controls import RestitutionControls, restitution_text
from viz.chrome.widgets import (
    VERDICT_COLOURS,
    Section,
    UpAndDown,
    caption,
    components_row,
    field,
    fit_rows,
    set_row,
    table,
)

PLANETS = ((None, "No planet"), ("earth", "The Earth"), ("moon", "The Moon"))
METRIC_CHOICES = (
    ("euclidean", "Euclidean: the square root of the sum of the squares"),
    ("manhattan", "Manhattan (taxicab): the sum of the components' sizes"),
    ("chebyshev", "Chebyshev: the largest component's size"),
)
FORMULATION_CHOICES = (
    ("potential", "as a potential, F = −∇U"),
    ("force", "as a force law"),
)
FORMULATION_TIP = (
    "How the field is written (A5.12): as a potential, whose negative gradient is the force, "
    "F = −∇U; or as a force law, the force given as the cause"
)
COLLISION_CHOICES = (
    (None, "Bodies pass through"),
    ("elastic", "Collide elastically"),
    ("stick", "Collide and stick"),
    ("contact", "Meet at contact points"),
)
COLLISION_NOTES = {
    None: "Every body passes through every other (A4.12).",
    "elastic": "Bodies with a radius collide when they touch and are closing (A4.8); momentum and "
    "kinetic energy are kept. Give a body its radius in Body, Mass and size.",
    "stick": "Bodies with a radius stick when they touch and are closing (A4.8); momentum is "
    "kept, and kinetic energy is lost. Give a body its radius in Body, Mass and size.",
    "contact": "Static bodies and rigid bodies with an outline meet at their contact points "
    "(A7.13), each contact solved after its step with the pair's restitution (A7.14).",
}
INTEGRATORS = (
    ("explicit euler", "Forward Euler"),
    ("symplectic euler", "Symplectic Euler"),
    ("velocity verlet", "Velocity Verlet"),
)
INTEGRATOR_NOTES = {
    "explicit euler": "Tier 0's: each step moves a body with its velocity at the step's start. "
    "An orbit spirals outward, its energy climbing every turn.",
    "symplectic euler": "The velocity is updated first, then the body moves with the new "
    "velocity: an orbit's energy oscillates and does not drift.",
    "velocity verlet": "Of second order, exact under a constant acceleration: an orbit's energy "
    "oscillates far less.",
}
PLANET_NOTES = {
    True: "Its real pull, G M / r², toward its centre straight below the origin, so y is the "
    "height above the ground (A5.27).",
    False: "No planet: nothing pulls the bodies but what is set below. The Earth or the Moon "
    "pulls with its real G M / r², toward its centre straight below the origin (A5.27).",
}
VERDICT_COLOUR = {"kept": VERDICT_COLOURS[True], "BROKEN": VERDICT_COLOURS[False]}
BEFORE_A_RUN = "Chosen before a run: Reset to change it"


def schedule_text(schedule):
    """A field's scheduled turnings, earliest first: "off at 0.5 s (done)"."""
    if not schedule:
        return ""
    parts = [
        f"{'on' if c['on'] else 'off'} at {figure_text(c['time'])}"
        + (" (done)" if c["done"] else "")
        for c in schedule
    ]
    return "Scheduled: " + ", ".join(parts)


def _choices(pairs, tooltip=""):
    """A drop-down of (key, text) pairs; a long text gives way to the panel's width."""
    combo = QComboBox()
    combo.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon)
    combo.setMinimumContentsLength(14)
    for key, text in pairs:
        combo.addItem(text, key)
    combo.setToolTip(tooltip)
    return combo


class FieldControls(QWidget):
    """A field's own controls: on or off, its formulation, the bodies it acts on, a turn on or
    off scheduled ahead, and Remove."""

    def __init__(self, sandbox, name, bodies, switch=True):
        super().__init__()
        self.name = name
        self.on = QCheckBox("On")
        self.on.setToolTip("Turn the field on or off, at any moment (A5.15)")
        self.on.setVisible(switch)
        self.formulation = _choices(FORMULATION_CHOICES, FORMULATION_TIP)
        self.remove = QPushButton("Remove")
        self.remove.setToolTip("Take the field out of the environment (A5.15)")
        self.members = {}
        members = QGridLayout()
        members.addWidget(QLabel("Acts on"), 0, 0)
        for index, (object_id, label, colour) in enumerate(bodies):
            box = QCheckBox(label)
            box.setIcon(dot(colour))
            box.toggled.connect(lambda checked, i=object_id: sandbox.set_member(name, i, checked))
            self.members[object_id] = box
            members.addWidget(box, index // 3, 1 + index % 3)
        if not bodies:
            members.addWidget(caption("no body with a mass yet", wrap=False), 0, 1)
        members.setColumnStretch(4, 1)
        self.when, self.turn = field("a moment"), QComboBox()
        self.when.setMaximumWidth(80)
        self.turn.addItem("turn off", False)
        self.turn.addItem("turn on", True)
        schedule = QPushButton("Schedule")
        timed = QHBoxLayout()
        timed.addWidget(QLabel("At t ="))
        timed.addWidget(self.when)
        timed.addWidget(QLabel("s"))
        timed.addWidget(self.turn)
        timed.addWidget(schedule)
        timed.addStretch(1)
        self.schedule = caption()
        top = QHBoxLayout()
        top.addWidget(self.on)
        top.addWidget(self.formulation, 1)
        top.addWidget(self.remove)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 4, 0, 0)
        layout.setSpacing(4)
        layout.addLayout(top)
        layout.addLayout(members)
        layout.addLayout(timed)
        layout.addWidget(self.schedule)
        self.on.toggled.connect(lambda checked: sandbox.set_field_on(name, checked))
        self.formulation.activated.connect(
            lambda index: sandbox.set_formulation(name, self.formulation.itemData(index))
        )
        self.remove.clicked.connect(lambda: sandbox.remove_field(name))
        schedule.clicked.connect(
            lambda: sandbox.schedule_field(name, self.when.text(), self.turn.currentData())
        )

    def refresh(self, found):
        """Show the field as readings.environment reads it."""
        self.on.blockSignals(True)
        self.on.setChecked(found["on"])
        self.on.blockSignals(False)
        self.formulation.setCurrentIndex(self.formulation.findData(found["formulation"]))
        for object_id, box in self.members.items():
            box.blockSignals(True)
            box.setChecked(object_id in found["member_ids"])
            box.blockSignals(False)
        self.schedule.setText(schedule_text(found["schedule"]))
        self.schedule.setVisible(bool(found["schedule"]))


class EnvironmentPanel(QWidget):
    """The environment's sections, and its laws."""

    FIELDS = {"planet": "planet", "uniform field": "uniform", "gravitation": "gravitation"}

    def __init__(self, sandbox):
        super().__init__()
        self.sandbox = sandbox
        self.axes = 2
        self.line_note = caption(
            "A line has no environment: fields, gravitation and collisions act in a plane or in "
            "space (A2.17). Start a plane or space with New."
        )
        self._build_fields()
        self._build_choices()
        self._build_laws()
        content = QWidget()
        self._layout = layout = QVBoxLayout(content)
        layout.setContentsMargins(6, 6, 6, 8)
        layout.setSpacing(2)
        layout.addWidget(self.third_law)  # pushes between two bodies act on a line too
        layout.addWidget(self.line_note)
        self.sections = [self.planet, self.uniform, self.gravitation, self.space, self.collisions,
                         self.stepping, self.laws_section]  # fmt: skip
        for section in self.sections:
            layout.addWidget(section)
        layout.addStretch(1)
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.addWidget(UpAndDown(content))
        self._shown_fields = None
        self.controls = {}  # a field's name: its FieldControls

    def _build_fields(self):
        """The planet, the uniform field and gravitation between bodies."""
        self.planet = Section("Planet")
        self.planet_choice = _choices(PLANETS, "The planet the scene stands on (A5.27)")
        self.planet.add(self.planet_choice)
        self.planet_note = caption(PLANET_NOTES[False])
        self.planet.add(self.planet_note)
        self.uniform = Section("Uniform field", expanded=False)
        row, self._third_g, self.uniform_components = components_row("g", "acceleration")
        for line, text in zip(self.uniform_components, ("0", "-9.8", "0")):
            line.setText(text)
        self.uniform_button = QPushButton("Set")
        self.uniform_button.setToolTip("Set the uniform field g to these components")
        typed = QHBoxLayout()
        typed.addWidget(row, 1)
        typed.addWidget(self.uniform_button)
        self.uniform.add(caption("An idealisation: one g everywhere, typed by hand (A2.14)."))
        self.uniform.add(typed)
        self.gravitation = Section("Gravitation between bodies", expanded=False)
        self.gravitation_box = QCheckBox("The bodies with a mass pull one another")
        self.gravitation_box.setToolTip(
            "F = G m₁ m₂ / r² along the line between each pair (A5.8): a field of the environment, "
            "turned on or off at any moment (A5.15)"
        )
        self.gravitation.add(self.gravitation_box)
        self.gravitation.add(
            caption("No closed form follows a body it pulls; the system's momentum and energy "
                    "are checked instead (A5.9).")  # fmt: skip
        )
        self.planet_choice.activated.connect(
            lambda index: self.sandbox.set_planet(self.planet_choice.itemData(index))
        )
        self.uniform_button.clicked.connect(self._set_uniform)
        for line in self.uniform_components:
            line.returnPressed.connect(self._set_uniform)
        self.gravitation_box.clicked.connect(self.sandbox.set_gravitation)

    def _build_choices(self):
        """The third law, space, collisions and the integrator, each chosen before a run."""
        self.third_law = Section("Third law", expanded=False)
        self.third_law_box = QCheckBox("A push between two bodies acts on both")
        self.third_law_box.clicked.connect(self.sandbox.set_third_law)
        self.third_law.add(self.third_law_box)
        self.third_law.add(
            caption(
                "Newton's third law for the pushes set between two bodies (A2.18): equal and "
                "opposite. Off, each push acts on its first body alone, and the pair's momentum "
                "changes (A2.19)."
            )
        )
        self.space = Section("Metric of space", expanded=False)
        self.metric_choice = _choices(
            METRIC_CHOICES, "The metric of space, chosen before a run (A5.14)"
        )
        self.space.add(QLabel("Distance is measured by"))
        self.space.add(self.metric_choice)
        self.collisions = Section("Collisions and contacts", expanded=False)
        self.collisions_choice = _choices(
            COLLISION_CHOICES, "How bodies meet, chosen before a run (A4.8, A7.13)"
        )
        self.collisions_note = caption()
        self.restitution = RestitutionControls(self.sandbox)
        self.collisions.add(self.collisions_choice)
        self.collisions.add(self.collisions_note)
        self.collisions.add(self.restitution)
        self.stepping = Section("Integrator", expanded=False)
        self.integrator_choice = _choices(INTEGRATORS, "The integrator bodies with a mass follow")
        self.integrator_note = caption()
        self.stepping.add(self.integrator_choice)
        self.stepping.add(self.integrator_note)
        self.metric_choice.activated.connect(
            lambda index: self.sandbox.set_metric(self.metric_choice.itemData(index))
        )
        self.collisions_choice.activated.connect(
            lambda index: self.sandbox.set_collisions(self.collisions_choice.itemData(index))
        )
        self.integrator_choice.activated.connect(
            lambda index: self.sandbox.set_integrator(self.integrator_choice.itemData(index))
        )

    def _build_laws(self):
        """The laws the environment promises, what the run does, and the warnings asked for."""
        self.laws_section = Section("Laws", expanded=False)
        self.laws = table(["law, and what the environment promises", "kept", "verdict"])
        self.laws.setWordWrap(True)  # the reasons are sentences: they wrap in their column
        self.laws.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        self.laws.horizontalHeader().setStretchLastSection(False)
        self._law_rows = []
        self.since = caption()
        self.watch = {}
        watching = QHBoxLayout()
        for law in ("energy", "momentum", "angular momentum"):
            box = QCheckBox(law)
            box.setToolTip(
                f"Pop up a warning when a setting does not promise {law}, or a step breaks it "
                "(A5.22); kept for every scene"
            )
            box.toggled.connect(lambda checked, n=law: self.sandbox.set_law_check(n, checked))
            self.watch[law] = box
            watching.addWidget(box)
        watching.addStretch(1)
        self.laws_section.add(QLabel("Warn me when it is not kept:"))
        self.laws_section.add(watching)
        self.laws_section.add(self.since)
        self.laws_section.add(self.laws)

    def add_section(self, section):
        """A later tier's section, placed before the Laws; the window shows and reads it."""
        self._layout.insertWidget(self._layout.indexOf(self.laws_section), section)
        self.sections.insert(self.sections.index(self.laws_section), section)
        return section

    def _set_uniform(self):
        texts = [line.text() for line in self.uniform_components[: self.axes]]
        self.sandbox.set_uniform_field(texts)

    # --- reading the scene ------------------------------------------------------------

    def refresh(self, snapshot, at_start):
        env, flat = snapshot["environment"], snapshot["axes"] > 1
        self.axes = snapshot["axes"]
        self.line_note.setVisible(not flat)
        for section in self.sections:
            section.setEnabled(flat)
        for widget in self._third_g:
            widget.setVisible(snapshot["axes"] == 3)
        fields = {found["name"]: found for found in env["fields"]}
        bodies = [(b["id"], b["name"], b["color"]) for b in snapshot["objects"] if "mass" in b]
        shape = sorted(fields), bodies
        if shape != self._shown_fields:  # rebuilt only when the fields or the bodies change
            self._shown_fields = shape
            self._rebuild(fields, bodies)
        for name, controls in self.controls.items():
            controls.refresh(fields[name])
        self._show_fields(fields, snapshot)
        self._show_choices(env, snapshot, at_start)
        self._show_laws(snapshot)

    def _rebuild(self, fields, bodies):
        """Each present field's controls, in its section."""
        for controls in self.controls.values():
            controls.deleteLater()
        self.controls = {}
        for name, attribute in self.FIELDS.items():
            if name in fields:
                controls = FieldControls(self.sandbox, name, bodies, switch=name != "gravitation")
                getattr(self, attribute).add(controls)
                self.controls[name] = controls

    def _show_fields(self, fields, snapshot):
        planet = fields.get("planet")
        key = planet["planet"] if planet else None
        self.planet_choice.setCurrentIndex(self.planet_choice.findData(key))
        if planet:
            state = "" if planet["on"] else ", off"
            g = figure_text(planet["g"], 6, ranges=False)
            self.planet.set_summary(f"the {key.capitalize()}, {g} at the ground{state}")
        else:
            self.planet.set_summary("none")
        self.planet_note.setText(PLANET_NOTES[bool(planet)])
        uniform = fields.get("uniform field")
        if uniform:
            for line, part in zip(self.uniform_components, uniform["g"]["components"]):
                if not line.hasFocus():
                    line.setText(f"{part['value']:g}")
        state = "none" if not uniform else f"g = {figure_text(uniform['g'], 6, ranges=False)}"
        self.uniform.set_summary(state + ("" if not uniform or uniform["on"] else ", off"))
        pulled = fields.get("gravitation")
        self.gravitation_box.setChecked(snapshot["gravitation"])
        members = len(pulled["member_ids"]) if pulled else 0
        self.gravitation.set_summary(
            f"on, acting on {members} {'body' if members == 1 else 'bodies'}"
            if snapshot["gravitation"]
            else "off"
        )

    def _show_choices(self, env, snapshot, at_start):
        self.third_law_box.setChecked(snapshot["third_law"])
        self.third_law_box.setEnabled(at_start)
        self.third_law_box.setToolTip(
            "Equal and opposite pushes between two bodies, chosen before a run (A2.19)"
            if at_start
            else BEFORE_A_RUN
        )
        self.third_law.set_summary(
            "kept" if snapshot["third_law"] else "off: each push on its first body alone"
        )
        for combo, data, section in (
            (self.metric_choice, env["metric"], self.space),
            (self.collisions_choice, snapshot["collision_kind"], self.collisions),
            (self.integrator_choice, snapshot["integrator"], self.stepping),
        ):
            combo.setCurrentIndex(combo.findData(data))
            combo.setEnabled(at_start)
            if not at_start:
                combo.setToolTip(BEFORE_A_RUN)
            section.set_summary(combo.currentText().split(":")[0])
        self.integrator_note.setText(INTEGRATOR_NOTES[snapshot["integrator"]])
        kind = snapshot["collision_kind"]
        self.collisions_note.setText(COLLISION_NOTES[kind])
        self.restitution.setVisible(kind == "contact")
        if kind == "contact":
            self.restitution.refresh(snapshot, at_start)
            e = restitution_text(snapshot["restitution"])
            self.collisions.set_summary(f"contact points, e = {e}")

    def _show_laws(self, snapshot):
        since = snapshot["system"] and snapshot["system"].get("since")
        reason = snapshot["system"] and snapshot["system"].get("since_reason")
        self.since.setText(
            "Checked from the start of the run."
            if not reason
            else f"Checked from t = {figure_text(since)}, when {reason}."
        )
        for law, box in self.watch.items():
            box.blockSignals(True)
            box.setChecked(law in snapshot["law_checks"])
            box.blockSignals(False)
        found = snapshot["laws"]
        self.laws.setRowCount(len(found))
        self._law_rows, verdicts = [], []
        for row, law in enumerate(found):
            kept = {True: "yes", False: "no", None: "undecided"}[law["kept"]]
            if law.get("broken_at"):
                kept = f"no, from t = {figure_text(law['broken_at'])}"
            untrusted = law.get("untrusted")
            if untrusted:  # A5.6, A5.32: the verdict reads ranges whose estimate's check rose
                since = f" from t = {figure_text(untrusted['at'])}" if untrusted["at"] else ""
                kept = f"{kept}; ranges untrusted{since} ({', '.join(untrusted['ids'])})"
            promised = "yes" if law["expected"] else "no"
            self._law_rows.append([law["law"], promised, law["reason"], kept, law["verdict"]])
            said = "promised" if law["expected"] else "not promised"
            texts = [f"{law['law']}: {said}, {law['reason']}", kept, law["verdict"]]
            set_row(self.laws, row, texts)
            colour = VERDICT_COLOUR.get(law["verdict"])
            if colour:
                self.laws.item(row, 2).setForeground(QColor(colour))
            verdicts.append(f"{law['law']} {law['verdict'].split(',')[0]}")
        self.laws.resizeRowsToContents()
        fit_rows(self.laws)
        broken = [law["law"] for law in found if law["verdict"] == "BROKEN"]
        if broken:
            self.laws_section.set_summary(f"BROKEN: {', '.join(broken)}", VERDICT_COLOURS[False])
        else:
            untrusted = any(law.get("untrusted") for law in found)  # A5.6, A5.32
            verdicts += ["ranges untrusted"] if untrusted else []
            self.laws_section.set_summary(" · ".join(verdicts) or "no body with a mass")

    def law_rows(self):
        """The laws as shown, as text: [law, promised, why, kept, verdict]."""
        return [list(row) for row in self._law_rows]
