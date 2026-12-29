"""The Springs page: each spring's stiffness, rest length, length, stretch, tension, stored
energy and where its parameters come from (A9.21); the heat the dashpots and meetings have
made and the work the drives have done (A9.18); each chain's lowest normal modes (A9.16);
each string's Courant number, rounding radius and energy (A9.19); each air drag's C_d, the
air's density, the Reynolds number and the terminal speed, with the spans flagged outside the
drag's regime (A9.27, A9.28). Its controls add a spring between two bodies or take one away,
and set or take away a body's air drag (a sphere's: C_d, the air's density, the diameter),
each a Scene call made through the window's one place for edits. Every number is the simulation's, from simulation.readings.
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

from simulation.observables import readings
from viz.chrome.formatting import figure_text

HEADINGS = ["spring", "stiffness", "rest length", "length", "stretch", "tension", "energy",
            "from"]  # fmt: skip
MODE_HEADINGS = ["chain", "mode", "angular frequency", "frequency", "energy"]
MODES_SHOWN = 4  # the lowest modes of each chain listed


def _table(headings):
    table = QTableWidget(0, len(headings))
    table.setHorizontalHeaderLabels(headings)
    table.verticalHeader().setVisible(False)
    table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
    table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)
    return table


def _fill(table, rows):
    table.setRowCount(len(rows))
    for i, row in enumerate(rows):
        for j, text in enumerate(row):
            table.setItem(i, j, QTableWidgetItem(text))


class SpringsPanel(QWidget):
    """Every spring of the scene, a row each, its chains' modes and its strings, and the
    controls that add or remove a spring."""

    def __init__(self, on_add, on_remove, on_air=None):
        super().__init__()
        self.account = QLabel("")
        self.account.setWordWrap(True)
        self.table = _table(HEADINGS)
        self.modes = _table(MODE_HEADINGS)
        self.strings = QLabel("")
        self.strings.setWordWrap(True)
        self.first, self.second = QComboBox(), QComboBox()
        self.first.setToolTip("The body the new spring starts at")
        self.second.setToolTip("The body the new spring ends at; its rest length is their distance")
        self.stiffness = QLineEdit("100")
        self.stiffness.setToolTip("The new spring's stiffness k in N/m (A9.1)")
        self.add = QPushButton("Add spring")
        self.add.clicked.connect(
            lambda: on_add(
                self.first.currentData(), self.second.currentData(), self.stiffness.text()
            )
        )
        self.remove = QPushButton("Remove the chosen spring")
        self.remove.clicked.connect(lambda: on_remove(self._chosen()))
        controls = QHBoxLayout()
        for widget in (QLabel("from"), self.first, QLabel("to"), self.second, QLabel("k, N/m"),
                       self.stiffness, self.add, self.remove):  # fmt: skip
            controls.addWidget(widget)
        layout = QVBoxLayout(self)
        for widget in (self.account, self.table, QLabel("Normal modes, lowest first"), self.modes,
                       self.strings):  # fmt: skip
            layout.addWidget(widget)
        layout.addLayout(controls)
        self.airs = QLabel("")
        self.airs.setWordWrap(True)
        layout.addWidget(self.airs)
        self.air_body = QComboBox()
        self.air_body.setToolTip("The body the air drag acts on")
        self.drag_coefficient = QLineEdit("0.47")
        self.drag_coefficient.setToolTip("The drag coefficient C_d, a pure number (A9.27)")
        self.density = QLineEdit("1.2")
        self.density.setToolTip("The still air's density rho in kg/m^3 (A9.27)")
        self.diameter = QLineEdit("0.127")
        self.diameter.setToolTip("The sphere's diameter in m: A = pi d^2 / 4, and L = d in Re")
        self.set_air = QPushButton("Set air drag")
        self.clear_air = QPushButton("No air drag")
        if on_air is not None:
            self.set_air.clicked.connect(lambda: on_air(
                self.air_body.currentData(), self.drag_coefficient.text(), self.density.text(),
                self.diameter.text()))  # fmt: skip
            self.clear_air.clicked.connect(
                lambda: on_air(self.air_body.currentData(), None, None, None)
            )
        air = QHBoxLayout()
        for widget in (QLabel("air drag on"), self.air_body, QLabel("C_d"), self.drag_coefficient,
                       QLabel("rho, kg/m^3"), self.density, QLabel("d, m"), self.diameter,
                       self.set_air, self.clear_air):  # fmt: skip
            air.addWidget(widget)
        layout.addLayout(air)

    def _chosen(self):
        row = self.table.currentRow()
        return None if row < 0 else self.table.item(row, 0).text()

    def refresh(self, scene):
        """Read the scene's springs, modes and strings, and offer its bodies to the controls."""
        rows = readings.springs(scene)
        _fill(self.table, [[row["name"], figure_text(row["stiffness"]),
                            figure_text(row["rest_length"]), figure_text(row["length"]),
                            figure_text(row["stretch"]), figure_text(row["tension"]),
                            figure_text(row["energy"]), row["provenance"]]
                           for row in rows])  # fmt: skip
        heat, work = scene.spring_heat(), scene.drive_work()
        self.account.setText(
            f"Heat from dashpots, drag and meetings: {figure_text(readings.figure(heat))}. "
            f"Work done by the drives: {figure_text(readings.figure(work))} (A9.18)."
        )
        _fill(self.modes, mode_rows(scene))
        self.strings.setText(string_text(scene))
        self.airs.setText(air_text(scene))
        self._offer(scene)

    def _offer(self, scene):
        bodies = [(o.name, o.id) for o in scene.objects() if getattr(o, "mass", None) is not None]
        for box in (self.first, self.second, self.air_body):
            chosen = box.currentData()
            box.blockSignals(True)
            box.clear()
            for name, object_id in bodies:
                box.addItem(name, object_id)
            if chosen is not None and box.findData(chosen) >= 0:
                box.setCurrentIndex(box.findData(chosen))
            box.blockSignals(False)

    def rows(self):
        return [[self.table.item(i, j).text() for j in range(self.table.columnCount())]
                for i in range(self.table.rowCount())]  # fmt: skip


def mode_rows(scene):
    """[chain, n, w, f, energy] for each chain's lowest modes, as Scene.chain_modes reads them;
    a chain with no closed-form modes (a slinky, or a stiffness below zero) is passed by."""
    rows = []
    for name in scene.chains():
        try:
            modes = scene.chain_modes(name)
        except ValueError:
            continue
        for n, (omega, energy) in enumerate(modes[:MODES_SHOWN]):
            frequency = omega * (1.0 / (2.0 * 3.141592653589793))
            rows.append([name, str(n), figure_text(readings.figure(omega)),
                         figure_text(readings.figure(frequency)),
                         figure_text(readings.figure(energy))])  # fmt: skip
    return rows


def string_text(scene):
    """One line for each string: its Courant number, rounding radius, energy and whether its
    slopes keep to the linear domain (A9.9, A9.11, A9.19)."""
    lines = []
    for row in readings.strings(scene):
        domain = (
            "small slopes" if row["small_slopes"] else "slopes past 0.1: outside the linear wave"
        )
        lines.append(f"String {row['name']}: r = {row['courant']:g}, rounding radius "
                     f"{row['radius']:.2g} m, energy {row['energy']:.6g} J, {domain}.")  # fmt: skip
    return "\n".join(lines)


def air_text(scene):
    """One line for each body under air drag: C_d, rho, kappa, Re now, the terminal speed and
    the spans flagged outside the drag's regime (A9.27, A9.28)."""
    lines = []
    for row in readings.air_drag_rows(scene):
        terminal = "none" if row["terminal_speed"] is None else figure_text(row["terminal_speed"])
        regime = "inside the regime" if row["inside"] else "outside the regime"
        flagged = "; ".join(f"t = {a:.3g} to {b:.3g} s: {why}" for a, b, why in row["flagged"])
        lines.append(f"Air drag on {row['name']}: C_d {figure_text(row['drag_coefficient'])}, "
                     f"rho {figure_text(row['density'])}, kappa {figure_text(row['kappa'])}, "
                     f"Re {row['reynolds']:.3g} ({regime}), terminal speed {terminal}"
                     + (f". Flagged: {flagged}" if flagged else "") + ".")  # fmt: skip
    return "\n".join(lines)
