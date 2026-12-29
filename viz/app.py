"""The sandbox window: the scene in the middle, every control around it a call to the Scene.

The top bar opens the presets, starts an empty scene, switches between a line, a plane and
space, and chooses what the views draw. Below it the stage shows either the preset gallery or
the scene: the view, the run bar under it, and the drawer of graphs and tables. On the right the
side panel holds the Guide (the preset's walkthrough), the Body (the bodies and the one
selected), the Environment and the Assumptions.

Every control makes one of the Scene's own public calls (viz.scene_calls), the calls a preset
makes and code can make directly; after each, the scene is read back through
simulation.readings and shown everywhere (viz.refresh). A refused edit changes nothing and is
reported in the status bar, naming the assumption it enforces. Nothing here computes physics.
"""

import logging

from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import (
    QComboBox,
    QHBoxLayout,
    QMainWindow,
    QMenu,
    QSplitter,
    QStackedWidget,
    QTabWidget,
    QToolButton,
    QVBoxLayout,
    QWidget,
)

from simulation import presets
from simulation.observables import readings
from simulation.scene import Scene, ValidationError
from viz import additions
from viz.additions import Additions
from viz.controls.assumptions_panel import AssumptionsPanel
from viz.controls.bodies_panel import BodiesPanel
from viz.clock import FRAME_MS, Clock
from viz.views.component_graphs import ComponentGraphs
from viz.views.patch_view import PatchView
from viz.chrome.comparisons import REFUSED, Comparisons
from viz.chrome.drawer import PAGE_TIPS, Drawer, SwitchedPage
from viz.controls.panel_dock import PanelDock, user_settings
from viz.controls.energy_panel import EnergyPanel
from viz.views.energy_view import EnergyGraph
from viz.views.mass_view import MassGraph
from viz.chrome.frame_stack import FrameStackView
from viz.views.spacetime_view import SpacetimeView
from viz.controls.environment_panel import EnvironmentPanel
from viz.controls.universe_panel import UniversePanel
from viz.views.error_view import ErrorGraph
from viz.controls.events_panel import EventsPanel, WatchesPanel, events_page
from viz.controls.evidence_panel import EvidencePanel
from viz.chrome.formatting import figure_text, number
from viz.views.gallery import PresetGallery
from simulation.presets.evidence_kept import ground_marks
from viz.views.graph_view import GraphView
from viz.controls.guide_panels import ComparePanel, ExplainerPanel
from viz.chrome.icons import icon
from viz.controls.inspector import InspectorPanel
from viz.chrome.law_warnings import LawWarnings
from viz.chrome.menus import Menus
from viz.programs import Programs
from viz.chrome.paper import BAD, use_paper
from viz.views.plane_view import PlaneView
from viz.views.plot_strip import PlotStrip
from viz.controls.readings_panels import CollisionsPanel, ReadingsPanel, RelativePanel
from viz.refresh import Refresh
from viz.chrome.run_bar import RunBar
from viz.chrome.theory_band import TheoryBand
from viz.scene_calls import SceneCalls
from viz.chrome.vector_bar import VectorBar
from viz.views.solid_view import TURNED, SolidView
from viz.views.phase_diagram_view import PhaseDiagramView
from viz.views.phase_view import PhaseView
from viz.views.systems_view import SystemsView
from viz.tiers import tier_title
from viz.chrome.top_bar import TopBar, menu_button
from viz.views.track_view import TrackView
from viz.chrome.widgets import caption

logger = logging.getLogger(__name__)

REGION_MS = 90  # ms the view rests after a zoom or a pan before its field is read again
AXES_WORDS = {1: "a line", 2: "a plane", 3: "space", 4: "a space of four axes"}
SIDE_TIPS = {
    "Guide": "The preset's walkthrough, the paragraph for the moment on the clock marked",
    "Body": "The bodies, and the one selected: its motion, mass, forces and changes",
    "Environment": "The planet, the fields, space, collisions, the integrator and the laws",
    "Assumptions": "Every assumption held, each refusal and failed check flagged",
    "Universe": "The assumptions a scene may bend, our rule beside this universe's (A0.43)",
}


class _GalleryHolder(QWidget):
    """The stage's place for the gallery: the gallery is built once the holder is shown and still visible."""

    def __init__(self, window):
        super().__init__()
        self._window = window
        QVBoxLayout(self).setContentsMargins(0, 0, 0, 0)

    def showEvent(self, event):
        super().showEvent(event)
        QTimer.singleShot(0, self, lambda: self.isVisible() and self._window.gallery.search.setFocus())  # dropped with the holder


class SandboxWindow(
    SceneCalls, Comparisons, Clock, LawWarnings, Refresh, Menus, Programs, Additions, QMainWindow
):
    """The sandbox: one Scene, its views, its panels, and every control."""

    builds_scenes = True  # whether the window offers a new, empty scene to build
    side_titles = ("Guide", "Body", "Environment", "Assumptions", "Universe")
    drawer_titles = ("Graphs", "Readings", "Events", "Evidence", "Compare")

    def __init__(self):
        use_paper()  # before any widget is made, so every one is made on paper
        super().__init__()
        self._init_state()
        self._build_views()
        self._build_panels()
        self._build_actions()
        self._build_menus()
        self._build_layout()
        additions.install(self)
        self.statusBar().showMessage(
            "Pick a preset to start (P), or press New for an empty line, plane or space."
        )
        self._retitle()
        self.refresh()
        self.show_gallery(self.builds_scenes)

    @property
    def gallery(self):
        """The preset gallery, built on first use."""
        if self._gallery is None:
            self._gallery = PresetGallery(presets.ALL)
            self._gallery.picked.connect(self.load_preset)
            self.gallery_holder.layout().addWidget(self._gallery)
            if self.preset is not None:
                self._gallery.select(self.preset.key)
        return self._gallery

    def _init_state(self):
        self.scene = Scene()
        self.selected = None
        self.preset = None
        self.speed = 1.0
        self.strobe = None
        self.displacement_start = 0.0  # the moment (s) the displacement arrow is measured from
        self.comparisons = []
        self.horizon = 1.0
        self.preview_extents = {}
        self.last_message = ""
        self.last_error = ""
        self.last_error_at_step = False
        self.law_checks = set()  # A5.22: the laws watched, in every scene the window shows
        self.law_warnings_shown = []  # each warning popped up, newest last
        self._warned = set()
        self._component_axes = None
        self._debt = 0.0
        self._refresh_s, self._drawn_at = 0.0, 0.0  # the drawing's cost and when it last ran, while playing
        self._last_tick = None
        self._timer = QTimer(self)
        self._timer.setTimerType(Qt.TimerType.PreciseTimer)  # one frame each FRAME_MS
        self._timer.setInterval(FRAME_MS)
        self._timer.timeout.connect(self._tick)
        self._field_key = None  # what the view's field samples were read for
        self._field_due = 0.0  # while playing, the field is read again from then
        self._error_due = 0.0  # while playing, the error graph is read again from then
        self._energy_due = 0.0  # while playing, the energy graph is read again from then
        self._evidence_due = 0.0  # while playing, the evidence is read again from then
        self._edits = 0  # edits made to the scene shown: a recorded run belongs to the count it began under
        self._catch_timer = QTimer(self)  # the live scene's catching up to a recorded run's playhead (viz.clock)
        self._catch_timer.setSingleShot(True)
        self._catch_timer.setInterval(0)
        self._catch_timer.timeout.connect(self._catch_slice)
        self._init_additions()
        self._region_timer = QTimer(self)
        self._region_timer.setSingleShot(True)
        self._region_timer.setInterval(REGION_MS)
        self._region_timer.timeout.connect(self._show_overlay)

    # --- building ---------------------------------------------------------------------

    def _build_views(self):
        """The three views of the scene, one shown at a time, and the graphs."""
        self.track, self.plane, self.solid = TrackView(), PlaneView(), SolidView()
        self.stack = FrameStackView()  # the plane stacked through time, for a frame's change
        self.views = QStackedWidget()
        for view in (self.track, self.plane, self.solid):
            self.views.addWidget(view)
            view.object_clicked.connect(self.inspect)
            view.edit_dragged.connect(self.drag_edit)
            view.drag_started.connect(self._drag_started)
            view.drag_finished.connect(self.refresh)
            view.add_requested.connect(self._add_here)
            view.rest_requested.connect(self.set_at_rest)
            view.remove_requested.connect(self.remove_object)
        self.views.addWidget(self.stack)
        self.stack.region_changed.connect(self._region_changed)
        self.systems_view = SystemsView()  # a scene's lattices and engines (Tier 12)
        self.views.addWidget(self.systems_view)
        self.systems_view.optics_dragged.connect(self.drag_optics)
        self.systems_view.optics_what_if.connect(self.optics_what_if)
        self.systems_view.bench_probed.connect(self.probe_bench)
        self.systems_view.bench_what_if.connect(self.bench_what_if)
        self.phase_view = PhaseView()  # systems in generalized coordinates (Tier 10)
        self.views.addWidget(self.phase_view)
        self.phase_diagram_view = PhaseDiagramView()  # any program's (q, p) panels with their flow
        self.views.addWidget(self.phase_diagram_view)
        self.component_graphs = ComponentGraphs()  # x-t and y-t beside the path
        self.component_graphs.hide()
        self.patch_view = PatchView(self)  # a patch of states carried by the map (A5.44)
        self.patch_view.hide()
        self.plane.region_changed.connect(self._region_changed)
        self.solid.region_changed.connect(self._region_changed)
        self.graphs, self.energy_graph, self.error_graph = GraphView(), EnergyGraph(), ErrorGraph()
        for graph in (self.graphs, self.energy_graph, self.error_graph):
            graph.setMinimumHeight(180)  # the drawer may be short: the view comes first
        self.graph_component = QComboBox()
        self.graph_component.setToolTip("The component the graphs plot against time")
        self.graph_component.currentIndexChanged.connect(lambda _: self.refresh())
        self.graph_header = QWidget()
        row = QHBoxLayout(self.graph_header)
        row.setContentsMargins(0, 0, 0, 0)
        row.addWidget(caption("component", wrap=False))
        row.addWidget(self.graph_component)
        self.graph_header.hide()

    def _build_panels(self):
        """Every panel, before the layout places them."""
        self.bodies_panel = BodiesPanel(self)
        self.inspector = InspectorPanel(self)
        self.body_page = QWidget()
        column = QVBoxLayout(self.body_page)
        column.setContentsMargins(0, 0, 0, 0)
        column.setSpacing(0)
        column.addWidget(self.bodies_panel)
        column.addWidget(self.inspector, 1)
        self.environment_panel = EnvironmentPanel(self)
        self.explainer = ExplainerPanel()
        self.assumptions_panel = AssumptionsPanel(readings.assumptions_held())
        self.universe_panel = UniversePanel(self)
        self.watches_panel, self.events_panel = WatchesPanel(self), EventsPanel()
        self.events_page = events_page(self.watches_panel, self.events_panel)
        self.compare_panel = ComparePanel(self)
        self.evidence_panel = EvidencePanel()
        self.time_bar = RunBar(self)
        self.theory_band = TheoryBand()  # A4: each subsystem's theory over the run, under the run bar
        self._gallery = None  # built when first shown (592 cards cost seconds): see the `gallery` property
        self.gallery_holder = _GalleryHolder(self)
        self._build_readings_page()
        self._build_graphs_page()

    def _build_readings_page(self):
        self.readings_panel = ReadingsPanel()
        self.relative_panel = RelativePanel(self)
        self.energy_panel = EnergyPanel()
        self.collisions_panel = CollisionsPanel()
        page = self.readings_page = SwitchedPage()
        page.add("bodies", "Bodies", self.readings_panel, "Every body now")
        page.add("relative", "Relative motion", self.relative_panel, "One body seen from another")
        page.add("energy", "Energy", self.energy_panel, "The selected body's energy and work")
        page.add("collisions", "Collisions", self.collisions_panel, "Every collision so far")
        for name in ("relative", "energy", "collisions"):
            page.set_shown(name, False)
        page.right.addWidget(self.readings_panel.ranges)
        page.right.addWidget(self.readings_panel.everything)
        page.tabs.currentChanged.connect(self._readings_switches)
        self.readings_tabs = page.tabs

    def _readings_switches(self, index):
        """The Bodies table's two switches show with the Bodies table."""
        for button in (self.readings_panel.ranges, self.readings_panel.everything):
            button.setVisible(index == 0)

    def _build_graphs_page(self):
        page = self.graphs_page = SwitchedPage()
        page.add("motion", "Motion: x, v, a", self.graphs, "Position, velocity and acceleration")
        page.add("error", "Error", self.error_graph, "Simulated less calculated, with the range")
        page.add("energy", "Energy", self.energy_graph, "The selected body's energies")
        page.set_shown("energy", False)
        self.mass_graph = MassGraph()  # Tier 4: each rocket's mass as it burns
        page.add("mass", "Mass", self.mass_graph, "Each rocket's mass against time")
        page.set_shown("mass", False)
        self.spacetime = SpacetimeView(self)  # Tier 13b: world lines in a chosen frame
        page.add("spacetime", "Spacetime", self.spacetime, "World lines, ct against x, in a frame")
        page.extras.addWidget(self.graph_header)
        page.tabs.currentChanged.connect(lambda _: self.refresh())
        self.graph_tabs = page.tabs

    def _fill_scene_column(self, column):
        """The vector bar (from Tier 1: a line has no vectors to show), the scene's view with the
        components' graphs beside it, and the run bar, down `column`."""
        self.vector_bar = VectorBar(self)
        column.addWidget(self.vector_bar)
        beside = self.beside_split = QSplitter(Qt.Orientation.Horizontal)
        beside.addWidget(self.views)
        beside.addWidget(self.component_graphs)
        beside.addWidget(self.patch_view)
        beside.setStretchFactor(0, 3)
        beside.setStretchFactor(1, 2)
        beside.setChildrenCollapsible(False)
        self.plot_strip = PlotStrip()  # a program's series against time (rule 6.6.8)
        self.plot_strip.hide()
        stacked = QSplitter(Qt.Orientation.Vertical)
        stacked.addWidget(beside)
        stacked.addWidget(self.plot_strip)
        stacked.setStretchFactor(0, 3)
        stacked.setStretchFactor(1, 2)
        stacked.setChildrenCollapsible(False)
        column.addWidget(stacked, 1)
        column.addWidget(self.time_bar)
        column.addWidget(self.theory_band)

    def _build_layout(self):
        """The top bar; the stage (the gallery, or the scene over its drawer); the side panel."""
        self.top_bar = TopBar()
        self._fill_top_bar()
        self.drawer = Drawer()
        pages = (self.graphs_page, self.readings_page, self.events_page, self.evidence_panel,
                 self.compare_panel)  # fmt: skip
        for page, title in zip(pages, self.drawer_titles):
            self.drawer.add_page(page, title)
        self.drawer.folded.connect(self._drawer_folded)
        self.drawer.currentChanged.connect(lambda _: self.refresh())
        scene_top = QWidget()
        column = QVBoxLayout(scene_top)
        column.setContentsMargins(0, 0, 0, 0)
        column.setSpacing(0)
        self._fill_scene_column(column)
        self.scene_split = QSplitter(Qt.Orientation.Vertical)
        self.scene_split.addWidget(scene_top)
        self.scene_split.addWidget(self.drawer)
        self.scene_split.setStretchFactor(0, 1)
        self.scene_split.setSizes([660, 280])
        self.drawer.set_folded(True)  # the view first; G or a tab opens the graphs and tables
        self.stage = QStackedWidget()
        self.stage.addWidget(self.gallery_holder)
        self.stage.addWidget(self.scene_split)
        self.side_tabs = QTabWidget()
        self.side_tabs.setDocumentMode(True)
        for title, widget in zip(
            self.side_titles,
            (
                self.explainer,
                self.body_page,
                self.environment_panel,
                self.assumptions_panel,
                self.universe_panel,
            ),
        ):
            self.side_tabs.addTab(widget, title)  # fmt: skip
        for index, title in enumerate(self.side_titles):
            tip = f"{SIDE_TIPS[title]} (Ctrl+{index + 1})"
            self.side_tabs.setTabToolTip(index, tip)
        self.split = QSplitter(Qt.Orientation.Horizontal)
        self.split.addWidget(self.stage)
        self.split.addWidget(self.side_tabs)
        self.split.setStretchFactor(0, 1)
        self.split.setSizes([1130, 470])
        central = QWidget()
        layout = QVBoxLayout(central)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        layout.addWidget(self.top_bar)
        layout.addWidget(self.split, 1)
        self.setCentralWidget(central)
        self.panels = PanelDock(self, {**PAGE_TIPS, **SIDE_TIPS}, user_settings())
        self.panels.restore()  # the calm window, then what the user left open

    def _fill_top_bar(self):
        bar = self.top_bar
        self.gallery_action.setIcon(icon("presets"))
        presets_button = bar.add_left(QToolButton())
        presets_button.setDefaultAction(self.gallery_action)
        presets_button.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextBesideIcon)
        if self.builds_scenes:
            bar.add_left(
                menu_button("New", self.new_scene_menu, "Start an empty line, plane or space")
            )
            for item in self.axes_actions.values():
                bar.add_right(QToolButton()).setDefaultAction(item)
            bar.add_divider()
        self.panels_menu = QMenu("Panels", self)  # filled by the PanelDock once it is built
        self.panels_button = bar.add_right(
            menu_button("Panels", self.panels_menu, "Open the Body, Environment, Assumptions, "
                        "graphs, readings, events, evidence and compare panels")
        )
        bar.add_right(menu_button("Show", self.show_menu, "What the views draw over the scene"))

    # --- the one place every edit goes through ----------------------------------------

    def _attempt(self, what, call):
        """Make one Scene call; on refusal change nothing and say why."""
        self._ready_for_edit()  # an edit is made to the engine's own state, which a recorded run's playhead is ahead of
        try:
            result = call()
        except ValidationError as failure:
            self._fail(f"Validation failed: {failure}", failure)
            self.pause()
            return False
        except REFUSED as refusal:
            self._fail(f"{what} refused: {refusal}", refusal)
            return False
        self._curves_scene = None  # the scene changed: its calculator curves are computed again
        if what != "Reset":  # a reset starts the same run again; any other call may change it
            self._edits += 1
            self._rerecord()
        self.refresh()
        return result if result is not None else True

    def _say(self, message):
        self.last_message = message
        self.statusBar().setStyleSheet("")
        self.statusBar().showMessage(message, 8000)
        logger.info(message)

    def _fail(self, message, failure=None):
        """Say what failed, in red; for a refusal or a failed check, name the assumptions it
        enforces and flag them in the Assumptions panel (A0.39)."""
        if failure is not None:
            ids = readings.assumptions_behind(failure)
            if ids:
                message = f"{message} [{', '.join(ids)}]"
                when = figure_text(readings.figure(self.scene.time)) if self.scene else ""
                self.assumptions_panel.flag(ids, when, message)
        self.last_error = message
        self.statusBar().setStyleSheet(f"color: {BAD};")
        self.statusBar().showMessage(message)
        logger.warning(message)

    # --- where things are shown -------------------------------------------------------

    def show_gallery(self, shown=True):
        """Show the preset gallery across the window, or the scene beside its panels."""
        self.stage.setCurrentWidget(self.gallery_holder if shown else self.scene_split)
        self.side_tabs.setVisible(not shown)
        self.gallery_action.blockSignals(True)
        self.gallery_action.setChecked(bool(shown))
        self.gallery_action.blockSignals(False)
        if shown and self._gallery is not None:
            self._gallery.search.setFocus()

    def _raise_panel(self, title):
        """Bring the side panel's tab `title` to the front, opening it if it was put away."""
        self.panels.open(title)

    def show_laws(self):
        """The Environment's Laws, opened: the laws promised, kept or broken (A5.16)."""
        self._raise_panel("Environment")
        self.environment_panel.laws_section.set_expanded(True)

    def _show_drawer(self, shown):
        if shown and not self.drawer.open_titles():
            self.panels.open(self.drawer_titles[0])  # G with no page open: the graphs
        self.drawer.set_folded(not shown)

    def _drawer_folded(self, folded):
        self.drawer_action.blockSignals(True)
        self.drawer_action.setChecked(not folded)
        self.drawer_action.blockSignals(False)
        total = sum(self.scene_split.sizes())
        bar = self.drawer.maximumHeight() if folded else 300
        self.scene_split.setSizes([total - bar, bar])  # folded, the view takes the height
        if not folded:
            self.refresh()  # the page opened is read now

    def _built_by_hand(self):
        """A body made by hand: the scene is shown, and the body inspected."""
        self.show_gallery(False)
        self._raise_panel("Body")
        self._retitle()

    def inspect(self, object_id):
        """Select a body and open it in the Body panel: a click in a view or in the list."""
        self._raise_panel("Body")
        self.select(object_id)

    def select(self, object_id):
        self.selected = object_id
        self.refresh()

    # --- scenes -----------------------------------------------------------------------

    def new_scene(self, axes=1):
        """Start an empty scene of `axes` axes: a line, a plane or space."""
        scene = Scene()
        try:
            scene.set_axes(axes)
        except REFUSED as refusal:
            self._fail(f"A new scene refused: {refusal}")
            return False
        self.open_scene(scene)
        self._say(f"A new scene of {axes} {'axis' if axes == 1 else 'axes'}: add a body to it.")
        return True

    def set_axes(self, axes):
        """The 2D/3D switch: give the scene shown `axes` axes, the Scene's set_axes.

        A plane made space keeps every body in the plane z = 0, the solid view turned to face
        it; space becomes a plane when every body lies and moves in z = 0, and a refusal says
        what lies out of it.
        """
        before, peopled = self.scene.axes, bool(self.scene.objects())
        self.preview_extents = {}  # the run previewed in the old number of axes is no guide
        result = self._attempt("The number of axes", lambda: self.scene.set_axes(axes))
        self._preview()
        if not result:
            self.refresh()  # the switch shows the axes the scene kept
            return result
        if axes == 3 and before == 2:
            self.solid.turn_to(*TURNED)  # facing the x-y plane, the bodies' own
        self.fit_view()
        self._retitle()
        message = f"The scene has {axes} {'axis' if axes == 1 else 'axes'}."
        if peopled and (before, axes) == (2, 3):
            message += " Every body stays in the plane z = 0, and a new body is made there."
        elif peopled and (before, axes) == (3, 2):
            message += " Every body lay and moved in the plane z = 0."
        self._say(message)
        self.refresh()
        return result

    def open_scene(self, scene):
        """Show `scene`, built in code by the Scene's own calls; it has no preset, so no
        walkthrough."""
        self._show_scene(scene, None)
        self.explainer.clear()
        self._preview()
        self.refresh()
        self._built_by_hand()
        return True

    def _show_scene(self, scene, preset):
        """Replace the scene and forget everything shown of the last one; the laws the window
        watches are watched in it too (A5.22)."""
        self._drop_playhead()  # a recorded run of the old scene owes the new one nothing
        self.pause()
        self.scene, self.preset = scene, preset
        self.program_path, self.program_text_shown = None, ""  # a program's install sets them again
        self._speed_by_hand = False  # a new scene opens at the speed chosen for its run (Clock.choose_speed)
        self.speed = 1.0
        self.time_bar.show_speed(self.speed)
        self.plane.ground_marks = ground_marks(preset.key) if preset is not None else []  # the evidence on the floor
        self.saved_run_panel.show_run(preset)  # decision 6: a long run, saved, played there
        for law in self.law_checks:
            scene.set_law_check(law, True)
        self._warned = set()
        self._refusal_note = ""  # a refusal met in the last scene is not this one's (A0.11)
        self.last_error = ""
        self.selected = None
        self.strobe = None
        self.comparisons = []
        self.compare_panel.table.setRowCount(0)
        self.compare_panel.show_drifts([])
        self.compare_panel.show_errors([])
        self.preview_extents = {}
        self.preview_series = []
        self.plot_strip.show_series([])
        self._focus_kept = None
        self._component_axes = None
        for view in (self.plane, self.solid, self.stack):
            view.reset_scales()
            view.focus_points, view.links = None, []
        self.plane.set_y_stretch(getattr(preset, "y_scale", 1.0))  # the header's `scale y K` (a fall beside kilometres)
        if self._gallery is not None:
            self._gallery.select(None if preset is None else preset.key)
        self.fit_view()

    def _tier(self):
        """The tier of the preset shown, or for a scene built by hand the latest tier whose
        ideas it uses."""
        if self.preset is not None:
            return self.preset.tier
        scene, bodies = self.scene, self.scene.objects()
        massive = (
            scene.gravity is not None
            or scene.planet is not None
            or any(b.mass is not None for b in bodies)
        )
        if scene.solver == "tier 8":
            return 8
        if scene.collision_kind == "contact" or any(b.static for b in bodies):
            return 7
        if any(b.shape is not None for b in bodies):
            return 6
        if scene.gravitation or scene.integrator != "explicit euler":
            return 5
        if scene.collision_kind is not None or any(
            b.mass is not None and scene.radius(b.id) is not None for b in bodies
        ):
            return 4
        if massive:
            return 2
        return 0 if scene.axes == 1 else 1

    def _retitle(self):
        """The window's title and the top bar's: the preset shown, or a scene of one's own, and
        its tier."""
        tier = tier_title(self._tier())
        if self.preset is not None:
            title, window = self.preset.name, f"{tier}: {self.preset.name}"
            subtitle = f"{tier} · {self.preset.description}"
        else:
            title = "A scene of your own" if self.scene.objects() else "An empty scene"
            window, subtitle = tier, f"{tier} · {AXES_WORDS[self.scene.axes]}"
        self.top_bar.set_title(title, subtitle)
        self.setWindowTitle(f"Physics engine sandbox: {window}")

    def scene_view(self):
        """The view drawing the scene now: the track, the plane or the solid view."""
        return self.views.currentWidget()

    def fit_view(self):
        """Forget any zoom or pan of every view: show the whole scene again."""
        for view in (self.track, self.plane, self.solid, self.stack):
            view.fit()

    def _add_here(self, place, with_mass):
        """A right click's "Add a body at ...": the place typed as the view read it, in the
        frame it is drawn from while one is (place_drawn)."""
        place = self.place_drawn(place)
        if with_mass:
            return self.add_body(x=place)
        return self.add_object(x=place)

    def _drag_started(self):
        if self.playing:
            self.pause()
            self._say("Paused while a body is dragged; Play goes on from the edit.")

    # --- presets and comparisons ------------------------------------------------------

    def load_preset(self, key, *, preview=True):
        """Replace the scene with a preset's, built by its own calls."""
        self.pause()
        preset = presets.find_preset(key)
        self._show_scene(presets.load(preset), preset)
        focus = [body.id for body in self.scene.objects() if body.name == preset.focus]
        self.selected = focus[0] if focus else None
        self.strobe = None if preset.strobe is None else readings.figure(preset.strobe)["value"]
        self.compare_panel.sizes.setText(
            ", ".join(number(readings.figure(size)["value"], 10) for size in preset.compare)
        )
        if preset.view in ("vertical", "horizontal"):  # a line's; a plane or a solid has its own
            self.track.set_vertical(preset.view == "vertical")
            self.vertical_action.setChecked(preset.view == "vertical")
        self.stack_mode = (
            preset.stacked
        )  # a plane drawn in three axes, x, y and time (viz.frame_stack)
        self.stack.reset()
        self.apply_shows(preset.shows or ())
        self.explainer.show_preset(preset)
        self._raise_panel("Guide")
        self.show_gallery(False)
        self._retitle()
        if preview:
            self.loading_key = preset.key  # the preview of the preset as built: from the run cache
            try:
                self._preview(saved=self.saved_run_panel.found)  # decision 6: no long run on loading
            finally:
                self.loading_key = None
        else:
            self._preview_generation += 1
            self.preview_pending = False
            self.preview_record = None
            self.horizon = 1.0
        self._say(f"Loaded {preset.name}.")
        self.refresh()
        return True
