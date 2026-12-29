"""The bar of the vector views, over the plane or the space: one button for each vector to show.

It offers a scene of two or three axes the place r from the origin, the displacement from a
chosen start, the velocity, the acceleration, the forces (a menu with each force by name and the
net force) and the components along the axes, and the x-t and y-t graphs beside the path. A scene
of one axis, Tier 0's, has no vectors: the bar is hidden and the track and its graphs are all
there is. The forces are offered only where a body has a mass (Tier 2 on). The buttons are the
window's own actions, so the Show menu and the bar stay in step.
"""

from PySide6.QtWidgets import QHBoxLayout, QLineEdit, QMenu, QToolButton, QFrame

from viz.chrome.top_bar import menu_button
from viz.chrome.widgets import caption

SHORT = {
    "position": "r",
    "displacement": "Δr",
    "gap": "B − A",
    "relative velocity": "v_B − v_A",
    "velocity": "v",
    "acceleration": "a",
    "components": "components",
    "time graphs": "x-t, y-t",
    "orbit": "e, h",
}


class VectorBar(QFrame):
    """The buttons of the vector views; the window gives it the actions and what to show."""

    def __init__(self, window):
        super().__init__()
        self._window = window
        self.setObjectName("Bar")
        row = QHBoxLayout(self)
        row.setContentsMargins(10, 3, 10, 3)
        row.setSpacing(4)
        row.addWidget(caption("Vectors", wrap=False))
        self.buttons = {}
        for name, action in (
            ("position", window.position_action),
            ("displacement", window.displacement_action),
            ("gap", window.gap_action),
            ("relative velocity", window.relative_velocity_action),
        ):
            row.addWidget(self._button(name, action))
        self.start = QLineEdit("0")
        self.start.setMaximumWidth(56)
        self.start.setToolTip("The moment the displacement is measured from, in seconds")
        self.start.editingFinished.connect(lambda: window.set_displacement_start(self.start.text()))
        self.start_label = caption("from t =", wrap=False)
        row.addWidget(self.start_label)
        row.addWidget(self.start)
        row.addWidget(caption("s", wrap=False))
        for name, action in (
            ("velocity", window.velocity_action),
            ("acceleration", window.acceleration_action),
        ):
            row.addWidget(self._button(name, action))
        self.forces_menu = QMenu("Forces", self)
        self.forces_button = menu_button("Forces", self.forces_menu, "Show or hide each force")
        row.addWidget(self.forces_button)
        self._force_names = None
        for name, action in (
            ("components", window.components_action),
            ("time graphs", window.time_graphs_action),
            ("orbit", window.orbit_action),
        ):
            row.addWidget(self._button(name, action))
        row.addStretch(1)
        self._wanted = False  # the Panels menu opens it; the window opens without it
        self._axes = 1
        self.hide()

    def _button(self, name, action):
        button = QToolButton()
        button.setText(SHORT[name])
        button.setCheckable(True)
        button.setChecked(action.isChecked())
        button.setEnabled(action.isEnabled())
        button.setToolTip(action.toolTip() or action.text())
        button.clicked.connect(lambda _=False: action.trigger())
        action.toggled.connect(button.setChecked)  # the Show menu and a preset reach it too
        action.changed.connect(lambda: button.setEnabled(action.isEnabled()))
        self.buttons[name] = button
        return button

    def set_wanted(self, wanted):
        """Show the bar (the Panels menu's Vectors), where the scene has vectors to show."""
        self._wanted = bool(wanted)
        self.setVisible(self._wanted and self._axes > 1)

    def configure(self, axes, forces):
        """Show the bar for a scene of `axes` axes; `forces` is [(kind, name)], one for each
        force arrow any body has, in the order drawn. None of it on a line."""
        self._axes = axes
        self.setVisible(self._wanted and axes > 1)
        names = tuple(forces)
        self.forces_button.setVisible(bool(names))
        if names == self._force_names:
            return
        self._force_names = names
        self.forces_menu.clear()
        window = self._window
        for _, name in names:
            hidden = name in window.plane.hidden_forces
            item = self.forces_menu.addAction(name[:1].upper() + name[1:])
            item.setCheckable(True)
            item.setChecked(not hidden)
            item.toggled.connect(lambda on, n=name: window.set_force_shown(n, on))
