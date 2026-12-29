"""The Assumptions panel: every assumption the engine and the simulation hold, where each is
enforced in code and which test checks it, with each refusal and failed check flagged (A0.39)."""

from PySide6.QtCore import Qt
from PySide6.QtGui import QColor
from PySide6.QtWidgets import QHeaderView, QTreeWidget, QTreeWidgetItem

from viz.chrome.widgets import BENT_COLOUR, VERDICT_COLOURS


class AssumptionsPanel(QTreeWidget):
    """The registries as a tree by layer, a "Flagged" branch on top once anything is flagged."""

    def __init__(self, assumptions):
        super().__init__()
        self.setColumnCount(2)
        self.setHeaderLabels(["Assumption", "Statement"])
        self.setWordWrap(True)
        self._items, self._flags, self._flagged = {}, None, set()
        layers = {}
        for entry in assumptions:
            if entry["layer"] not in layers:
                layers[entry["layer"]] = QTreeWidgetItem([f"{entry['layer'].capitalize()}", ""])
                self.addTopLevelItem(layers[entry["layer"]])
            item = QTreeWidgetItem([f"{entry['id']}  {entry['title']}", entry["statement"]])
            item.setToolTip(1, entry["statement"])
            item.setToolTip(
                0,
                "Enforced by:\n  " + "\n  ".join(entry["enforced_by"])
                + "\nChecked by:\n  " + "\n  ".join(entry["checked_by"]),
            )  # fmt: skip
            layers[entry["layer"]].addChild(item)
            self._items[entry["id"]] = item
        self.expandAll()
        self.header().setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)

    def flag(self, ids, when, message):
        """A0.39: a refusal or a failed check, flagged.

        A row under "Flagged" at the top gives the moment, the assumptions and the reason, and
        each assumption's own row turns red. The same flag twice is shown once.
        """
        key = (tuple(ids), when, message)
        if key in self._flagged:
            return
        self._flagged.add(key)
        if self._flags is None:
            self._flags = QTreeWidgetItem(["Flagged", "refusals and failed checks, newest first"])
            self.insertTopLevelItem(0, self._flags)
        row = QTreeWidgetItem(
            [f"t = {when}  {', '.join(ids)}" if when else ", ".join(ids), message]
        )
        row.setToolTip(1, message)
        row.setForeground(0, QColor(VERDICT_COLOURS[False]))
        self._flags.insertChild(0, row)
        self._flags.setExpanded(True)
        for found in ids:
            item = self._items.get(found)
            if item is not None:
                item.setForeground(0, QColor(VERDICT_COLOURS[False]))
                item.setToolTip(0, f"Flagged at t = {when}: {message}\n\n" + item.toolTip(0))

    def mark_bent(self, rows):
        """A0.43: each assumption the scene's universe bends in purple, its tooltip leading
        with this universe's rule; the others red where flagged, else black."""
        flagged = {found for key in self._flagged for found in key[0]}
        for row in rows:
            item = self._items.get(row["id"])
            if item is None:
                continue
            base = item.data(0, Qt.ItemDataRole.UserRole + 7) or item.toolTip(0)
            item.setData(0, Qt.ItemDataRole.UserRole + 7, base)
            if row["bent"]:
                item.setForeground(0, QColor(BENT_COLOUR))
                item.setToolTip(0, f"Bent in this universe: {row['rule']}\n\n{base}")
            else:
                red = row["id"] in flagged
                item.setForeground(0, QColor(VERDICT_COLOURS[False] if red else "#000000"))
                item.setToolTip(0, base)

    def flags(self):
        """The flagged rows, newest first, as text: [moment and ids, reason]."""
        if self._flags is None:
            return []
        return [
            [self._flags.child(i).text(0), self._flags.child(i).text(1)]
            for i in range(self._flags.childCount())
        ]
