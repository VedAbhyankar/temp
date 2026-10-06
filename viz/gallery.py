"""The preset gallery: every preset as a card, grouped by tier, each with its one-line
description; a click loads it. A card says the space it is drawn in, and whether the preset sets
its theory beside measurements. A search line narrows the cards to those whose name, description
or key holds the words typed, and the tier buttons jump to a tier.
"""

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QScrollArea,
    QToolButton,
    QVBoxLayout,
    QWidget,
)

from viz.widgets import caption, sized

TIERS = {
    0: "scalar kinematics",
    1: "vector kinematics",
    2: "Newtonian dynamics",
    3: "work and energy",
    4: "momentum and collisions",
    5: "gravitation and integrators",
    6: "rotation and rigid bodies",
    7: "collisions and contacts",
}
VIEWS = {"vertical": "a line", "horizontal": "a line", "plane": "a plane", "solid": "space"}
CARD_WIDTH = 252  # pixels
SPACING = 12  # pixels between cards


def tier_title(tier):
    """The title of tier `tier`: "Tier 2, Newtonian dynamics"."""
    return f"Tier {tier}, {TIERS.get(tier, 'its scenes')}"


class Card(QFrame):
    """One preset: its name, its description and the space it is drawn in."""

    picked = Signal(str)

    def __init__(self, preset):
        super().__init__()
        self.setObjectName("Card")
        self.key = preset.key
        self.words = " ".join((preset.name, preset.description, preset.key)).lower()
        self.matches = True  # whether the search shows it
        self.setFixedWidth(CARD_WIDTH)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setToolTip(f"{preset.name}: {preset.description}\nClick to load it.")
        name = sized(QLabel(preset.name), bold=True)
        name.setWordWrap(True)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 10, 12, 10)
        layout.setSpacing(4)
        layout.addWidget(name)
        layout.addWidget(caption(preset.description), 1)
        where = f"Tier {preset.tier} · {VIEWS[preset.view]}"
        if getattr(preset, "evidence", None) is not None:
            where += " · beside measurements"  # its Evidence page has rows
        layout.addWidget(caption(where, wrap=False))

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton and self.rect().contains(
            event.position().toPoint()
        ):
            self.picked.emit(self.key)

    def set_current(self, current):
        self.setProperty("current", bool(current))
        self.style().unpolish(self)
        self.style().polish(self)


class PresetGallery(QWidget):
    """The cards by tier, the search line and the tier buttons above them."""

    picked = Signal(str)

    def __init__(self, presets):
        super().__init__()
        self.cards = {}
        self._sections = {}  # tier: (heading, grid holder, grid, its cards)
        self.search = QLineEdit()
        self.search.setPlaceholderText("Find a preset: a word of its name or description")
        self.search.setClearButtonEnabled(True)
        self.search.setMaximumWidth(420)
        jumps = QHBoxLayout()
        jumps.setSpacing(2)
        content = QWidget()
        self._column = QVBoxLayout(content)
        self._column.setContentsMargins(24, 8, 24, 24)
        self._column.setSpacing(8)
        for tier in sorted({preset.tier for preset in presets}):
            self._add_section(tier, [p for p in presets if p.tier == tier])
            jump = QToolButton()
            jump.setText(f"Tier {tier}")
            jump.setToolTip(tier_title(tier))
            jump.clicked.connect(lambda _=False, t=tier: self.scroll_to(t))
            jumps.addWidget(jump)
        jumps.addStretch(1)
        self._column.addStretch(1)
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setWidget(content)
        head = QVBoxLayout()
        head.setContentsMargins(24, 18, 24, 6)
        head.setSpacing(6)
        head.addWidget(sized(QLabel("Presets"), points=6, bold=True))
        head.addWidget(
            caption(
                "Ready-made scenes, one or more for every scenario each tier covers. Click one to "
                "load it; its walkthrough opens in the Guide beside it. Press P to come back here."
            )
        )
        head.addWidget(self.search)
        head.addLayout(jumps)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        layout.addLayout(head)
        layout.addWidget(self.scroll, 1)
        self.search.textChanged.connect(self.filter)
        self.search.returnPressed.connect(self._load_first)
        self._columns = 0

    def _add_section(self, tier, presets):
        heading = sized(QLabel(tier_title(tier)), points=2, bold=True)
        holder = QWidget()
        grid = QGridLayout(holder)
        grid.setContentsMargins(0, 0, 0, 10)
        grid.setHorizontalSpacing(SPACING)
        grid.setVerticalSpacing(SPACING)
        grid.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
        cards = []
        for index, preset in enumerate(presets):
            card = Card(preset)
            card.picked.connect(self.picked)
            self.cards[preset.key] = card
            cards.append(card)
            grid.addWidget(card, index // 4, index % 4)  # laid out again as the width allows
        self._sections[tier] = (heading, holder, grid, cards)
        self._column.addWidget(heading)
        self._column.addWidget(holder)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._reflow()

    def _reflow(self, force=False):
        """Lay the shown cards out in as many columns as the width holds."""
        room = self.width() - 48 - self.scroll.verticalScrollBar().sizeHint().width()
        columns = max(1, (room + SPACING) // (CARD_WIDTH + SPACING))
        if columns == self._columns and not force:
            return
        self._columns = columns
        for _, _, grid, cards in self._sections.values():
            for card in cards:
                grid.removeWidget(card)
            shown = [card for card in cards if card.matches]
            for index, card in enumerate(shown):
                grid.addWidget(card, index // columns, index % columns)

    def filter(self, text):
        """Show the cards whose name, description or key holds every word of `text`."""
        words = text.lower().split()
        for tier, (heading, holder, _, cards) in self._sections.items():
            for card in cards:
                card.matches = all(word in card.words for word in words)
                card.setVisible(card.matches)
            shown = any(card.matches for card in cards)
            heading.setVisible(shown)
            holder.setVisible(shown)
        self._reflow(force=True)

    def visible_keys(self):
        return [key for key, card in self.cards.items() if card.matches]

    def _load_first(self):
        keys = self.visible_keys()
        if keys:
            self.picked.emit(keys[0])

    def select(self, key):
        """Mark the card of the preset shown."""
        for each, card in self.cards.items():
            card.set_current(each == key)

    def scroll_to(self, tier):
        heading = self._sections[tier][0]
        self.scroll.verticalScrollBar().setValue(heading.y() - 8)
