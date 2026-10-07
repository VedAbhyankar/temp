"""Where a later tier's parts join the sandbox: a page of readings, a section of the
environment, and an overlay on the view.

A page joins the drawer's Readings with add_readings_page: it is offered while `shown(snapshot)`
holds, and `read(scene, snapshot, page)` fills it after every call and every frame. A section
joins the Environment with add_environment_section, before its Laws, shown and read the same
way: Tier 8's surfaces, joints and solver, Tier 9's springs, Tier 11's charges and fields each
have one, folded under its title until opened. An overlay joins the views with add_overlay: an
object with show_state(snapshot) and paint(painter, projection, view) (viz.space_view), drawn
over the bodies, with its switch in the Show menu.

Tier 7 joins here: the Contacts page (viz.readings_panels), offered in contact mode, and the
contacts drawn over the plane (viz.contact_overlay). Its choices, contact mode and restitution,
are in the Environment's Contacts section (viz.environment_panel). The Frame page
(viz.frame_panel, A2.20, A6.13) is offered once a body has a mass in a plane or in space.

Later tiers' pages are each offered only while the scene holds what they show, and the drawer
opens on the latest one after a preset loads (show_home): Springs (Tier 9), Charges (Tier 11a),
Circuits (viz.induction_panel, Tier 11b) and Gas (Tier 12).
"""

from PySide6.QtGui import QAction

from simulation import inputs, readings
from viz.charge_overlay import ChargeOverlay
from viz.charge_panel import ChargePanel
from viz.contact_overlay import ContactOverlay
from viz.frame_panel import FramePanel
from viz.gas_overlay import GasOverlay
from viz.gas_panel import GasPanel
from viz.grid_layers import GridLayersOverlay, GridLayersPage
from viz.induction_panel import InductionPanel
from viz.readings_panels import ContactsPanel
from viz.spring_overlay import SpringOverlay
from viz.springs_panel import SpringsPanel

CONTACTS_TIP = (
    "Each contact's points, its normal from the first body toward the second, and the impulse "
    "on each moving body (Tier 7), fading over a quarter of a second"
)


def install(window):
    """Add the later tiers' pages and overlays to `window`."""
    window.contacts_panel = window.add_readings_page(
        "contacts", "Contacts", ContactsPanel(), "Every contact so far, and the laws it kept",
        shown=lambda snapshot: snapshot["collision_kind"] == "contact",
        read=lambda scene, snapshot, page: page.refresh(readings.contact_rows(scene), snapshot),
    )  # fmt: skip
    window.frame_panel = window.add_readings_page(
        "frame", "Frame", FramePanel(window), "The scene read from a frame riding one body",
        shown=lambda snapshot: snapshot["axes"] > 1
        and any(body.get("mass") is not None for body in snapshot["objects"]),
        read=lambda scene, snapshot, page: page.refresh(snapshot),
    )  # fmt: skip
    window.gas_panel = window.add_readings_page(
        "gas", "Gas", GasPanel(*_gas_calls(window)),
        "Each gas's temperature, pressure, speeds and proven share (Tier 12)",
        shown=lambda snapshot: bool(snapshot.get("gases")),
        read=lambda scene, snapshot, page: page.refresh(scene),
    )  # fmt: skip
    window.gas_overlay = GasOverlay()
    window.gas_action = window.add_overlay(
        window.gas_overlay, "Gases: discs coloured by speed", GAS_TIP, ("plane", "solid")
    )
    window.springs_panel = window.add_readings_page(
        "springs", "Springs", SpringsPanel(*_spring_calls(window)),
        "Each spring's stretch, tension and energy, each chain's modes, each string (Tier 9)",
        shown=lambda snapshot: _has_springs(window.scene),
        read=lambda scene, snapshot, page: page.refresh(scene),
    )  # fmt: skip
    window.spring_overlay = SpringOverlay(lambda: window.scene)
    window.springs_action = window.add_overlay(
        window.spring_overlay, "Springs and strings", SPRINGS_TIP, ("plane", "solid")
    )
    window.induction_panel = window.add_readings_page(
        "circuits", "Circuits", InductionPanel(),
        "Each ring's current and EMF, and the induction's energy ledger (Tier 11b)",
        shown=lambda snapshot: window.induction_now(snapshot) is not None,
        read=lambda scene, snapshot, page: page.refresh(
            window.induction_now(snapshot), snapshot["time"]["value"]
        ),
    )  # fmt: skip
    window.grid_overlay = GridLayersOverlay()
    window.grid_page = window.add_readings_page(
        "fields", "Fields", GridLayersPage(window, window.grid_overlay),
        "E and c B on the grid's plane, as colour maps and arrows (Tier 11c)",
        shown=lambda snapshot: _grid_offered(window),
        read=lambda scene, snapshot, page: page.refresh(scene, window.playing),
    )  # fmt: skip
    window.grid_action = window.add_overlay(
        window.grid_overlay, "Fields: E and c B on the grid", GRID_TIP, ("plane",)
    )
    window.contact_overlay = ContactOverlay()
    window.contacts_action = window.add_overlay(
        window.contact_overlay, "Contacts: points, normals and pushes", CONTACTS_TIP, ("plane",)
    )
    window.charge_overlay = ChargeOverlay()
    window.charge_panel = window.add_readings_page(
        "charges", "Charges", ChargePanel(*_charge_calls(window)),
        "Each charge's forces, the sources of E and B, and the lines of the fields (Tier 11a)",
        shown=lambda snapshot: bool(snapshot.get("charged"))
        or (snapshot["axes"] > 1 and any(body.get("mass") is not None for body in snapshot["objects"])),
        read=lambda scene, snapshot, page: page.refresh(scene, snapshot),
    )  # fmt: skip
    window.charge_action = window.add_overlay(
        window.charge_overlay, "Charges and currents: lines of E and B, equipotentials", CHARGES_TIP,
        ("plane", "solid"),
    )  # fmt: skip


SPRINGS_TIP = (
    "Each spring as a coil, blue while it pulls, red while it pushes, grey when slack; each "
    "contact spring dashed; each string through its nodes (Tier 9)"
)


def _has_springs(scene):
    """The page is offered where a spring, a string, or two point bodies a spring may join are."""
    if scene.springs() or scene.contact_springs() or scene.strings():
        return True
    points = [o for o in scene.objects() if o.mass is not None and o.shape is None]
    return scene.axes > 1 and len(points) > 1


def _spring_calls(window):
    """The Springs page's two calls, each made through the window's one place for edits."""

    def add(first, second, stiffness):
        if first is None or second is None:
            return
        name = f"Spring {len(window.scene.springs()) + 1}"
        window._attempt(
            "Add spring",
            lambda: window.scene.add_spring(
                name, first, inputs.stiffness(stiffness), second_id=second
            ),
        )

    def remove(name):
        if name:
            window._attempt("Remove spring", lambda: window.scene.remove_spring(name))

    return add, remove


GRID_TIP = (
    "The grid's E and c B on its plane: a colour map of the component across it and arrows "
    "for the components in it, as the run plays (Tier 11c)"
)


def _grid_offered(window):
    """Whether the scene has a grid of two axes; the overlay is cleared when it has none."""
    found = bool(readings.grid_names(window.scene))
    if not found:
        window.grid_overlay.show_layers(None)
    return found


HOMES = ("springs", "charges", "circuits", "gas")  # Tiers 9 to 12
GAS_TIP = "Each gas's box and its discs at their true size, coloured by speed (Tier 12)"


def _gas_calls(window):
    """The Gas panel's two calls, each made through the window's one place for edits."""

    def arithmetic(name, kind):
        if name:
            window._attempt("Set arithmetic", lambda: window.scene.set_gas_arithmetic(name, kind))

    def walls(name, kind, kelvin):
        if name:
            temperature = inputs.temperature(repr(kelvin)) if kind == "thermal" else None
            window._attempt(
                "Set walls", lambda: window.scene.set_gas_walls(name, kind, temperature)
            )

    return arithmetic, walls


CHARGES_TIP = (
    "Each charge and source of fields, the lines of E and of B and the equipotentials, traced "
    "from nominal samples of the scene's fields (Tier 11a, A11.16)"
)


def _charge_calls(window):
    """The Charges page's calls, each made through the window's one place for edits, and the
    hand-over of a drawing to the overlay."""

    def charge(name, text):
        found = [body for body in window.scene.objects() if body.name == name]
        if not found:
            return
        try:
            amount = inputs.charge(text)
        except ValueError as refusal:
            window._fail(f"Set charge refused: {refusal}", refusal)
            return
        window._attempt("Set charge", lambda: window.scene.set_charge(found[0].id, amount))

    def push(on):
        window._attempt("Coulomb's push", lambda: window.scene.set_electrostatics(on))

    def between(on):
        window._attempt("Magnetism between charges",
                        lambda: window.scene.set_magnetism_between_charges(on))  # fmt: skip

    def add(kind, name, text):
        try:
            window._attempt("Add source", lambda: inputs.add_source(window.scene, kind, name, text))
        except (ValueError, KeyError) as refusal:  # the text is no number, or the wrong count
            window._fail(f"Add source refused: {refusal}", refusal)

    def remove(name):
        if name:
            window._attempt("Remove source", lambda: window.scene.remove_source(name))

    def drawing(found):
        window.charge_overlay.set_drawing(found)
        window.plane.update()
        window.solid.update()

    return charge, push, between, add, remove, drawing


class Additions:
    """The window's pages and overlays added by later tiers."""

    def _init_additions(self):
        self.added_pages = []  # (key, page, shown, read)
        self.added_sections = []  # (section, shown, read)
        self.added_overlays = []  # (overlay, views, action)
        self._read_for, self._read_rows = None, {}

    def induction_now(self, snapshot):
        """readings.induction for the snapshot's moment, read once however many pages ask: None
        without induction (Tier 11b)."""
        if self._read_for is not snapshot:
            self._read_for, self._read_rows = snapshot, {}
        if "induction" not in self._read_rows:
            self._read_rows["induction"] = readings.induction(self.scene)
        return self._read_rows["induction"]

    def add_readings_page(self, key, title, page, tooltip, shown, read):
        """Offer `page` in the drawer's Readings while `shown(snapshot)` holds."""
        self.readings_page.add(key, title, page, tooltip)
        self.readings_page.set_shown(key, False)
        self.added_pages.append((key, page, shown, read))
        return page

    def add_environment_section(self, section, shown, read):
        """Show `section` (a viz.widgets.Section) in the Environment while `shown(snapshot)`
        holds, read by `read(scene, snapshot, section)` after every call and every frame."""
        self.environment_panel.add_section(section)
        section.setVisible(False)
        self.added_sections.append((section, shown, read))
        return section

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

    def show_home(self):
        """The page a later tier's scene is read on, chosen in the Readings, so the drawer opens
        on it; the drawer stays as it was, folded or not. The Springs and Charges pages are offered
        to any scene of massive bodies in a plane (so a spring or a charge can be added), but are
        home only to a scene that holds springs or strings, charges or sources of fields."""
        scene = self.scene
        held = {  # as readings "charged" and viz.additions._has_springs
            "springs": bool(scene.springs() or scene.contact_springs() or scene.strings()),
            "charges": bool(scene.charges() or scene.sources()),
        }
        for key, _, _, _ in self.added_pages:
            if key in HOMES and held.get(key, True):
                if not self.readings_page.switch.buttons[key].isHidden():
                    self.readings_page._chosen(key)
                    self.readings_page.switch.set_current(key)
                    return

    def _show_additions(self, snapshot):
        """Each added page and section offered while the scene calls for it, and read while
        offered."""
        for key, page, shown, read in self.added_pages:
            offered = bool(shown(snapshot))
            self.readings_page.set_shown(key, offered)
            if offered:
                read(self.scene, snapshot, page)
        for section, shown, read in self.added_sections:
            offered = bool(shown(snapshot))
            section.setVisible(offered)
            if offered:
                read(self.scene, snapshot, section)
