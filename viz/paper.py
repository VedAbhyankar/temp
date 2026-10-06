"""Dark ink on white paper in every window, whatever colour scheme the system
is in. A Mac in dark mode would otherwise draw the views, the readings and the
explainers as light text on black, and the arrows and paths, chosen for paper,
would sink into it.

The application is told to use the light colour scheme, so the platform's own
controls draw light, and is given the palette below, so every widget that
paints from the palette (the views paint their ground in Base and their lines
and labels in Text) has paper and ink in every colour group.
"""

from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QGuiApplication, QPalette

PAPER = "#ffffff"
INK = "#1c1c1c"
FADED_INK = "#6a6a6a"  # placeholder text, and every text of a disabled control
LINK = "#0b57a4"
VISITED_LINK = "#6b3fa0"
SELECTION = "#cfe3fb"  # the selected text's or row's ground; the ink stays dark on it

_ROLES = {
    QPalette.ColorRole.Window: "#f3f3f3",
    QPalette.ColorRole.WindowText: INK,
    QPalette.ColorRole.Base: PAPER,
    QPalette.ColorRole.AlternateBase: "#f6f6f6",
    QPalette.ColorRole.Text: INK,
    QPalette.ColorRole.Button: "#ececec",
    QPalette.ColorRole.ButtonText: INK,
    QPalette.ColorRole.BrightText: "#b3261e",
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
    """Give the running application, or `app`, the light colour scheme and the
    paper palette."""
    app = app or QGuiApplication.instance()
    if app is None:
        return
    app.styleHints().setColorScheme(Qt.ColorScheme.Light)
    app.setPalette(paper_palette())
