"""The Circuits page (Tier 11b): rings, coils and the induction's energy ledger.

A row for each ring or coil gives its current, EMF, flux and stored energy with ranges (A11.31);
the graphs draw current and EMF as the run goes on. The ledger sets the work of the pushes and the
sources against the heat and the field's gain, with the what-ifs (A11.32) and light's crossing over
the shortest time (A11.26). Numbers: readings.induction.
"""

from PySide6.QtWidgets import QHBoxLayout, QVBoxLayout, QWidget

from viz.formatting import figure_text
from viz.paper import BAD
from viz.plots import LinePlot
from viz.widgets import VERDICT_COLOURS, caption, set_row, table

RING_HEADINGS = ["ring or coil", "current", "EMF", "flux", "stored energy"]
LEDGER_HEADINGS = ["the induction's energy ledger", "value ± range"]
LONGEST = 3000  # samples kept for the graphs


class InductionPanel(QWidget):
    """Every ring and coil of the scene, their histories, and the ledger."""

    def __init__(self):
        super().__init__()
        self.heading = caption("")
        self.rings = table(RING_HEADINGS)
        self.ledger = table(LEDGER_HEADINGS)
        self.verdict = caption("")
        self.current = LinePlot("current (A) against time")
        self.emf = LinePlot("EMF (V) against time")
        for plot in (self.current, self.emf):
            plot.x_label = "time (s)"
        self.what_ifs = caption("")
        self._history, self._time = {}, 0.0
        graphs = QHBoxLayout()
        graphs.addWidget(self.current)
        graphs.addWidget(self.emf)
        left = QVBoxLayout()
        left.addWidget(self.rings, 1)
        left.addWidget(self.ledger, 2)
        columns = QHBoxLayout()
        columns.addLayout(left, 2)
        columns.addLayout(graphs, 3)
        layout = QVBoxLayout(self)
        layout.addWidget(self.heading)
        layout.addLayout(columns, 1)
        layout.addWidget(self.verdict)
        layout.addWidget(self.what_ifs)

    def refresh(self, found, now):
        """found: readings.induction; now: the scene's time in seconds."""
        if now < self._time:
            self._history = {}  # the run began again
        self._time = now
        rings = found["rings"]
        self.heading.setText(
            f"{len(rings)} ring or coil{'s' if len(rings) != 1 else ''}. The EMF round a ring is "
            "the rate its flux falls; its current follows the EMF over its resistance, a little "
            "late by its inductance."
        )
        self.rings.setRowCount(len(rings))
        for k, ring in enumerate(rings):
            set_row(
                self.rings, k,
                [ring["name"], figure_text(ring["current"], 5), figure_text(ring["emf"], 5),
                 figure_text(ring["flux"], 5), figure_text(ring["magnetic energy"], 5)],
            )  # fmt: skip
            samples = self._history.setdefault(ring["name"], [])
            if not samples or samples[-1][0] != now:
                samples.append((now, ring["current"]["value"], ring["emf"]["value"]))
                del samples[:-LONGEST]
        self.current.show_series(
            [(n, [(t, i) for t, i, _ in s]) for n, s in self._history.items()],
            note=(
                ""
                if len(next(iter(self._history.values()), [])) > 1
                else "Run: the graph is drawn as it goes."
            ),
        )
        self.emf.show_series(
            [(n, [(t, e) for t, _, e in s]) for n, s in self._history.items()],
            note=(
                ""
                if len(next(iter(self._history.values()), [])) > 1
                else "Run: the graph is drawn as it goes."
            ),
        )
        ledger = found["ledger"]
        entries = [("heat made in the wires", ledger["heat"]),
                   ("the field's gain", ledger["field gain"]),
                   ("work taken from the bodies by the pushes", ledger["work by pushes"]),
                   ("work given by the sources", ledger["work by sources"]),
                   ("gap: sources less pushes less heat less the field's gain", ledger["gap"])]  # fmt: skip
        self.ledger.setRowCount(len(entries))
        for k, (label, value) in enumerate(entries):
            set_row(self.ledger, k, [label, figure_text(value, 5)])
        kept = ledger["kept"]
        self.verdict.setText(
            "The ledger balances within its share ✓" if kept else "The ledger does not balance ✗"
        )
        self.verdict.setStyleSheet(f"color: {VERDICT_COLOURS[kept]};")
        words = list(found["what_ifs"])
        ratio = found["quasi_static"]
        if ratio is not None:
            share = figure_text(ratio["ratio"], 3)
            words.append(
                f"light's crossing over the shortest time, l / (c T) = {share}"
                + (
                    ", too large for the quasi-static law (A11.26)"
                    if ratio["flagged"]
                    else ", small (A11.26)"
                )
            )
        self.what_ifs.setText("; ".join(words) if words else "No what-if bent.")
        self.what_ifs.setStyleSheet(f"color: {BAD};" if found["what_ifs"] else "")
