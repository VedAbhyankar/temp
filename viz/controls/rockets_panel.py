"""The Rockets page: each rocket's mass, the stage burning, the propellant left, the thrust,
and the speed its engine has given, the stepped sum beside the bracket that holds
Tsiolkovsky's logarithm (A4.13). Its controls add a rocket at the origin, add a stage under
the chosen rocket's, and turn its thrust, each a Scene call made through the window's one
place for edits: add_rocket, add_stage and set_thrust_direction (A4.15). Every number is the
simulation's, from simulation.mixins.rockets.rows.
"""

from PySide6.QtWidgets import (
    QAbstractItemView,
    QComboBox,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from simulation.mixins import rockets
from viz.chrome.formatting import number

HEADINGS = ["rocket", "mass, kg", "stage", "propellant left, kg", "thrust, N",
            "Δv stepped, m/s", "c ln(m₀/m), m/s", "bracket, m/s"]  # fmt: skip


def _line(text, tip):
    line = QLineEdit(text)
    line.setToolTip(tip)
    return line


def _row(*widgets):
    row = QHBoxLayout()
    for widget in widgets:
        row.addWidget(QLabel(widget) if isinstance(widget, str) else widget)
    return row


class RocketsPanel(QWidget):
    """Every rocket of the scene, a row each, and the controls that add a rocket, add a stage
    and turn a thrust."""

    def __init__(self, on_add_rocket, on_add_stage, on_direction):
        super().__init__()
        self.table = QTableWidget(0, len(HEADINGS))
        self.table.setHorizontalHeaderLabels(HEADINGS)
        self.table.verticalHeader().setVisible(False)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)
        self.name = _line("Rocket", "The new rocket's name")
        self.payload = _line("1", "Its mass without stages, in kg: the payload (A2.2)")
        self.angles = [_line("90", "Its thrust's direction, degrees above the x axis toward y"),
                       _line("0", "In space: the azimuth, degrees from x toward z")]  # fmt: skip
        self.add_rocket = QPushButton("Add rocket")
        self.add_rocket.setToolTip("A body at the origin, at rest, with an engine (A4.15)")
        self.add_rocket.clicked.connect(lambda: on_add_rocket(
            self.name.text(), self.payload.text(), self._angles()))  # fmt: skip
        self.rocket = QComboBox()
        self.rocket.setToolTip("The rocket a stage is added to, or whose thrust is turned")
        self.dry = _line("0", "The stage's dry mass in kg, dropped when it is spent (A4.14)")
        self.propellant = _line("1", "The stage's propellant in kg")
        self.flow = _line("0.5", "The mass flow ṁ in kg/s, thrown out one parcel ṁ h a step")
        self.exhaust = _line("2500", "The exhaust speed c in m/s, relative to the rocket (A4.13)")
        self.add_stage = QPushButton("Add stage")
        self.add_stage.setToolTip("A stage under those added before, chosen before a run (A4.15)")
        self.add_stage.clicked.connect(lambda: on_add_stage(
            self.rocket.currentData(), self.dry.text(), self.propellant.text(),
            self.flow.text(), self.exhaust.text()))  # fmt: skip
        self.turn = QPushButton("Point thrust")
        self.turn.setToolTip("The chosen rocket's thrust along the angles above, from now")
        self.turn.clicked.connect(lambda: on_direction(self.rocket.currentData(), self._angles()))
        layout = QVBoxLayout(self)
        layout.addWidget(self.table, 1)
        layout.addLayout(_row("name", self.name, "payload, kg", self.payload, "thrust at, °",
                              *self.angles, self.add_rocket))  # fmt: skip
        layout.addLayout(_row("on", self.rocket, "dry, kg", self.dry, "propellant, kg",
                              self.propellant, "ṁ, kg/s", self.flow, "c, m/s", self.exhaust,
                              self.add_stage, self.turn))  # fmt: skip
        self.axes = 2

    def _angles(self):
        return [line.text() for line in self.angles[: self.axes - 1]]

    def rows(self):
        """The table's text, row by row."""
        return [[self.table.item(i, j).text() for j in range(self.table.columnCount())]
                for i in range(self.table.rowCount())]  # fmt: skip

    def refresh(self, scene):
        """Read the scene's rockets, and offer them to the controls."""
        self.axes = scene.axes
        self.angles[1].setVisible(scene.axes == 3)
        found = rockets.rows(scene)
        self.table.setRowCount(len(found))
        for i, row in enumerate(found):
            low, high = row["gain bracket"]
            texts = [row["name"], number(row["mass"], 6),
                     "spent" if row["stage"] is None else str(row["stage"]),
                     number(row["propellant left"], 6), number(row["thrust"], 6),
                     number(row["gain stepped"], 7), number(row["gain continuous"], 7),
                     f"[{number(low, 7)}, {number(high, 7)}]"]  # fmt: skip
            for j, text in enumerate(texts):
                self.table.setItem(i, j, QTableWidgetItem(text))
        chosen = self.rocket.currentData()
        self.rocket.blockSignals(True)
        self.rocket.clear()
        for row in found:
            self.rocket.addItem(row["name"], row["id"])
        index = self.rocket.findData(chosen)
        if index >= 0:
            self.rocket.setCurrentIndex(index)
        self.rocket.blockSignals(False)
