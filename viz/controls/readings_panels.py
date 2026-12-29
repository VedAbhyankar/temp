"""The readings drawn as tables: every body now, the motion of one body seen from another,
every collision so far, and every contact so far (Tier 7).

The Bodies table shows the values a person first wants (position, velocity, acceleration,
whether the body agrees with its calculator, and for a body with a mass its mass and the net
force on it). Two switches unfold the rest: "± ranges" writes every value with its error range,
and "All columns" adds the calculator's columns, the vectors' lengths and the momentum. A cell's
tooltip always holds the value with its range.
"""

from PySide6.QtWidgets import QComboBox, QHBoxLayout, QLabel, QToolButton, QVBoxLayout, QWidget

from viz.controls.restitution_controls import restitution_text
from viz.chrome.formatting import component_figure, component_names, figure_text
from viz.chrome.icons import dot, dots
from viz.chrome.widgets import caption, rows, set_headings, set_row, table

LENGTH_NAMES = {"x": "length |x|", "v": "speed |v|", "a": "length |a|"}
KEPT = {True: "kept", False: "CHANGED", None: "undecided"}
COLLIDE = {
    None: "bodies pass through",
    "elastic": "elastic collisions",
    "stick": "colliding bodies stick",
    "contact": "shapes meet at contact points",
}  # how the scene's bodies meet, in the scene's line


def system_text(system):
    """The bodies with a mass as one system, in a line or two.

    Their total momentum and mechanical energy now, each beside its start and whether it is
    kept within its range; where the ranges cannot decide the energy, the run's own nominal
    energy beside its start.
    """
    if system is None:
        return ""
    momentum = (
        f"The system ({system['bodies']} {'body' if system['bodies'] == 1 else 'bodies'} with a "
        f"mass): momentum "
        f"{figure_text(system['momentum'], 7)}, at the start "
        f"{figure_text(system['momentum_start'], 7)}: {KEPT[system['momentum_kept']]}."
    )
    if system["mechanical"] is not None and system["mechanical_start"] is not None:
        energy = (
            f" Mechanical energy {figure_text(system['mechanical'], 9)}, at the start "
            f"{figure_text(system['mechanical_start'], 9)}: {KEPT[system['energy_kept']]}."
        )
    else:
        energy = (
            " Mechanical energy: the ranges are too wide to decide it; the run's own, "
            f"{figure_text(system['mechanical_nominal'], 9)}, began at "
            f"{figure_text(system['mechanical_nominal_start'], 9)}."
        )
    return momentum + energy


def _switch(text, tooltip):
    button = QToolButton()
    button.setText(text)
    button.setToolTip(tooltip)
    button.setCheckable(True)
    return button


class ReadingsPanel(QWidget):
    """Every body now: the simulation's values beside the calculator's, and whether they agree.

    In two or three axes each vector is read component by component and its length beside it.
    A body pulled by the others' gravitation (Tier 5) has no calculator: its calculator columns
    read "none" and its agreement "-". Above the table, the scene in a line and the bodies with a
    mass as one system (readings.system).
    """

    HEADINGS = ["Body", "x", "v", "a", "calculator x", "calculator v", "agrees"]
    FIRST = {"Body", "x", "v", "a", "position", "velocity", "acceleration", "agrees", "mass",
             "net force"}  # fmt: skip  # the columns shown before All columns is chosen

    def __init__(self):
        super().__init__()
        self.clock = caption(wrap=False)
        self.system = caption()
        self.ranges = _switch("± ranges", "Write every value with its error range")
        self.everything = _switch(
            "All columns", "Add the calculator's columns, the lengths, the net force's size "
            "and the momentum"
        )  # fmt: skip
        self.table = table(self.HEADINGS)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 6, 8, 8)
        layout.addWidget(self.clock)
        layout.addWidget(self.system)
        layout.addWidget(self.table, 1)
        self.ranges.toggled.connect(lambda _: self._redraw())
        self.everything.toggled.connect(lambda _: self._redraw())
        self._snapshot = None

    @classmethod
    def headings(cls, axes, masses=False):
        """The columns for a scene of `axes` axes.

        On a line, HEADINGS; in two or three axes, the vectors named by their components, then
        their lengths; with `masses`, then each body's mass, the net force on it and its momentum.
        """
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

    def set_ranges(self, on):
        """Write every value with its error range, or the values alone."""
        self.ranges.setChecked(bool(on))

    def set_all_columns(self, on):
        self.everything.setChecked(bool(on))

    def refresh(self, snapshot):
        self._snapshot = snapshot
        self._redraw()

    def _redraw(self):
        snapshot = self._snapshot
        if snapshot is None:
            return
        axes, bodies = snapshot["axes"], snapshot["objects"]
        masses = any("mass" in body for body in bodies)
        self.clock.setText(self._scene_line(snapshot, masses))
        self.system.setText(system_text(snapshot["system"]))
        self.system.setVisible(snapshot["system"] is not None)
        headings = self.headings(axes, masses)
        set_headings(self.table, headings)
        for column, heading in enumerate(headings):
            first = heading.split(" (")[0] in self.FIRST
            self.table.setColumnHidden(column, not (first or self.everything.isChecked()))
        self.table.setRowCount(len(bodies))
        for row, body in enumerate(bodies):
            full = self._texts(body, axes, masses, True)
            shown = full if self.ranges.isChecked() else self._texts(body, axes, masses, False)
            set_row(self.table, row, shown)
            for column, text in enumerate(full):
                self.table.item(row, column).setToolTip(text)
            self.table.item(row, 0).setIcon(dot(body["color"]))

    @staticmethod
    def _scene_line(snapshot, masses):
        """The scene in a line: the clock, the step, the stop, the field and how it steps."""
        parts = [
            f"t = {figure_text(snapshot['time'], 9)}",
            f"step = {figure_text(snapshot['step_size'])}",
            f"stop: {snapshot['stop']}",
        ]
        if snapshot["axes"] > 1 and (masses or snapshot["gravity"] is not None):
            gravity = snapshot["gravity"]
            parts.append(
                "field g: none" if gravity is None else f"field g = {figure_text(gravity)}"
            )
        if snapshot["axes"] > 1 and masses:
            parts += [snapshot["integrator"], COLLIDE[snapshot["collision_kind"]]]
            if snapshot["gravitation"]:
                parts.append("gravitation between bodies")
        return "    ".join(parts)

    @staticmethod
    def _texts(body, axes, masses, ranges):
        """A body's row, each value with its range or without."""

        def text(figure):
            return figure_text(figure, 9, ranges=ranges)

        texts = [body["name"]] + [text(body[key]) for key in ("x", "v", "a")]
        for key in ("calculator_x", "calculator_v"):
            texts.append(text(body[key]) if body[key] is not None else "none: no closed form")
        texts.append({True: "yes", False: "NO", None: "-"}[body["agrees"]])
        if axes > 1:
            texts += [text(body[key]["magnitude"]) for key in ("x", "v", "a")]
        if masses and "mass" in body:
            net = body["net_force"]
            texts += [text(body["mass"]), text(net), text(net["magnitude"])]
            texts.append(text(body["momentum"]))
        elif masses:
            texts += ["-", "-", "-", "-"]
        return texts

    def rows(self):
        return rows(self.table)


class RelativePanel(QWidget):
    """The motion of one body seen from another, now.

    The velocity of one minus the velocity of the other, and the same of their positions (the
    Galilean addition of velocities, Tier 1's), with the speed and the distance between them.
    The simulation reads it out; the panel picks the two bodies. A line, Tier 0's, has none.
    """

    HEADINGS = ["quantity", "value ± range"]

    def __init__(self, sandbox):
        super().__init__()
        self.sandbox = sandbox
        self.of = QComboBox()
        self.seen_from = QComboBox()
        self.note = caption()
        self.table = table(self.HEADINGS)
        top = QHBoxLayout()
        top.addWidget(QLabel("The motion of"))
        top.addWidget(self.of, 1)
        top.addWidget(QLabel("seen from"))
        top.addWidget(self.seen_from, 1)
        top.addStretch(1)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 6, 8, 8)
        layout.addLayout(top)
        layout.addWidget(self.note)
        layout.addWidget(self.table, 1)
        self.of.activated.connect(lambda _: self.sandbox.refresh())
        self.seen_from.activated.connect(lambda _: self.sandbox.refresh())

    def set_bodies(self, bodies, selected):
        """Offer every body; keep the two chosen while they remain, else follow the selected
        body, seen from the first other one."""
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
                combo.addItem(dot(body["color"]), body["name"], body["id"])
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
        found = []
        for key, stem, length in (("velocity", "v", "speed"), ("position", "x", "distance")):
            for axis, name in enumerate(component_names(stem, axes)):
                found.append(
                    (f"relative {name}", figure_text(component_figure(seen[key], axis), 12))
                )
            found.append((length, figure_text(seen[length], 12)))
        self.table.setRowCount(len(found))
        for row, texts in enumerate(found):
            set_row(self.table, row, list(texts))

    def rows(self):
        return rows(self.table)


class CollisionsPanel(QWidget):
    """Every collision so far (Tier 4), as readings.collision_rows reads them.

    When, which two bodies, how, their velocities before and after, the pair's momentum and
    kinetic energy before and after, and whether each was kept. Momentum is kept in every
    collision; kinetic energy in an elastic one, and lost in one where the bodies stick.
    """

    HEADINGS = [
        "t", "bodies", "kind", "velocities before", "velocities after",
        "momentum before", "momentum after", "kinetic before", "kinetic after",
        "momentum kept", "kinetic energy kept",
    ]  # fmt: skip
    HOW = {
        None: "Bodies pass through one another: choose how they collide in Environment, "
        "Collisions.",
        "elastic": "Bodies with a radius collide elastically: momentum and kinetic energy are "
        "both kept.",
        "stick": "Bodies with a radius stick when they collide: momentum is kept, and kinetic "
        "energy is lost.",
        "contact": "Shapes meet at contact points (Tier 7): the Contacts page lists each contact.",
    }

    def __init__(self):
        super().__init__()
        self.heading = caption()
        self.table = table(self.HEADINGS)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 6, 8, 8)
        layout.addWidget(self.heading)
        layout.addWidget(self.table, 1)

    def refresh(self, snapshot):
        found = snapshot["collisions"]
        colours = {body["id"]: body["color"] for body in snapshot["objects"]}
        count = f"{len(found)} collision{'s' if len(found) != 1 else ''} so far."
        self.heading.setText(f"{self.HOW[snapshot['collision_kind']]} {count}")
        self.table.setRowCount(len(found))
        yes = {True: "yes", False: "no"}
        for row, each in enumerate(found):
            texts = [
                figure_text(each["time"], 7),
                " and ".join(each["bodies"]),
                each["kind"],
                "; ".join(figure_text(v, 5) for v in each["velocities_before"]),
                "; ".join(figure_text(v, 5) for v in each["velocities_after"]),
                figure_text(each["momentum_before"], 7),
                figure_text(each["momentum_after"], 7),
                figure_text(each["kinetic_before"], 7),
                figure_text(each["kinetic_after"], 7),
                yes[each["momentum_kept"]],
                yes[each["energy_kept"]],
            ]
            set_row(self.table, row, texts)
            self.table.item(row, 1).setIcon(dots(colours.get(i, "#ffffff") for i in each["ids"]))

    def rows(self):
        return rows(self.table)


class ContactsPanel(QWidget):
    """Every contact so far (Tier 7), island by island, as readings.contact_rows reads them.

    When, which bodies, each point's place, normal and impulse, whether the contact's ranges
    are proven, and each law it had to keep and kept (A7.17).
    """

    HEADINGS = [
        "t", "bodies", "points", "normals", "impulses", "proven", "momentum",
        "angular momentum", "kinetic energy",
    ]  # fmt: skip

    def __init__(self):
        super().__init__()
        self.heading = caption()
        self.table = table(self.HEADINGS)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 6, 8, 8)
        layout.addWidget(self.heading)
        layout.addWidget(self.table, 1)

    @staticmethod
    def _law(row, law):
        before, after = row["before"][law], row["after"][law]
        verdict = "kept" if row["kept"][law] else "changed"
        must = ", as it must" if row["expected"][law] else ""
        return f"{figure_text(before, 6)} to {figure_text(after, 6)}: {verdict}{must}"

    def refresh(self, found, snapshot):
        """Show readings.contact_rows' rows, under the scene's restitution and each pair's."""
        pairs = "".join(
            f" {' and '.join(pair['bodies'])} meet with e = {figure_text(pair['e'], 4)}."
            for pair in snapshot["pair_restitutions"]
        )
        count = f"{len(found)} contact{'s' if len(found) != 1 else ''} so far"
        self.heading.setText(
            f"Shapes meet at contact points with e = {restitution_text(snapshot['restitution'])} "
            f"unless a pair has its own.{pairs} {count}; each is solved after its step and "
            "checked against the laws it must keep."
        )
        colours = {body["id"]: body["color"] for body in snapshot["objects"]}
        shown = getattr(self, "_shown", [])
        kept = len(shown)  # the rows already written stay: a contact, once read, does not change
        if kept > len(found) or (kept and (found[0] is not shown[0] or found[kept - 1] is not shown[-1])):
            kept = 0
        self._shown = list(found)
        self.table.setRowCount(len(found))
        for row, each in enumerate(found[kept:], start=kept):
            points = each["points"]
            proven = "proven" if each["proven"] else "estimated: " + "; ".join(each["reasons"])
            texts = [
                figure_text(each["time"], 7),
                " and ".join(each["bodies"]),
                "; ".join(figure_text(point["position"], 5) for point in points),
                "; ".join(figure_text(point["normal"], 4) for point in points),
                "; ".join(figure_text(point["impulse"], 6) for point in points),
                proven,
                self._law(each, "momentum"),
                self._law(each, "angular momentum"),
                self._law(each, "energy"),
            ]
            set_row(self.table, row, texts)
            self.table.item(row, 1).setIcon(dots(colours.get(i, "#ffffff") for i in each["ids"]))

    def rows(self):
        return rows(self.table)
