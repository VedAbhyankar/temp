"""Where a later tier's parts join the sandbox: a page of readings, and an overlay on the view.

A page joins the drawer's Readings with add_readings_page: it is offered while `shown(snapshot)`
holds, and `read(scene, snapshot, page)` fills it after every call and every frame. An overlay
joins the views with add_overlay: an object with show_state(snapshot) and paint(painter,
projection, view) (viz.space_view), drawn over the bodies, with its switch in the Show menu.

Tier 7 (branch wip/tier7-contacts) joins here. In install(window):

    window.add_readings_page(
        "contacts", "Contacts", ContactsPanel(), "Every contact so far",
        shown=lambda snapshot: snapshot["collision_kind"] == "contact",
        read=lambda scene, snapshot, page: page.refresh(
            readings.contact_rows(scene), snapshot["restitution"]),
    )
    window.add_overlay(ContactOverlay(), "Contacts: points, normals and pushes", tip, ("plane",))

Its ContactsPanel goes beside CollisionsPanel in viz.readings_panels; viz.contact_overlay's
recent() and draw() become an overlay's show_state and paint. The contact choice and the
restitution field join the Environment's Collisions section (viz.environment_panel).
"""

from PySide6.QtGui import QAction


def install(window):
    """Add the later tiers' pages and overlays to `window`; Tier 7's calls go here."""


class Additions:
    """The window's pages and overlays added by later tiers."""

    def _init_additions(self):
        self.added_pages = []  # (key, page, shown, read)
        self.added_overlays = []  # (overlay, views, action)

    def add_readings_page(self, key, title, page, tooltip, shown, read):
        """Offer `page` in the drawer's Readings while `shown(snapshot)` holds."""
        self.readings_page.add(key, title, page, tooltip)
        self.readings_page.set_shown(key, False)
        self.added_pages.append((key, page, shown, read))
        return page

    def add_overlay(self, overlay, text, tooltip, views=("plane", "solid"), shown=True):
        """Draw `overlay` over the bodies in `views`, switched on and off in the Show menu."""
        action = QAction(text, self)
        action.setCheckable(True)
        action.setChecked(shown)
        action.setToolTip(tooltip)
        drawn = [getattr(self, name) for name in views]
        action.toggled.connect(lambda on: self._overlay_switched(overlay, drawn, on))
        self.show_menu.addAction(action)
        self.added_overlays.append((overlay, drawn, action))
        self._overlay_switched(overlay, drawn, shown)
        return action

    def _overlay_switched(self, overlay, views, on):
        for view in views:
            if on and overlay not in view.overlays:
                view.overlays.append(overlay)
            elif not on and overlay in view.overlays:
                view.overlays.remove(overlay)
            view.update()

    def _show_additions(self, snapshot):
        """Each added page offered while the scene calls for it, and read while offered."""
        for key, page, shown, read in self.added_pages:
            offered = bool(shown(snapshot))
            self.readings_page.set_shown(key, offered)
            if offered:
                read(self.scene, snapshot, page)
