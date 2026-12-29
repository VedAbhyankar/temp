"""The Gas panel: each gas's temperature, pressure, speeds and proven share, as
simulation.gas_readings reads them, each labelled proven or statistical (A12.28), the
histogram of the chosen gas's speeds and its gauges (viz.gas_views), and the controls that
change a gas: its arithmetic and its walls.
"""

from PySide6.QtWidgets import (
    QAbstractItemView,
    QComboBox,
    QDoubleSpinBox,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from simulation.observables import gas_readings
from viz.views.gas_views import GaugeBoard, SpeedHistogram

HEADINGS = ["gas", "discs", "temperature", "pressure", "Z", "against the model",
            "against the ideal 1", "speeds", "places proven"]  # fmt: skip


class GasPanel(QWidget):
    """Every gas of the scene, a row each, and the controls for the one chosen."""

    def __init__(self, on_arithmetic, on_walls):
        super().__init__()
        self.heading = QLabel("No gas in the scene.")
        self.heading.setWordWrap(True)
        self.table = QTableWidget(0, len(HEADINGS))
        self.table.setHorizontalHeaderLabels(HEADINGS)
        self.table.verticalHeader().setVisible(False)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)
        self.gas = QComboBox()
        self.gas.setToolTip("The gas the controls change, and the one the histogram and gauges show")
        self._scene = None
        self.gas.currentTextChanged.connect(lambda _: self._scene and self._show_views(self._scene))
        self.arithmetic = QComboBox()
        self.arithmetic.addItems(["binary64", "ranges"])
        self.arithmetic.setToolTip("Ranges prove each place until its first undecided event")
        self.walls = QComboBox()
        self.walls.addItems(["specular", "thermal", "speed-keeping"])
        self.walls.setToolTip("How the walls send a disc back")
        self.wall_temperature = QDoubleSpinBox()
        self.wall_temperature.setRange(1.0, 100000.0)
        self.wall_temperature.setValue(300.0)
        self.wall_temperature.setSuffix(" K")
        self.wall_temperature.setToolTip("A thermal wall's temperature")
        apply_arithmetic = QPushButton("Set arithmetic")
        apply_arithmetic.clicked.connect(
            lambda: on_arithmetic(self.gas.currentText(), self.arithmetic.currentText())
        )
        apply_walls = QPushButton("Set walls")
        apply_walls.clicked.connect(
            lambda: on_walls(self.gas.currentText(), self.walls.currentText(),
                             self.wall_temperature.value())  # fmt: skip
        )
        controls = QHBoxLayout()
        for widget in (self.gas, self.arithmetic, apply_arithmetic, self.walls,
                       self.wall_temperature, apply_walls):  # fmt: skip
            controls.addWidget(widget)
        controls.addStretch(1)
        self.histogram = SpeedHistogram()
        self.gauges = GaugeBoard()
        views = QHBoxLayout()
        views.addWidget(self.histogram, 3)
        views.addWidget(self.gauges, 2)
        layout = QVBoxLayout(self)
        layout.addWidget(self.heading)
        layout.addLayout(controls)
        layout.addLayout(views, 3)
        layout.addWidget(self.table, 2)

    def rows(self):
        """The table's text, row by row."""
        return [
            [self.table.item(r, c).text() for c in range(self.table.columnCount())]
            for r in range(self.table.rowCount())
        ]

    def refresh(self, scene):
        self._scene = scene
        gases = scene.gases()
        names = [gas.name for gas in gases]
        if [self.gas.itemText(k) for k in range(self.gas.count())] != names:
            self.gas.clear()
            self.gas.addItems(names)
        self.heading.setText(
            f"{len(gases)} gas{'es' if len(gases) != 1 else ''}. The temperature of a gas whose "
            "walls keep its energy is proven from the start; every average over the run is "
            "statistical, with its standard error and its verdict at 3 and 5 sigma."
        )
        self.table.setRowCount(len(gases))
        for row, gas in enumerate(gases):
            for column, text in enumerate(_row(scene, gas)):
                item = self.table.item(row, column)
                if item is None:
                    item = QTableWidgetItem()
                    self.table.setItem(row, column, item)
                item.setText(text)
                item.setToolTip(text)
        self._show_views(scene)

    def _show_views(self, scene):
        """The histogram and the gauges of the gas chosen in the controls."""
        name = self.gas.currentText()
        if not name or name not in [gas.name for gas in scene.gases()]:
            self.histogram.show_state("", None)
            self.gauges.show_state("", None)
            return
        self.histogram.show_state(name, gas_readings.speed_histogram(scene, name))
        self.gauges.show_state(name, gas_readings.gauges(scene, name))


def _row(scene, gas):
    t = gas_readings.temperature(scene, gas.name)
    error = f" ± {t['error']:.3g}" if t["error"] else ""
    temperature = f"{t['value'].value:.6g}{error} K, {t['label']}"
    p = gas_readings.pressure(scene, gas.name)
    if p is None:
        pressure = z = model = ideal = "after the settling time"
    else:
        unit = "N/m" if gas.axes == 2 else "Pa"
        pressure = f"{p['mean']:.5g} ± {p['error']:.2g} {unit}"
        z = f"{p['z']:.4f} ± {p['z_error']:.4f} at packing {p['packing']:.4f}"
        model = (f"{p['model']} {p['z_unshifted']:.4f}, the walls' excess allowed "
                 f"{p['z_predicted']:.4f} ± {p['z_range']:.4f}: {p['verdict']}")  # fmt: skip
        middle = p["middle"]
        if middle:
            model += (f"; the middle at packing {middle['packing']:.4f}: "
                      f"{middle['z']:.4f} ± {middle['z_error']:.4f} beside "
                      f"{middle['z_predicted']:.4f}, {middle['verdict']}")  # fmt: skip
        ideal = p["ideal_verdict"]
    s = gas_readings.speeds(scene, gas.name)
    if s is None:
        speeds = "too few snapshots"
    else:
        speeds = "; ".join(f"{key}: chi-squared {row['chi_squared']:.1f}, {row['verdict']}"
                           for key, row in s["tests"].items())  # fmt: skip
    proof = gas_readings.predictability(scene, gas.name)
    proven = f"{100 * proof['proven']:.1f}%, {proof['collisions_per_disc']:.1f} meetings a disc"
    return [gas.name, str(gas.count), temperature, pressure, z, model, ideal, speeds, proven]
