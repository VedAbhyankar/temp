"""The Energy panel (Tier 3): the selected body's energy now and the work done
on it, as the simulation reads them out, each with its error range.

On the left, its kinetic, potential and mechanical energy now
(readings.energy; potential energy is zero at the scene's origin, S3.1, and
there is none without a field). On the right, the work-energy theorem, force
by force (readings.work_done): the work each named force and the weight have
done since the account began, at the start or when its velocity was last set
by hand (S3.4), their total, the change in its kinetic energy, and whether
the two agree within their ranges; and beneath, the power of each force now,
F . v (readings.power), the rate it is doing work.

A body without a mass has no energy: its acceleration is given, not caused.
Energy is a diagnostic (T3.5, S3.2): the panel only reads it."""

from PySide6.QtWidgets import QHBoxLayout, QLabel, QVBoxLayout, QWidget

from viz.formatting import body_label, figure_text
from viz.panels import VERDICT_COLOURS, _rows, _set_row, _table

NO_MASS = "has no mass, and so no energy: its acceleration is given, not caused by forces."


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

    def refresh(self, body, account, rates=None):
        """body: the selected body's snapshot record, or None; account:
        readings.work_done for it, None for a body without a mass; rates:
        readings.power for it."""
        if body is None or "mass" not in body or account is None:
            self.heading.setText(
                "No body is selected." if body is None else f"{body['name']} {NO_MASS}"
            )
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
