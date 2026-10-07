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

Tiers 9 to 12 join the Readings the same way, each page offered only while the scene holds what
it shows, and the drawer opens on it after a preset loads (show_home): Oscillation (springs and
strings, viz.oscillation_panel), Systems (viz.analytical_panel, Tier 10), Charges
(viz.charge_panel, Tier 11a), Circuits (viz.induction_panel, Tier 11b) and Gas (Tier 12). Their
overlays are the springs and strings (viz.spring_overlay, viz.string_overlay), the lines of E
(viz.charge_overlay) and the gases. Tier 13b's spacetime diagram is a page of the Graphs and Tier
11d's rays are drawn by the systems view; Tier 10's systems have a view of their own
(viz.mechanism_view).
"""

from PySide6.QtGui import QAction

from simulation import inputs, readings
from viz.analytical_panel import AnalyticalPanel
from viz.charge_overlay import ChargeOverlay
from viz.charge_panel import ChargePanel
from viz.contact_overlay import ContactOverlay
from viz.frame_panel import FramePanel
from viz.gas_overlay import GasOverlay
from viz.gas_panel import GasPanel
from viz.induction_panel import InductionPanel
from viz.oscillation_panel import OscillationPanel
from viz.readings_panels import ContactsPanel
from viz.spring_overlay import SpringOverlay
from viz.string_overlay import StringOverlay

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
    window.oscillation_panel = window.add_readings_page(
        "oscillation", "Oscillation", OscillationPanel(),
        "Each spring's tension along the chain, and each string's modes (Tier 9)",
        shown=lambda snapshot: any(window.springs_and_strings(snapshot)),
        read=lambda scene, snapshot, page: page.refresh(
            *window.springs_and_strings(snapshot), snapshot
        ),
    )  # fmt: skip
    window.analytical_panel = window.add_readings_page(
        "systems", "Systems", AnalyticalPanel(),
        "Each system's phase portrait, Hamiltonian and symmetries (Tier 10)",
        shown=lambda snapshot: bool(window.lagrangian_rows),
        read=lambda scene, snapshot, page: page.refresh(scene, window.lagrangian_rows),
    )  # fmt: skip
    window.induction_panel = window.add_readings_page(
        "circuits", "Circuits", InductionPanel(),
        "Each ring's current and EMF, and the induction's energy ledger (Tier 11b)",
        shown=lambda snapshot: window.induction_now(snapshot) is not None,
        read=lambda scene, snapshot, page: page.refresh(
            window.induction_now(snapshot), snapshot["time"]["value"]
        ),
    )  # fmt: skip
    window.spring_overlay = SpringOverlay(lambda snapshot: window.springs_and_strings(snapshot)[0])
    window.spring_action = window.add_overlay(
        window.spring_overlay, "Springs: a coil between the bodies each joins", SPRING_TIP,
        ("plane", "solid"),
    )  # fmt: skip
    window.string_overlay = StringOverlay(lambda snapshot: window.springs_and_strings(snapshot)[1])
    window.string_action = window.add_overlay(
        window.string_overlay, "Strings: the nodes of each string", STRING_TIP, ("plane", "solid")
    )  # fmt: skip
    window.gas_overlay = GasOverlay()
    window.gas_action = window.add_overlay(
        window.gas_overlay, "Gases: discs coloured by speed", GAS_TIP, ("plane", "solid")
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


SPRING_TIP = (
    "A coil between the two bodies each spring joins: red where it is stretched, blue where "
    "it is compressed (Tier 9)"
)
STRING_TIP = (
    "Each string drawn node by node over its rest line, its displacement drawn larger by the "
    "factor written beside it (Tier 9)"
)
HOMES = ("oscillation", "systems", "charges", "circuits", "gas")  # Tiers 9 to 12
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
        self.lagrangian_rows = []  # readings.lagrangian_systems, read with the view (Tier 10)
        self._read_for, self._read_rows = None, {}

    def _read_once(self, snapshot, key, read):
        """What `read` gives for this snapshot, read once however many pages ask."""
        if self._read_for is not snapshot:
            self._read_for, self._read_rows = snapshot, {}
        if key not in self._read_rows:
            self._read_rows[key] = read()
        return self._read_rows[key]

    def springs_and_strings(self, snapshot):
        """(readings.springs, readings.strings) for the snapshot's moment (Tier 9)."""
        return self._read_once(
            snapshot, "oscillation",
            lambda: (readings.springs(self.scene), readings.strings(self.scene)),
        )  # fmt: skip

    def induction_now(self, snapshot):
        """readings.induction for the snapshot's moment: None without induction (Tier 11b)."""
        return self._read_once(snapshot, "induction", lambda: readings.induction(self.scene))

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
        on it; the drawer stays as it was, folded or not. The Charges page is offered to any
        massive body in a plane (it reads the body's fields), but is home only to a scene that
        holds charges or sources of fields."""
        charged = bool(self.scene.charges() or self.scene.sources())  # as readings "charged"
        for key, _, _, _ in self.added_pages:
            if key == "charges" and not charged:
                continue
            if key in HOMES and not self.readings_page.switch.buttons[key].isHidden():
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
