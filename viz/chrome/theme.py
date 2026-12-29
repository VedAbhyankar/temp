"""The sandbox's visual system: colour tokens, the type scale, line weights, and the style sheet.

Every colour the chrome and the views draw with is a token here, so the window reads as one
instrument: calm chrome on a pale canvas, a white view that carries the physics, one accent for
what is chosen, and dark ink on white paper throughout (docs/project/plans/sandbox_look.md). The
style sheet is laid over viz.paper's (which gives the palette and Fusion) on the main window, so
every control the window holds takes it: one control height, quiet tabs, slim scroll bars, a
combo box and a menu drawn alike. Nothing here computes or reads the simulation.
"""

import tempfile
from pathlib import Path

from PySide6.QtGui import QColor, QFont

# --- colour ----------------------------------------------------------------------------------

PAPER = "#ffffff"  # the view's ground and the panels'
CANVAS = "#f6f7f9"  # the chrome: the top bar, the run bar, the status bar
RAISED = "#ffffff"  # a card or a control on the chrome
INK = "#15181d"  # text, the axes' names
INK_2 = "#4b5360"  # secondary text: the tier line, captions, tick numbers
INK_3 = "#8a929e"  # tertiary text: units, hints, minor ticks
LINE = "#e3e6eb"  # hairlines between parts, a card's border
LINE_STRONG = "#cdd2d9"  # a control's border
HOVER = "#eceff3"  # a control's ground under the pointer
PRESSED = "#e2e6ec"
GRID_MINOR = "#f0f2f5"
GRID_MAJOR = "#e1e5ea"
AXIS = "#9aa3ae"  # the lines x = 0 and y = 0
ACCENT = "#2458e6"  # the chosen tab, a checked switch, Play, the selection ring
ACCENT_HOVER = "#1d4ccc"
ACCENT_SOFT = "#eaf0fe"
ACCENT_BORDER = "#bfd0fa"
ACCENT_INK = "#1a3fa8"
GROUND_LINE = "#5a4a36"  # the ground's edge
GROUND_FILL = "#b39a78"  # the soil below it, faded with depth
SHADOW = "#0f172a"  # cards' and bodies' shadows, at low opacity
SKY_TOP, SKY_HORIZON = "#ffffff", "#eef2f7"  # the solid view's background, top to horizon

# --- type: one scale of five steps, in points ------------------------------------------------

TYPE = {"tick": 8.5, "label": 9.5, "control": 10.5, "section": 11.5, "title": 13.5}

# --- lines, in pixels ------------------------------------------------------------------------

HAIRLINE = 1.0
AXIS_WIDTH = 1.25
TRAIL_WIDTH = 2.5
CASING = 2.0  # the white casing under an arrow or a trail, wider than it by this much
CASING_ALPHA = 215
RADIUS = 6  # a control's and a card's corner


def colour(token, alpha=None):
    """A token as a QColor, at `alpha` (0 to 255) when given."""
    found = QColor(token)
    if alpha is not None:
        found.setAlpha(int(alpha))
    return found


def font(base, step, bold=False):
    """`base` (a QFont) at the step `step` of the type scale, semibold when `bold`."""
    found = QFont(base)
    found.setPointSizeF(TYPE[step])
    found.setWeight(QFont.Weight.DemiBold if bold else QFont.Weight.Normal)
    return found


def _chevron():
    """The combo box's arrow, a small chevron in ink_2, written once as an SVG file the style
    sheet points to (a style sheet takes an image by its path)."""
    folder = Path(tempfile.gettempdir()) / "physics-engine-theme"
    folder.mkdir(exist_ok=True)
    path = folder / "chevron.svg"
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" width="10" height="6" viewBox="0 0 10 6">'
        f'<path d="M1 1 L5 5 L9 1" fill="none" stroke="{INK_2}" stroke-width="1.5" '
        'stroke-linecap="round" stroke-linejoin="round"/></svg>'
    )
    if not path.exists() or path.read_text() != svg:
        path.write_text(svg)
    return path.as_posix()


def sheet():
    """The style sheet the main window wears over the application's."""
    chevron = _chevron()
    return f"""
QMainWindow, QMainWindow > QWidget {{ background: {CANVAS}; }}
QFrame#Bar {{ background: {CANVAS}; border: none; border-bottom: 1px solid {LINE}; }}
QFrame#RunBar {{ background: {CANVAS}; border: none; border-top: 1px solid {LINE};
    border-bottom: none; }}
QLabel#Title {{ color: {INK}; font-size: {TYPE['title']}pt; font-weight: 600; }}
QFrame#Bar QLabel#Caption {{ color: {INK_2}; font-size: {TYPE['label']}pt; }}
QLabel#Caption, QLabel#Unit, QLabel#Summary {{ color: {INK_2}; }}

QToolButton {{ color: {INK}; background: transparent; border: 1px solid transparent;
    border-radius: {RADIUS}px; padding: 4px 9px; min-height: 18px; }}
QToolButton:hover {{ background: {HOVER}; }}
QToolButton:pressed {{ background: {PRESSED}; }}
QToolButton:checked {{ background: {RAISED}; border-color: {LINE_STRONG}; color: {ACCENT_INK}; }}
QToolButton:disabled {{ color: {INK_3}; }}
QToolButton::menu-indicator {{ image: none; width: 0px; }}
QToolButton#SectionHeader {{ border: none; padding: 8px 2px 6px 2px; font-weight: 600;
    color: {INK}; background: transparent; }}
QToolButton#SectionHeader:hover {{ color: {ACCENT}; background: transparent; }}

QPushButton {{ color: {INK}; background: {RAISED}; border: 1px solid {LINE_STRONG};
    border-radius: {RADIUS}px; padding: 4px 12px; min-height: 18px; }}
QPushButton:hover {{ background: #f8f9fb; border-color: #b9c0ca; }}
QPushButton:pressed {{ background: {PRESSED}; }}
QPushButton:checked {{ background: {ACCENT_SOFT}; border-color: {ACCENT_BORDER};
    color: {ACCENT_INK}; }}
QPushButton:disabled {{ color: {INK_3}; border-color: {LINE}; background: {CANVAS}; }}
QPushButton#Icon {{ padding: 4px 8px; }}
QPushButton#Primary {{ background: {ACCENT}; border: 1px solid {ACCENT_HOVER}; color: {PAPER};
    font-weight: 600; padding: 4px 16px; }}
QPushButton#Primary:hover {{ background: {ACCENT_HOVER}; }}
QPushButton#Primary:pressed, QPushButton#Primary:checked {{ background: {ACCENT_INK};
    border-color: {ACCENT_INK}; color: {PAPER}; }}

QComboBox {{ color: {INK}; background: {RAISED}; border: 1px solid {LINE_STRONG};
    border-radius: {RADIUS}px; padding: 4px 26px 4px 9px; min-height: 18px; }}
QComboBox:hover {{ border-color: #b9c0ca; }}
QComboBox:on {{ border-color: {ACCENT}; }}
QComboBox::drop-down {{ subcontrol-origin: padding; subcontrol-position: center right;
    width: 22px; border: none; }}
QComboBox::down-arrow {{ image: url({chevron}); width: 10px; height: 6px; }}
QComboBox QAbstractItemView {{ background: {PAPER}; border: 1px solid {LINE};
    selection-background-color: {ACCENT_SOFT}; selection-color: {INK}; outline: none;
    padding: 4px; }}

QLineEdit, QSpinBox, QDoubleSpinBox {{ color: {INK}; background: {RAISED};
    border: 1px solid {LINE_STRONG}; border-radius: {RADIUS}px; padding: 4px 8px;
    min-height: 18px; selection-background-color: {ACCENT_SOFT}; selection-color: {INK}; }}
QLineEdit:hover {{ border-color: #b9c0ca; }}
QLineEdit:focus {{ border: 1px solid {ACCENT}; }}
QLineEdit:disabled {{ background: {CANVAS}; color: {INK_3}; }}

QTabWidget::pane {{ border: none; border-top: 1px solid {LINE}; background: {PAPER}; }}
QTabWidget::tab-bar {{ left: 8px; }}
QTabBar {{ background: transparent; }}
QTabBar::tab {{ background: transparent; border: none; border-bottom: 2px solid transparent;
    padding: 8px 12px 7px 12px; margin-right: 2px; color: {INK_2}; }}
QTabBar::tab:hover {{ color: {INK}; }}
QTabBar::tab:selected {{ color: {INK}; border-bottom: 2px solid {ACCENT}; }}

QMenu {{ background: {PAPER}; border: 1px solid {LINE_STRONG}; border-radius: 8px;
    padding: 5px; }}
QMenu::item {{ color: {INK}; padding: 5px 26px 5px 26px; border-radius: 5px; }}
QMenu::item:selected {{ background: {ACCENT_SOFT}; color: {ACCENT_INK}; }}
QMenu::item:disabled {{ color: {INK_3}; }}
QMenu::separator {{ height: 1px; background: {LINE}; margin: 5px 8px; }}
QMenu::indicator {{ width: 14px; height: 14px; left: 6px; }}
QMenuBar {{ background: {CANVAS}; border-bottom: 1px solid {LINE}; color: {INK}; }}
QMenuBar::item {{ padding: 4px 10px; background: transparent; border-radius: 5px; }}
QMenuBar::item:selected {{ background: {HOVER}; }}

QScrollBar:vertical {{ background: transparent; width: 10px; margin: 2px; border: none; }}
QScrollBar:horizontal {{ background: transparent; height: 10px; margin: 2px; border: none; }}
QScrollBar::handle:vertical {{ background: #c9ced6; border-radius: 3px; min-height: 28px; }}
QScrollBar::handle:horizontal {{ background: #c9ced6; border-radius: 3px; min-width: 28px; }}
QScrollBar::handle:hover {{ background: #a9b1bc; }}
QScrollBar::add-line, QScrollBar::sub-line {{ width: 0px; height: 0px; border: none;
    background: none; }}
QScrollBar::add-page, QScrollBar::sub-page {{ background: none; }}

QSplitter::handle {{ background: {LINE}; }}
QSplitter::handle:horizontal {{ width: 1px; }}
QSplitter::handle:vertical {{ height: 1px; }}
QStatusBar {{ background: {CANVAS}; border-top: 1px solid {LINE}; color: {INK_2}; }}
QStatusBar QLabel {{ color: {INK_2}; }}
QToolTip {{ background: {PAPER}; color: {INK}; border: 1px solid {LINE_STRONG};
    border-radius: 5px; padding: 5px 7px; }}

QFrame#Group, QWidget#Group {{ background: {HOVER}; border: none; border-radius: 8px; }}
QFrame#Group QToolButton, QWidget#Group QToolButton {{ padding: 3px 11px; border-radius: 6px; }}
QFrame#Group QToolButton:hover, QWidget#Group QToolButton:hover {{ background: #e2e6ec; }}
QFrame#Group QToolButton:checked, QWidget#Group QToolButton:checked {{ background: {PAPER};
    border: 1px solid {LINE_STRONG}; color: {ACCENT_INK}; }}
QFrame#Section {{ background: {PAPER}; border: none; border-bottom: 1px solid {LINE}; }}
QHeaderView::section {{ background: {CANVAS}; color: {INK_2}; border: none;
    border-bottom: 1px solid {LINE}; border-right: 1px solid {LINE}; padding: 5px 7px; }}
QTableWidget, QTreeWidget, QListWidget {{ border: 1px solid {LINE}; border-radius: {RADIUS}px;
    gridline-color: {GRID_MINOR}; background: {PAPER}; alternate-background-color: #fafbfc; }}
QTextBrowser {{ border: none; background: {PAPER}; }}
QTableWidget::item:selected, QListWidget::item:selected, QTreeWidget::item:selected {{
    background: {ACCENT_SOFT}; color: {INK}; }}
QCheckBox, QRadioButton {{ color: {INK}; spacing: 6px; }}
QFrame#Card {{ background: {PAPER}; border: 1px solid {LINE}; border-radius: 10px; }}
QFrame#Card:hover {{ border-color: {ACCENT_BORDER}; background: #fbfcff; }}
QFrame#Card[current="true"] {{ border: 2px solid {ACCENT}; }}
"""


def apply(widget):
    """Give `widget` (the main window) and every control in it the theme's style sheet."""
    widget.setStyleSheet(sheet())
