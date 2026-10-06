"""The bar across the top of the window.

On the left, Presets (the gallery, the way in) and New (an empty line, plane or space). In the
middle, what is shown: the preset's name, or "A scene of your own", over its tier. On the right,
the switch between a line, a plane and space, the Show menu of what the views draw, and Fit.
"""

from PySide6.QtCore import QSize, Qt
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QSizePolicy,
    QToolButton,
    QVBoxLayout,
)

from viz.icons import icon
from viz.widgets import caption, sized


def tool_button(text="", name=None, tooltip="", checkable=False):
    """A flat button of the bar: an icon, a word, or both."""
    button = QToolButton()
    button.setText(text)
    button.setToolTip(tooltip)
    button.setCheckable(checkable)
    if name is not None:
        button.setIcon(icon(name))
        button.setIconSize(QSize(16, 16))
        style = Qt.ToolButtonStyle
        button.setToolButtonStyle(style.ToolButtonTextBesideIcon if text else style.ToolButtonIconOnly)
    return button


def menu_button(text, menu, tooltip=""):
    """A button that opens `menu` at once, its text ending in a small triangle."""
    button = QToolButton()
    button.setText(f"{text}  ▾")
    button.setToolTip(tooltip)
    button.setMenu(menu)
    button.setPopupMode(QToolButton.ToolButtonPopupMode.InstantPopup)
    return button


class TopBar(QFrame):
    """The top bar's widgets; the window gives it the actions and menus they show."""

    def __init__(self):
        super().__init__()
        self.setObjectName("Bar")
        self.title = sized(QLabel(), points=3, bold=True)
        self.subtitle = caption(wrap=False)
        for label in (self.title, self.subtitle):  # a long title gives way to the buttons
            label.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)
        self.left = QHBoxLayout()
        self.left.setSpacing(4)
        self.right = QHBoxLayout()
        self.right.setSpacing(4)
        titles = QVBoxLayout()
        titles.setSpacing(0)
        titles.addWidget(self.title)
        titles.addWidget(self.subtitle)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(10, 6, 10, 6)
        layout.setSpacing(12)
        layout.addLayout(self.left)
        layout.addSpacing(8)
        layout.addLayout(titles, 1)
        layout.addLayout(self.right)

    def add_left(self, widget):
        self.left.addWidget(widget)
        return widget

    def add_right(self, widget):
        self.right.addWidget(widget)
        return widget

    def add_divider(self):
        """A thin upright line between groups on the right."""
        line = QFrame()
        line.setFrameShape(QFrame.Shape.VLine)
        line.setStyleSheet("color: #dcdfe4;")
        self.right.addWidget(line)

    def set_title(self, title, subtitle):
        self.title.setText(title)
        self.subtitle.setText(subtitle)
