"""Dark ink on white paper in every window, whatever colour scheme the system is in.

A Mac in dark mode would otherwise draw the views, the readings and the explainers as light
text on black, and the arrows and paths, chosen for paper, would sink into it. The application
uses Qt's Fusion style, the light colour scheme and the palette below, so every widget that
paints from the palette (the views paint their ground in Base and their lines in Text) has paper
and ink in every colour group. A style sheet gives the controls one look: white panels, a pale
grey for the bars around the view, hairlines between the parts, and one accent colour.
"""

from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QGuiApplication, QPalette
from PySide6.QtWidgets import QApplication

PAPER = "#ffffff"
INK = "#1c1c1c"
FADED_INK = "#6a6a6a"  # placeholder text, and every text of a disabled control
QUIET = "#5b616b"  # captions, units and the names of columns
LINK = "#0b57a4"
VISITED_LINK = "#6b3fa0"
SELECTION = "#cfe3fb"  # the selected text's or row's ground; the ink stays dark on it
CHROME = "#f5f6f8"  # the bars around the view: the top bar, the run bar, the status bar
LINE = "#e2e5e9"  # the hairlines between the parts
ACCENT = "#1f6feb"  # the chosen tab, the checked switch, the Play button
ACCENT_SOFT = "#e3edfd"  # a checked button's ground, a selected row's
BAD = "#b3261e"  # a refusal, a broken law
BENT = "#6a3d9a"  # an assumption the scene's universe bends (A0.41)

_ROLES = {
    QPalette.ColorRole.Window: PAPER,
    QPalette.ColorRole.WindowText: INK,
    QPalette.ColorRole.Base: PAPER,
    QPalette.ColorRole.AlternateBase: "#f7f8fa",
    QPalette.ColorRole.Text: INK,
    QPalette.ColorRole.Button: "#f3f4f6",
    QPalette.ColorRole.ButtonText: INK,
    QPalette.ColorRole.BrightText: BAD,
    QPalette.ColorRole.PlaceholderText: FADED_INK,
    QPalette.ColorRole.Link: LINK,
    QPalette.ColorRole.LinkVisited: VISITED_LINK,
    QPalette.ColorRole.Highlight: SELECTION,
    QPalette.ColorRole.HighlightedText: INK,
    QPalette.ColorRole.ToolTipBase: "#fffbe6",
    QPalette.ColorRole.ToolTipText: INK,
    QPalette.ColorRole.Light: PAPER,
    QPalette.ColorRole.Midlight: "#e4e4e4",
    QPalette.ColorRole.Mid: "#b8b8b8",
    QPalette.ColorRole.Dark: "#8a8a8a",
    QPalette.ColorRole.Shadow: "#4a4a4a",
}
_DISABLED = (
    QPalette.ColorRole.WindowText,
    QPalette.ColorRole.Text,
    QPalette.ColorRole.ButtonText,
)

SHEET = f"""
QMainWindow {{ background: {PAPER}; }}
QFrame#Bar {{ background: {CHROME}; border: none; border-bottom: 1px solid {LINE}; }}
QFrame#RunBar {{ background: {CHROME}; border: none; border-top: 1px solid {LINE};
    border-bottom: 1px solid {LINE}; }}
QFrame#Rail {{ background: {CHROME}; border: none; border-bottom: 1px solid {LINE}; }}
QListWidget#TierRail {{ background: {CHROME}; border: none; border-right: 1px solid {LINE};
    border-radius: 0px; padding: 14px 6px; }}
QListWidget#TierRail::item {{ padding: 5px 8px; border-radius: 6px; color: {INK}; }}
QListWidget#TierRail::item:disabled {{ color: {FADED_INK}; }}
QListWidget#TierRail::item:selected {{ background: {ACCENT_SOFT}; color: #0b3d91; }}
QTabWidget::pane {{ border: none; border-top: 1px solid {LINE}; }}
QTabWidget::tab-bar {{ left: 6px; }}
QTabBar::tab {{ background: transparent; border: none; padding: 7px 11px 6px 11px;
    margin-right: 1px; color: {QUIET}; }}
QTabBar::tab:hover {{ color: {INK}; }}
QTabBar::tab:selected {{ color: {INK}; border-bottom: 2px solid {ACCENT}; }}
QToolButton {{ border: 1px solid transparent; border-radius: 6px; padding: 4px 7px; }}
QToolButton:hover {{ background: #eceef2; border-color: #dcdfe4; }}
QToolButton:checked {{ background: {ACCENT_SOFT}; border-color: #b9cff7; color: #0b3d91; }}
QToolButton::menu-indicator {{ image: none; width: 0px; }}
QPushButton {{ border: 1px solid #cfd4db; border-radius: 6px; padding: 4px 12px;
    background: {PAPER}; }}
QPushButton:hover {{ background: #f3f5f8; }}
QPushButton:pressed {{ background: #e8ebf0; }}
QPushButton:disabled {{ color: #9aa0a8; border-color: {LINE}; }}
QPushButton#Icon {{ padding: 4px 7px; }}
QPushButton#Primary {{ background: {ACCENT}; border-color: {ACCENT}; color: {PAPER};
    font-weight: 600; }}
QPushButton#Primary:hover {{ background: #1a5fd0; }}
QPushButton#Primary:checked {{ background: #0b3d91; border-color: #0b3d91; }}
QLineEdit {{ border: 1px solid #cfd4db; border-radius: 5px; padding: 3px 5px;
    background: {PAPER}; selection-background-color: {SELECTION}; }}
QLineEdit:focus {{ border-color: {ACCENT}; }}
QLineEdit:disabled {{ background: {CHROME}; color: #9aa0a8; }}
QHeaderView::section {{ background: {CHROME}; color: {QUIET}; border: none;
    border-bottom: 1px solid {LINE}; border-right: 1px solid #eceef2; padding: 4px 6px; }}
QTableWidget, QTreeWidget, QListWidget, QTextBrowser {{ border: 1px solid {LINE};
    border-radius: 6px; gridline-color: #eef0f3; background: {PAPER}; }}
QTableWidget::item:selected, QListWidget::item:selected, QTreeWidget::item:selected {{
    background: {ACCENT_SOFT}; color: {INK}; }}
QListWidget::item {{ padding: 3px 4px; }}
QSplitter::handle {{ background: {LINE}; }}
QStatusBar {{ background: {CHROME}; border-top: 1px solid {LINE}; }}
QScrollArea {{ border: none; background: transparent; }}
QToolTip {{ background: #fffbe6; color: {INK}; border: 1px solid #d8cfa8; padding: 4px; }}
QMenuBar {{ background: {CHROME}; border-bottom: 1px solid {LINE}; }}
QMenuBar::item {{ padding: 4px 10px; background: transparent; }}
QMenuBar::item:selected {{ background: {ACCENT_SOFT}; border-radius: 4px; }}
QFrame#Card {{ background: {PAPER}; border: 1px solid {LINE}; border-radius: 8px; }}
QFrame#Card:hover {{ border-color: #8fb3f3; background: #fafcff; }}
QFrame#Card[current="true"] {{ border: 2px solid {ACCENT}; }}
QFrame#Section {{ background: {PAPER}; border: none; border-bottom: 1px solid #eceef2; }}
QToolButton#SectionHeader {{ border: none; padding: 7px 2px 5px 2px; font-weight: 600; }}
QToolButton#SectionHeader:hover {{ background: transparent; color: {ACCENT}; }}
QLabel#Caption, QLabel#Unit, QLabel#Summary {{ color: {QUIET}; }}
QLabel#Heading {{ font-weight: 600; }}
QToolButton#Flag {{ color: {BAD}; font-weight: 600; }}
QToolButton#TurningNote {{ color: {QUIET}; background: {PAPER}; border: 1px solid {LINE};
    border-radius: 4px; padding: 2px 8px; }}
QToolButton#Bent {{ color: {BENT}; font-weight: 600; background: {PAPER};
    border: 1px solid {BENT}; border-radius: 4px; padding: 2px 8px; }}
"""


def paper_palette():
    """Every role that shows text or its ground, the same in every colour group;
    a disabled control's text faded."""
    palette = QPalette()
    for role, colour in _ROLES.items():
        palette.setColor(role, QColor(colour))
    for role in _DISABLED:
        palette.setColor(QPalette.ColorGroup.Disabled, role, QColor(FADED_INK))
    return palette


def use_paper(app=None):
    """Give the running application, or `app`, Fusion, the light colour scheme, the paper
    palette and the style sheet."""
    app = app or QGuiApplication.instance()
    if app is None:
        return
    app.styleHints().setColorScheme(Qt.ColorScheme.Light)
    if isinstance(app, QApplication):
        if app.style().name().lower() != "fusion":
            QApplication.setStyle("Fusion")
        if app.styleSheet() != SHEET:
            app.setStyleSheet(SHEET)
    app.setPalette(paper_palette())
