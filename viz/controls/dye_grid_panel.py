"""The Dye grid page of the Readings (Tier 13a): a dye grid's current, typed as a speed.

The page is offered while the scene holds a dye grid. Its drop-down names the grid; its field
takes the current's speed in metres a second, and Set makes the Scene's set_field_speed call from
the scene's present moment (A13a.1.1). A speed whose Courant number passes one is refused: the
sandbox shows the refusal in red, with its assumption, and the grid stays as it was, its field
showing the speed the grid still has. Every value shown is read by simulation.system_readings.
dye_grid; the page computes none of them.
"""

from PySide6.QtWidgets import QComboBox, QHBoxLayout, QPushButton, QVBoxLayout, QWidget

from simulation.observables import system_readings
from viz.chrome.formatting import number
from viz.chrome.widgets import caption, field

SPEED_TIP = (
    "The current's speed in m/s, from the scene's present moment (A13a.1.1): the dye is carried "
    "downstream; a speed past the Courant bound is refused and the grid stays as it was"
)


class DyeGridPanel(QWidget):
    """The dye grids of the scene: each one's current, its speed set from the present moment."""

    def __init__(self, sandbox):
        super().__init__()
        self.sandbox = sandbox
        self.grid = QComboBox()
        self.grid.setToolTip("The dye grid whose current the speed changes")
        self.speed = field("m/s")
        self.speed.setMaximumWidth(120)
        self.speed.setToolTip(SPEED_TIP)
        self.set_button = QPushButton("Set")
        self.set_button.setToolTip("Set the current's speed from the present moment (A13a.1.1)")
        self.note = caption()
        controls = QHBoxLayout()
        controls.setSpacing(6)
        for widget in (self.grid, self.speed, self.set_button):
            controls.addWidget(widget, 1 if widget is self.grid else 0)
        layout = QVBoxLayout(self)
        layout.addLayout(controls)
        layout.addWidget(self.note)
        layout.addStretch(1)
        self._names = None  # the grids the drop-down lists, in the scene's order
        self._shown = ""  # the speed the field shows, as the readings give it
        self.grid.activated.connect(lambda _: self.sandbox.refresh())
        self.set_button.clicked.connect(self._typed)
        self.speed.returnPressed.connect(self._typed)

    def refresh(self, scene):
        """Show the scene's dye grids and the chosen grid's speed, as the readings give them."""
        names = scene.grid_fields()
        if names != self._names:
            self._names = names
            chosen = self.grid.currentText()
            self.grid.clear()
            self.grid.addItems(names)
            self.grid.setCurrentIndex(max(self.grid.findText(chosen), 0))
        if not names:
            self.note.setText("No dye grid in the scene.")
            return
        row = system_readings.dye_grid(scene, self.grid.currentText())
        self._shown = number(row["speed"], 6)
        if not self.speed.hasFocus():
            self.speed.setText(self._shown)
        self.note.setText(
            f"Speed {self._shown} m/s, read at t = {number(row['time'], 6)} s on the grid's own "
            "clock, in whole ticks."
        )

    def _typed(self):
        """Set the typed speed; a refusal leaves the grid, and the field shows its speed again."""
        name = self.grid.currentText()
        if not name:
            return
        if not self.sandbox.set_field_speed(name, self.speed.text()):
            self.speed.setText(self._shown)
