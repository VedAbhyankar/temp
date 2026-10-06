"""The Universe panel: the assumptions a scene may bend, each with its control (A0.41).

Each bendable assumption has a group of its own: our universe's rule; the parameter that
bends it, typed or chosen, with its allowed range in the tooltip; and this universe's rule,
in purple while it is bent. A bend chosen before a run is greyed out once the run has
begun. Above the groups, a line names what this universe bends, and Back to our universe
gives every assumption our rule again (resetting the run first where a bend is chosen before
a run). The same line, bent_text, shows in the run bar and over the view. Every row is the simulation's (readings.universe), and every control is one of the
Scene's own calls, bend and unbend, made through the window; the panel computes nothing.
"""

from PySide6.QtCore import QEvent, QObject
from PySide6.QtGui import QColor
from PySide6.QtWidgets import (
    QComboBox,
    QToolButton,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)

from viz.widgets import BENT_COLOUR, caption


def bent_text(rows):
    """What the scene's universe bends, as a short line and a tooltip; ("", "") for ours."""
    bent = [row for row in rows if row["bent"]]
    if not bent:
        return "", ""
    short = "Bent: " + ", ".join(f"{row['id']} {row['parameter']} {row['value']}" for row in bent)
    tip = "\n".join(f"{row['id']} {row['title']}: {row['rule']} (ours: {row['ours']})"
                     for row in bent)  # fmt: skip
    return short, f"This universe bends what ours keeps (A0.41).\n{tip}"


class BentBadge(QToolButton):
    """The universe's bends over the top of the view, centred between its title and its key,
    in purple; hidden in ours.
    A click opens the Universe panel."""

    MARGIN = 8

    def __init__(self, over, opened):
        super().__init__(over)
        self.setObjectName("Bent")
        self.over = over
        self.clicked.connect(opened)
        self.hide()
        self._follower = _Follower(self)
        over.installEventFilter(self._follower)

    def show_bent(self, short, tip):
        self.setText(short)
        self.setToolTip(f"{tip}\n\nClick to open the Universe panel." if tip else "")
        self.setVisible(bool(short))
        if short:
            self.adjustSize()
            self.place()
            self.raise_()

    def place(self):
        """Keep to the middle of the view's top edge, whatever its size."""
        width = min(self.sizeHint().width(), max(self.over.width() - 2 * self.MARGIN, 40))
        self.resize(width, self.sizeHint().height())
        self.move((self.over.width() - width) // 2, self.MARGIN)


class _Follower(QObject):
    """Moves the badge when the view it sits over changes size."""

    def __init__(self, badge):
        super().__init__(badge)
        self.badge = badge

    def eventFilter(self, watched, event):
        if event.type() == QEvent.Type.Resize and self.badge.isVisible():
            self.badge.place()
        return False


class UniversePanel(QWidget):
    """A group per bendable assumption: our rule, its control, this universe's rule."""

    def __init__(self, sandbox):
        super().__init__()
        self.sandbox = sandbox
        self.groups = {}
        self.box = QWidget()
        self.layout_ = QVBoxLayout(self.box)
        intro = QLabel(
            "Alternate universes. Bend an assumption, and the code that enforces it "
            "applies the bent rule; the Laws table says which law the bend gives up."
        )
        intro.setWordWrap(True)
        self.layout_.addWidget(intro)
        top = QHBoxLayout()
        self.summary = caption("Our universe: nothing is bent.")
        top.addWidget(self.summary, 1)
        self.ours_button = QPushButton("Back to our universe")
        self.ours_button.setToolTip(
            "Give every bent assumption our universe's rule again; a bend chosen before a run "
            "resets the run first"
        )
        self.ours_button.clicked.connect(lambda _=False: self.sandbox.unbend_all())
        top.addWidget(self.ours_button)
        self.layout_.addLayout(top)
        self.layout_.addStretch(1)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setWidget(self.box)
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.addWidget(scroll)

    def _group(self, row):
        """The group of one bendable assumption, made once."""
        group = QGroupBox(f"{row['id']}  {row['title']} (Tier {row['tier']})")
        group.setToolTip(row["meaning"])
        layout = QVBoxLayout(group)
        ours = QLabel(f"Ours: {row['ours']}.")
        ours.setWordWrap(True)
        layout.addWidget(ours)
        line = QHBoxLayout()
        line.addWidget(QLabel(row["parameter"].capitalize() + ":"))
        if row["kind"] in ("choice", "switch"):
            control = QComboBox()
            for choice in row["choices"] or ["on", "off"]:
                control.addItem(choice, choice)
            control.activated.connect(
                lambda index, i=row["id"], c=control: self.sandbox.bend(i, c.itemData(index))
            )
        else:
            control = QLineEdit()
            control.editingFinished.connect(lambda i=row["id"], c=control: self._typed(i, c.text()))
        control.setToolTip(f"{row['parameter'].capitalize()}: {row['allowed']}; chosen "
                           f"{row['when']}")  # fmt: skip
        line.addWidget(control, 1)
        restore = QPushButton("Ours")
        restore.setToolTip(f"Give {row['id']} our universe's rule again: {row['ours_value']}")
        restore.clicked.connect(lambda _=False, i=row["id"]: self.sandbox.unbend(i))
        line.addWidget(restore)
        layout.addLayout(line)
        here = QLabel()
        here.setWordWrap(True)
        layout.addWidget(here)
        self.layout_.insertWidget(self.layout_.count() - 1, group)
        return {"group": group, "control": control, "here": here, "restore": restore,
                "row": row}  # fmt: skip

    def _typed(self, assumption_id, text):
        found = self.groups[assumption_id]
        if text.strip() and text != found["row"]["value"]:
            self.sandbox.bend(assumption_id, text)

    def refresh(self, rows, at_start):
        """Show every bendable assumption as the scene's universe has it."""
        short, tip = bent_text(rows)
        self.summary.setText(short or "Our universe: nothing is bent.")
        self.summary.setToolTip(tip)
        self.summary.setStyleSheet(f"color: {BENT_COLOUR};" if short else "")
        self.ours_button.setEnabled(bool(short))
        for row in rows:
            found = self.groups.get(row["id"]) or self._group(row)
            self.groups[row["id"]] = found
            found["row"] = row
            control = found["control"]
            control.blockSignals(True)
            if isinstance(control, QComboBox):
                control.setCurrentIndex(control.findData(row["value"]))
            elif not control.hasFocus():
                control.setText(row["value"])
            control.blockSignals(False)
            free = at_start or row["when"] != "before a run"
            control.setEnabled(free)
            found["restore"].setEnabled(free and row["bent"])
            found["here"].setText(
                f"This universe: {row['rule']}." if row["bent"] else "This universe: ours."
            )
            colour = BENT_COLOUR if row["bent"] else "#000000"
            found["here"].setStyleSheet(f"color: {QColor(colour).name()};")

    def rows(self):
        """Each group as text: [title, value, this universe's rule]."""
        return [
            [found["group"].title(), found["row"]["value"], found["here"].text()]
            for found in self.groups.values()
        ]
