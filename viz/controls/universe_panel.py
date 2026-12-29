"""The Universe panel: the assumptions a scene may bend, each with its control (A0.43).

Each bendable assumption has a group of its own: our universe's rule; the parameter that
bends it, typed or chosen, with its allowed range in the tooltip; and this universe's rule,
in purple while it is bent. A bend chosen before a run is greyed out once the run has
begun. Every row is the simulation's (readings.universe), and every control is one of the
Scene's own calls, bend and unbend, made through the window; the panel computes nothing.
"""

from PySide6.QtGui import QColor
from PySide6.QtWidgets import (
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

from viz.chrome.widgets import BENT_COLOUR


def _by_tier(row):
    """A row's place in the panel: its tier's number, then its letter (11a before 11b)."""
    tier = str(row["tier"])
    digits = "".join(c for c in tier if c.isdigit())
    return int(digits or 0), tier[len(digits):]


class UniversePanel(QWidget):
    """A group per bendable assumption: our rule, its control, this universe's rule."""

    def __init__(self, sandbox):
        super().__init__()
        self.sandbox = sandbox
        self.groups = {}
        self.box = QWidget()
        self.layout_ = QVBoxLayout(self.box)
        intro = QLabel(
            "Alternate universes. Bend an assumption, and the code that enforces it "
            "applies the bent rule; the Laws table says which law the bend gives up."
        )
        intro.setWordWrap(True)
        self.layout_.addWidget(intro)
        self.layout_.addStretch(1)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setWidget(self.box)
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.addWidget(scroll)

    def _group(self, row):
        """The group of one bendable assumption, made once."""
        group = QGroupBox(f"{row['id']}  {row['title']} (Tier {row['tier']})")
        group.setToolTip(row["meaning"])
        layout = QVBoxLayout(group)
        ours = QLabel(f"Ours: {row['ours']}.")
        ours.setWordWrap(True)
        layout.addWidget(ours)
        line = QHBoxLayout()
        line.addWidget(QLabel(row["parameter"].capitalize() + ":"))
        if row["kind"] in ("choice", "switch"):
            control = QComboBox()
            for choice in row["choices"] or ["on", "off"]:
                control.addItem(choice, choice)
            control.activated.connect(
                lambda index, i=row["id"], c=control: self.sandbox.bend(i, c.itemData(index))
            )
        else:
            control = QLineEdit()
            control.editingFinished.connect(lambda i=row["id"], c=control: self._typed(i, c.text()))
        control.setToolTip(f"{row['parameter'].capitalize()}: {row['allowed']}; chosen "
                           f"{row['when']}")  # fmt: skip
        line.addWidget(control, 1)
        restore = QPushButton("Ours")
        restore.setToolTip(f"Give {row['id']} our universe's rule again: {row['ours_value']}")
        restore.clicked.connect(lambda _=False, i=row["id"]: self.sandbox.unbend(i))
        line.addWidget(restore)
        layout.addLayout(line)
        here = QLabel()
        here.setWordWrap(True)
        layout.addWidget(here)
        self.layout_.insertWidget(self.layout_.count() - 1, group)
        return {"group": group, "control": control, "here": here, "restore": restore,
                "row": row}  # fmt: skip

    def _typed(self, assumption_id, text):
        found = self.groups[assumption_id]
        if text.strip() and text != found["row"]["value"]:
            self.sandbox.bend(assumption_id, text)

    def refresh(self, rows, at_start):
        """Show every bendable assumption as the scene's universe has it, by tier: Tier 1's
        metric of distances and norm of lengths first."""
        for row in sorted(rows, key=_by_tier):
            found = self.groups.get(row["id"]) or self._group(row)
            self.groups[row["id"]] = found
            found["row"] = row
            control = found["control"]
            control.blockSignals(True)
            if isinstance(control, QComboBox):
                control.setCurrentIndex(control.findData(row["value"]))
            elif not control.hasFocus():
                control.setText(row["value"])
            control.blockSignals(False)
            free = at_start or row["when"] != "before a run"
            control.setEnabled(free)
            found["restore"].setEnabled(free and row["bent"])
            found["here"].setText(
                f"This universe: {row['rule']}." if row["bent"] else "This universe: ours."
            )
            colour = BENT_COLOUR if row["bent"] else "#000000"
            found["here"].setStyleSheet(f"color: {QColor(colour).name()};")

    def rows(self):
        """Each group as text: [title, value, this universe's rule]."""
        return [
            [found["group"].title(), found["row"]["value"], found["here"].text()]
            for found in self.groups.values()
        ]
