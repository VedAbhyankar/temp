"""The Environment panel: the scene's space and its fields, each with a panel of
its own, and the conservation laws set against what the run does (A5.14-A5.16).

**Space** chooses the metric before a run: Euclidean, manhattan or chebyshev,
every distance a field or a collision measures being measured by it.

**Each field** has a group of its own: on or off, at any moment, or at a
moment typed ahead, as a scheduled force is; its formulation, the force given
as the cause or derived as the gradient of a potential; and the bodies
registered to it, a box each, ticked for a member. A uniform field also shows
its g. Fields are added from the buttons below the groups and taken away from
their own group.

**Laws** gives energy, momentum and angular momentum: whether the environment
promises each and why, whether the run has kept it, and the verdict. A promised
law that the run breaks is flagged BROKEN, in red: the simulation and the
environment disagree. The laws are checked over the present stretch: from the
start, or from the moment the environment last changed or a body was set by
hand, which the line above the table names (A5.16).

Every number and verdict is the simulation's (readings.environment and
readings.laws); the panel computes nothing, and every control is one of the
Scene's own calls, made through the window.
"""

from PySide6.QtGui import QColor
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)

from viz.formatting import figure_text
from viz.panels import BENT_COLOUR, VERDICT_COLOURS, _rows, _set_row, _table

METRIC_CHOICES = (
    ("euclidean", "Euclidean: the square root of the sum of the squares"),
    ("manhattan", "Manhattan (taxicab): the sum of the components' sizes"),
    ("chebyshev", "Chebyshev: the largest component's size"),
)
FORMULATION_CHOICES = (
    ("potential", "a potential: the force is the negative gradient of its energy"),
    ("force", "a force: the force is the cause, given as a law"),
)
VERDICT_COLOUR = {"kept": VERDICT_COLOURS[True], "BROKEN": VERDICT_COLOURS[False]}


class EnvironmentPanel(QWidget):
    """The scene's space, a group per field, and the laws."""

    def __init__(self, sandbox):
        super().__init__()
        self.sandbox = sandbox
        self.metric = QComboBox()
        for name, text in METRIC_CHOICES:
            self.metric.addItem(text, name)
        self.metric.setToolTip("The metric of space, chosen before a run (A5.14)")
        self.metric.activated.connect(
            lambda index: self.sandbox.set_metric(self.metric.itemData(index))
        )
        space = QGroupBox("Space")
        row = QVBoxLayout(space)
        row.addWidget(QLabel("Distance is measured by"))
        row.addWidget(self.metric)
        self.fields_box = QWidget()
        self.fields_layout = QVBoxLayout(self.fields_box)
        self.fields_layout.setContentsMargins(0, 0, 0, 0)
        self.add_uniform = QPushButton("Stand on the Earth (its real pull)")
        self.add_gravitation = QPushButton("Add gravitation between bodies")
        self.add_uniform.clicked.connect(self.sandbox.add_uniform_field)
        self.add_gravitation.clicked.connect(lambda: self.sandbox.set_gravitation(True))
        adding = QHBoxLayout()
        adding.addWidget(self.add_uniform)
        adding.addWidget(self.add_gravitation)
        self.laws = _table(["law", "promised", "why", "kept", "verdict"])
        self.since = QLabel()
        self.since.setWordWrap(True)
        self.watch = {}
        watching = QHBoxLayout()
        watching.addWidget(QLabel("Warn me when it is not kept:"))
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
        self.laws.setMinimumHeight(120)
        content = QWidget()
        layout = QVBoxLayout(content)
        layout.addWidget(space)
        layout.addWidget(QLabel("<b>Fields</b>: each acts on the bodies ticked in it"))
        layout.addWidget(self.fields_box)
        layout.addLayout(adding)
        layout.addWidget(
            QLabel("<b>Laws</b>: what the environment promises, and what the run does")
        )
        layout.addLayout(watching)
        layout.addWidget(self.since)
        layout.addWidget(self.laws, 1)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setWidget(content)
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.addWidget(scroll)
        self._shown_fields = None
        self._groups = {}

    def refresh(self, snapshot, at_start):
        env = snapshot["environment"]
        flat = snapshot["axes"] > 1
        self.setEnabled(flat)
        self.metric.setCurrentIndex(self.metric.findData(env["metric"]))
        self.metric.setEnabled(at_start)
        bodies = [(b["id"], b["name"]) for b in snapshot["objects"] if "mass" in b]
        shape = [(f["name"], f["kind"]) for f in env["fields"]], bodies
        if shape != self._shown_fields:  # rebuilt only when the fields or the bodies change
            self._shown_fields = shape
            self._rebuild(env["fields"], bodies)
        for field in env["fields"]:
            group = self._groups.get(field["name"])
            if group is None:
                continue
            group["on"].blockSignals(True)
            group["on"].setChecked(field["on"])
            group["on"].blockSignals(False)
            group["formulation"].setCurrentIndex(
                group["formulation"].findData(field["formulation"])
            )
            for object_id, box in group["members"].items():
                box.blockSignals(True)
                box.setChecked(object_id in field["member_ids"])
                box.blockSignals(False)
            if "planet" in field:
                group["g"].setText(
                    f"The {field['planet'].capitalize()}, its centre below the origin: "
                    f"g = {figure_text(field['g'])} at the ground, falling as 1/r²"
                )
            elif "g" in field:
                group["g"].setText(f"g = {figure_text(field['g'])}, the same everywhere")
            group["schedule"].setText(schedule_text(field["schedule"]))
        kinds = {f["kind"] for f in env["fields"]}
        self.add_uniform.setVisible("planet's pull" not in kinds)
        self.add_gravitation.setVisible("gravitation" not in kinds)
        since = snapshot["system"] and snapshot["system"].get("since")
        reason = snapshot["system"] and snapshot["system"].get("since_reason")
        self.since.setText(
            "Checked from the start of the run"
            if not reason
            else f"Checked from t = {figure_text(since)}, when {reason}"
        )
        for law, box in self.watch.items():
            box.blockSignals(True)
            box.setChecked(law in snapshot["law_checks"])
            box.blockSignals(False)
        rows = snapshot["laws"]
        self.laws.setRowCount(len(rows))
        for row, law in enumerate(rows):
            kept = {True: "yes", False: "no", None: "undecided"}[law["kept"]]
            if law.get("broken_at"):
                kept = f"no, from t = {figure_text(law['broken_at'])}"
            texts = [
                law["law"],
                "yes" if law["expected"] else "no",
                law["reason"],
                kept,
                law["verdict"],
            ]
            _set_row(self.laws, row, texts)
            colour = VERDICT_COLOUR.get(law["verdict"])
            if colour:
                self.laws.item(row, 4).setForeground(QColor(colour))
            if law.get("bent"):  # A0.41: withdrawn by a bend of the scene's universe
                self.laws.item(row, 2).setForeground(QColor(BENT_COLOUR))

    def _rebuild(self, fields, bodies):
        while self.fields_layout.count():
            item = self.fields_layout.takeAt(0)
            if item.widget() is not None:
                item.widget().deleteLater()
        self._groups = {}
        for field in fields:
            name = field["name"]
            group = QGroupBox(field["kind"].capitalize())
            layout = QVBoxLayout(group)
            on = QCheckBox("on")
            on.setToolTip("Turn the field on or off, at any moment (A5.15)")
            on.toggled.connect(lambda checked, n=name: self.sandbox.set_field_on(n, checked))
            formulation = QComboBox()
            for key, text in FORMULATION_CHOICES:
                formulation.addItem(text, key)
            formulation.activated.connect(
                lambda index, n=name, box=formulation: self.sandbox.set_formulation(
                    n, box.itemData(index)
                )
            )
            remove = QPushButton("Remove")
            remove.clicked.connect(lambda _=False, n=name: self.sandbox.remove_field(n))
            top = QHBoxLayout()
            top.addWidget(on)
            top.addWidget(formulation, 1)
            top.addWidget(remove)
            layout.addLayout(top)
            entry = {"on": on, "formulation": formulation, "members": {}}
            if field["kind"] in ("uniform field", "planet's pull"):
                entry["g"] = QLabel()
                layout.addWidget(entry["g"])
            members = QHBoxLayout()
            members.addWidget(QLabel("acts on"))
            for object_id, label in bodies:
                box = QCheckBox(label)
                box.toggled.connect(
                    lambda checked, n=name, i=object_id: self.sandbox.set_member(n, i, checked)
                )
                entry["members"][object_id] = box
                members.addWidget(box)
            members.addStretch(1)
            layout.addLayout(members)
            when, turn, schedule = QLineEdit(), QComboBox(), QPushButton("Schedule")
            when.setPlaceholderText("a moment, s")
            when.setMaximumWidth(90)
            turn.addItem("turn off", False)
            turn.addItem("turn on", True)
            schedule.clicked.connect(
                lambda _=False, n=name, w=when, t=turn: self.sandbox.schedule_field(
                    n, w.text(), t.currentData()
                )
            )
            timed = QHBoxLayout()
            timed.addWidget(QLabel("at t ="))
            timed.addWidget(when)
            timed.addWidget(turn)
            timed.addWidget(schedule)
            timed.addStretch(1)
            layout.addLayout(timed)
            entry["schedule"] = QLabel()
            entry["when"], entry["turn"] = when, turn
            layout.addWidget(entry["schedule"])
            self._groups[name] = entry
            self.fields_layout.addWidget(group)

    def law_rows(self):
        """The Laws table, as text: [law, promised, why, kept, verdict]."""
        return _rows(self.laws)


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
