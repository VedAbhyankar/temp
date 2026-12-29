"""The preset gallery: every preset as a card, grouped by tier, each with its one-line
description; a click loads it. A card says the space it is drawn in, and whether the preset sets
its theory beside measurements. A search line narrows the cards to those whose name, description
or key holds the words typed.

On the left a rail lists every tier, from Tier 0 to Tier 13b, with its name and the number of its
presets shown; a click scrolls to the tier, and the rail marks the tier in view. A tier still
being built (docs/project/plans/) is listed, faded, with no presets yet, so the rail keeps one place for
each tier as it lands.
"""

from PySide6.QtCore import QRect, QSize, Qt, Signal
from PySide6.QtWidgets import (
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)

from viz.tiers import TIERS, ordered, tier_key, tier_title
from viz.chrome.widgets import caption, sized

VIEWS = {"front": "space, face on", "vertical": "a line", "horizontal": "a line", "plane": "a plane", "solid": "space",
         "systems": "panels of its systems"}  # fmt: skip
CARD_WIDTH = 252  # pixels
SPACING = 12  # pixels between cards
RAIL_WIDTH = 250  # pixels
_TIER = Qt.ItemDataRole.UserRole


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
        where = f"Tier {tier_key(preset.tier)} · {VIEWS[preset.view]}"
        if preset.has_evidence:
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
    """The tier rail, the search line, and the cards by tier."""

    picked = Signal(str)

    def __init__(self, presets):
        super().__init__()
        self.cards = {}
        self._sections = {}  # tier: (heading, grid holder, grid, its cards)
        self.search = QLineEdit()
        self.search.setPlaceholderText("Find a preset: a word of its name or description")
        self.search.setClearButtonEnabled(True)
        self.search.setMaximumWidth(460)
        content = QWidget()
        self._column = QVBoxLayout(content)
        self._column.setContentsMargins(24, 4, 24, 24)
        self._column.setSpacing(8)
        tiers = ordered([tier for tier, _ in TIERS] + [preset.tier for preset in presets])
        for tier in tiers:
            mine = [p for p in presets if tier_key(p.tier) == tier]
            if mine:
                self._add_section(tier, mine)
        self._column.addStretch(1)
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setFrameShape(QFrame.Shape.NoFrame)
        self.scroll.setWidget(content)
        self.rail = self._build_rail(tiers)
        head = QVBoxLayout()
        head.setContentsMargins(24, 18, 24, 10)
        head.setSpacing(6)
        head.addWidget(sized(QLabel("Presets"), points=6, bold=True))
        head.addWidget(
            caption(
                "Ready-made scenes, one or more for every scenario each tier covers. Click one to "
                "load it; its walkthrough opens in the Guide beside it. Press P to come back here."
            )
        )
        head.addWidget(self.search)
        cards = QVBoxLayout()
        cards.setContentsMargins(0, 0, 0, 0)
        cards.setSpacing(0)
        cards.addLayout(head)
        cards.addWidget(self.scroll, 1)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        layout.addWidget(self.rail)
        layout.addLayout(cards, 1)
        self.search.textChanged.connect(self.filter)
        self.search.returnPressed.connect(self._load_first)
        self.scroll.verticalScrollBar().valueChanged.connect(self._follow_scroll)
        self._columns = 0
        self._count_rail()

    def _build_rail(self, tiers):
        """The list of every tier, a click on one scrolling to its presets."""
        rail = QListWidget()
        rail.setObjectName("TierRail")
        rail.setFixedWidth(RAIL_WIDTH)
        rail.setWordWrap(True)
        rail.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        for tier in tiers:
            item = QListWidgetItem()
            item.setData(_TIER, tier)
            rail.addItem(item)
        rail.itemClicked.connect(lambda item: self.scroll_to(item.data(_TIER)))
        return rail

    def _count_rail(self):
        """Each tier's line in the rail: its title and the presets shown, or that it is being
        built."""
        for row in range(self.rail.count()):
            item = self.rail.item(row)
            tier = item.data(_TIER)
            title = tier_title(tier)
            if tier not in self._sections:
                self._set_line(item, f"{title}\nbeing built")
                item.setToolTip(f"{title}: no presets yet; its plan is docs/project/plans/.")
                item.setFlags(Qt.ItemFlag.NoItemFlags)
                continue
            shown = sum(card.matches for card in self._sections[tier][3])
            self._set_line(item, f"{title}\n{shown} preset{'s' if shown != 1 else ''}")
            item.setToolTip(f"{title}: show its presets")
            enabled = Qt.ItemFlag.ItemIsEnabled | Qt.ItemFlag.ItemIsSelectable
            item.setFlags(enabled if shown else Qt.ItemFlag.NoItemFlags)

    def _set_line(self, item, text):
        """A rail item's text, the item as tall as the text wrapped to the rail's width."""
        item.setText(text)
        room = QRect(0, 0, RAIL_WIDTH - 40, 1000)  # the rail less its padding
        flags = int(Qt.TextFlag.TextWordWrap)
        tall = self.rail.fontMetrics().boundingRect(room, flags, text).height()
        item.setSizeHint(QSize(RAIL_WIDTH - 24, tall + 12))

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
        room = self.scroll.width() - 48 - self.scroll.verticalScrollBar().sizeHint().width()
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
        for heading, holder, _, cards in self._sections.values():
            for card in cards:
                card.matches = all(word in card.words for word in words)
                card.setVisible(card.matches)
            shown = any(card.matches for card in cards)
            heading.setVisible(shown)
            holder.setVisible(shown)
        self._reflow(force=True)
        self._count_rail()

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
        """Bring tier `tier`'s presets to the top."""
        section = self._sections.get(tier_key(tier))
        if section is not None:
            self.scroll.verticalScrollBar().setValue(section[0].y() - 8)

    def _follow_scroll(self, value):
        """Mark in the rail the tier whose presets are at the top of the view."""
        current = None
        for tier, (heading, _, _, _) in self._sections.items():
            if heading.isVisible() and heading.y() - 8 <= value + 40:
                current = tier
        for row in range(self.rail.count()):
            item = self.rail.item(row)
            if item.data(_TIER) == current and self.rail.currentItem() is not item:
                self.rail.blockSignals(True)
                self.rail.setCurrentItem(item)
                self.rail.blockSignals(False)
