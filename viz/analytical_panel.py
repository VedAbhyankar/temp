"""The Systems page (Tier 10): phase portrait, coordinates, energy H, symmetries and twins.

The portrait is the chosen system's path in (q, p) over the contours of its Hamiltonian, with its
clouds as rings (A10.19). Tabs give each coordinate with Richardson's estimate of its error
(A10.10), H against its start (A10.7), and each symmetry of L as promised, evidence or broken
(A10.6, A10.18); twins part on a logarithmic axis (A10.20). Numbers: readings.lagrangian_systems,
symmetries, twins, clouds and phase.
"""

from PySide6.QtGui import QColor
from PySide6.QtWidgets import QComboBox, QHBoxLayout, QTabWidget, QVBoxLayout, QWidget

from simulation import readings
from viz.formatting import number
from viz.plots import LinePlot, PhasePlot
from viz.paper import BAD
from viz.widgets import caption, set_row, table

COORDINATE_HEADINGS = ["system", "coordinate q", "q", "velocity", "momentum p",
                      "Richardson's estimate of q's error (A10.10)"]  # fmt: skip
SYSTEM_HEADINGS = ["system", "kind", "method", "H", "H less its start (A10.7)", "symplectic"]
SYMMETRY_HEADINGS = ["system", "symmetry", "verdict", "quantity at the start", "now", "kept"]


class AnalyticalPanel(QWidget):
    """The systems of a scene, a phase portrait of one, and its symmetries."""

    def __init__(self):
        super().__init__()
        self.heading = caption("")
        self.system = QComboBox()
        self.system.setToolTip("The system whose phase portrait is drawn")
        self.system.currentIndexChanged.connect(lambda _: self._redraw())
        self.coordinate = QComboBox()
        self.coordinate.setToolTip("The coordinate q whose momentum p is the vertical axis")
        self.coordinate.currentIndexChanged.connect(lambda _: self._redraw())
        self.portrait = PhasePlot()
        self.twins = LinePlot(
            "twins parting: separation from the original, against time (s)", log=True
        )
        self.coordinates = table(COORDINATE_HEADINGS)
        self.systems = table(SYSTEM_HEADINGS)
        self.symmetries = table(SYMMETRY_HEADINGS)
        self.tables = QTabWidget()
        self.tables.addTab(self.coordinates, "Coordinates")
        self.tables.addTab(self.systems, "Energy H")
        self.tables.addTab(self.symmetries, "Symmetries")
        self._scene, self._rows = None, []
        chooser = QHBoxLayout()
        chooser.addWidget(caption("system", wrap=False))
        chooser.addWidget(self.system)
        chooser.addWidget(caption("coordinate", wrap=False))
        chooser.addWidget(self.coordinate)
        chooser.addStretch(1)
        left = QVBoxLayout()
        left.addLayout(chooser)
        left.addWidget(self.portrait, 1)
        right = QVBoxLayout()
        right.addWidget(self.tables, 3)
        right.addWidget(self.twins, 2)
        columns = QHBoxLayout()
        columns.addLayout(left, 2)
        columns.addLayout(right, 3)
        layout = QVBoxLayout(self)
        layout.addWidget(self.heading)
        layout.addLayout(columns, 1)

    def refresh(self, scene, rows):
        """rows: readings.lagrangian_systems(scene)."""
        self._scene, self._rows = scene, rows
        names = [row["name"] for row in rows]
        if [self.system.itemText(k) for k in range(self.system.count())] != names:
            self.system.blockSignals(True)
            self.system.clear()
            self.system.addItems(names)
            self.system.blockSignals(False)
        self.heading.setText(
            f"{len(rows)} system{'s' if len(rows) != 1 else ''} in generalized coordinates. "
            "A path in (q, p) that stays on one contour of H keeps its energy; a ring of starting "
            "states keeps its area under a symplectic step (Liouville)."
        )
        flat = [(row, c) for row in rows for c in row["coordinates"]]
        self.coordinates.setRowCount(len(flat))
        for k, (row, c) in enumerate(flat):
            estimate = (
                "none: a twin's is its original's"
                if c["q_estimate"] is None
                else number(c["q_estimate"], 3)
            )
            set_row(
                self.coordinates, k,
                [row["name"], c["name"], number(c["q"], 8), number(c["q_dot"], 6),
                 number(c["p"], 6), estimate],
            )  # fmt: skip
        self.systems.setRowCount(len(rows))
        for k, row in enumerate(rows):
            symplectic = {None: "not asked", True: "kept", False: "broken"}[row["symplectic"]]
            what = " (a what-if)" if row["what_if"] else ""
            twin = f", twin of {row['twin_of']}" if row["twin_of"] else ""
            set_row(
                self.systems, k,
                [row["name"], row["kind"] + twin + what, row["method"],
                 number(row["hamiltonian"], 10), f"{row['hamiltonian_drift']:.3g}", symplectic],
            )  # fmt: skip
        found = readings.symmetries(scene)
        self.symmetries.setRowCount(len(found))
        for k, row in enumerate(found):
            set_row(
                self.symmetries, k,
                [row["system"], row["symmetry"], row["verdict"], number(row["start"], 8),
                 number(row["now"], 8),
                 "a promise broken" if row["broken_promise"] else "yes" if row["kept"] else "no"],
            )  # fmt: skip
            if row["broken_promise"]:  # only a promise broken is a failure (A10.18)
                self.symmetries.item(k, 5).setForeground(QColor(BAD))
        self._redraw()
        parting = readings.twins(scene)
        self.twins.setVisible(bool(parting))
        self.twins.show_series([(row["twin"], row["history"]) for row in parting])

    def _redraw(self):
        """The phase portrait of the chosen system and coordinate."""
        row = next((r for r in self._rows if r["name"] == self.system.currentText()), None)
        if row is None or self._scene is None:
            self.portrait.show_phase(None, "", "No system in this scene.")
            return
        coordinates = [c["name"] for c in row["coordinates"]]
        if [self.coordinate.itemText(k) for k in range(self.coordinate.count())] != coordinates:
            self.coordinate.blockSignals(True)
            self.coordinate.clear()
            self.coordinate.addItems(coordinates)
            self.coordinate.blockSignals(False)
        which = max(self.coordinate.currentIndex(), 0)
        phase = readings.phase(self._scene, row["name"], which)
        note = "Step the run: the path is drawn from its record." if len(phase["path"]) < 2 else ""
        self.portrait.show_phase(phase, coordinates[which], note)
