"""The sandbox's form for a prescribed path (A1.20, A1.25): a family, its radius and its rate, and Add path.

The families and the choices they make from the radius and the rate are in simulation.path_families. The T, N and
osculating-circle switches of the Show menu draw every path they are on (viz.path_overlay).
"""

from PySide6.QtWidgets import QComboBox, QHBoxLayout, QLabel, QLineEdit, QPushButton, QWidget

from simulation.mechanics.path_families import FAMILIES


class PathForm(QWidget):
    """One row: the family, the radius in metres, the rate in radians per second, and Add path."""

    def __init__(self, sandbox, parent=None):
        super().__init__(parent)
        self.sandbox = sandbox
        self.family = QComboBox()
        self.family.addItems(FAMILIES)
        self.radius = QLineEdit("2")
        self.rate = QLineEdit("1")
        self.add = QPushButton("Add path")
        row = QHBoxLayout(self)
        row.setContentsMargins(0, 0, 0, 0)
        for widget in (QLabel("Path"), self.family, QLabel("radius m"), self.radius,
                       QLabel("rate rad/s"), self.rate, self.add):
            row.addWidget(widget)
        self.add.clicked.connect(self._add)

    def _add(self):
        self.sandbox.add_path(self.family.currentText(), self.radius.text(), self.rate.text())
