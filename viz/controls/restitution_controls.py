"""The restitution of contacts (Tier 7): the scene's coefficient, and a pair's own.

The scene's restitution e holds for every pair of bodies without one of its own; a pair's own
replaces it for those two bodies, and Clear gives the pair the scene's again. Each is a plain
number within 0 (the points stay together) and 1 (elastic), chosen before a run (A7.14).
Every value shown is the simulation's (readings.snapshot's restitution and pair_restitutions).
"""

from PySide6.QtWidgets import (
    QComboBox,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from viz.chrome.formatting import figure_text, number
from viz.chrome.icons import dot
from viz.chrome.widgets import caption, field

BEFORE_A_RUN = "Chosen before a run: Reset to change it"
SCENE_TIP = (
    "The coefficient of restitution of every pair without its own, within 0 (the points stay "
    "together) and 1 (elastic) (A7.14)"
)
LAW_TIP = (
    "The ice law of Bridges, Hatzes and Lin: e falls with each impact's normal speed (A7.23); "
    "Constant gives back a typed e"
)
LAW_NAME = "ice law"  # the scene field's text when the scene's e is the law
PAIR_TIP = (
    "This pair's own coefficient of restitution, within 0 and 1, in place of the scene's (A7.14); "
    "Clear gives the pair the scene's again"
)


def restitution_text(figure):
    """A restitution as the sandbox writes it: its value, or the law's words for a law (A7.23)."""
    if figure.get("law"):
        return figure["law"]["text"]
    return figure_text(figure, 4)


def _number_or_none(text):
    """The number a field's text reads as, or None: to tell an edit from a field left."""
    try:
        return float(text.strip().replace("−", "-"))
    except ValueError:
        return None


class RestitutionControls(QWidget):
    """The scene's restitution, typed; a pair chosen and its own restitution set or cleared."""

    def __init__(self, sandbox):
        super().__init__()
        self.sandbox = sandbox
        self.scene_field = field("e")
        self.scene_field.setMaximumWidth(80)
        self.scene_field.setToolTip(SCENE_TIP)
        self.law_button = QPushButton("Ice law")
        self.law_button.setToolTip(LAW_TIP)
        self.first, self.second = QComboBox(), QComboBox()
        for combo in (self.first, self.second):
            combo.setToolTip("A body of the pair")
            combo.setSizeAdjustPolicy(
                QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon
            )
            combo.setMinimumContentsLength(8)
        self.pair_field = field("e")
        self.pair_field.setMaximumWidth(80)
        self.pair_field.setToolTip(PAIR_TIP)
        self.set_button = QPushButton("Set")
        self.set_button.setToolTip("Give this pair its own restitution")
        self.clear_button = QPushButton("Clear")
        self.clear_button.setToolTip("Give this pair the scene's restitution again")
        self.pairs = caption()
        pair = QHBoxLayout()
        pair.setSpacing(6)
        for widget in (self.first, QLabel("and"), self.second):
            pair.addWidget(widget, 0 if isinstance(widget, QLabel) else 1)
        own = QHBoxLayout()
        own.setSpacing(6)
        for widget in (self.pair_field, self.set_button, self.clear_button):
            own.addWidget(widget)
        own.addStretch(1)
        every = QHBoxLayout()
        every.setSpacing(6)
        every.addWidget(self.scene_field)
        every.addWidget(caption("for every pair without its own", wrap=False))
        every.addWidget(self.law_button)
        every.addStretch(1)
        form = QFormLayout()
        form.setContentsMargins(0, 0, 0, 0)
        form.setVerticalSpacing(5)
        form.addRow("Restitution e", every)
        form.addRow("A pair", pair)
        form.addRow("Its own e", own)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 4, 0, 0)
        layout.setSpacing(4)
        layout.addLayout(form)
        layout.addWidget(self.pairs)
        self._shown_scene = None
        self._bodies = None
        self.scene_field.editingFinished.connect(self._scene_typed)
        self.law_button.clicked.connect(self._law_chosen)
        self.set_button.clicked.connect(self._pair_set)
        self.pair_field.returnPressed.connect(self._pair_set)
        self.clear_button.clicked.connect(self._pair_cleared)
        self.first.activated.connect(lambda _: self._show_pair())
        self.second.activated.connect(lambda _: self._show_pair())
        self._pair_rows = []

    def refresh(self, snapshot, at_start):
        """Show the scene's restitution and each pair's own, as the snapshot reads them."""
        e = snapshot["restitution"]
        self._shown_scene = LAW_NAME if e.get("law") else number(e["value"], 10)
        if not self.scene_field.hasFocus():
            self.scene_field.setText(self._shown_scene)
        self._pair_rows = snapshot["pair_restitutions"]
        bodies = [(b["id"], b["name"], b["color"]) for b in snapshot["objects"]]
        if bodies != self._bodies:
            self._bodies = bodies
            for index, combo in enumerate((self.first, self.second)):
                chosen = combo.currentData()
                combo.clear()
                for object_id, name, colour in bodies:
                    combo.addItem(dot(colour), name, object_id)
                found = combo.findData(chosen)
                combo.setCurrentIndex(found if found >= 0 else min(index, combo.count() - 1))
        for widget in (self.scene_field, self.pair_field, self.set_button, self.clear_button,
                       self.first, self.second):  # fmt: skip
            widget.setEnabled(at_start)
        self.scene_field.setToolTip(SCENE_TIP if at_start else BEFORE_A_RUN)
        self.pair_field.setToolTip(PAIR_TIP if at_start else BEFORE_A_RUN)
        self.pairs.setText(
            "Pairs with their own: "
            + "; ".join(
                f"{' and '.join(row['bodies'])}, e = {restitution_text(row['e'])}"
                for row in self._pair_rows
            )
            if self._pair_rows
            else "No pair has its own restitution."
        )
        self._show_pair()

    def _show_pair(self):
        """The chosen pair's own restitution in its field, blank when it has none."""
        if self.pair_field.hasFocus():
            return
        chosen = {self.first.currentData(), self.second.currentData()}
        own = next((row for row in self._pair_rows if set(row["ids"]) == chosen), None)
        self.pair_field.setText(
            "" if own is None or own["e"].get("law") else number(own["e"]["value"], 10)
        )

    def _law_chosen(self):
        """The scene's restitution becomes the ice law, chosen before a run (A7.23)."""
        self.sandbox.set_restitution(LAW_NAME)

    def _scene_typed(self):
        text = self.scene_field.text()
        if text == self._shown_scene or _number_or_none(text) == _number_or_none(
            self._shown_scene or ""
        ):
            return
        if not self.sandbox.set_restitution(text):
            self.scene_field.setText(self._shown_scene or "")

    def _pair_set(self):
        self.sandbox.set_pair_restitution(
            self.first.currentData(), self.second.currentData(), self.pair_field.text()
        )

    def _pair_cleared(self):
        self.sandbox.set_pair_restitution(self.first.currentData(), self.second.currentData(), "")
