"""The bound A5.27 leaves out, over the view of a scene on a planet's ground.

The scene's planet does not turn. A line at the bottom right of the view names the most its
turning would add to a body's acceleration (`turning_left_out`), while a planet pulls a body.
"""

from PySide6.QtCore import QEvent, QObject
from PySide6.QtWidgets import QToolButton

from viz.formatting import figure_text


def left_out(snapshot):
    """(figure, body's name) of the largest bound A5.27 leaves out, or (None, "")."""
    pulled = [b for b in snapshot["objects"] if b.get("turning_left_out") is not None]
    most = max(pulled, key=lambda b: b["turning_left_out"]["value"], default=None)
    return (None, "") if most is None else (most["turning_left_out"], most["name"])


def turning_line(snapshot):
    """('Planet's turning left out (A5.27): at most 0.0339 m/s²', tip), or ('', '')."""
    bound, name = left_out(snapshot)
    if bound is None:
        return "", ""
    short = f"Planet's turning left out (A5.27): at most {figure_text(bound, 3, ranges=False)}"
    tip = (
        f"The planet does not turn in this scene (A5.27). Its turning would add at most "
        f"{figure_text(bound, 3, ranges=False)} to the acceleration of {name}: the centrifugal "
        "pull Omega squared r plus the Coriolis pull 2 Omega v. The bound is outside every range "
        "shown.\n\nClick to open the Environment."
    )
    return short, tip


class TurningNote(QToolButton):
    """The bound, at the bottom right of the view it sits over."""

    MARGIN = 8

    def __init__(self, over, opened):
        super().__init__(over)
        self.setObjectName("TurningNote")
        self.over = over
        self.clicked.connect(opened)
        self.hide()
        self._follower = _Follower(self)
        over.installEventFilter(self._follower)

    def show_note(self, short, tip):
        self.setText(short)
        self.setToolTip(tip)
        self.setVisible(bool(short))
        if short:
            self.adjustSize()
            self.place()
            self.raise_()

    def place(self):
        width = min(self.sizeHint().width(), max(self.over.width() - 2 * self.MARGIN, 40))
        self.resize(width, self.sizeHint().height())
        self.move(
            self.over.width() - width - self.MARGIN,
            self.over.height() - self.height() - 2 * self.MARGIN - 18,
        )


class _Follower(QObject):
    """Moves the note when the view it sits over changes size."""

    def __init__(self, note):
        super().__init__(note)
        self.note = note

    def eventFilter(self, watched, event):
        if event.type() == QEvent.Type.Resize and self.note.isVisible():
            self.note.place()
        return False
