"""The Charges page (Tier 11a): each charge's forces, and a charge turning in a field B.

A row for each charge in its body's colour: its charge, electric and magnetic force, the magnetic
force's power (which agrees with zero, A11.6), v / c with the flag where the Newtonian model fails
(A11.14) and any what-if (A11.18). A charge alone in one uniform B gets its exact circle beside
Boris's step (A11.12). Numbers: readings.charge_rows and readings.cyclotron.
"""

from PySide6.QtGui import QColor
from PySide6.QtWidgets import QVBoxLayout, QWidget

from simulation import readings
from viz.formatting import figure_text
from viz.icons import dot
from viz.paper import BAD
from viz.widgets import caption, set_row, table

CHARGE_HEADINGS = ["charge", "q", "electric force", "magnetic force", "magnetic power",
                   "v / c", "Newtonian model", "what ifs"]  # fmt: skip
CYCLOTRON_HEADINGS = ["a charge alone in one uniform B", "value ± range"]


def figured(value):
    """A reading as the simulation's figure: a quantity or a vector of them; a number as it is."""
    return value if isinstance(value, (int, float)) or value is None else readings.figure(value)


class ChargePanel(QWidget):
    """The charges of a scene, a row each, and a lone charge's cyclotron circle."""

    def __init__(self):
        super().__init__()
        self.heading = caption("")
        self.charges = table(CHARGE_HEADINGS)
        self.cyclotron = table(CYCLOTRON_HEADINGS)
        layout = QVBoxLayout(self)
        layout.addWidget(self.heading)
        layout.addWidget(self.charges, 2)
        layout.addWidget(self.cyclotron, 1)

    def refresh(self, scene, snapshot):
        colours = {body["id"]: body["color"] for body in snapshot["objects"]}
        rows = readings.charge_rows(scene)
        self.heading.setText(
            f"{len(rows)} charge{'s' if len(rows) != 1 else ''}. A magnetic force is always "
            "across the velocity, so its power agrees with zero. The lines of E and the "
            "equipotentials are drawn over the view; the Show menu switches them."
        )
        self.charges.setRowCount(len(rows))
        for k, row in enumerate(rows):
            zero = "agrees with zero ✓" if row["power agrees with zero"] else "does not agree ✗"
            power = f"{figure_text(figured(row['magnetic power']), 4)}, {zero}"
            bound = figure_text(figured(row["newtonian bound"]), 3)
            item = set_row(
                self.charges, k,
                [row["name"], figure_text(figured(row["charge"]), 4),
                 figure_text(figured(row["electric force"]), 4),
                 figure_text(figured(row["magnetic force"]), 4), power,
                 figure_text(figured(row["beta"]), 4),
                 row["flag"] or f"holds: 1 - 1/γ = {bound}",
                 ", ".join(map(str, row["what if"])) or "none"],
            )  # fmt: skip
            item.setIcon(dot(colours.get(row["id"], "#888888")))
            if not row["power agrees with zero"]:
                self.charges.item(k, 4).setForeground(QColor(BAD))
            if row["flag"]:
                self.charges.item(k, 6).setForeground(QColor(BAD))
        facts = []
        for row in rows:
            found = readings.cyclotron(scene, row["id"])
            if found:
                facts = [
                    ("radius m v / (q B), the exact circle", found["radius"]),
                    ("period 2π m / (q B)", found["period"]),
                    ("angular frequency q B / m", found["angular frequency"]),
                    ("ω dt, the angle a step turns", found["omega dt"]),
                    (
                        "Boris's radius, as a multiple of the exact one",
                        found["boris radius factor"],
                    ),
                    ("Boris's phase lag, rad a turn", found["boris phase lag a turn"]),
                    ("the Newtonian phase error, rad a turn", found["newtonian phase a turn"]),
                ]
                break
        self.cyclotron.setVisible(bool(facts))
        self.cyclotron.setRowCount(len(facts))
        for k, (label, value) in enumerate(facts):
            set_row(self.cyclotron, k, [label, figure_text(figured(value), 6)])
