"""The bar across the top of the window.

On the left, Presets (the gallery, the way in) and New (an empty line, plane or space). In the
middle, what is shown: the preset's name, or "A scene of your own", over its tier. On the right,
the switch between a line, a plane and space, the Show menu of what the views draw, and Fit.
"""

from PySide6.QtCore import QSize, Qt
from PySide6.QtGui import QPainter
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QSizePolicy,
    QToolButton,
    QVBoxLayout,
)

from viz.chrome import theme
from viz.chrome.icons import icon
from viz.chrome.widgets import sized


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
        button.setToolButtonStyle(
            style.ToolButtonTextBesideIcon if text else style.ToolButtonIconOnly
        )
    return button


def menu_button(text, menu, tooltip=""):
    """A button that opens `menu` at once, its text ending in a small triangle."""
    button = QToolButton()
    button.setText(f"{text}  ▾")
    button.setToolTip(tooltip)
    button.setMenu(menu)
    button.setPopupMode(QToolButton.ToolButtonPopupMode.InstantPopup)
    return button


class Elided(QLabel):
    """A line of text that ends in "…" where its room ends; the whole of it in its tooltip."""

    def __init__(self):
        super().__init__()
        self.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)

    def setText(self, text):
        super().setText(text)
        self.setToolTip(text)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setPen(self.palette().color(self.foregroundRole()))
        shown = self.fontMetrics().elidedText(
            self.text(), Qt.TextElideMode.ElideRight, self.width()
        )
        painter.drawText(
            self.rect(), int(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter), shown
        )


class TopBar(QFrame):
    """The top bar's widgets; the window gives it the actions and menus they show."""

    def __init__(self):
        super().__init__()
        self.setObjectName("Bar")
        self.title = sized(Elided(), points=3, bold=True)  # a long title gives way to the buttons
        self.title.setObjectName("Title")
        self.subtitle = Elided()
        self.subtitle.setObjectName("Caption")
        self.left = QHBoxLayout()
        self.left.setSpacing(4)
        self.right = QHBoxLayout()
        self.right.setSpacing(4)
        self._grouped = 0  # the items of `right` before this index are grouped already
        titles = QVBoxLayout()
        titles.setSpacing(0)
        titles.addWidget(self.title)
        titles.addWidget(self.subtitle)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(12, 7, 12, 7)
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
        """Close a group on the right: the buttons added since the last divider become one
        segmented control (the switch between a line, a plane and space), and a gap follows."""
        group = QFrame()
        group.setObjectName("Group")
        inside = QHBoxLayout(group)
        inside.setContentsMargins(2, 2, 2, 2)
        inside.setSpacing(2)
        start = self._grouped
        while self.right.count() > start:
            item = self.right.takeAt(start)
            if item.widget() is not None:
                inside.addWidget(item.widget())
        self.right.addWidget(group)
        self.right.addSpacing(10)
        self._grouped = self.right.count()

    def set_title(self, title, subtitle):
        self.title.setText(title)
        self.subtitle.setText(subtitle)
