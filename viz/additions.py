"""Where a later tier's parts join the sandbox: a page of readings, a section of the
environment, and an overlay on the view.

A page joins the drawer's Readings with add_readings_page: it is offered while `shown(snapshot)`
holds, and `read(scene, snapshot, page)` fills it after every call and every frame. A section
joins the Environment with add_environment_section, before its Laws, shown and read the same
way: Tier 8's surfaces, joints and solver, Tier 9's springs, Tier 11's charges and fields each
have one, folded under its title until opened. An overlay joins the views with add_overlay: an
object with show_state(snapshot) and paint(painter, projection, view) (viz.space_view), drawn
over the bodies, with its switch in the Show menu.

Tier 8 joins here too: the Constraints page and the joints and friction cones drawn over the
plane (viz.constraint_views).

Tier 7 joins here: the Contacts page (viz.readings_panels), offered in contact mode, and the
contacts drawn over the plane (viz.contact_overlay). A preset's saved run (decision 6) has its
page and its overlay (viz.saved_run_panel). Its choices, contact mode and restitution,
are in the Environment's Contacts section (viz.environment_panel). The Frame page
(viz.frame_panel, A2.20, A6.13) is offered once a body has a mass in a plane or in space.
"""

from PySide6.QtGui import QAction

from simulation.epistemic import inputs
from simulation.observables import readings
from viz.views.constraint_views import ConstraintOverlay, ConstraintsPanel
from viz.overlays.charge_overlay import ChargeOverlay
from viz.controls.charge_panel import ChargePanel
from viz.controls.constraints_panel import ConstraintsSection
from viz.overlays.contact_overlay import ContactOverlay
from viz.controls.dye_grid_panel import DyeGridPanel
from viz.controls.frame_panel import FramePanel
from viz.overlays.spin_overlay import SpinOverlay
from viz.overlays.gas_overlay import GasOverlay
from viz.overlays.handedness_overlay import TIP as HANDEDNESS_TIP
from viz.overlays.handedness_overlay import HandednessOverlay
from viz.controls.gas_panel import GasPanel
from viz.overlays.grid_layers import GridLayersOverlay, GridLayersPage
from viz.overlays import path_overlay
from viz.controls.readings_panels import ContactsPanel
from viz.controls.spin_panel import SPIN_KINDS, SpinPanel
from viz.controls.rockets_panel import RocketsPanel
from viz.controls.saved_run_panel import SavedRunOverlay, SavedRunPanel


from viz.overlays.spring_overlay import SpringOverlay
from viz.overlays.induction_overlay import InductionOverlay
from viz.controls.springs_panel import SpringsPanel

CONTACTS_TIP = (
    "Each contact's points, its normal from the first body toward the second, and the impulse "
    "on each moving body (Tier 7), fading over a quarter of a second"
)


CONSTRAINTS_TIP = (
    "Each joint as a line between its anchors; each friction point green while it sticks, "
    "orange while it slides, grey where the ranges leave it open, with its cone of half-angle "
    "atan μ_s about the normal (Tier 8)"
)


def install(window):
    """Add the later tiers' pages and overlays to `window`."""
    window.contacts_panel = window.add_readings_page(
        "contacts", "Contacts", ContactsPanel(), "Every contact so far, and the laws it kept",
        shown=lambda snapshot: snapshot["collision_kind"] == "contact",
        read=lambda scene, snapshot, page: page.refresh(_contact_rows(window, scene), snapshot),
    )  # fmt: skip
    window.frame_panel = window.add_readings_page(
        "frame", "Frame", FramePanel(window), "The scene read from a frame riding one body",
        shown=lambda snapshot: snapshot["axes"] > 1
        and any(body.get("mass") is not None for body in snapshot["objects"]),
        read=lambda scene, snapshot, page: page.refresh(snapshot),
    )  # fmt: skip
    window.constraints_section = window.add_environment_section(
        ConstraintsSection(window),
        shown=lambda snapshot: snapshot["axes"] == 2,
        read=lambda scene, snapshot, section: section.refresh(
            snapshot, readings.constraint_settings(scene)
        ),
    )  # Tier 8: rigid bodies, their surfaces and joints, are a plane's (A6.9)
    window.dye_grid_page = window.add_readings_page(
        "dye grid", "Dye grid", DyeGridPanel(window),
        "A dye grid's current, its speed set from the present moment (Tier 13a)",
        shown=lambda snapshot: bool(window.scene.grid_fields()),
        read=lambda scene, snapshot, page: page.refresh(scene),
    )  # fmt: skip
    window.gas_panel = window.add_readings_page(
        "gas", "Gas", GasPanel(*_gas_calls(window)),
        "Each gas's temperature, pressure, speeds and proven share (Tier 12)",
        shown=lambda snapshot: bool(snapshot.get("gases")),
        read=lambda scene, snapshot, page: page.refresh(scene),
    )  # fmt: skip
    window.spin_page = window.add_readings_page(
        "spin", "Spin", SpinPanel(window),
        "A beam's magnet angle, and a Bell run's analysers and model, set before the run (Tier 14c)",
        shown=lambda snapshot: any(s.kind in SPIN_KINDS for s in window.scene.systems()),
        read=lambda scene, snapshot, page: page.refresh(scene),
    )  # fmt: skip
    window.gas_overlay = GasOverlay()
    window.gas_action = window.add_overlay(
        window.gas_overlay, "Gases: discs coloured by speed", GAS_TIP, ("plane", "solid")
    )
    window.constraints_panel = window.add_readings_page(
        "constraints", "Constraints", ConstraintsPanel(),
        "Each joint's force, violation and power, and each friction point's state (Tier 8)",
        shown=lambda snapshot: bool(snapshot.get("constraints"))
        or bool(snapshot.get("friction", {}).get("points")),
        read=lambda scene, snapshot, page: page.refresh(snapshot),
    )  # fmt: skip
    window.constraint_overlay = ConstraintOverlay()
    window.constraints_action = window.add_overlay(
        window.constraint_overlay, "Constraints: joints, friction cones, stick or slip",
        CONSTRAINTS_TIP, ("plane",),
    )  # fmt: skip
    window.rockets_panel = window.add_readings_page(
        "rockets", "Rockets", RocketsPanel(*_rocket_calls(window)),
        "Each rocket's mass, stage, thrust and speed gained; add a rocket or a stage (Tier 4)",
        shown=lambda snapshot: snapshot["axes"] > 1,
        read=lambda scene, snapshot, page: page.refresh(scene),
    )  # fmt: skip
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
    window.induction_overlay = InductionOverlay(lambda: window.scene)
    window.induction_action = window.add_overlay(
        window.induction_overlay, "Induction: rings, pipes and rails", INDUCTION_TIP, ("track", "plane")
    )
    window.spin_axes_overlay = SpinOverlay(lambda: window.scene, "axes")
    window.spin_axes_action = window.add_overlay(
        window.spin_axes_overlay, "Principal axes of a spinning body", SPIN_AXES_TIP, ("solid",)
    )
    window.spin_momentum_overlay = SpinOverlay(lambda: window.scene, "momentum")
    window.spin_momentum_action = window.add_overlay(
        window.spin_momentum_overlay, "Angular momentum L", SPIN_MOMENTUM_TIP, ("solid",)
    )
    window.spin_velocity_overlay = SpinOverlay(lambda: window.scene, "velocity")
    window.spin_velocity_action = window.add_overlay(
        window.spin_velocity_overlay, "Angular velocity ω", SPIN_VELOCITY_TIP, ("solid",)
    )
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
        window.contact_overlay, "Contacts: points, normals and pushes", CONTACTS_TIP, ("plane",), shown=False
    )
    window.charge_overlay = ChargeOverlay()
    window.charge_panel = window.add_readings_page(
        "charges", "Charges", ChargePanel(*_charge_calls(window)),
        "Each charge's forces, the sources of E and B, and the lines of the fields (Tier 11a)",
        shown=lambda snapshot: bool(snapshot.get("charged"))
        or (snapshot["axes"] > 1 and any(body.get("mass") is not None for body in snapshot["objects"])),
        read=lambda scene, snapshot, page: page.refresh(scene, snapshot),
    )  # fmt: skip
    window.saved_run_panel = window.add_readings_page(
        "saved", "Saved run", SavedRunPanel(changed=lambda: _redraw(window)),
        "The preset's full run, computed once and saved, played (decision 6)",
        shown=lambda snapshot: window.saved_run_panel.found is not None,
        read=lambda scene, snapshot, page: None,
    )  # fmt: skip
    window.saved_run_overlay = SavedRunOverlay(window.saved_run_panel)
    window.saved_run_action = window.add_overlay(
        window.saved_run_overlay, "Saved run: each body's saved path and place", SAVED_TIP,
        ("plane",),
    )  # fmt: skip
    window.charge_action = window.add_overlay(
        window.charge_overlay, "Charges and currents: lines of E and B, equipotentials", CHARGES_TIP,
        ("plane", "solid"), shown=False,
    )  # fmt: skip
    path_overlay.install(window)  # Tier 1, re-opening 9: prescribed paths, T, N, ρ
    window.handedness_overlay = HandednessOverlay()
    window.handedness_action = window.add_overlay(
        window.handedness_overlay, "Frame: axes x, y, z and the cross products", HANDEDNESS_TIP,
        ("plane", "solid"), shown=False,
    )  # fmt: skip


def _contact_rows(window, scene):
    """readings.contact_rows(scene), each contact read once: the log only grows, so the rows of the contacts
    already read are kept and only the new ones are read (a reset or a new scene starts afresh)."""
    contacts = scene.contacts()
    scene_was, known, rows = getattr(window, "_contact_cache", (None, [], []))
    n = len(known)
    if scene_was is not scene or n > len(contacts) or (n and (contacts[0] is not known[0] or contacts[n - 1] is not known[-1])):
        known, rows, n = [], [], 0
    for contact in contacts[n:]:
        rows.append(readings.contact_row(scene, contact))
        known.append(contact)
    window._contact_cache = (scene, known, rows)
    return list(rows)


SAVED_TIP = (
    "A preset's full run, saved (decision 6 of docs/project/plans/decisions.md): each body's path to the "
    "frame the Saved run page shows, dotted, and a ring where it is then"
)


def _redraw(window):
    """The plane drawn again, for the saved run's frame shown."""
    if hasattr(window, "plane"):
        window.plane.update()


SPIN_AXES_TIP = (
    "A body turning in three axes (Tier 6): its three principal axes from its centre, "
    "each named by its moment; the centre stays put (A6.21)"
)
SPIN_MOMENTUM_TIP = (
    "A body turning in three axes: its angular momentum L in the scene's axes, from its "
    "centre; the longer of L and ω at a fixed reach (A6.16)"
)
SPIN_VELOCITY_TIP = (
    "A body turning in three axes: its angular velocity ω in the scene's axes, from its "
    "centre (A6.17)"
)
INDUCTION_TIP = "Each ring with its current's sense and size, each copper pipe's walls, each bar's rails (Tier 11b)"
SPRINGS_TIP = (
    "Each spring as a coil, blue while it pulls, red while it pushes, grey when slack; each "
    "contact spring dashed; each string through its nodes (Tier 9)"
)


def _has_springs(scene):
    """The page is offered where a spring, a string, or two point bodies a spring may join are."""
    if scene.springs() or scene.contact_springs() or scene.strings() or scene.air_drags():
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

    def air(body, drag_coefficient, density, diameter):
        if body is None:
            return
        window._attempt(
            "Air drag", lambda: inputs.set_sphere_air_drag(
                window.scene, body, drag_coefficient, density, diameter))  # fmt: skip

    return add, remove, air


def _rocket_calls(window):
    """The Rockets page's three calls, each made through the window's one place for edits
    (A4.15): a rocket at the origin and at rest, a stage under the chosen rocket's, and its
    thrust's direction."""

    def add_rocket(name, payload, angles):
        def add():
            zero = ["0"] * window.scene.axes
            return window.scene.add_rocket(
                name or f"Rocket {len(window.scene.rockets()) + 1}",
                x=inputs.entered_vector("position", zero),
                v=inputs.entered_vector("velocity", zero),
                payload=inputs.entered("mass", payload),
                direction=inputs.direction(angles),
            )

        window._attempt("Add rocket", add)

    def add_stage(rocket, dry, propellant, flow, exhaust_speed):
        if rocket is None:
            return
        window._attempt("Add stage", lambda: window.scene.add_stage(
            rocket, inputs.entered("mass", dry), inputs.entered("mass", propellant),
            inputs.flow(flow), inputs.entered("velocity", exhaust_speed)))  # fmt: skip

    def direction(rocket, angles):
        if rocket is None:
            return
        window._attempt("Point thrust", lambda: window.scene.set_thrust_direction(
            rocket, inputs.direction(angles)))  # fmt: skip

    return add_rocket, add_stage, direction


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

    def _show_additions(self, snapshot, due=True):
        """Each added page and section offered while the scene calls for it, and read while
        offered. While playing, a page or section is read only when it is on screen, and only when
        the slow panels are due (five times a second); paused, each offered one is read."""
        for key, page, shown, read in self.added_pages:
            offered = bool(shown(snapshot))
            self.readings_page.set_shown(key, offered)
            if offered and self._read_now(page, due):
                read(self.scene, snapshot, page)
        for section, shown, read in self.added_sections:
            offered = bool(shown(snapshot))
            section.setVisible(offered)
            if offered and self._read_now(section, due):
                read(self.scene, snapshot, section)

    def _read_now(self, panel, due):
        """Whether a refresh reads this panel: always paused; while playing, when due and shown."""
        return not self.playing or (due and panel.isVisible())
