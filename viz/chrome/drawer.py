"""The drawer under the view, and the pages it holds that switch between a few views of one kind.

The drawer's tabs (Graphs, Readings, Events, Evidence, Compare) sit on a bar that stays when the
drawer folds, giving the view its full height; a click on a tab, or a page brought forward by a
control, opens it again. A switched page shows
one of its views at a time, chosen by a row of buttons at its top (Motion, Error, Energy on the
Graphs page), with room on that row for the page's own controls.
"""

from PySide6.QtCore import Signal
from PySide6.QtWidgets import QHBoxLayout, QTabWidget, QToolButton, QVBoxLayout, QWidget

from viz.chrome.icons import icon
from viz.chrome.paper import QUIET
from viz.chrome.widgets import Segmented

FOLDED_TIP = "Show the graphs and tables (G)"
OPEN_TIP = "Fold the drawer away, giving the view the room (G)"
PAGE_TIPS = {
    "Guide": "The preset's walkthrough, the paragraph for the moment on the clock marked",
    "Body": "The bodies, and the one selected: its motion, mass, forces and changes",
    "Graphs": "Position, velocity and acceleration against time; the error; the energy",
    "Readings": "Every body now, one body seen from another, the energy, the collisions",
    "Events": "The questions asked of the motion, and their answers",
    "Evidence": "Each theory's prediction beside what was measured, in standard uncertainties",
    "Compare": "The scene run again from its start at other step sizes",
}


class Drawer(QTabWidget):
    """The tabs under the view; folded, only their bar shows."""

    folded = Signal(bool)

    def __init__(self):
        super().__init__()
        self.setDocumentMode(True)
        self.fold_button = QToolButton()
        self.fold_button.setIcon(icon("down", QUIET))
        self.fold_button.setToolTip(OPEN_TIP)
        self.setCornerWidget(self.fold_button)
        self.is_folded = False
        self.fold_button.clicked.connect(lambda: self.set_folded(not self.is_folded))
        self.tabBarClicked.connect(lambda _: self.set_folded(False))
        self.currentChanged.connect(lambda _: self.set_folded(False))  # a page asked for shows

    def add_page(self, page, title):
        """Add `page` under the tab `title`, its tooltip saying what it holds."""
        index = self.addTab(page, title)
        self.setTabToolTip(index, f"{PAGE_TIPS.get(title, title)} (G folds the drawer)")
        return index

    def page(self, title):
        """The page under the tab `title`."""
        for index in range(self.count()):
            if self.tabText(index) == title:
                return self.widget(index)
        raise KeyError(title)

    def titles(self):
        return [self.tabText(index) for index in range(self.count())]

    def open_titles(self):
        """The titles of the pages on offer: all of them, unless some were put away."""
        return [self.tabText(i) for i in range(self.count()) if self.isTabVisible(i)]

    def offer(self, title, shown):
        """Offer the page `title` on the tab bar, or put it away. With no page on offer the
        drawer is not drawn at all; the view has the whole height."""
        for index in range(self.count()):
            if self.tabText(index) == title:
                self.setTabVisible(index, bool(shown))
        self._present()

    def _present(self):
        """The drawer shows only while some page is on offer."""
        on_offer = bool(self.open_titles())
        if on_offer != self.isVisibleTo(self.parentWidget()):
            self.setVisible(on_offer)
        if not on_offer and not self.is_folded:
            self.set_folded(True)

    def set_folded(self, folded):
        folded = bool(folded)
        if folded == self.is_folded:
            return
        self.is_folded = folded
        if not folded and not self.isTabVisible(self.currentIndex()):
            for index in range(self.count()):  # a page asked for shows first
                if self.isTabVisible(index):
                    self.setCurrentIndex(index)
                    break
        for index in range(self.count()):
            self.widget(index).setVisible(not folded and index == self.currentIndex())
        bar = self.tabBar().sizeHint().height() + 2
        self.setMaximumHeight(bar if folded else 16777215)
        self.fold_button.setIcon(icon("right" if folded else "down", QUIET))
        self.fold_button.setToolTip(FOLDED_TIP if folded else OPEN_TIP)
        self.folded.emit(folded)


class SwitchedPage(QWidget):
    """Views of one kind, one shown at a time, chosen by the buttons at the top.

    `tabs` holds the views; its own tab bar is hidden and the buttons stand for it, each shown
    while its view is.
    """

    def __init__(self):
        super().__init__()
        self.switch = Segmented()
        self.tabs = QTabWidget()
        self.tabs.tabBar().hide()
        self.tabs.setStyleSheet("QTabWidget::pane { border: none; }")
        self.header = QHBoxLayout()
        self.header.setContentsMargins(8, 6, 8, 0)
        self.header.addWidget(self.switch)
        self.header.addSpacing(12)
        self.extras = QHBoxLayout()  # the page's own controls, beside the buttons
        self.header.addLayout(self.extras)
        self.header.addStretch(1)
        self.right = QHBoxLayout()  # controls at the right end of the row
        self.header.addLayout(self.right)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        layout.addLayout(self.header)
        layout.addWidget(self.tabs, 1)
        self.switch.changed.connect(self._chosen)
        self.tabs.currentChanged.connect(self._shown)
        self._keys = []

    def add(self, key, text, widget, tooltip=""):
        self._keys.append(key)
        self.tabs.addTab(widget, text)
        self.switch.add(key, text, tooltip)

    def set_shown(self, key, shown):
        """Offer the view `key`, or take it away; taken away while shown, the first is shown."""
        index = self._keys.index(key)
        self.tabs.setTabVisible(index, shown)
        self.switch.set_shown(key, shown)
        if not shown and self.tabs.currentIndex() == index:
            self.tabs.blockSignals(True)
            self.tabs.setCurrentIndex(0)
            self.tabs.blockSignals(False)
            self.switch.set_current(self._keys[0])

    def _chosen(self, key):
        self.tabs.setCurrentIndex(self._keys.index(key))

    def _shown(self, index):
        if 0 <= index < len(self._keys):
            self.switch.set_current(self._keys[index])
