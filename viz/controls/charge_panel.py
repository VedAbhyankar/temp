"""The Charges page: each charged body's charge, forces and speed over c as
simulation.readings.charge_page reads them, the controls that change them (a body's charge,
Coulomb's push and the magnetism between moving charges), and the layers drawn over the view
(lines of E, equipotentials, lines of B), traced by simulation.readings.charge_drawing and
handed to the overlay (viz.charge_overlay).

The drawing is traced again when the scene's charges, bodies or sources have moved, at most
every REDRAW seconds or twice as long as the last tracing took, and always at a pause: a
tracing is drawing (A11.16), and a person dragging a charge sees the lines follow it.
"""

import time

from PySide6.QtCore import QTimer
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QSpinBox,
    QVBoxLayout,
    QWidget,
)

from simulation.epistemic import inputs
from simulation.observables import readings
from viz.chrome.formatting import figure_text
from viz.chrome.widgets import caption, rows, set_headings, set_row, table

HEADINGS = ["body", "charge", "electric force", "magnetic force", "magnetic power", "v / c",
            "flag"]  # fmt: skip
LAYERS = (
    ("E lines", "Lines of E", "Lines of the electric field from the charges and sources"),
    ("equipotentials", "Equipotentials", "Curves of one potential, evenly spaced in phi"),
    ("B lines", "Lines of B", "Lines of the magnetic field in space; B across a flat scene "
     "as dots (toward you) and crosses (away)"),
)  # fmt: skip
REDRAW = 0.5  # seconds between tracings, at least


class ChargePanel(QWidget):
    """The charged bodies of the scene, a row each, with the controls for them and the layers."""

    def __init__(self, on_charge, on_electrostatics, on_between, on_add, on_remove, on_drawing):
        super().__init__()
        self._scene, self._snapshot = None, None
        self._on_drawing = on_drawing
        self._key, self._last, self._cost = None, 0.0, 0.0
        self.heading = caption("No charge or source in the scene.")
        self.layers = {}
        layer_row = QHBoxLayout()
        for key, text, tip in LAYERS:
            box = QCheckBox(text)
            box.setToolTip(tip)
            box.setChecked(True)
            box.toggled.connect(self._options_changed)
            self.layers[key] = box
            layer_row.addWidget(box)
        self.half = QLineEdit("auto")
        self.half.setMaximumWidth(80)
        self.half.setToolTip("Half the width of the box drawn, in metres, or auto")
        self.half.editingFinished.connect(self._options_changed)
        self.lines = QSpinBox()
        self.lines.setRange(2, 24)
        self.lines.setValue(12)
        self.lines.setToolTip("Lines drawn from each source (fewer in space)")
        self.lines.valueChanged.connect(self._options_changed)
        redraw = QPushButton("Redraw")
        redraw.setToolTip("Trace the lines again now")
        redraw.clicked.connect(lambda: self._options_changed(force=True))
        for widget in (QLabel("half-width m"), self.half, QLabel("lines"), self.lines, redraw):
            layer_row.addWidget(widget)
        layer_row.addStretch(1)
        self.body = QComboBox()
        self.body.setToolTip("The body whose charge is set")
        self.amount = QLineEdit()
        self.amount.setPlaceholderText("charge in C, blank for none")
        self.amount.setMaximumWidth(180)
        self.set_charge_button = QPushButton("Set charge")
        self.set_charge_button.clicked.connect(
            lambda: on_charge(self.body.currentText(), self.amount.text())
        )
        self.push = QCheckBox("Charges push one another (Coulomb)")
        self.push.setToolTip("A11.3: bodies with charge push by Coulomb's law")
        self.push.toggled.connect(lambda on: on_electrostatics(on))
        self.between = QCheckBox("Moving charges act on one another by B")
        self.between.setToolTip("A11.13: each moving charge's slow-speed field acts on the others")
        self.between.toggled.connect(lambda on: on_between(on))
        edit_row = QHBoxLayout()
        for widget in (self.body, self.amount, self.set_charge_button, self.push, self.between):
            edit_row.addWidget(widget)
        edit_row.addStretch(1)
        self.kind = QComboBox()
        self.kind.addItems(list(inputs.SOURCE_ARGUMENTS))
        self.kind.setToolTip("The kind of source to add (A11.15)")
        self.kind.currentTextChanged.connect(self._kind_changed)
        self.source_name = QLineEdit()
        self.source_name.setPlaceholderText("name")
        self.source_name.setMaximumWidth(110)
        self.numbers = QLineEdit()
        self.numbers.setToolTip("The source's numbers in SI units, in a row")
        self.add_button = QPushButton("Add source")
        self.add_button.clicked.connect(
            lambda: on_add(self.kind.currentText(), self.source_name.text(), self.numbers.text())
        )
        self.victim = QComboBox()
        self.victim.setToolTip("The source to take away")
        self.remove_button = QPushButton("Remove source")
        self.remove_button.clicked.connect(lambda: on_remove(self.victim.currentText()))
        source_row = QHBoxLayout()
        for widget in (self.kind, self.source_name, self.numbers, self.add_button, self.victim,
                       self.remove_button):  # fmt: skip
            source_row.addWidget(widget)
        self.table = table(HEADINGS)
        self.sources = caption("")
        self.what_ifs = caption("")
        layout = QVBoxLayout(self)
        layout.addWidget(self.heading)
        layout.addLayout(layer_row)
        layout.addLayout(edit_row)
        layout.addLayout(source_row)
        layout.addWidget(self.sources)
        layout.addWidget(self.what_ifs)
        layout.addWidget(self.table, 1)

    def rows(self):
        """The table's text, row by row."""
        return rows(self.table)

    def chosen(self):
        """The layers switched on."""
        return tuple(key for key, box in self.layers.items() if box.isChecked())

    def refresh(self, scene, snapshot):
        """Read the page from the scene, and trace the drawing again if it has moved."""
        self._scene, self._snapshot = scene, snapshot
        page = readings.charge_page(scene)
        count = len(page["charges"])
        self.heading.setText(
            f"{count} charged {'body' if count == 1 else 'bodies'} and {len(page['sources'])} "
            f"source{'s' if len(page['sources']) != 1 else ''} of fields. Every field is that of "
            "the sources where they are now (A11.8)."
        )
        names = [row["name"] for row in page["charges"]]
        if [self.body.itemText(k) for k in range(self.body.count())] != names + [
            body["name"] for body in snapshot["objects"] if body["name"] not in names
        ]:
            self.body.clear()
            self.body.addItems(names + [b["name"] for b in snapshot["objects"]
                                        if b["name"] not in names])  # fmt: skip
        for box, state in ((self.push, scene.electrostatics),
                           (self.between, scene.magnetism_between_charges)):  # fmt: skip
            if box.isChecked() != state:
                box.blockSignals(True)
                box.setChecked(state)
                box.blockSignals(False)
        sources = [row["name"] for row in page["sources"]]
        if [self.victim.itemText(k) for k in range(self.victim.count())] != sources:
            self.victim.clear()
            self.victim.addItems(sources)
        self._kind_changed(self.kind.currentText())
        self.sources.setText(
            "Sources: " + (", ".join(f"{s['name']} ({s['kind']})" for s in page["sources"])
                           or "none") + "."  # fmt: skip
        )
        self.what_ifs.setText("Bent laws in force: " + "; ".join(page["what ifs"]) + "."
                              if page["what ifs"] else "")  # fmt: skip
        set_headings(self.table, HEADINGS)
        self.table.setRowCount(len(page["charges"]))
        for row, found in enumerate(page["charges"]):
            set_row(self.table, row, _cells(found),
                    "The magnetic power agrees with zero: a magnetic force does no work (A11.6)")  # fmt: skip
        self._draw_if_moved()

    def _kind_changed(self, kind):
        """Name the numbers a source of this kind takes in the scene's axes."""
        axes = self._snapshot["axes"] if self._snapshot else 2
        arguments = inputs.source_arguments(kind, axes) if kind else None
        self.numbers.setPlaceholderText(
            arguments or f"a {kind} needs three axes (A11.7)" if kind else ""
        )

    def _signature(self):
        """(where the bodies are, what else changes the drawing): a move is throttled, an edit
        of the charges, the sources or the layers is drawn at once."""
        snapshot = self._snapshot
        places = tuple(
            part["value"]
            for body in snapshot["objects"]
            for part in (body["x"]["components"] if "components" in body["x"] else [body["x"]])
        )
        # A Quantity is never compared with == (A0.9), so a charge enters the key as its
        # numbers; its dimension is always the coulomb (A11.1), so the numbers say it all
        edits = (tuple(self._scene.sources()), tuple(self._scene.charges()),
                 tuple((q.value, q.radius) for q in self._scene.charges().values()),
                 self.chosen(), self.half.text(), self.lines.value(), tuple(self._scene.what_ifs()))  # fmt: skip
        return places, edits

    def _options_changed(self, *_, force=False):
        if self._scene is not None:
            self._draw_if_moved(force=force)

    def _draw_if_moved(self, force=False):
        key = self._signature()
        if key == self._key and not force:
            return
        wait = max(REDRAW, 2.0 * self._cost) - (time.monotonic() - self._last)
        moved_only = self._key is not None and key[1] == self._key[1]
        if wait > 0.0 and not force and moved_only and not self._snapshot["stopped"]:
            QTimer.singleShot(int(wait * 1000) + 1, self._retrace)
            return
        self._trace(key)

    def _retrace(self):
        if self._scene is not None and self._signature() != self._key:
            self._trace(self._signature())

    def _trace(self, key):
        began = time.monotonic()
        try:
            half = float(self.half.text()) if self.half.text().strip() != "auto" else None
        except ValueError:
            half = None
        drawing = readings.charge_drawing(
            self._scene, layers=self.chosen(), half=half, lines=self.lines.value()
        )
        self._on_drawing(drawing)
        self._key, self._last = key, time.monotonic()
        self._cost = self._last - began


def _cells(found):
    return [
        found["name"],
        figure_text(found["charge"], 6),
        figure_text(found["electric force"], 6),
        figure_text(found["magnetic force"], 6),
        figure_text(found["magnetic power"], 3)
        + ("" if found["power agrees with zero"] else "  NOT ZERO"),
        figure_text(found["beta"], 4, ranges=False),
        found["flag"],
    ]
