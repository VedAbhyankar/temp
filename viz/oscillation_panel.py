"""The Springs page (Tier 9): the tension along a chain of springs, each spring, each string.

A bar for each spring shows its tension, stretched above the line and compressed below, so a wave
or a fall is the bars moving. The table gives each spring's ends, stiffness, rest length, length,
stretch, tension and stored energy with ranges (A9.1, A9.2); a string gets its Courant number,
energy (A9.19), slopes (A9.11) and first fifteen sine modes. Numbers: readings.springs and strings.
"""

from PySide6.QtWidgets import QHBoxLayout, QVBoxLayout, QWidget

from viz.formatting import figure_text, number
from viz.plots import BarPlot
from viz.widgets import caption, fit_rows, set_row, table

SPRING_HEADINGS = ["spring", "joins", "stiffness k", "rest length", "length", "stretch",
                   "tension", "stored energy", "k from"]  # fmt: skip
STRING_HEADINGS = ["string", "steps", "Courant number", "energy", "largest slope",
                   "slopes small (A9.11)", "gap from d'Alembert"]  # fmt: skip


class OscillationPanel(QWidget):
    """Every spring and string of the scene, drawn and tabulated."""

    def __init__(self):
        super().__init__()
        self.heading = caption("")
        self.tensions = BarPlot("tension in each spring (N), along the chain")
        self.tensions.setMinimumHeight(120)
        self.springs = table(SPRING_HEADINGS)
        self.modes = BarPlot("the string's first sine modes")
        self.modes.setMinimumHeight(110)
        self.strings = table(STRING_HEADINGS)
        left = QVBoxLayout()
        left.addWidget(self.tensions, 1)
        left.addWidget(self.modes, 1)
        right = QVBoxLayout()
        right.addWidget(self.springs, 3)
        right.addWidget(self.strings, 1)
        columns = QHBoxLayout()
        columns.addLayout(left, 2)
        columns.addLayout(right, 3)
        layout = QVBoxLayout(self)
        layout.addWidget(self.heading)
        layout.addLayout(columns, 1)

    def refresh(self, springs, strings, snapshot):
        """springs: readings.springs; strings: readings.strings; snapshot: for the names."""
        names = {body["id"]: body["name"] for body in snapshot["objects"]}
        said = []
        if springs:
            said.append(
                f"{len(springs)} spring{'s' if len(springs) != 1 else ''}. A bar above the line is a "
                "spring stretched, pulling its ends together; below, one compressed, pushing them "
                "apart. Each spring's number carries its range."
            )
        if strings:
            said.append(
                f"{len(strings)} string{'s' if len(strings) != 1 else ''}. Each bar is a sine mode "
                "of the string, in metres; a pluck at a node silences its harmonics."
            )
        self.heading.setText(" ".join(said))
        self.tensions.show_values(
            [row["tension"]["value"] for row in springs],
            [f"{row['name']}, stretch {figure_text(row['stretch'], 4)}" for row in springs],
            note="" if springs else "No springs in this scene.",
        )
        self.tensions.setVisible(bool(springs))  # a string alone has none to draw
        self.springs.setVisible(bool(springs))
        self.springs.setRowCount(len(springs))
        for k, row in enumerate(springs):
            ends = " to ".join(
                names.get(each, "the wall") if each else "the wall"
                for each in (row["first"], row["second"])
            )
            set_row(
                self.springs, k,
                [row["name"], ends, figure_text(row["stiffness"], 6), figure_text(row["rest_length"], 6),
                 figure_text(row["length"], 6), figure_text(row["stretch"], 4),
                 figure_text(row["tension"], 4), figure_text(row["energy"], 4), row["provenance"]],
            )  # fmt: skip
        self.strings.setRowCount(len(strings))
        for k, row in enumerate(strings):
            gap = row["gap_from_dalembert"]
            set_row(
                self.strings, k,
                [row["name"], str(row["steps"]), number(row["courant"], 4),
                 f"{number(row['energy'], 5)} J", number(row["largest_slope"], 4),
                 "yes" if row["small_slopes"] else "no",
                 "no closed form" if gap is None else f"{number(gap, 3)} m"],
            )  # fmt: skip
        fit_rows(self.strings, 3, 1)
        first = strings[0] if strings else None
        self.modes.show_values(
            [] if first is None else first["modes"],
            [] if first is None else [f"mode {k + 1}" for k in range(len(first["modes"]))],
            note="" if first else "No string in this scene.",
        )
        self.modes.setVisible(first is not None)
        self.strings.setVisible(first is not None)
