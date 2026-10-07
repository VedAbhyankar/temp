"""The Energy panel (Tier 3): the selected body's energy now and the work done
on it, as the simulation reads them out, each with its error range.

On the left, its kinetic, potential and mechanical energy now
(readings.energy; potential energy is zero at the scene's origin, A3.8, and
there is none without a field). On the right, the work-energy theorem, force
by force (readings.work_done): the work each named force and the weight have
done since the account began, at the start or when its velocity was last set
by hand (A3.11), their total, the change in its kinetic energy, and whether
the two agree within their ranges; and beneath, the power of each force now,
F . v (readings.power), the rate it is doing work.

Under gravitation between bodies (Tier 5), springs (Tier 9) or charges (Tier 11a) the
potential energy belongs to the pair, and the panel reads the bodies with a mass as one system
(show_system): their kinetic, potential and mechanical energy now beside the
energy they started with, the run's own nominal energy, and the system's
momentum; the selected body's kinetic energy and momentum; and the power of
its named forces.

A body without a mass has no energy: its acceleration is given.
Energy is a diagnostic (A3.5, A3.9): the panel only reads it."""

from PySide6.QtWidgets import QHBoxLayout, QLabel, QVBoxLayout, QWidget

from viz.formatting import body_label, figure_text
from viz.panels import VERDICT_COLOURS, _rows, _set_row, _table

NO_ACCOUNT = "is pulled by a force that depends on where the bodies are: the work it does is not counted stretch by stretch."
WHY = {  # what holds for each interaction that ties the bodies' energies together
    "gravitation": "pulling one another. A pull's potential energy, −G m₁ m₂ / r, belongs to the pair",
    "springs": "joined by springs. A spring's potential energy belongs to the pair it joins",
    "charges": "charged, pushing and pulling one another. A pair of charges' potential energy, "
    "k q₁ q₂ / r, belongs to the pair",
    None: "moved by forces that depend on where they are. That force's potential energy belongs "
    "to the bodies together",
}
NO_MASS = "has no mass, and so no energy: its acceleration is given, and no force causes it."


class EnergyPanel(QWidget):
    """The selected body's energies now, and the work account since it began."""

    def __init__(self):
        super().__init__()
        self.heading = QLabel("Select a body with a mass.")
        self.heading.setWordWrap(True)
        self.energies = _table(["energy now", "value ± range"])
        self.work = _table(["work done on it", "value ± range"])
        self.power = _table(["power now, F · v", "value ± range"])
        self.verdict = QLabel()
        self.verdict.setWordWrap(True)
        left = QVBoxLayout()
        left.addWidget(self.energies, 1)
        left.addWidget(self.power, 1)
        right = QVBoxLayout()
        right.addWidget(self.work, 1)
        right.addWidget(self.verdict)
        columns = QHBoxLayout()
        columns.addLayout(left, 2)
        columns.addLayout(right, 3)
        layout = QVBoxLayout(self)
        layout.addWidget(self.heading)
        layout.addLayout(columns, 1)

    def show_system(self, system, body, rates=None, interactions=("gravitation",)):
        """system: readings.system; body: the selected body's snapshot record, or
        None; rates: readings.power for it; interactions: readings' "interactions", what ties the
        bodies' energies together: their pulls (Tier 5), springs (Tier 9, A9.18), charges
        (Tier 11a, A11.3)."""
        if system is None:
            self.refresh(None, None)
            return
        parts = [WHY[name] for name in interactions]
        why = " and ".join(parts) if parts else WHY[None]
        self.heading.setText(
            f"<b>The system</b>: {system['bodies']} bodies with a mass, {why}, so energy is read "
            "for the system as a whole."
        )
        undecided = "too wide to decide: see the run's own"
        rows = [
            ("kinetic K", figure_text(system["kinetic"], 10) if system["kinetic"] else undecided),
            ("potential U", undecided if system["mechanical"] is None
             else "none" if system["potential"] is None
             else figure_text(system["potential"], 10)),
            ("mechanical E = K + U", figure_text(system["mechanical"], 10)
             if system["mechanical"] else undecided),
            ("E at the start", figure_text(system["mechanical_start"], 10)
             if system["mechanical_start"] else undecided),
            ("the run's own E (nominal)", figure_text(system["mechanical_nominal"], 10)),
            ("the run's own E at the start", figure_text(system["mechanical_nominal_start"], 10)),
        ]  # fmt: skip
        if system.get("heat") is not None:  # A9.18: what dashpots, drag and drives did
            rows += [("heat made", figure_text(system["heat"], 10)),
                     ("work of the drives", figure_text(system["drive_work"], 10))]  # fmt: skip
        self._fill(self.energies, rows)
        account = [("momentum of the system", figure_text(system["momentum"], 10)),
                   ("at the start", figure_text(system["momentum_start"], 10))]  # fmt: skip
        if body is not None and "mass" in body:
            account += [
                (f"{body['name']}: kinetic energy", figure_text(body["energy"]["kinetic"], 10)),
                (f"{body['name']}: momentum", figure_text(body["momentum"], 10)),
            ]
        self._fill(self.work, account)
        self._fill(
            self.power,
            [(f"of {name}", figure_text(rate, 10)) for name, rate in (rates or {}).items()
             if name not in ("weight", "net")],
        )  # fmt: skip
        kept = system["energy_kept"]
        if system.get("ledger_kept") is not None:  # A9.18: E + heat - work against E at the start
            kept = system["ledger_kept"]
        if kept is None:
            text, colour = "The energy is undecided: the ranges are too wide to say.", None
        elif kept:
            text, colour = "E now agrees with E at the start, within their ranges ✓", True
        else:
            text, colour = "E now and E at the start do not overlap ✗", False
        self.verdict.setText(text)
        self.verdict.setStyleSheet(f"color: {VERDICT_COLOURS[colour]};")

    def refresh(self, body, account, rates=None):
        """body: the selected body's snapshot record, or None; account:
        readings.work_done for it, None for a body without a mass; rates:
        readings.power for it."""
        if body is None or "mass" not in body or account is None:
            if body is None:
                text = "No body is selected."
            elif "mass" in body:
                text = f"{body['name']} {NO_ACCOUNT}"
            else:
                text = f"{body['name']} {NO_MASS}"
            self.heading.setText(text)
            for table in (self.energies, self.work, self.power):
                table.setRowCount(0)
            self.verdict.setText("")
            return
        since = figure_text(account["since"], 8)
        self.heading.setText(
            f"<b>{body_label(body)}</b>: its energy now, and the work done on it since "
            f"t = {since}"
        )
        energy = body["energy"]
        potential = energy["potential"]
        self._fill(
            self.energies,
            [
                ("kinetic K", figure_text(energy["kinetic"], 10)),
                (
                    "potential U",
                    "none (no field)" if potential is None else figure_text(potential, 10),
                ),
                ("mechanical E = K + U", figure_text(energy["mechanical"], 10)),
            ],
        )
        weight = account["by_weight"]
        self._fill(
            self.work,
            [(f"by {name}", figure_text(done, 10)) for name, done in account["by_force"].items()]
            + [
                ("by its weight", "none (no field)" if weight is None else figure_text(weight, 10)),
                ("total work W", figure_text(account["total"], 10)),
                ("change in kinetic energy ΔK", figure_text(account["kinetic_change"], 10)),
            ],
        )
        names = {"weight": "of its weight", "net": "of the net force"}
        self._fill(
            self.power,
            [
                (names.get(name, f"of {name}"), figure_text(rate, 10))
                for name, rate in (rates or {}).items()
            ],
        )
        agrees = account["agrees"]
        self.verdict.setText(
            f"W = ΔK  ✓ agrees within their ranges, since t = {since}"
            if agrees
            else f"W ≠ ΔK  ✗ their ranges do not overlap, since t = {since}"
        )
        self.verdict.setStyleSheet(f"color: {VERDICT_COLOURS[bool(agrees)]};")

    @staticmethod
    def _fill(table, rows):
        table.setRowCount(len(rows))
        for row, texts in enumerate(rows):
            _set_row(table, row, list(texts))

    def energy_rows(self):
        """The energies now, as text: [energy, value ± range]."""
        return _rows(self.energies)

    def power_rows(self):
        """The power of each force now, as text: [force, value ± range]."""
        return _rows(self.power)

    def work_rows(self):
        """The work account, as text: [work, value ± range]."""
        return _rows(self.work)
