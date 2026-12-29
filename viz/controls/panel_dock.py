"""The Panels menu: which of the sandbox's panels are open, and the memory of it.

The window opens calm: the view, the run bar, and the Guide beside it. Every other panel is
one click away in the Panels menu of the top bar, a checkable item each:

    Side panel   Body, Environment, Assumptions, Universe (tabs beside the Guide)
    Drawer       Graphs, Readings, Events, Evidence, Compare (tabs under the view)
    Bars         Vectors (the bar of vector toggles over the view), Stop controls
                 (the stop and the run to it, on the run bar)

A panel opened gains its tab (a tab's x closes it again); a panel the code raises (a click on a
body raises Body, a law flag raises Environment) is opened first, so nothing is unreachable
because it is put away. What is open is written to the user's settings when it changes and read
back the next time the window opens. Where no user is (a headless run) nothing is written.
Nothing here draws or computes: it shows and hides widgets the window has already built.
"""

from PySide6.QtCore import QSettings
from PySide6.QtGui import QAction
from PySide6.QtWidgets import QApplication, QTabBar, QToolButton

from viz.chrome import theme

VECTORS = "Vectors"
STOP = "Stop controls"
KEY = "panels/open"


def user_settings():
    """The user's settings for the sandbox; None where the platform is offscreen, so a
    headless run (a test, a screenshot) neither reads nor writes what a person chose."""
    app = QApplication.instance()
    if app is None or app.platformName() == "offscreen":
        return None
    return QSettings("PhysicsEngine", "Sandbox")


class PanelDock:
    """The Panels menu over the window's side tabs, drawer and vector bar."""

    def __init__(self, window, tips, settings=None):
        self.window = window
        theme.apply(window)  # the window's controls in the sandbox's visual system (viz.theme)
        self.settings = settings
        self.side = window.side_tabs
        self.drawer = window.drawer
        self.menu = window.panels_menu  # the top bar's button opens it
        self.actions = {}
        self._restoring = False
        for tabs in (self.side, self.drawer):
            for index in range(tabs.count()):
                if tabs.widget(index) is not window.explainer:  # the Guide stays
                    tabs.tabBar().setTabButton(
                        index, QTabBar.ButtonPosition.RightSide, self._closer(tabs, index)
                    )
        self.menu.addSection("Beside the view")
        for title in window.side_titles[1:]:
            self._item(title, tips[title])
        self.menu.addSection("Under the view")
        for title in window.drawer_titles:
            self._item(title, tips[title])
        self.menu.addSection("Over the view")
        self._item(VECTORS, "The bar of vector toggles: r, Δr, v, a, forces, components")
        self._item(STOP, "The stop (a time, or a watch answered) and the run to it, on the run bar")
        window.time_bar.more_button.toggled.connect(lambda on: self.set_open(STOP, on))
        self.side.currentChanged.connect(self._raised_side)
        self.drawer.currentChanged.connect(self._raised_drawer)
        self.defaults()

    # --- the menu ---------------------------------------------------------------------

    def _closer(self, tabs, index):
        """The small x at the end of a tab, putting its panel away."""
        widget = tabs.widget(index)
        button = QToolButton()
        button.setText("\u00d7")
        button.setAutoRaise(True)
        button.setStyleSheet(
            f"QToolButton {{ padding: 0px; color: {theme.INK_3}; border: none; border-radius: 8px; }}"
            f"QToolButton:hover {{ color: {theme.INK}; background: {theme.HOVER}; }}"
        )
        button.setToolTip("Put this panel away (Panels brings it back)")
        button.setFixedSize(16, 16)
        button.clicked.connect(lambda: self.close(tabs.tabText(tabs.indexOf(widget))))
        return button

    def _item(self, title, tip):
        item = QAction(title, self.window)
        item.setCheckable(True)
        item.setToolTip(tip)
        item.setStatusTip(tip)
        item.toggled.connect(lambda on, t=title: self.open(t) if on else self.close(t))
        self.menu.addAction(item)
        self.actions[title] = item

    # --- opening and closing ----------------------------------------------------------

    def is_open(self, title):
        return title in self.actions and self.actions[title].isChecked()

    def open(self, title):
        """Open the panel `title` and bring it to the front."""
        self.set_open(title, True)
        self.raise_panel(title)

    def close(self, title):
        self.set_open(title, False)

    def set_open(self, title, on):
        """Open or close the panel `title`, the menu's item following."""
        item = self.actions.get(title)
        if item is None:
            return
        if item.isChecked() != on:
            item.blockSignals(True)
            item.setChecked(on)
            item.blockSignals(False)
        window = self.window
        if title == VECTORS:
            window.vector_bar.set_wanted(on)
        elif title == STOP:
            window.time_bar.more_button.setChecked(on)
        elif title in window.drawer_titles:
            self.drawer.offer(title, on)
            if on:
                self.drawer.setCurrentWidget(self.drawer.page(title))
                self.drawer.set_folded(False)
        else:
            index = window.side_titles.index(title)
            self.side.setTabVisible(index, on)
        self._remember()

    def raise_panel(self, title):
        """Bring an open panel to the front of its tabs."""
        if title in self.window.drawer_titles:
            self.drawer.setCurrentWidget(self.drawer.page(title))
        elif title in self.window.side_titles:
            self.side.setCurrentIndex(self.window.side_titles.index(title))

    def _raised_side(self, index):
        """A tab raised by code is opened first."""
        if 0 <= index < self.side.count() and not self.side.isTabVisible(index):
            self.set_open(self.window.side_titles[index], True)

    def _raised_drawer(self, index):
        if 0 <= index < self.drawer.count() and not self.drawer.isTabVisible(index):
            self.set_open(self.drawer.tabText(index), True)

    # --- the memory -------------------------------------------------------------------

    def defaults(self):
        """The calm window: the Guide, and nothing else."""
        self._restoring = True
        for title in self.actions:
            self.set_open(title, False)
        self.side.setCurrentIndex(0)
        self._restoring = False

    def open_titles(self):
        return [title for title, item in self.actions.items() if item.isChecked()]

    def _remember(self):
        if self.settings is not None and not self._restoring:
            self.settings.setValue(KEY, self.open_titles() or [""])

    def restore(self):
        """Open what the settings say was open when the window last closed."""
        if self.settings is None:
            return
        found = self.settings.value(KEY, None)
        if found is None:
            return
        if isinstance(found, str):
            found = [found]
        self._restoring = True
        for title in found:
            if title in self.actions:
                self.set_open(title, True)
        self.side.setCurrentIndex(0)
        self._restoring = False
