"""The bodies of the scene: a list in their colours, Add and Remove.

Add makes a body whose acceleration is given (Tiers 0 and 1); its menu also makes a body with a
mass of 1 kg (Tier 2, two or three axes only, A2.17) and opens the form for one typed in full:
its name, mass, position, velocity and shape, a point or a rigid body that turns (Tier 6, a
plane only, A6.9). The list gives each body with a mass its mass beside its name.
"""

from PySide6.QtCore import QSize, Qt
from PySide6.QtWidgets import (
    QComboBox,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QMenu,
    QPushButton,
    QToolButton,
    QVBoxLayout,
    QWidget,
)

from viz.formatting import body_label
from viz.icons import dot, icon
from viz.widgets import Section, components_row, field, sized, with_unit

_ID = Qt.ItemDataRole.UserRole
SHAPE_CHOICES = (
    (None, "a point"),
    ("disc", "a disc"),
    ("box", "a box"),
    ("rod", "a rod"),
    ("dumbbell", "a dumbbell"),
)  # the shapes a new body with a mass may have (Tier 6)
ROW = 24  # pixels: a row of the list


class BodiesPanel(QWidget):
    """The list of bodies, the Add and Remove buttons, and the form for a body with a mass."""

    def __init__(self, sandbox):
        super().__init__()
        self.sandbox = sandbox
        self.axes = None
        self.list = QListWidget()
        self.list.setIconSize(QSize(12, 12))
        self.add_button = QToolButton()
        self.add_button.setText("Add")
        self.add_button.setIcon(icon("add"))
        self.add_button.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextBesideIcon)
        self.add_button.setPopupMode(QToolButton.ToolButtonPopupMode.MenuButtonPopup)
        self.add_button.setToolTip(
            "Add a body whose acceleration is given; the arrow beside it offers a body with a mass"
        )
        self.add_menu = QMenu(self)
        self.add_button.setMenu(self.add_menu)
        self.add_kinematic = self.add_menu.addAction("A body, its acceleration given")
        self.add_massive = self.add_menu.addAction("A body with a mass of 1 kg")
        self.add_typed = self.add_menu.addAction("A body with a mass, typed in full...")
        self.remove_button = QToolButton()
        self.remove_button.setText("Remove")
        self.remove_button.setToolTip("Remove the selected body (Delete)")
        top = QHBoxLayout()
        top.addWidget(sized(QLabel("Bodies"), bold=True))
        top.addStretch(1)
        top.addWidget(self.add_button)
        top.addWidget(self.remove_button)
        self._build_form()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 8, 10, 4)
        layout.setSpacing(6)
        layout.addLayout(top)
        layout.addWidget(self.list)
        layout.addWidget(self.new_body)
        self.add_button.clicked.connect(lambda: self.sandbox.add_object())
        self.add_kinematic.triggered.connect(lambda: self.sandbox.add_object())
        self.add_massive.triggered.connect(lambda: self.sandbox.add_body())
        self.add_typed.triggered.connect(self._open_form)
        self.add_massive_button.clicked.connect(self._add_massive)
        self.remove_button.clicked.connect(self._remove)
        self.list.itemClicked.connect(self._picked)
        self.list.currentItemChanged.connect(lambda item, _: self._picked(item))
        self.builds = sandbox.builds_scenes  # the lessons window changes bodies, adding none
        for widget in (self.add_button, self.remove_button):
            widget.setVisible(self.builds)
        self._show_axes(1)

    def _build_form(self):
        """The folded form for a body with a mass, typed in full."""
        self.new_body = Section("New body with a mass", expanded=False)
        self.new_name = field("name")
        self.new_mass = field("mass")
        self.new_mass.setText("1")
        position_row, third_x, self.new_position = components_row("x", "position")
        velocity_row, third_v, self.new_velocity = components_row("v", "velocity")
        for line in self.new_position + self.new_velocity:
            line.setText("0")
        self._third_axis = third_x + third_v
        self.new_shape = QComboBox()
        for kind, text in SHAPE_CHOICES:
            self.new_shape.addItem(text, kind)
        self.new_shape.setToolTip(
            "A point, as at Tiers 2 to 5, or a rigid body that turns (Tier 6, a plane only): "
            "a disc of a radius, a box of a width and a height, a rod of a length, a dumbbell "
            "of a length"
        )
        self.new_size = field("radius or width")
        self.new_height = field("height")
        shape_row = QHBoxLayout()
        shape_row.addWidget(self.new_shape, 2)
        shape_row.addWidget(with_unit(self.new_size, "position"), 2)
        shape_row.addWidget(with_unit(self.new_height, "position"), 2)
        self.add_massive_button = QPushButton("Add body with mass")
        self.add_massive_button.setToolTip(
            "A body with this mass, at this position, moving at this velocity: its forces and "
            "the scene's fields move it (Tier 2)"
        )
        form = QFormLayout()
        form.setContentsMargins(0, 0, 0, 0)
        form.addRow("Name", self.new_name)
        form.addRow("Mass", with_unit(self.new_mass, "mass"))
        form.addRow("Position", position_row)
        form.addRow("Velocity", velocity_row)
        form.addRow("Shape", shape_row)
        self.new_body.add(form)
        self.new_body.add(self.add_massive_button)

    def _show_axes(self, axes):
        """A body with a mass is added only in two or three axes (A2.17)."""
        if axes == self.axes:
            return
        self.axes = axes
        self.new_body.setVisible(axes > 1 and self.builds)
        for action in (self.add_massive, self.add_typed):
            action.setEnabled(axes > 1)
        for widget in self._third_axis:
            widget.setVisible(axes == 3)
        self.new_shape.setEnabled(axes == 2)  # a rigid body turns in a plane (A6.9)
        if axes != 2:
            self.new_shape.setCurrentIndex(0)

    def _open_form(self):
        self.new_body.set_expanded(True)
        self.new_name.setFocus()

    def refresh(self, bodies, selected, axes=1):
        self._show_axes(axes)
        self.list.blockSignals(True)
        self.list.clear()
        for body in bodies:
            item = QListWidgetItem(dot(body["color"]), body_label(body))
            item.setData(_ID, body["id"])
            item.setToolTip(f"{body['name']} ({body['id']}): click to inspect it")
            self.list.addItem(item)
            if body["id"] == selected:
                self.list.setCurrentItem(item)
        self.list.blockSignals(False)
        shown = min(max(len(bodies), 2), 6)  # the list is as tall as its bodies, two to six rows
        self.list.setFixedHeight(shown * ROW + 8)
        self.remove_button.setEnabled(selected is not None)

    def _picked(self, item):
        if item is not None:
            self.sandbox.inspect(item.data(_ID))

    def _remove(self):
        if self.sandbox.selected is not None:
            self.sandbox.remove_object(self.sandbox.selected)

    def _add_massive(self):
        axes = self.axes
        name = self.new_name.text().strip() or None
        x = [line.text() for line in self.new_position[:axes]]
        v = [line.text() for line in self.new_velocity[:axes]]
        kind = self.new_shape.currentData()
        if kind is None:
            self.sandbox.add_body(name, self.new_mass.text(), x, v)
        else:
            self.sandbox.add_rigid_body(
                name, self.new_mass.text(), x, v, kind, self.new_size.text(), self.new_height.text()
            )
