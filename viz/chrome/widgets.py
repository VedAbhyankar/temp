"""The small widgets every panel shares.

A field with its unit, a row of one field per component, a vector typed as a length and its
angles, a read-only table, a section that folds under its title with a one-line summary beside
it, and a segmented switch of a few choices. None of them computes anything: each shows text it
is given and passes on what is typed.
"""

from PySide6.QtCore import QSize, Qt, Signal
from PySide6.QtGui import QFont
from PySide6.QtWidgets import (
    QAbstractItemView,
    QButtonGroup,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QScrollArea,
    QSizePolicy,
    QTableWidget,
    QTableWidgetItem,
    QToolButton,
    QVBoxLayout,
    QWidget,
)

from simulation.epistemic.inputs import UNIT_SYMBOLS
from viz.chrome.formatting import component_names, unit_symbol
from viz.chrome.icons import icon
from viz.chrome.theme import INK_2 as QUIET

VERDICT_COLOURS = {True: "#1b7f3b", False: "#b3261e", None: "#8a6d00"}
BENT_COLOUR = "#6a3d9a"  # an assumption the scene's universe bends (A0.43)


def field(placeholder=""):
    """A line to type in, its placeholder saying what goes there."""
    found = QLineEdit()
    found.setPlaceholderText(placeholder)
    return found


def caption(text="", wrap=True):
    """A quiet line of explanation."""
    label = QLabel(text)
    label.setObjectName("Caption")
    label.setWordWrap(wrap)
    return label


def sized(widget, points=0, bold=False):
    """`widget` with its font `points` larger than the application's, and bold if asked."""
    font = QFont(widget.font())
    if points:
        font.setPointSizeF(font.pointSizeF() + points)
    font.setBold(bold)
    widget.setFont(font)
    return widget


def unit_label(role):
    """The unit of a field for `role`, as the sandbox writes it: N for a force."""
    label = QLabel(unit_symbol(UNIT_SYMBOLS[role]))
    label.setObjectName("Unit")
    return label


def with_unit(line, role):
    """`line` with its unit after it."""
    row = QWidget()
    layout = QHBoxLayout(row)
    layout.setContentsMargins(0, 0, 0, 0)
    layout.setSpacing(4)
    layout.addWidget(line, 1)
    layout.addWidget(unit_label(role))
    return row


def components_row(stem, role):
    """A row of three fields, one per axis, each named, then the unit.

    Returns the row, the third axis's widgets (hidden in a scene of two axes) and the fields.
    """
    row = QWidget()
    layout = QHBoxLayout(row)
    layout.setContentsMargins(0, 0, 0, 0)
    layout.setSpacing(3)
    fields, third = [], []
    for axis, name in enumerate(component_names(stem, 3)):
        label, line = QLabel(name), field(name)
        label.setObjectName("Unit")
        line.setMinimumWidth(44)
        layout.addWidget(label)
        layout.addWidget(line, 1)
        fields.append(line)
        if axis == 2:
            third += [label, line]
    layout.addWidget(unit_label(role))
    return row, third, fields


def direction_row(length, angles, labels, role, button):
    """A vector typed as its length, with `button` beside it, and its direction below it.

    The direction is one or two angles in degrees, each after its label. Returns the row and
    the second angle's widgets, which only a scene of three axes shows.
    """
    row = QWidget()
    grid = QGridLayout(row)
    grid.setContentsMargins(0, 0, 0, 0)
    grid.setHorizontalSpacing(3)
    grid.addWidget(length, 0, 0, 1, 2)
    grid.addWidget(unit_label(role), 0, 2)
    grid.addWidget(button, 0, 3, 1, 3)
    second_degrees = QLabel("°")
    for column, widget in enumerate(
        (labels[0], angles[0], QLabel("°"), labels[1], angles[1], second_degrees)
    ):
        grid.addWidget(widget, 1, column)
    return row, [labels[1], angles[1], second_degrees]


def table(headings):
    """A read-only table with these column headings, rows selected whole."""
    found = QTableWidget(0, len(headings))
    found.setHorizontalHeaderLabels(headings)
    found.verticalHeader().setVisible(False)
    found.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
    found.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
    found.setShowGrid(False)
    found.setAlternatingRowColors(True)
    found.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)
    found.horizontalHeader().setStretchLastSection(True)
    found.horizontalHeader().setDefaultAlignment(Qt.AlignmentFlag.AlignLeft)
    return found


def set_row(found, row, texts, tooltip=""):
    """Write `texts` into a table's row, each cell's tooltip the text or `tooltip`."""
    for column, text in enumerate(texts):
        item = found.item(row, column)
        if item is None:
            item = QTableWidgetItem()
            found.setItem(row, column, item)
        item.setText(text)
        item.setToolTip(tooltip or text)
    return found.item(row, 0)


def set_headings(found, headings):
    """Give a table these column headings, if it has others."""
    shown = [found.horizontalHeaderItem(c) for c in range(found.columnCount())]
    if [item.text() if item else "" for item in shown] != headings:
        found.setColumnCount(len(headings))
        found.setHorizontalHeaderLabels(headings)


def fit_rows(found, most=10, least=1):
    """Make a table as tall as its rows, `least` to `most` of them; past `most` it scrolls."""
    shown = min(found.rowCount(), most)
    height = sum(found.rowHeight(r) for r in range(shown))
    height += max(least - shown, 0) * found.verticalHeader().defaultSectionSize()
    header = found.horizontalHeader().sizeHint().height()
    bar = found.horizontalScrollBar().sizeHint().height()  # room for a sideways scroll bar
    found.setFixedHeight(header + height + bar + 2 * found.frameWidth())


def rows(found):
    """A table's cells as text, row by row."""
    return [
        [found.item(r, c).text() for c in range(found.columnCount())]
        for r in range(found.rowCount())
    ]


class Section(QFrame):
    """A titled part of a panel that folds: its title, a summary of it beside the title, and
    its content below while it is open."""

    toggled = Signal(bool)

    def __init__(self, title, expanded=True, summary=""):
        super().__init__()
        self.setObjectName("Section")
        self.header = QToolButton()
        self.header.setObjectName("SectionHeader")
        self.header.setText(title)
        self.header.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextBesideIcon)
        self.header.setIconSize(QSize(12, 12))
        self.header.setCursor(Qt.CursorShape.PointingHandCursor)
        self.summary = QLabel(summary)
        self.summary.setObjectName("Summary")
        self.summary.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        self.summary.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)
        top = QHBoxLayout()
        top.setContentsMargins(0, 0, 0, 0)
        top.addWidget(self.header)
        top.addWidget(self.summary, 1)
        self.content = QWidget()
        self.layout_ = QVBoxLayout(self.content)
        self.layout_.setContentsMargins(18, 0, 2, 10)
        self.layout_.setSpacing(6)
        outer = QVBoxLayout(self)
        outer.setContentsMargins(4, 0, 4, 0)
        outer.setSpacing(0)
        outer.addLayout(top)
        outer.addWidget(self.content)
        self.header.clicked.connect(lambda: self.set_expanded(not self.expanded))
        self.expanded = None
        self.set_expanded(expanded)

    def add(self, item, stretch=0):
        """Add a widget or a layout to the content."""
        if isinstance(item, QWidget):
            self.layout_.addWidget(item, stretch)
        else:
            self.layout_.addLayout(item, stretch)
        return item

    def set_summary(self, text, colour=None):
        """The one line beside the title, which says what the section holds when folded."""
        self.summary.setText(text)
        self.summary.setToolTip(text)
        self.summary.setStyleSheet(f"color: {colour};" if colour else "")

    def set_expanded(self, expanded):
        expanded = bool(expanded)
        if expanded == self.expanded:
            return
        self.expanded = expanded
        self.content.setVisible(expanded)
        self.header.setIcon(icon("down" if expanded else "right", QUIET))
        self.toggled.emit(expanded)


class Segmented(QWidget):
    """A few choices side by side, one of them chosen, as a row of buttons."""

    changed = Signal(object)

    def __init__(self):
        super().__init__()
        self.setObjectName("Group")  # drawn as one control (viz.theme)
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.setSizePolicy(QSizePolicy.Policy.Maximum, QSizePolicy.Policy.Fixed)
        self.group = QButtonGroup(self)
        self.group.setExclusive(True)
        self.buttons = {}
        self._layout = QHBoxLayout(self)
        self._layout.setContentsMargins(2, 2, 2, 2)
        self._layout.setSpacing(2)
        self.group.buttonClicked.connect(lambda button: self.changed.emit(button.property("key")))

    def add(self, key, text, tooltip=""):
        button = QToolButton()
        button.setText(text)
        button.setToolTip(tooltip)
        button.setCheckable(True)
        button.setProperty("key", key)
        self.group.addButton(button)
        self._layout.addWidget(button)
        self.buttons[key] = button
        if len(self.buttons) == 1:
            button.setChecked(True)
        return button

    def current(self):
        button = self.group.checkedButton()
        return None if button is None else button.property("key")

    def set_current(self, key):
        if key in self.buttons:
            self.buttons[key].setChecked(True)

    def set_shown(self, key, shown):
        self.buttons[key].setVisible(shown)


class UpAndDown(QScrollArea):
    """A scroll area that scrolls up and down only, as wide as its content needs."""

    def __init__(self, content):
        super().__init__()
        self.setWidgetResizable(True)
        self.setFrameShape(QFrame.Shape.NoFrame)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.setWidget(content)

    def minimumSizeHint(self):
        wide = self.widget().minimumSizeHint().width() + self.verticalScrollBar().sizeHint().width()
        return QSize(wide, super().minimumSizeHint().height())

    def sizeHint(self):
        """The content's own: given the room, the area shows it all, unscrolled."""
        hint = self.widget().sizeHint()
        return QSize(hint.width() + self.verticalScrollBar().sizeHint().width(), hint.height())


class Squeezable(QWidget):
    """A scroll area's content that, at a given width, asks only for its least height, so its
    tables give up room before the area scrolls."""

    def heightForWidth(self, width):
        return self.layout().totalMinimumHeightForWidth(width)
