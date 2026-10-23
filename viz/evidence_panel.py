"""The Evidence panel: each theory's prediction beside what nature was measured to do.

The rows are readings.evidence(scene, preset): the theory, the measurement and its source, the
prediction, the measured value with its standard uncertainty σ and where σ comes from, the
separation in σ, the least separation the prediction's range allows, and the verdict. A figure
with no known σ decides nothing ("undecided"); beside an upper limit the separation is the
prediction's size over the limit, and the verdict "allowed" or "excluded". A verdict is
statistical (A0.40): a measurement proves no range. The conventions are in docs/guides/data.md.
"""

from PySide6.QtCore import Qt
from PySide6.QtGui import QColor
from PySide6.QtWidgets import QVBoxLayout, QWidget

from viz.formatting import figure_text, number, unit_symbol
from viz.widgets import VERDICT_COLOURS, caption, fit_rows, rows, set_row, table

HEADINGS = ["theory", "measured", "prediction", "measured value ± σ", "separation",
            "least separation", "verdict (statistical)"]  # fmt: skip
VERDICT_COLOUR = {
    "agrees": VERDICT_COLOURS[True],
    "allowed": VERDICT_COLOURS[True],
    "in tension": VERDICT_COLOURS[None],
    "undecided": VERDICT_COLOURS[None],
    "disagrees": VERDICT_COLOURS[False],
    "excluded": VERDICT_COLOURS[False],
}
BASES = {
    "stated": "",
    "probable": "σ from a probable error",
    "unknown": "σ unknown",
}  # where a sigma comes from, as the measured cell says it; "scatter about ..." is its own
ABOUT = (
    "Each theory's prediction, a proven range, beside a measurement and its standard "
    "uncertainty σ. The separation is |prediction − measured| / σ; the least separation is the "
    "smallest the prediction's range allows. Within 3σ the theory agrees, beyond 5σ it disagrees, "
    "between it is in tension; a figure with no known σ decides nothing. Beside an upper limit "
    "the separation is the prediction's size over the limit: within it the theory is allowed, "
    "beyond it excluded. A measurement proves no range, so each verdict is statistical (A0.40)."
)
NONE = (
    "This preset sets no measurement beside its theory. A preset's evidence gives the measured "
    "figures, each with its source (docs/guides/data.md)."
)


def sigmas(value, basis="stated"):
    """A separation: in standard uncertainties, "2.31σ"; beside an upper limit, the share of
    the limit, "0.42 of the limit"; "-" where nothing is known."""
    if value is None:
        return "-"
    if basis == "upper limit":
        return f"{number(value, 3)} of the limit"
    return f"{number(value, 3)}σ"


def measured_text(value, sigma, basis="stated"):
    """A measured value and its standard uncertainty in one unit, "9.81 ± 0.02 m/s^2", with
    where the sigma comes from when the source does not state it; "below 3e-5 m" for an upper
    limit."""
    unit = "" if value["unit"] == "1" else f" {unit_symbol(value['unit'])}"
    if basis == "upper limit":
        return f"below {number(value['value'], 9)}{unit}"
    if sigma is None:
        return f"{number(value['value'], 9)}{unit} (σ unknown)"
    said = BASES.get(basis, basis.replace("scatter about", "σ from the scatter about"))
    return f"{number(value['value'], 9)} ± {number(sigma['value'], 3)}{unit}" + (
        f" ({said})" if said else ""
    )


def source_text(row):
    """A row's source: the citation, then where in it the figure is printed."""
    return row["source"] + (f", {row['where']}" if row["where"] else "")


class EvidencePanel(QWidget):
    """The evidence rows as a table, their sources listed beneath it."""

    def __init__(self):
        super().__init__()
        self.note = caption(NONE)
        self.about = caption(ABOUT)
        self.table = table(HEADINGS)
        self.table.setWordWrap(True)
        self.sources = caption()
        self.sources.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 8, 10, 8)
        layout.setSpacing(6)
        layout.addWidget(self.note)
        layout.addWidget(self.table)
        layout.addWidget(self.sources)
        layout.addWidget(self.about)
        layout.addStretch(1)
        self._rows = []

    def refresh(self, found, reason=""):
        """Show readings.evidence's rows; none says the preset sets no measurement, or why
        none could be read."""
        self._rows = found
        for widget in (self.table, self.sources, self.about):
            widget.setVisible(bool(found))
        self.note.setVisible(not found)
        self.note.setText(reason or NONE)
        self.table.setRowCount(len(found))
        for index, row in enumerate(found):
            texts = [
                row["theory"],
                row["label"],
                figure_text(row["prediction"], 9),
                measured_text(row["measured"], row["sigma"], row.get("basis", "stated")),
                sigmas(row["separation"], row.get("basis", "stated")),
                sigmas(row["least"], row.get("basis", "stated")),
                row["verdict"],
            ]
            set_row(self.table, index, texts, f"Source: {source_text(row)}")
            self.table.item(index, 6).setForeground(QColor(VERDICT_COLOUR[row["verdict"]]))
        cited = list(dict.fromkeys(source_text(row) for row in found))
        self.sources.setText("Sources: " + " ".join(f"[{i + 1}] {c}." for i, c in enumerate(cited)))
        self.table.resizeRowsToContents()
        fit_rows(self.table)

    def verdicts(self):
        """The verdicts shown, in order."""
        return [row["verdict"] for row in self._rows]

    def rows(self):
        return rows(self.table)
