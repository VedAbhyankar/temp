"""The Circuits panel: each ring's and coil's current and the terms of its loop law, the EMF
and the voltages across its resistance, its coil and its capacitor, its flux and its field's
energy, as simulation.readings.circuits reads them (A11.22, A11.28); above the table, the
energy account, the what ifs and the quasi-static ratio (A11.26, A11.31, A11.32).
"""

from PySide6.QtWidgets import (
    QAbstractItemView,
    QHeaderView,
    QLabel,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from simulation import readings

HEADINGS = ["circuit", "current", "EMF", "R I", "L dI/dt + M dI'/dt", "q/C", "flux", "field energy"]


def _text(value, unit=""):
    """A reading as the table shows it: value and range, or a dash where it has none."""
    if value is None:
        return "–"
    radius = f" ± {value.radius:.2g}" if value.radius else ""
    return f"{value.value:.6g}{radius} {unit}".rstrip()


def row_texts(row):
    """One circuit's cells, in the order of HEADINGS."""
    return [
        row["name"] + (" (lumped)" if row["lumped"] else ""),
        _text(row["current"], "A"),
        _text(row["emf"], "V"),
        _text(row["across R"], "V"),
        _text(row["across L"], "V"),
        _text(row["across C"], "V"),
        _text(row["flux"], "Wb"),
        _text(row["magnetic energy"], "J"),
    ]


def heading_text(found):
    """The account, the what ifs and the quasi-static ratio, in words."""
    ledger = found["ledger"]
    words = (
        f"Energy account: heat {_text(ledger['heat'], 'J')}, field gain "
        f"{_text(ledger['field gain'], 'J')}, work by pushes {_text(ledger['work by pushes'], 'J')}"
        f", by sources {_text(ledger['work by sources'], 'J')}; gap {_text(ledger['gap'], 'J')}, "
        + ("kept." if ledger["kept"] else "BROKEN.")
    )
    for what in found["what ifs"]:
        words += f" What if: {what}."
    ratio = found["quasi-static"]
    if ratio is not None:
        words += (
            f" Quasi-static ratio l/(c T) = {ratio['ratio'].value:.3g}, l = "
            f"{_text(ratio['size'], 'm')}, T = {_text(ratio['time scale'], 's')}"
            + (": past the tolerance (A11.26)." if ratio["flagged"] else ".")
        )
    if found["solenoids"]:
        words += " Ramped solenoids: " + ", ".join(found["solenoids"]) + "."
    return words


class CircuitsPanel(QWidget):
    """Every circuit of the scene, a row each, read after every call and every frame."""

    def __init__(self):
        super().__init__()
        self.heading = QLabel("No circuit in the scene.")
        self.heading.setWordWrap(True)
        self.table = QTableWidget(0, len(HEADINGS))
        self.table.setHorizontalHeaderLabels(HEADINGS)
        self.table.verticalHeader().setVisible(False)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)
        layout = QVBoxLayout(self)
        layout.addWidget(self.heading)
        layout.addWidget(self.table, 1)

    def rows(self):
        """The table's text, row by row."""
        return [
            [self.table.item(r, c).text() for c in range(self.table.columnCount())]
            for r in range(self.table.rowCount())
        ]

    def refresh(self, scene):
        found = readings.circuits(scene)
        if found is None:
            self.heading.setText("No circuit in the scene.")
            self.table.setRowCount(0)
            return
        self.heading.setText(heading_text(found))
        self.table.setRowCount(len(found["rows"]))
        for r, row in enumerate(found["rows"]):
            for c, text in enumerate(row_texts(row)):
                item = self.table.item(r, c)
                if item is None:
                    item = QTableWidgetItem()
                    self.table.setItem(r, c, item)
                item.setText(text)
                item.setToolTip(text)
