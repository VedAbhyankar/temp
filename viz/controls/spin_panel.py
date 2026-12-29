"""The Spin page of the Readings (Tier 14c): a beam's magnet angle, and a Bell run's four analyser
angles and its model, each typed and set by the Scene's call from the run's start.

The page is offered while the scene holds a spin beam or a pair run. Its drop-down names the
system; its fields show the choices the readings give (system_readings.spin_settings). A choice
after the system has drawn an atom or a pair is refused: the sandbox shows the refusal in red with
its assumption, and the fields show the choices the system still has. A reset draws again from the
seed, and the choices may then be made again.
"""

from PySide6.QtWidgets import (
    QComboBox,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from simulation.observables import system_readings
from viz.chrome.formatting import number
from viz.chrome.widgets import caption, field

SPIN_KINDS = ("spin beam", "spin pairs")
ANGLES = ("a", "a'", "b", "b'")  # the four analysers, in the order the Bell test names them
ANGLE_TIP = (
    "An analyser's angle in degrees from x in the x-y plane (the standard CHSH angles are a 0, a' "
    "-90, b 135, b' 45); chosen before the run draws a pair (A14c.2)"
)
AXIS_TIP = (
    "The magnet's angle in degrees from z in the x-z plane (0 is the z axis); chosen before the "
    "beam draws an atom (A14c.1)"
)
MODEL_TIP = "The singlet's quantum state, or a local hidden-variable model (A14c.2)"


class SpinPanel(QWidget):
    """The spin systems of the scene: a beam's magnet angle, or a pair run's angles and model."""

    def __init__(self, sandbox):
        super().__init__()
        self.sandbox = sandbox
        self._names = None  # the systems the drop-down lists, in the scene's order
        self._scene = None  # the scene the fields were last read from
        self.system = QComboBox()
        self.system.setToolTip("The spin system whose magnet or analysers are set")
        self.system.activated.connect(lambda _: self.sandbox.refresh())
        self.beam_box = QWidget()
        beam = QHBoxLayout(self.beam_box)
        beam.setContentsMargins(0, 0, 0, 0)
        self.axis = field("degrees")
        self.axis.setMaximumWidth(120)
        self.axis.setToolTip(AXIS_TIP)
        self.axis_button = QPushButton("Set")
        self.axis_button.setToolTip("Set the magnet's angle (A14c.1)")
        beam.addWidget(QLabel("Magnet, from z"))
        beam.addWidget(self.axis)
        beam.addWidget(self.axis_button)
        beam.addStretch(1)
        self.pair_box = QWidget()
        grid = QGridLayout(self.pair_box)
        grid.setContentsMargins(0, 0, 0, 0)
        self.angles = {}
        for k, name in enumerate(ANGLES):
            self.angles[name] = field("degrees")
            self.angles[name].setMaximumWidth(120)
            self.angles[name].setToolTip(ANGLE_TIP)
            grid.addWidget(QLabel(f"{name}, from x"), k // 2, 2 * (k % 2))
            grid.addWidget(self.angles[name], k // 2, 2 * (k % 2) + 1)
        self.model = QComboBox()
        self.model.addItems(["singlet", "local"])
        self.model.setToolTip(MODEL_TIP)
        self.pair_button = QPushButton("Set")
        self.pair_button.setToolTip("Set the analysers' angles and the model (A14c.2)")
        grid.addWidget(QLabel("Model"), 2, 0)
        grid.addWidget(self.model, 2, 1)
        grid.addWidget(self.pair_button, 2, 2)
        self.note = caption()
        layout = QVBoxLayout(self)
        layout.addWidget(self.system)
        layout.addWidget(self.beam_box)
        layout.addWidget(self.pair_box)
        layout.addWidget(self.note)
        layout.addStretch(1)
        self.axis_button.clicked.connect(self._beam_set)
        self.pair_button.clicked.connect(self._pair_set)
        self.axis.returnPressed.connect(self._beam_set)

    def refresh(self, scene):
        """Show the scene's spin systems and the chosen system's settings, as the readings give
        them."""
        names = [s.name for s in scene.systems() if s.kind in SPIN_KINDS]
        if names != self._names:
            self._names = names
            chosen = self.system.currentText()
            self.system.clear()
            self.system.addItems(names)
            self.system.setCurrentIndex(max(self.system.findText(chosen), 0))
        self.beam_box.setVisible(False)
        self.pair_box.setVisible(False)
        if not names:
            self.note.setText("No spin system in the scene.")
            return
        self._scene = scene
        settings = system_readings.spin_settings(scene, self.system.currentText())
        if settings["kind"] == "spin beam":
            self.beam_box.setVisible(True)
            if not self.axis.hasFocus():
                self.axis.setText(number(settings["axis degrees"], 6))
            self.note.setText(self._chosen_note(settings, "an atom"))
        else:
            self.pair_box.setVisible(True)
            for name in ANGLES:
                if not self.angles[name].hasFocus():
                    self.angles[name].setText(number(settings["angles"][name], 6))
            self.model.setCurrentText(settings["model"])
            self.note.setText(self._chosen_note(settings, "a pair"))

    @staticmethod
    def _chosen_note(settings, unit):
        if settings["drawn"]:
            return (f"Drawn: {settings['drawn']} so far, so the choices are fixed; a reset draws "
                    "again from the seed, and they may be chosen again.")
        return f"Nothing drawn yet: the choices apply to the run that follows, the {unit} first."

    def _beam_set(self):
        """Set the magnet's angle; a refusal leaves the beam, and the field shows the angle it has."""
        name = self.system.currentText()
        if not name:
            return
        self.sandbox.set_beam_axis(name, self.axis.text())
        self._reshow(name)

    def _pair_set(self):
        """Set the four angles and the model; a refusal leaves the run, and the fields show its
        choices again."""
        name = self.system.currentText()
        if not name:
            return
        texts = [self.angles[angle].text() for angle in ANGLES]
        self.sandbox.set_pair_angles(name, *texts)
        self.sandbox.set_pair_model(name, self.model.currentText())
        self._reshow(name)

    def _reshow(self, name):
        """The fields show the system's choices as the scene now holds them."""
        if self._scene is None or not name:
            return
        settings = system_readings.spin_settings(self._scene, name)
        if settings["kind"] == "spin beam":
            self.axis.setText(number(settings["axis degrees"], 6))
        else:
            for angle in ANGLES:
                self.angles[angle].setText(number(settings["angles"][angle], 6))
            self.model.setCurrentText(settings["model"])
