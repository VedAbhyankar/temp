"""The sandbox window: owns the Scene, draws it, and turns every control into
one of the Scene's own public calls, the calls a preset makes and code can
make directly. After each call it reads the scene back through
simulation.readings and refreshes every view and panel.

The scene is drawn by the view its number of axes calls for: the track for a
line (Tier 0), the plane for two axes and the solid view for three (Tier 1).
The views swap whenever a scene is shown, made, or given its number of axes.
The scene toolbar's switch, Line, 2D and 3D, gives the scene shown its number of
axes, as UniverseBuilder's view toolbar turns between its flat and solid views: a
plane made space keeps every body in z = 0 and turns the solid view to face it,
where a new body is made too; space flattens when every body lies in z = 0, and a
refusal says what lies out of the plane.
In a scene of two or three axes every value is typed and read component by
component, the graphs plot the component chosen above them, and the Readings
dock also shows the motion of one body seen from another.

In a scene of two or three axes a body may have a mass (Tier 2): Objects adds
one, the Inspector chooses its mass before a run and sets, ends or schedules
its named forces, alone or as an equal and opposite pair with another body,
and the scene toolbar chooses the scene's field g before a run. The views
draw each such body's forces, weight and net force (View > Force arrows), and
the Readings give its mass and the net force on it. The graphs plot x, v and
a against time as before: a body's a(t) is its net force over its mass, and
the net force itself is not recorded per step, so it has no graph of its own.

Once a body has a mass (Tier 3), the Readings' Energy tab gives the selected
body's kinetic, potential and mechanical energy now and the work each force
has done on it beside its kinetic energy's change; the graphs' Energy tab
plots its energies against time, the mechanical energy also at a scale of its
own against its starting value, where forward Euler's drift shows; and
Compare gives each run's change in mechanical energy in a field. All of it is
read from the simulation, after the steps: energy moves and stops nothing.

The views take the pointer as well as the panels do. Dragging a body moves
it; dragging the ring at the tip of the selected body's velocity, its
acceleration (a body without a mass) or one of its named forces sets that
vector; Alt-drag from a body draws its velocity; a right click adds a body
where it is made, or sets a body at rest or removes it. The view types the
components a pixel resolves, and the window makes the Scene call the
Inspector makes for the same edit: set_position, set_velocity,
set_acceleration, set_force (set_force_pair for a force one of an equal and
opposite pair), add_object, add_body or remove_object. Play pauses while a
body is dragged. Every window is dark ink on white paper, whatever colour
scheme the system is in (viz.paper).

An edit the scene refuses (text that is no number, a value of the wrong
dimension, a moment already passed, a calculator that will not guess) changes
nothing and is reported in the status bar. A step that breaks an error bound
raises ValidationError in the scene; play stops and the failure is reported.
"""

import logging
import re
import time
from bisect import bisect_left

from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QAction, QActionGroup, QKeySequence
from PySide6.QtWidgets import (
    QApplication,
    QCheckBox,
    QComboBox,
    QDockWidget,
    QFileDialog,
    QHBoxLayout,
    QInputDialog,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QSplitter,
    QStackedWidget,
    QTabWidget,
    QToolBar,
    QToolButton,
    QVBoxLayout,
    QWidget,
)

from simulation import gas_readings, inputs, presets, readings
from simulation.readings import AXIS_NAMES
from simulation.scene import Scene, ValidationError
from viz.energy_panel import EnergyPanel
from viz.environment_panel import EnvironmentPanel
from viz.energy_view import EnergyGraph
from viz.error_view import ErrorGraph
from viz.frame_panel import FramePanel
from viz.gas_panel import GasPanel
from viz.formatting import body_label, component_names, figure_text, number
from viz.graph_view import GraphView, thinned
from viz.paper import use_paper
from viz.guide_panels import ComparePanel, ExplainerPanel, PresetsPanel, TimeBar
from viz.panels import (
    CollisionsPanel,
    ContactsPanel,
    AssumptionsPanel,
    EventsPanel,
    InspectorPanel,
    ObjectsPanel,
    ReadingsPanel,
    RelativePanel,
    WatchesPanel,
)
from viz.plane_view import PlaneView
from viz.solid_view import TURNED
from viz.solid_view import VIEWS as SOLID_VIEWS
from viz.solid_view import SolidView
from viz.track_view import TrackView

logger = logging.getLogger(__name__)

TITLES = {
    1: "Physics engine sandbox: Tier 0, scalar kinematics",
    2: "Physics engine sandbox: Tier 1, vector kinematics",
    3: "Physics engine sandbox: Tier 1, vector kinematics",
}
TITLE = TITLES[1]


def _number_or_none(text):
    """The number a field's text reads as, or None: to tell an edit from a field left."""
    try:
        return float(text.strip().replace("−", "-"))
    except ValueError:
        return None


TIER_TITLES = {
    0: "Tier 0, scalar kinematics",
    1: "Tier 1, vector kinematics",
    2: "Tier 2, Newtonian dynamics",
    3: "Tier 3, work and energy",
    4: "Tier 4, momentum and collisions",
    5: "Tier 5, gravitation and integrators",
    6: "Tier 6, rotation and rigid bodies",
    7: "Tier 7, collision detection and contacts",
    12: "Tier 12, statistical mechanics and thermodynamics",
}
SCENE_KINDS = ((1, "A line, 1 axis"), (2, "A plane, 2 axes"), (3, "Space, 3 axes"))
AXES_SWITCH = (
    (1, "Line", "A line, one axis (Tier 0); a scene with bodies keeps its own"),
    (2, "2D", "A plane, x along and y up: space flattens when every body lies in z = 0"),
    (3, "3D", "Space, z across: every body of a plane stays in z = 0"),
)  # the scene toolbar's switch between a line, a plane and space
FIELDS = (
    ("none", "No pull"),
    ("earth", "The Earth's pull: G M / r², 9.820 m/s² at the ground"),
    ("moon", "The Moon's pull: G M / r², 1.624 m/s² at the ground"),
    ("custom", "A uniform field g, an idealisation..."),
)  # the scene toolbar's choices of field: a planet's real pull, or a uniform field typed
COLLISION_CHOICES = (
    (None, "Bodies pass through"),
    ("elastic", "Collide elastically"),
    ("stick", "Collide and stick"),
    ("contact", "Meet at contact points"),
)  # the scene toolbar's choices of how bodies collide (Tier 4) or meet by contact (Tier 7)
INTEGRATORS = (
    ("explicit euler", "Forward Euler"),
    ("symplectic euler", "Symplectic Euler"),
    ("velocity verlet", "Velocity Verlet"),
)  # the scene toolbar's integrators (Tier 5)
PLANETS = ("earth", "moon")  # the planets a scene may stand on (A5.27)
FIRST_COMPONENT = 1  # a flat or solid scene's graphs first show y: heights, as the upright track
FRAME_MS = 16  # the play timer's interval
STEPS_PER_FRAME = (
    4000  # the most steps one frame of play takes; faster asked, the clock falls behind
)
RUN_CHUNK = 2000  # Run to stop takes steps in chunks of this, keeping the window responsive
RUN_STEP_LIMIT = 2_000_000
RUN_TIME_LIMIT = 1000.0  # s past the present moment: Run to stop gives up there
RUN_STEPS_OF_TIME = 100_000  # or this many of the scene's steps, where that is longer
CALCULATOR_SAMPLES = 160
REGION_MS = 90  # ms the plane rests after a zoom or a pan before its field is read again
CHECKED_STYLE = (
    "QToolButton:checked:enabled { background-color: palette(highlight); "
    "color: palette(highlighted-text); border-radius: 4px; }"
)  # a toolbar's chosen setting, read at a glance, as UniverseBuilder's view toolbar has it
REFUSED = (ValueError, TypeError, ArithmeticError, KeyError)
SETTERS = {
    "position": "set_position",
    "velocity": "set_velocity",
    "acceleration": "set_acceleration",
}
READINGS = {"position": "x", "velocity": "v", "acceleration": "a"}  # a Reading's names


class SandboxWindow(QMainWindow):
    builds_scenes = True  # whether the window offers a new, empty scene to build

    def __init__(self):
        use_paper()  # before any widget is made, so every one is made on paper
        super().__init__()
        self.scene = Scene()
        self.selected = None
        self.preset = None
        self.speed = 1.0
        self.strobe = None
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
        self._last_tick = None
        self._timer = QTimer(self)
        self._timer.setInterval(FRAME_MS)
        self._timer.timeout.connect(self._tick)
        self._field_key = None  # what the plane's field samples were read for
        self._field_due = 0.0  # while playing, the field is read again from then
        self._region_timer = QTimer(self)
        self._region_timer.setSingleShot(True)
        self._region_timer.setInterval(REGION_MS)
        self._region_timer.timeout.connect(self._show_overlay)

        self.track = TrackView()
        self.plane = PlaneView()
        self.solid = SolidView()
        self.views = QStackedWidget()
        for view in (self.track, self.plane, self.solid):
            self.views.addWidget(view)
            view.object_clicked.connect(self.select)
            view.edit_dragged.connect(self.drag_edit)
            view.drag_started.connect(self._drag_started)
            view.drag_finished.connect(self.refresh)
            view.add_requested.connect(self._add_here)
            view.rest_requested.connect(self.set_at_rest)
            view.remove_requested.connect(self.remove_object)
        self.plane.region_changed.connect(self._region_changed)
        self.solid.region_changed.connect(self._region_changed)
        self.graphs = GraphView()
        self.graph_component = QComboBox()
        self.graph_component.setToolTip("The component the graphs plot against time")
        self.graph_header = QWidget()
        header = QHBoxLayout(self.graph_header)
        header.setContentsMargins(6, 2, 6, 0)
        header.addWidget(QLabel("Graphs of the component"))
        header.addWidget(self.graph_component)
        header.addStretch(1)
        self.graph_header.hide()
        graph_box = QWidget()
        box = QVBoxLayout(graph_box)
        box.setContentsMargins(0, 0, 0, 0)
        box.setSpacing(0)
        box.addWidget(self.graph_header)
        box.addWidget(self.graphs, 1)
        self.energy_graph = EnergyGraph()
        self.error_graph = ErrorGraph()
        self.graph_tabs = QTabWidget()  # Energy shows once a body has a mass (Tier 3)
        self.graph_tabs.setDocumentMode(True)
        self.graph_tabs.addTab(graph_box, "Motion: x, v, a")
        self.graph_tabs.addTab(self.error_graph, "Error: simulated less calculated")
        self.graph_tabs.addTab(self.energy_graph, "Energy")
        self.graph_tabs.setTabVisible(2, False)
        self._error_due = 0.0  # while playing, the error graph is read again from then
        self._energy_due = 0.0  # while playing, the energy graph is read again from then
        splitter = QSplitter(Qt.Orientation.Vertical)
        splitter.addWidget(self.views)
        splitter.addWidget(self.graph_tabs)
        splitter.setSizes([560, 400])  # the scene first
        self.setCentralWidget(splitter)
        self.graph_component.currentIndexChanged.connect(lambda _: self.refresh())
        self.graph_tabs.currentChanged.connect(lambda _: self.refresh())

        self.objects_panel = ObjectsPanel(self)
        self.inspector = InspectorPanel(self)
        self.watches_panel = WatchesPanel(self)
        self.readings_panel = ReadingsPanel()
        self.relative_panel = RelativePanel(self)
        self.readings_tabs = QTabWidget()
        self.readings_tabs.addTab(self.readings_panel, "Bodies")
        self.readings_tabs.addTab(self.relative_panel, "Relative motion")
        self.energy_panel = EnergyPanel()
        self.readings_tabs.addTab(self.energy_panel, "Energy")  # shown once a body has a mass
        self.readings_tabs.setTabVisible(2, False)
        self.collisions_panel = CollisionsPanel()
        self.readings_tabs.addTab(self.collisions_panel, "Collisions")  # once bodies collide
        self.readings_tabs.setTabVisible(3, False)
        self.contacts_panel = ContactsPanel()
        self.readings_tabs.addTab(self.contacts_panel, "Contacts")  # in contact mode (Tier 7)
        self.readings_tabs.setTabVisible(4, False)
        self.frame_panel = FramePanel(self)
        self.readings_tabs.addTab(self.frame_panel, "Frame")  # once a body has a mass (A2.20)
        self.gas_panel = GasPanel(self._set_gas_arithmetic, self._set_gas_walls)
        self.readings_tabs.addTab(self.gas_panel, "Gas")  # once the scene holds a gas (Tier 12)
        self.readings_tabs.setTabVisible(5, False)
        self.readings_tabs.tabBar().hide()
        self.events_panel = EventsPanel()
        self.explainer = ExplainerPanel()
        self.presets_panel = PresetsPanel(self, presets.ALL)
        self.compare_panel = ComparePanel(self)
        self.assumptions_panel = AssumptionsPanel(readings.assumptions_held())
        self.environment_panel = EnvironmentPanel(self)
        self.time_bar = TimeBar(self)
        self.time_toolbar = QToolBar("Time")
        self.time_toolbar.setMovable(False)
        self.time_toolbar.addWidget(self.time_bar)
        self.addToolBar(self.time_toolbar)

        self.docks = {}
        self._build_docks()
        self._build_menus()
        if self.builds_scenes:
            self._build_scene_toolbar()
        self._build_view_toolbar()
        self.statusBar().showMessage(
            "Load a preset from the Presets panel, or add a body and build a scene."
        )
        self.setWindowTitle(TITLE)
        self.refresh()

    # --- layout -----------------------------------------------------------------------

    def _build_docks(self):
        left, right, bottom = (
            Qt.DockWidgetArea.LeftDockWidgetArea,
            Qt.DockWidgetArea.RightDockWidgetArea,
            Qt.DockWidgetArea.BottomDockWidgetArea,
        )
        for title, widget, area in (
            ("Objects", self.objects_panel, left),
            ("Inspector", self.inspector, left),
            ("Watches", self.watches_panel, left),
            ("Environment", self.environment_panel, right),
            ("Explainer", self.explainer, right),
            ("Presets", self.presets_panel, right),
            ("Compare", self.compare_panel, right),
            ("Assumptions", self.assumptions_panel, right),
            ("Events", self.events_panel, right),
            ("Readings", self.readings_tabs, bottom),
        ):
            self._add_dock(title, widget, area)
        self.tabifyDockWidget(self.docks["Inspector"], self.docks["Watches"])
        self.tabifyDockWidget(self.docks["Explainer"], self.docks["Environment"])
        for title in ("Presets", "Compare", "Assumptions"):
            self.tabifyDockWidget(self.docks["Explainer"], self.docks[title])
        self.docks["Inspector"].raise_()
        self.docks["Presets"].raise_()
        self.resizeDocks([self.docks["Readings"]], [150], Qt.Orientation.Vertical)
        self.resizeDocks(
            [self.docks["Objects"], self.docks["Explainer"]], [330, 420], Qt.Orientation.Horizontal
        )

    def _add_dock(self, title, widget, area):
        """Dock `widget` under `title`; the Panels menu lists every dock added."""
        dock = QDockWidget(title, self)
        dock.setObjectName(title)
        dock.setWidget(widget)
        self.addDockWidget(area, dock)
        self.docks[title] = dock
        return dock

    def _build_menus(self):
        def action(menu, text, slot, shortcut=None, checkable=False, checked=False):
            item = QAction(text, self)
            if shortcut:
                item.setShortcut(QKeySequence(shortcut))
            item.setCheckable(checkable)
            item.setChecked(checked)
            item.triggered.connect(slot)
            menu.addAction(item)
            return item

        bar = self.menuBar()
        file_menu = bar.addMenu("File")
        self.new_scene_menu = None
        if self.builds_scenes:
            self.new_scene_menu = file_menu.addMenu("New scene")
            for axes, text in SCENE_KINDS:
                action(self.new_scene_menu, text, lambda _=False, n=axes: self.new_scene(n))
        action(file_menu, "Export run as CSV...", self._export_dialog, "Ctrl+E")
        action(file_menu, "Quit", self.close, "Ctrl+Q")
        run_menu = bar.addMenu("Run")
        action(run_menu, "Play / Pause", self.toggle_play, "Space")
        action(run_menu, "Step", self.step_once, "Right")
        action(run_menu, "Run to stop", self.run_to_stop, "Ctrl+R")
        action(run_menu, "Reset", self.reset, "R")
        watch_menu = run_menu.addMenu("Warn when a law is not kept")
        self.law_check_actions = {}
        for law in readings.LAW_NAMES:
            self.law_check_actions[law] = action(
                watch_menu,
                law.capitalize(),
                lambda checked, n=law: self.set_law_check(n, checked),
                None,
                True,
                False,
            )
        view_menu = bar.addMenu("View")
        self.vertical_action = action(
            view_menu, "Track upright", self._set_vertical, None, True, True
        )
        action(view_menu, "Calculator ring and curves", self._set_calculator, None, True, True)
        action(view_menu, "Error ranges", self._set_ranges, None, True, True)
        action(view_menu, "Velocity arrows", self._set_velocity_arrows, None, True, True)
        action(view_menu, "Acceleration arrows", self._set_acceleration_arrows, None, True, False)
        self.force_arrows_action = action(
            view_menu, "Force arrows", self._set_force_arrows, None, True, True
        )
        self.contacts_action = action(
            view_menu, "Contacts: points, normals and pushes", self._set_contacts, None, True, True
        )
        self.contacts_action.setToolTip(
            "Each contact's points, its normal from the first body toward the second, and the "
            "impulse on each moving body (Tier 7), fading over a quarter of a second"
        )
        self.equal_arrows_action = action(
            view_menu, "Arrows of one length, size by shade", self.set_equal_arrows, None, True,
            False,
        )  # fmt: skip
        view_menu.addSeparator()
        self.vector_field_action = action(
            view_menu, "Show the vector field", self.set_vector_field_shown, None, True, False
        )
        self.vector_field_action.setToolTip(
            "The field g = -grad φ over the plane (A5.12): arrows of one length giving its "
            "direction, coloured by |g|, on a log scale where it spans decades"
        )
        self.potential_field_action = action(
            view_menu, "Show the potential field", self.set_potential_field_shown, None, True, False
        )
        self.potential_field_action.setToolTip(
            "The potential φ over the plane (A5.12), the potential energy per kilogram of a test "
            "body: a heat map, and equipotentials at even steps of φ"
        )
        view_menu.addSeparator()
        action(view_menu, "Slopes on the graphs", self._set_slopes, None, True, True)
        action(view_menu, "Strobe interval...", self._strobe_dialog)
        action(view_menu, "Fit the view", self.fit_view, "F")
        solid_menu = view_menu.addMenu("Solid view")
        for text, (azimuth, elevation) in SOLID_VIEWS:
            action(
                solid_menu,
                f"Turn to: {text}",
                lambda _=False, a=azimuth, e=elevation: self.solid.turn_to(a, e),
            )
        self.side_views_action = action(
            solid_menu, "Side views", self.solid.set_side_views, None, True, True
        )
        self.solid.side_button.toggled.connect(self.side_views_action.setChecked)
        panels_menu = bar.addMenu("Panels")
        for dock in self.docks.values():
            panels_menu.addAction(dock.toggleViewAction())
        help_menu = bar.addMenu("Help")
        action(help_menu, "About Tier 0", self._about)
        action(help_menu, "About Tier 1", self._about_tier1)
        action(help_menu, "About Tier 2", self._about_tier2)
        action(help_menu, "About Tier 3", self._about_tier3)
        action(help_menu, "About Tier 4", self._about_tier4)
        action(help_menu, "About Tier 5", self._about_tier5)

    def _build_scene_toolbar(self):
        """New scene, of 1, 2 or 3 axes; the number of axes of the scene shown,
        which an empty scene can change; and, in two or three axes, the scene's
        field g, chosen before a run."""
        self.scene_toolbar = QToolBar("Scene")
        self.scene_toolbar.setMovable(False)
        new_button = QToolButton()
        new_button.setText("New scene")
        new_button.setToolTip("Start an empty scene: a line, a plane or space")
        new_button.setPopupMode(QToolButton.ToolButtonPopupMode.InstantPopup)
        new_button.setMenu(self.new_scene_menu)
        self.axes_actions = {}  # the switch between a line, 2D and 3D, as UniverseBuilder's views
        switch = QActionGroup(self)
        switch.setExclusive(True)
        for axes, text, tip in AXES_SWITCH:
            item = QAction(text, self)
            item.setCheckable(True)
            item.setToolTip(tip)
            item.triggered.connect(lambda _=False, n=axes: self.set_axes(n))
            switch.addAction(item)
            self.axes_actions[axes] = item
        self.field_choice = QComboBox()
        for key, text in FIELDS:
            self.field_choice.addItem(text, key)
        self.field_choice.activated.connect(
            lambda index: self._field_chosen(self.field_choice.itemData(index))
        )
        field = QWidget()
        row = QHBoxLayout(field)
        row.setContentsMargins(8, 0, 0, 0)
        row.addWidget(QLabel("field"))
        row.addWidget(self.field_choice)
        self.scene_toolbar.setStyleSheet(CHECKED_STYLE)
        self.scene_toolbar.addWidget(new_button)
        self.scene_toolbar.addSeparator()
        self.scene_toolbar.addWidget(QLabel(" Axes: "))
        for item in self.axes_actions.values():
            self.scene_toolbar.addAction(item)
        self.scene_toolbar.addSeparator()
        self.field_action = self.scene_toolbar.addWidget(field)
        self.collisions_choice = QComboBox()
        for kind, text in COLLISION_CHOICES:
            self.collisions_choice.addItem(text, kind)
        self.collisions_choice.activated.connect(
            lambda index: self.set_collisions(self.collisions_choice.itemData(index))
        )
        self.integrator_choice = QComboBox()
        for method, text in INTEGRATORS:
            self.integrator_choice.addItem(text, method)
        self.integrator_choice.activated.connect(
            lambda index: self.set_integrator(self.integrator_choice.itemData(index))
        )
        self.gravitation_box = QCheckBox("gravitation between bodies")
        self.gravitation_box.clicked.connect(self.set_gravitation)
        self.dynamics_actions = [
            self.scene_toolbar.addWidget(widget)
            for widget in (self.collisions_choice, self.integrator_choice, self.gravitation_box)
        ]
        self.third_law_box = QCheckBox("third law")
        self.third_law_box.clicked.connect(self.set_third_law)
        self.third_law_action = self.scene_toolbar.addWidget(self.third_law_box)
        self.restitution_field = QLineEdit()
        self.restitution_field.setMaximumWidth(60)
        self.restitution_field.editingFinished.connect(
            lambda: self.set_restitution(self.restitution_field.text())
        )
        restitution = QWidget()
        row = QHBoxLayout(restitution)
        row.setContentsMargins(8, 0, 0, 0)
        row.addWidget(QLabel("restitution e"))
        row.addWidget(self.restitution_field)
        self.restitution_action = self.scene_toolbar.addWidget(restitution)
        self.insertToolBar(self.time_toolbar, self.scene_toolbar)
        self.insertToolBarBreak(self.time_toolbar)  # the clock's controls on a row of their own

    def _build_view_toolbar(self):
        """What the views draw over every scene, as UniverseBuilder's view toolbar has
        it: the vector field and the potential field, the View menu's own two actions,
        each a setting of the sandbox kept whatever scene or preset is shown."""
        self.view_toolbar = QToolBar("View")
        self.view_toolbar.setMovable(False)
        self.view_toolbar.setStyleSheet(CHECKED_STYLE)
        self.view_toolbar.addWidget(QLabel(" Show: "))
        self.view_toolbar.addAction(self.vector_field_action)
        self.view_toolbar.addAction(self.potential_field_action)
        self.addToolBar(self.view_toolbar)

    # --- the one place every edit goes through ----------------------------------------

    def _attempt(self, what, call):
        """Make one Scene call; on refusal change nothing and say why."""
        try:
            result = call()
        except ValidationError as failure:
            self._fail(f"Validation failed: {failure}", failure)
            self.pause()
            return False
        except REFUSED as refusal:
            self._fail(f"{what} refused: {refusal}", refusal)
            return False
        self.refresh()
        return result if result is not None else True

    def _set_gas_arithmetic(self, name, arithmetic):
        """The Gas panel's Set arithmetic: the gas runs on in this arithmetic (A12.27)."""
        if name:
            self._attempt("Set arithmetic", lambda: self.scene.set_gas_arithmetic(name, arithmetic))

    def _set_gas_walls(self, name, kind, kelvin):
        """The Gas panel's Set walls: every wall of the gas of this kind from now (A12.17)."""
        if name:
            temperature = inputs.temperature(repr(kelvin)) if kind == "thermal" else None
            self._attempt("Set walls", lambda: self.scene.set_gas_walls(name, kind, temperature))

    def _say(self, message):
        self.last_message = message
        self.statusBar().setStyleSheet("")
        self.statusBar().showMessage(message, 8000)
        logger.info(message)

    def _fail(self, message, failure=None):
        """Say what failed, in red; for a refusal or a failed check, name the
        assumptions it enforces and flag them in the Assumptions panel (A0.39)."""
        if failure is not None:
            ids = readings.assumptions_behind(failure)
            if ids:
                message = f"{message} [{', '.join(ids)}]"
                when = figure_text(readings.figure(self.scene.time)) if self.scene else ""
                self.assumptions_panel.flag(ids, when, message)
        self.last_error = message
        self.statusBar().setStyleSheet("color: #b3261e;")
        self.statusBar().showMessage(message)
        logger.warning(message)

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
        """The 2D/3D switch: give the scene shown `axes` axes, the Scene's set_axes. An
        empty scene takes any; with bodies, before a run, a plane becomes space with
        every body kept in the plane z = 0, the solid view turned to face it, so a new
        body is made in it too; space becomes a plane when every body lies and moves in
        z = 0, and is refused otherwise, the status bar saying what lies out of it."""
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
        self.setWindowTitle(self._title())
        message = f"The scene has {axes} {'axis' if axes == 1 else 'axes'}."
        if peopled and (before, axes) == (2, 3):
            message += " Every body stays in the plane z = 0, and a new body is made there."
        elif peopled and (before, axes) == (3, 2):
            message += " Every body lay and moved in the plane z = 0."
        self._say(message)
        self.refresh()
        return result

    def open_scene(self, scene):
        """Show `scene`, built in code by the Scene's own calls, in place of the
        current one; it has no preset, so no walkthrough."""
        self._show_scene(scene, None)
        self.explainer.clear()
        self.setWindowTitle(self._title())
        self._preview()
        self.refresh()
        return True

    def _show_scene(self, scene, preset):
        """Replace the scene and forget everything shown of the last one; the laws
        the window watches are watched in it too (A5.22)."""
        self.pause()
        self.scene, self.preset = scene, preset
        for law in self.law_checks:
            scene.set_law_check(law, True)
        self._warned = set()
        self.selected = None
        self.strobe = None
        self.comparisons = []
        self.compare_panel.table.setRowCount(0)
        self.compare_panel.show_drifts([])
        self.compare_panel.show_errors([])
        self.preview_extents = {}
        self._component_axes = None
        for view in (self.plane, self.solid):
            view.reset_scales()
        self.fit_view()

    def _title(self):
        """The window's title: the tier of the preset shown, or for a scene built
        by hand the latest tier whose ideas it uses."""
        if self.preset is not None:
            tier = self.preset.tier
        else:
            scene, bodies = self.scene, self.scene.objects()
            massive = scene.gravity is not None or any(b.mass is not None for b in bodies)
            if scene.collision_kind == "contact" or any(b.static for b in bodies):
                tier = 7
            elif any(b.shape is not None for b in bodies):
                tier = 6
            elif scene.gravitation or scene.integrator != "explicit euler":
                tier = 5
            elif scene.collision_kind is not None or any(
                b.mass is not None and scene.radius(b.id) is not None for b in bodies
            ):
                tier = 4
            elif massive:
                tier = 2
            else:
                tier = 0 if scene.axes == 1 else 1
        return f"Physics engine sandbox: {TIER_TITLES[tier]}"

    def scene_view(self):
        """The view drawing the scene now: the track, the plane or the solid view."""
        return self.views.currentWidget()

    def fit_view(self):
        """Forget any zoom or pan of every view: show the whole scene again."""
        for view in (self.track, self.plane, self.solid):
            view.fit()

    # --- bodies -----------------------------------------------------------------------

    def add_object(self, name=None, x=None):
        """Add a body without a mass, at rest with no acceleration: at the origin,
        or at `x`, a text per component."""
        name = name or f"Body {len(self.scene.objects()) + 1}"

        def add():
            if self.scene.axes == 1:
                at, v, a = (inputs.entered(role, "0") for role in READINGS)
                if x is not None:
                    at = inputs.entered("position", x[0])
            else:
                zero = ["0"] * self.scene.axes
                at, v, a = (inputs.entered_vector(role, zero) for role in READINGS)
                if x is not None:
                    at = inputs.entered_vector("position", x)
            body = self.scene.add_object(name, x=at, v=v, a=a)
            self.selected = body.id
            return body.id

        return self._attempt("Adding a body", add)

    def add_body(self, name=None, mass="1", x=None, v=None):
        """Add a body with a mass (Tier 2), moved by forces: `mass` typed in kg,
        `x` and `v` a text per component (zero where not given). Only in a scene
        of two or three axes; the scene refuses one on a line (A2.17)."""
        name = name or f"Body {len(self.scene.objects()) + 1}"

        def add():
            if self.scene.axes == 1:  # the scene says why it takes none
                position = inputs.entered("position", "0")
                velocity = inputs.entered("velocity", "0")
            else:
                zero = ["0"] * self.scene.axes
                position = inputs.entered_vector("position", x or zero)
                velocity = inputs.entered_vector("velocity", v or zero)
            body = self.scene.add_body(
                name, x=position, v=velocity, mass=inputs.entered("mass", mass)
            )
            self.selected = body.id
            return body.id

        result = self._attempt("Adding a body with a mass", add)
        if result and self.preset is None:
            self.setWindowTitle(self._title())
        return result

    def apply_mass(self, object_id, text):
        """Type a body's mass, in kg: chosen before a run; mid-run the scene
        refuses it (A2.16) and the status bar says why."""
        return self._attempt(
            "The mass", lambda: self.scene.set_mass(object_id, inputs.entered("mass", text))
        )

    def set_force(self, object_id, name, texts, partner=None, when=""):
        """Set the body's named force, typed component by component in N: on the
        body alone, or with `partner` as an equal and opposite pair (A2.15); now,
        or, with `when` typed, scheduled for that moment (A2.12)."""
        return self._force_change(
            "Setting a force",
            object_id,
            name,
            lambda: inputs.entered_vector("force", texts),
            partner,
            when,
        )

    def set_force_by_angles(self, object_id, name, length, angles, partner=None, when=""):
        """Set the body's named force typed as its length in N and its direction
        in degrees: one angle in two axes, an elevation and an azimuth in three."""
        return self._force_change(
            "Setting a force",
            object_id,
            name,
            lambda: inputs.entered_by_angles("force", length, angles),
            partner,
            when,
        )

    def end_force(self, object_id, name, partner=None, when=""):
        """End the body's named force (and its pair's, with `partner`): now, or at
        the moment typed as `when`."""
        return self._force_change("Ending a force", object_id, name, lambda: None, partner, when)

    def _force_change(self, what, object_id, name, made, partner, when):
        """One change of a named force, the force `made()` gives, None for its
        end: the Scene's set_force, set_force_pair, schedule_force or
        schedule_force_pair, as `partner` and `when` choose."""

        def change():
            label = name.strip()
            if not label:
                raise ValueError("a force needs a name: push, wind, thrust...")
            force = made()
            if when.strip():
                moment = inputs.entered("time", when)
                if partner is None:
                    return self.scene.schedule_force(object_id, moment, label, force)
                return self.scene.schedule_force_pair(object_id, partner, moment, label, force)
            if force is None and label not in self.scene.forces(object_id):
                body = self.scene.get_object(object_id).name
                raise ValueError(f"{body} has no force named {label!r} to end")
            if partner is None:
                return self.scene.set_force(object_id, label, force)
            return self.scene.set_force_pair(object_id, partner, label, force)

        return self._attempt(what, change)

    def set_gravity(self, choice):
        """The scene's pull, at any moment (A5.15): "none"; "earth" or "moon", the
        planet's real pull, G M / r^2 toward its centre below the origin (A5.27); or a
        uniform field g, an idealisation, typed per component in m/s^2 (A2.14). A
        line refuses it."""

        def put():
            if self.scene.axes == 1 or choice in (None, "none"):
                self.scene.set_gravity(None)
                self.scene.set_planet(None)
            elif choice in PLANETS:
                self.scene.set_gravity(None)
                self.scene.set_planet(choice)
            else:
                field = inputs.entered_vector("acceleration", choice)
                self.scene.set_planet(None)
                self.scene.set_gravity(field)

        result = self._attempt("The field", put)
        if result and self.preset is None:
            self.setWindowTitle(self._title())
        return result

    def _downward(self, strength):
        """A field of `strength`, typed in m/s^2, pointing down: along -y."""
        texts = ["0"] * self.scene.axes
        texts[1] = f"-{strength}"
        return inputs.entered_vector("acceleration", texts)

    def _field_chosen(self, key):
        if key == "custom":
            self._custom_field_dialog()
        else:
            self.set_gravity(key)
        self.refresh()

    def _custom_field_dialog(self):
        names = ", ".join(component_names("g", self.scene.axes))
        text, ok = QInputDialog.getText(
            self,
            "The field g",
            f"g in m/s², component by component ({names}):",
            text=", ".join(["0", "-9.8", "0"][: self.scene.axes]),
        )
        if ok:
            self.set_gravity([part for part in re.split(r"[,\s]+", text.strip()) if part])

    def _show_field(self, snapshot, at_start):
        """The toolbar's field: the scene's, chosen before a run, in two or three axes."""
        if not self.builds_scenes:
            return
        axes, gravity = snapshot["axes"], snapshot["gravity"]
        self.field_action.setVisible(axes > 1)
        if axes == 1:
            return
        self.field_choice.setToolTip(
            "The scene's pull: a planet's real pull, G M / r^2 toward its centre, the planet "
            "the scene's background (A5.27); or a uniform field g, an idealisation (A2.14). A "
            "field of the environment, changed at any moment (A5.15)"
        )
        index = 0
        if snapshot.get("planet") in PLANETS:
            index = 1 + PLANETS.index(snapshot["planet"])
        elif gravity is not None:
            index = len(FIELDS) - 1
        custom = len(FIELDS) - 1
        if index == custom:
            self.field_choice.setItemText(custom, f"g = {figure_text(gravity)}")
        else:
            self.field_choice.setItemText(custom, FIELDS[custom][1])
        self.field_choice.setCurrentIndex(index)

    def add_rigid_body(self, name, mass, x, v, kind, size, height=""):
        """Add a rigid body (Tier 6): a body with a mass and a shape, a disc of
        radius `size`, a box `size` by `height`, a rod or a dumbbell of length
        `size`, all typed in metres; only in a plane (A6.9)."""
        name = name or f"Body {len(self.scene.objects()) + 1}"

        def add():
            if self.scene.axes != 2:
                raise ValueError("a rigid body turns in a plane: choose a scene of two axes")
            length = inputs.entered("position", size)
            shape = {
                "disc": lambda: inputs.shape("disc", length),
                "box": lambda: inputs.shape("box", length, inputs.entered("position", height)),
                "rod": lambda: inputs.shape("rod", length),
                "dumbbell": lambda: inputs.shape("dumbbell", length),
            }[kind]()
            body = self.scene.add_rigid_body(
                name,
                x=inputs.entered_vector("position", x),
                v=inputs.entered_vector("velocity", v),
                mass=inputs.entered("mass", mass),
                shape=shape,
            )
            self.selected = body.id
            return body.id

        result = self._attempt("Adding a rigid body", add)
        if result and self.preset is None:
            self.setWindowTitle(self._title())
        return result

    def apply_orientation(self, object_id, text):
        """Type a rigid body's angle, in radians (A6.11)."""
        return self._attempt(
            "The angle",
            lambda: self.scene.set_orientation(object_id, inputs.entered("angle", text)),
        )

    def apply_omega(self, object_id, text):
        """Type a rigid body's spin, in rad/s (A6.11)."""
        return self._attempt(
            "The spin", lambda: self.scene.set_omega(object_id, inputs.entered("spin", text))
        )

    def set_torque(self, object_id, name, text):
        """Set a rigid body's named torque, in N m, or end it with text None (A6.10)."""

        def change():
            label = (name or "").strip()
            if not label:
                raise ValueError("a torque needs a name: motor, brake...")
            torque = None if text is None else inputs.entered("torque", text)
            return self.scene.set_torque(object_id, label, torque)

        return self._attempt("Setting a torque", change)

    def set_metric(self, name):
        """The metric of space, chosen before a run (A5.14)."""
        return self._attempt("The metric", lambda: self.scene.set_metric(name))

    def set_field_on(self, name, on):
        """Turn a field on or off, at any moment (A5.15)."""
        return self._attempt("The field", lambda: self.scene.set_field_on(name, on))

    def set_formulation(self, name, formulation):
        """A field formulated as a force or as a potential (A5.12, A5.15)."""
        return self._attempt(
            "The formulation", lambda: self.scene.set_formulation(name, formulation)
        )

    def set_member(self, name, object_id, member):
        """Register a body to a field, or take it out (A5.15)."""
        call = self.scene.register if member else self.scene.unregister
        return self._attempt("The field's members", lambda: call(name, object_id))

    def schedule_field(self, name, when, on):
        """Turn a field on or off at a moment typed in s, as a scheduled force
        changes (A5.15): the Scene's schedule_field."""
        return self._attempt(
            "The field's schedule",
            lambda: self.scene.schedule_field(name, inputs.entered("time", when), on),
        )

    def set_law_check(self, law, on):
        """Watch a conservation law, in this scene and every scene shown after it
        (A5.22): a setting that does not promise it, or a step that does not keep
        it, pops up a warning at once."""
        if not self._attempt("The check", lambda: self.scene.set_law_check(law, on)):
            return False
        (self.law_checks.add if on else self.law_checks.discard)(law)
        for each, item in self.law_check_actions.items():
            item.blockSignals(True)
            item.setChecked(each in self.law_checks)
            item.blockSignals(False)
        if on:  # warn afresh about what already goes against it
            self._warned = {key for key in self._warned if key[0] != law}
        self.refresh()
        return True

    def _watched_law_broken(self):
        """Whether a watched law broke at a step not yet warned of (A5.22)."""
        breaks = self.scene.law_breaks()
        return any(
            (law, "run", breaks[law].value) not in self._warned
            for law in self.scene.law_checks()
            if law in breaks
        )

    def _warn_laws(self, snapshot):
        """A5.22: each new warning about a watched law pops up, once: a setting the
        environment does not promise it under, or the first step that broke it. A
        run that breaks a watched law is paused."""
        for row in snapshot["law_warnings"]:
            detail = row["reason"] if row["kind"] == "setting" else row["moment"]["value"]
            key = (row["law"], row["kind"], detail)
            if key in self._warned:
                continue
            self._warned.add(key)
            if row["kind"] == "setting":
                title = f"{row['law'].capitalize()} will not be kept"
                text = (
                    f"You asked to be warned when {row['law']} is not kept. In this scene the "
                    f"environment does not promise it: {row['reason']}."
                )
            else:
                self.pause()
                title = f"{row['law'].capitalize()} was not kept"
                text = (
                    f"At t = {figure_text(row['moment'])} the system's {row['law']} stopped "
                    f"agreeing with its value when the stretch began, {row['reason']}. "
                    "The run is paused; see Environment > Laws."
                )
            self.law_warnings_shown.append((title, text))
            self.assumptions_panel.flag(["A5.22"], figure_text(snapshot["time"]), title)
            box = QMessageBox(
                QMessageBox.Icon.Warning, title, text, QMessageBox.StandardButton.Ok, self
            )
            box.setModal(False)
            box.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
            box.show()

    def remove_field(self, name):
        """Take a field out of the environment (A5.15)."""
        return self._attempt("Removing the field", lambda: self.scene.remove_field(name))

    def add_uniform_field(self):
        """Stand the scene on the Earth: its real pull (A5.27)."""
        return self.set_gravity("earth")

    def apply_radius(self, object_id, text):
        """Type a body's radius, in m, or clear it for a point: chosen before a run;
        mid-run the scene refuses it (A4.8)."""
        radius = None if not text.strip() else text
        return self._attempt(
            "The radius",
            lambda: self.scene.set_radius(
                object_id, None if radius is None else inputs.entered("position", radius)
            ),
        )

    def set_collisions(self, kind):
        """How the scene's bodies collide: None, "elastic", "stick" or "contact"; chosen
        before a run (A4.8, A7.13)."""
        return self._attempt("Collisions", lambda: self.scene.set_collisions(kind))

    def set_restitution(self, text):
        """The scene's coefficient of restitution, typed: within 0 and 1, chosen before a
        run (A7.14)."""
        if self.scene.restitution.value == _number_or_none(text):
            return True
        return self._attempt(
            "Restitution", lambda: self.scene.set_restitution(inputs.restitution(text))
        )

    def add_static_body(self, name, x, kind, size, height=""):
        """Add a static body (Tier 7), a floor or a wall: a box `size` by `height` or a
        disc of radius `size`, in metres, at `x`; only in a plane (A7.12)."""
        name = name or f"Static body {len(self.scene.objects()) + 1}"

        def add():
            length = inputs.entered("position", size)
            if kind == "disc":
                shape = inputs.shape("disc", length)
            else:
                shape = inputs.shape("box", length, inputs.entered("position", height))
            body = self.scene.add_static_body(
                name, x=inputs.entered_vector("position", x), shape=shape
            )
            self.selected = body.id
            return body.id

        result = self._attempt("Adding a static body", add)
        if result and self.preset is None:
            self.setWindowTitle(self._title())
        return result

    def set_integrator(self, method):
        """The integrator the bodies with a mass are stepped by; chosen before a run (A5.7)."""
        return self._attempt("The integrator", lambda: self.scene.set_integrator(method))

    def set_gravitation(self, on):
        """Whether the bodies with a mass pull one another; chosen before a run (A5.8)."""
        return self._attempt("Gravitation", lambda: self.scene.set_gravitation(bool(on)))

    def set_frame(self, rider_id, turning=False):
        """The frame the scene is read in: riding the body `rider_id`, turning with it
        if asked; None, the scene's own (A2.20, A6.13)."""
        chosen = (rider_id, True) if turning else (rider_id,)
        return self._attempt("The frame", lambda: self.scene.set_frame(*chosen))

    def set_fictitious_forces(self, on):
        """Whether the frame's own forces are counted on every body there (A2.20)."""
        return self._attempt(
            "The frame's forces", lambda: self.scene.set_fictitious_forces(bool(on))
        )

    def set_third_law(self, on):
        """Whether a push between two bodies acts on both, equal and opposite; chosen
        before a run (A2.19)."""
        return self._attempt("The third law", lambda: self.scene.set_third_law(bool(on)))

    def _show_dynamics(self, snapshot, at_start):
        """The toolbar's third law, collisions, integrator and gravitation: the scene's,
        the last three in two or three axes, each chosen before a run."""
        if not self.builds_scenes:
            return
        self.third_law_box.setChecked(snapshot["third_law"])
        self.third_law_box.setEnabled(at_start)
        self.third_law_box.setToolTip(
            "Newton's third law for the pushes set between two bodies (A2.18): off, each "
            "push acts on its first body alone, and the pair's momentum is not kept (A2.19)"
            if at_start
            else "Chosen before a run: Reset to change it"
        )
        flat = snapshot["axes"] > 1
        for action in self.dynamics_actions:
            action.setVisible(flat)
        self.restitution_action.setVisible(flat and snapshot["collision_kind"] == "contact")
        if not flat:
            return
        later = "Chosen before a run: Reset to change it"
        for widget, data, tip in (
            (self.collisions_choice, snapshot["collision_kind"],
             "How bodies with a radius collide (A4.8)"),
            (self.integrator_choice, snapshot["integrator"],
             "The integrator the bodies with a mass are stepped by (A5.7)"),
        ):  # fmt: skip
            widget.setEnabled(at_start)
            widget.setToolTip(tip if at_start else later)
            widget.setCurrentIndex(widget.findData(data))
        if not self.restitution_field.hasFocus():
            self.restitution_field.setText(f"{snapshot['restitution']['value']:g}")
        self.restitution_field.setEnabled(at_start)
        self.restitution_field.setToolTip(
            "The coefficient of restitution of every pair without its own, within 0 (the "
            "points stay together) and 1 (elastic) (A7.14)"
            if at_start
            else later
        )
        self.gravitation_box.setChecked(snapshot["gravitation"])
        self.gravitation_box.setToolTip(
            "Whether the bodies with a mass pull one another, F = G m₁ m₂ / r² (A5.8): a field "
            "of the environment, turned on or off at any moment (A5.15)"
        )

    def _add_here(self, place, with_mass):
        """A right click's "Add a body at ...": the place typed as the view read it."""
        if with_mass:
            return self.add_body(x=place)
        return self.add_object(x=place)

    def set_at_rest(self, object_id):
        """A right click's "Set ... at rest": its velocity typed as zero."""
        if self.scene.axes == 1:
            return self.apply_field(object_id, "velocity", "0")
        return self.apply_vector(object_id, "velocity", ["0"] * self.scene.axes)

    def _drag_started(self):
        if self.playing:
            self.pause()
            self._say("Paused while a body is dragged; Play goes on from the edit.")

    def drag_edit(self, object_id, role, name, changes):
        """A drag in a view: the components it moved, {axis: text}, typed into the
        body's position, velocity, acceleration or named force, every other
        component kept exactly; the Scene's own set_position, set_velocity,
        set_acceleration or set_force, as the Inspector makes them. A force one
        of an equal and opposite pair is set as the pair (A2.15)."""
        if self.scene.axes == 1:
            return self.apply_field(object_id, role, changes[0])

        def edit():
            if role == "force":
                now = self.scene.forces(object_id)[name]
                partner = self._partner(object_id, name, now)
            else:
                now = getattr(self.scene.reading(object_id), READINGS[role])
            for axis, text in changes.items():
                now = inputs.entered_component(role, now, axis, text)
            if role != "force":
                return getattr(self.scene, SETTERS[role])(object_id, now)
            if partner is None:
                return self.scene.set_force(object_id, name, now)
            return self.scene.set_force_pair(object_id, partner, name, now)

        return self._attempt(f"Dragging the {role}", edit)

    def _partner(self, object_id, name, force):
        """The other body whose force of the same name is this one's exact
        opposite, as set_force_pair leaves them; None if there is none."""
        opposite = [-part.value for part in force]
        for obj in self.scene.objects():
            if obj.id == object_id or obj.mass is None:
                continue
            other = self.scene.forces(obj.id).get(name)
            if other is not None and [part.value for part in other] == opposite:
                return obj.id
        return None

    def remove_object(self, object_id):
        def remove():
            self.scene.remove_object(object_id)
            if self.selected == object_id:
                self.selected = None

        return self._attempt("Removing a body", remove)

    def select(self, object_id):
        self.selected = object_id
        self.refresh()

    def rename(self, object_id, name):
        return self._attempt("Renaming", lambda: self.scene.set_name(object_id, name))

    def recolour(self, object_id, colour):
        return self._attempt("Recolouring", lambda: self.scene.set_color(object_id, colour))

    def apply_field(self, object_id, role, text):
        """Type `text` into the selected body's field for `role`."""
        setter = getattr(self.scene, SETTERS[role])
        return self._attempt(f"The {role}", lambda: setter(object_id, inputs.entered(role, text)))

    def apply_component(self, object_id, role, axis, text):
        """Type `text` into one component, on `axis`, of a body's position,
        velocity or acceleration; its other components stay exactly as they are."""
        setter = getattr(self.scene, SETTERS[role])

        def edit():
            now = getattr(self.scene.reading(object_id), READINGS[role])
            setter(object_id, inputs.entered_component(role, now, axis, text))

        return self._attempt(f"The {role}", edit)

    def apply_vector(self, object_id, role, texts):
        """Type every component of a body's position, velocity or acceleration."""
        setter = getattr(self.scene, SETTERS[role])
        return self._attempt(
            f"The {role}", lambda: setter(object_id, inputs.entered_vector(role, texts))
        )

    def apply_by_angles(self, object_id, role, length, angles):
        """Type a body's velocity (or another vector) as its length and its
        direction in degrees: one angle in two axes, an elevation and an
        azimuth in three."""
        setter = getattr(self.scene, SETTERS[role])
        return self._attempt(
            f"The {role}",
            lambda: setter(object_id, inputs.entered_by_angles(role, length, angles)),
        )

    def schedule(self, object_id, when, acceleration):
        """Schedule a change of acceleration: `acceleration` is the text typed on a
        line, or a text per component in two or three axes."""

        def change():
            moment = inputs.entered("time", when)
            if isinstance(acceleration, str):
                becomes = inputs.entered("acceleration", acceleration)
            else:
                becomes = inputs.entered_vector("acceleration", acceleration)
            return self.scene.schedule_acceleration(object_id, moment, becomes)

        return self._attempt("Scheduling a change", change)

    def unschedule(self, change):
        return self._attempt("Removing a change", lambda: self.scene.unschedule(change))

    # --- watches and the stop ---------------------------------------------------------

    def add_watch(self, kind, object_ids, text="", axis=None):
        """Ask when a body reaches a position or a velocity, or when two meet: on a
        line with no axis, in two or three axes along `axis`."""

        def add():
            if kind == "meeting":
                return self.scene.watch_meeting(*object_ids, axis=axis)
            ask = self.scene.watch_position if kind == "position" else self.scene.watch_velocity
            return ask(object_ids[0], inputs.entered(kind, text), axis=axis)

        return self._attempt("Adding a watch", add)

    def remove_watch(self, watch):
        return self._attempt("Removing a watch", lambda: self.scene.unwatch(watch))

    def set_stop_watch(self, watch):
        result = self._attempt("Choosing the stop", lambda: self.scene.stop_when(watch))
        self._preview()
        return result

    def set_stop_time(self, text):
        result = self._attempt(
            "Choosing the stop", lambda: self.scene.stop_at_time(inputs.entered("time", text))
        )
        self._preview()
        return result

    def clear_stop(self):
        return self._attempt("Clearing the stop", self.scene.clear_stop)

    def set_step_size(self, text):
        result = self._attempt(
            "The step size", lambda: self.scene.set_step_size(inputs.entered("time", text))
        )
        self._preview()
        return result

    def set_speed(self, speed):
        self.speed = speed

    # --- time -------------------------------------------------------------------------

    @property
    def playing(self):
        return self._timer.isActive()

    def play(self):
        self._debt, self._last_tick = 0.0, time.monotonic()
        self._timer.start()
        self.refresh()

    def pause(self):
        self._timer.stop()
        self.refresh()

    def toggle_play(self):
        self.pause() if self.playing else self.play()

    def step_once(self):
        self._advance(1)
        self.refresh()

    def reset(self):
        self.pause()
        self._warned = {key for key in self._warned if key[1] != "run"}  # a new run warns anew
        self._attempt("Reset", self.scene.reset)

    def run_to_stop(self):
        """Step until the scene's stop, in chunks, keeping the window alive."""
        if self.scene.stop is None:
            self._fail("Choose a stop first: a time, or a watch to wait for.")
            return False
        self.pause()
        started = readings.figure(self.scene.time)["value"]
        # give up after RUN_TIME_LIMIT s, or after RUN_STEPS_OF_TIME steps of the scene's own
        # step where that is longer: an orbit stepped by the hour runs for weeks
        step = readings.figure(self.scene.step_size)["value"]
        limit = max(RUN_TIME_LIMIT, RUN_STEPS_OF_TIME * step)
        taken = 0
        while taken < RUN_STEP_LIMIT:
            stopped = self._advance(RUN_CHUNK)
            taken += RUN_CHUNK
            if stopped or self.last_error_at_step:
                break
            if readings.figure(self.scene.time)["value"] - started > limit:
                self._fail(f"No stop within {number(limit)} s of simulated time.")
                break
            QApplication.processEvents()
        self.refresh()
        return self.scene.stopped

    def _advance(self, steps):
        """Take up to `steps` steps; True if the stop was reached."""
        self.last_error_at_step = False
        for _ in range(steps):
            try:
                self.scene.step()
            except ValidationError as failure:
                self.last_error_at_step = True
                self.pause()
                self._fail(f"Validation failed: {failure}", failure)
                return False
            if self.law_checks and self._watched_law_broken():  # A5.22: stop at that step
                self.pause()
                return False
            if self.scene.stopped:
                self.pause()
                self._say(
                    f"Stopped {readings.stop_label(self.scene)}; the clock reads "
                    f"{figure_text(readings.figure(self.scene.time), 8)}."
                )
                return True
        return False

    def _tick(self):
        now = time.monotonic()
        elapsed, self._last_tick = now - self._last_tick, now
        if self.speed is None:
            steps = STEPS_PER_FRAME
        else:
            dt = readings.figure(self.scene.step_size)["value"]
            self._debt += self.speed * elapsed
            steps = int(self._debt / dt)
            if steps > STEPS_PER_FRAME:
                steps, self._debt = STEPS_PER_FRAME, 0.0
            else:
                self._debt -= steps * dt
        if steps:
            self._advance(steps)
        self.refresh()

    # --- presets and comparisons ------------------------------------------------------

    def load_preset(self, key):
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
        self.explainer.show_preset(preset)
        self.presets_panel.select(key)
        self.docks["Explainer"].raise_()
        self.setWindowTitle(f"{self._title()}: {preset.name}")
        self._preview()
        self._say(f"Loaded {preset.name}.")
        self.refresh()

    def compare(self, text):
        """Run the scene from its start at each step size typed, to its stop."""

        def run():
            sizes = [
                inputs.entered("time", part) for part in re.split(r"[,\s]+", text.strip()) if part
            ]
            if not sizes:
                raise ValueError("type one or more step sizes")
            self.comparisons = readings.compare_step_sizes(self.scene, sizes)
            self.compare_panel.show_runs(self.comparisons)
            self.compare_panel.show_drifts(self.energy_drifts(self.comparisons))
            self.compare_panel.show_errors(self.position_errors(self.comparisons))

        return self._attempt("Comparing step sizes", run)

    @staticmethod
    def position_errors(runs):
        """Each compared run's position error at its end, for each body: its
        simulated position less the calculator's, as the simulation reads them
        (readings.error_history), on the axis where it is largest, and the error
        the steps declared there: [{"step", "body", "error", "declared"}]."""
        errors = []
        for run in runs:
            copy = run["scene"]
            for body in copy.objects():
                last = readings.error_history(copy, body.id)[-1]["x_error"]
                worst = max(last, key=lambda part: abs(part["value"]))
                errors.append(
                    {
                        "step": run["step_size"],
                        "body": body.name,
                        "error": worst["value"],
                        "declared": worst["radius"],
                    }
                )
        return errors

    @staticmethod
    def energy_drifts(runs):
        """In a field, each compared run's mechanical energy at its start and at
        its end, as the simulation reads them from the run's record, for each
        body with a mass, and the change between their nominal values (Tier 3):
        [{"step", "body", "start", "end", "change"}]; none without a field."""
        drifts = []
        for run in runs:
            copy = run["scene"]
            if copy.gravity is None:
                continue
            for body in copy.objects():
                if body.mass is None:
                    continue
                history = readings.energy_history(copy, body.id)
                start, end = history[0]["mechanical"], history[-1]["mechanical"]
                drifts.append(
                    {
                        "step": run["step_size"],
                        "body": body.name,
                        "start": start,
                        "end": end,
                        "change": end["value"] - start["value"],
                    }
                )
        return drifts

    def _preview(self):
        """How long the scene runs to its stop, for the graphs' time axis; and, in
        two or three axes, where each body goes on the way, so a fitted view
        shows the whole run from its start."""
        self.horizon = 1.0
        self.preview_extents = {}
        if self.scene.stop is None:
            return
        try:
            [run] = readings.compare_step_sizes(self.scene, [self.scene.step_size])
        except (ValidationError, *REFUSED) as reason:
            logger.info("no preview of the run: %s", reason)
            return
        self.horizon = run["time"]["value"]
        copy = run["scene"]
        if copy.axes > 1:
            for body in copy.objects():
                trace = copy.trace(body.id)
                self.preview_extents[body.id] = [
                    (min(trace.column("x", axis)), max(trace.column("x", axis)))
                    for axis in range(copy.axes)
                ]

    # --- files and dialogs ------------------------------------------------------------

    def export_csv(self, path):
        with open(path, "w", encoding="utf-8", newline="") as out:
            out.write(readings.history_csv(self.scene))
        self._say(f"Wrote the run to {path}.")

    def _export_dialog(self):
        path, _ = QFileDialog.getSaveFileName(self, "Export run as CSV", "run.csv", "CSV (*.csv)")
        if path:
            self.export_csv(path)

    def _strobe_dialog(self):
        text, ok = QInputDialog.getText(
            self, "Strobe", "Mark each body every (s), 0 for none:", text=str(self.strobe or 0)
        )
        if ok:
            self.set_strobe(text)

    def set_strobe(self, text):
        try:
            value = readings.figure(inputs.entered("time", text))["value"]
        except REFUSED as refusal:
            self._fail(f"Strobe refused: {refusal}")
            return False
        self.strobe = value if value > 0 else None
        self.refresh()
        return True

    def _about(self):
        QMessageBox.about(
            self,
            "Tier 0: scalar kinematics",
            "Bodies on one straight line, each with a position, a velocity and a constant "
            "acceleration, moved together on one clock by forward Euler, which declares its own "
            "error. Every number carries its unit and its error range; every step is checked "
            "against the closed-form calculator; every event is validated by the window the "
            "simulation proves around it.\n\nNo vectors, no mass, no force, no energy: those "
            "come with the tiers that need them.",
        )

    def _about_tier1(self):
        QMessageBox.about(
            self,
            "Tier 1: vector kinematics",
            "Bodies in a plane (x along, y up) or in space (z across), each with a position, a "
            "velocity and an acceleration that are vectors: one quantity per axis, each with its "
            "own error range. Each axis moves as Tier 0's line does, so a projectile is a "
            "steady motion along x beside a fall along y. A watch names its axis: when does "
            "the ball reach y = 0? The motion of one body seen from another is the difference "
            "of their velocities.\n\nFile > New scene starts a line, a plane or space; the "
            "Inspector types a velocity component by component, or as a speed and its angles. "
            "No mass, no force, no collisions: a body falls through y = 0, since nothing stops "
            "it there until Tier 7.",
        )

    def _about_tier2(self):
        QMessageBox.about(
            self,
            "Tier 2: Newtonian dynamics",
            "A body may have a mass, in kilograms: then it is moved by the forces on it: "
            "its acceleration is the net force over its mass, a = F/m. A force is a "
            "vector of newtons with a name, acting from when it is set until it is changed or "
            "ends; a push between two bodies is set as a pair, equal and opposite; the scene's "
            "one uniform field g gives each body with a mass its weight, m g, so every body "
            "falls alike whatever its mass. A mass and the field are chosen before a run.\n\n"
            "Objects adds a body with a mass in a plane or in space; the Inspector chooses its "
            "mass and sets, ends or schedules its forces; the scene toolbar chooses the field. "
            "View > Force arrows draws each named force, the weight and the net force. Bodies "
            "never act on one another by where they are, and nothing happens when they touch: "
            "that is Tier 4's.",
        )

    def _about_tier3(self):
        QMessageBox.about(
            self,
            "Tier 3: work and energy",
            "A body with a mass has a kinetic energy, ½ m v·v, and in the scene's field a "
            "potential energy, zero at the origin; their sum is its mechanical energy. A force "
            "does work F·d over the body's displacement, and the work of every force together "
            "is the change in its kinetic energy: the Energy tab of the Readings checks it, "
            "force by force, each value with its range.\n\nEnergy is read after each step and "
            "never drives one. Read from a falling ball, it shows forward Euler's drift: the "
            "mechanical energy's nominal value climbs by ½ m g² t dt, while its declared range "
            "still holds the value it started with (the Energy graph, and Compare at two step "
            "sizes). An integrator that keeps the energy is Tier 5's.",
        )

    def _about_tier4(self):
        QMessageBox.about(
            self,
            "Tier 4: momentum and collisions",
            "A body with a mass has a momentum, p = m v, read out in the Inspector and the "
            "Readings. A force acting for a time gives it an impulse, F dt, which is its change "
            "of momentum.\n\nGive bodies a radius in the Inspector and choose in the toolbar how "
            "they collide. Two bodies collide when their centres are no farther apart than the "
            "sum of their radii and they are closing. In an elastic collision they keep both "
            "their momentum and their kinetic energy; when they stick, they keep their momentum "
            "and lose kinetic energy. The Collisions tab of the Readings lists every collision "
            "with both bodies' velocities before and after, and checks what was kept.",
        )

    def _about_tier5(self):
        QMessageBox.about(
            self,
            "Tier 5: gravitation and integrators",
            'Tick "gravitation between bodies" in the toolbar and every body with a mass pulls '
            "every other one, F = G m₁ m₂ / r² along the line between them. Their motion then "
            "has no closed form: no calculator follows them, and their events are undetermined. "
            "What is checked is the system: its total momentum and its mechanical energy, "
            "kinetic plus every pair's potential −G m₁ m₂ / r, in the Readings and the Energy "
            "tabs.\n\nThe toolbar also chooses the integrator. Forward Euler, Tier 0's, makes an "
            "orbit spiral outward, its energy climbing every turn. Symplectic Euler updates the "
            "velocity first and then moves the body with the new velocity: its energy "
            "oscillates and does not drift. Velocity Verlet is of second order: exact under a "
            "constant acceleration, and its energy oscillates far less.",
        )

    def _set_vertical(self, on):
        self.track.set_vertical(on)

    def _set_calculator(self, on):
        self.graphs.show_calculator = on
        for view in (self.track, self.plane, self.solid):
            view.show_calculator = on
        self.refresh()

    def _set_ranges(self, on):
        self.graphs.show_ranges = self.energy_graph.show_ranges = on
        for view in (self.track, self.plane, self.solid):
            view.show_ranges = on
        self.refresh()

    def _set_velocity_arrows(self, on):
        self.plane.show_velocity = self.solid.show_velocity = on
        self.refresh()

    def _set_acceleration_arrows(self, on):
        self.plane.show_acceleration = self.solid.show_acceleration = on
        self.refresh()

    def _set_contacts(self, on):
        self.plane.show_contacts = on
        self.refresh()

    def _set_force_arrows(self, on):
        self.plane.show_forces = self.solid.show_forces = on
        self.refresh()

    def set_equal_arrows(self, on):
        """Draw the bodies' arrows of one length, each shaded by its size, pale for the
        least and deep for the greatest, or to scale: for sizes that span decades."""
        self.plane.equal_arrows = self.solid.equal_arrows = bool(on)
        self.equal_arrows_action.blockSignals(True)
        self.equal_arrows_action.setChecked(bool(on))
        self.equal_arrows_action.blockSignals(False)
        self.refresh()

    def _set_slopes(self, on):
        self.graphs.show_slopes = on
        self.refresh()

    # --- the environment's potential and field (A5.12) ------------------------------

    def set_vector_field_shown(self, on):
        """Show the vector field, g = -grad phi, in every view that draws it: over the
        plane, and on the plane the solid view faces; arrows of one length coloured by
        |g|. A setting of the sandbox, kept when a preset is loaded, the scene is reset
        or a new scene is made."""
        self.plane.show_field = self.solid.show_field = bool(on)
        self._overlay_toggled()

    def set_potential_field_shown(self, on):
        """Show the potential field, phi, in every view that draws it: a heat map with
        its equipotentials. A setting of the sandbox, kept as the vector field's is."""
        self.plane.show_potential = self.solid.show_potential = bool(on)
        self._overlay_toggled()

    def _overlay_toggled(self):
        for item, on in ((self.potential_field_action, self.plane.show_potential),
                         (self.vector_field_action, self.plane.show_field)):  # fmt: skip
            item.blockSignals(True)
            item.setChecked(on)
            item.blockSignals(False)
        self._field_key = None
        self.refresh()
        if self.plane.overlay_shown() and self.scene.axes == 1:
            self._say("The fields are drawn in a plane or in space: a line shows none.")

    def _show_overlay(self):
        """The potential and the field sampled for the view drawing the scene,
        readings.field_samples over the nodes the view asks for: over the region the plane
        shows, or on the plane the solid view faces. Read again when the field or that
        region changes, and while playing no more often than reading it allows."""
        view = self.scene_view()
        for other in (self.plane, self.solid):
            if other is not view and other.field_samples is not None:
                other.show_field_samples(None)
        if view is self.track or not view.overlay_shown():
            if view is not self.track and view.field_samples is not None:
                view.show_field_samples(None)
            self._field_key = None
            return
        moving = self.playing or view.dragging()
        request = view.field_request(coarse=moving)
        key = readings.field_key(self.scene)
        if key == self._field_key and view.field_covers(request):
            return
        if moving and time.monotonic() < self._field_due:
            return
        started = time.monotonic()
        samples = readings.field_samples(
            self.scene,
            request["bounds"],
            request["count"],
            across=request["across"],
            potential=view.show_potential,
            field=view.show_field,
            plane=request["plane"],
        )
        self._field_due = time.monotonic() + max(0.2, 3.0 * (time.monotonic() - started))
        self._field_key = key
        view.show_field_samples(samples, request)

    def _region_changed(self):
        """A view zoomed, panned, turned or resized: its samples are read again shortly
        after, once the pointer rests, so a drag across the view is not held up by them."""
        if self.scene_view() is not self.track and self.scene_view().overlay_shown():
            self._region_timer.start()

    # --- reading the scene back -------------------------------------------------------

    def _positions(self, trace):
        """A trace's recorded positions: one column on a line, one per axis otherwise."""
        return [trace.column("x", axis) for axis in range(self.scene.axes)]

    def _strobe_marks(self):
        if not self.strobe:
            return {}
        marks = {}
        step = readings.figure(self.scene.step_size)["value"]
        line = self.scene.axes == 1
        for body in self.scene.objects():
            trace = self.scene.trace(body.id)
            columns = self._positions(trace)
            found, k = [], 0
            while trace.time and k * self.strobe <= trace.time[-1] + 1e-9 and len(found) < 2000:
                i = bisect_left(trace.time, k * self.strobe - 1e-9)
                if i < len(trace.time) and abs(trace.time[i] - k * self.strobe) <= step / 2:
                    found.append(columns[0][i] if line else tuple(c[i] for c in columns))
                k += 1
            marks[body.id] = found
        return marks

    def _paths(self):
        """Each body's recorded positions, (x, y[, z]), thinned for drawing."""
        paths = {}
        for body in self.scene.objects():
            trace = self.scene.trace(body.id)
            columns = self._positions(trace)
            paths[body.id] = [tuple(c[i] for c in columns) for i in thinned(len(trace.time))]
        return paths

    def _calculator_samples(self):
        """The calculator's (t, x, v) for each body, when its curves are shown."""
        if not self.graphs.show_calculator:
            return {}
        return {
            body.id: readings.calculator_samples(self.scene, body.id, CALCULATOR_SAMPLES)
            for body in self.scene.objects()
        }

    @property
    def graph_axis(self):
        """The axis whose component the graphs plot: 0 on a line."""
        if self.scene.axes == 1 or self.graph_component.currentData() is None:
            return 0
        return self.graph_component.currentData()

    def _graph_data(self, samples):
        axis, line = self.graph_axis, self.scene.axes == 1
        traces, calculator = {}, {}
        for body in self.scene.objects():
            trace = self.scene.trace(body.id)
            traces[body.id] = {
                "name": body.name, "color": body.color, "time": trace.time,
                "x": trace.column("x", axis), "x_radius": trace.radii("x", axis),
                "v": trace.column("v", axis), "v_radius": trace.radii("v", axis),
                "a": trace.column("a", axis),
            }  # fmt: skip
            if body.id in samples:
                calculator[body.id] = (
                    samples[body.id]
                    if line
                    else [(t, x[axis], v[axis]) for t, x, v in samples[body.id]]
                )
        overlays = []
        if self.compare_panel.overlay.isChecked():
            for run in self.comparisons:
                copy = run["scene"]
                overlays.append(
                    {
                        "label": f"dt = {figure_text(run['step_size'])}",
                        "curves": {
                            b.id: (copy.trace(b.id).time, copy.trace(b.id).column("x", axis))
                            for b in copy.objects()
                        },
                    }
                )
        return traces, calculator, overlays

    def _show_views(self, axes):
        """The view, the graphs' component and the panels a scene of `axes` axes calls for."""
        view = {1: self.track, 2: self.plane, 3: self.solid}[axes]
        if self.views.currentWidget() is not view:
            self.views.setCurrentWidget(view)
        self.vertical_action.setEnabled(axes == 1)
        if self._component_axes != axes:
            self._component_axes = axes
            self.graph_component.blockSignals(True)
            self.graph_component.clear()
            if axes > 1:
                for axis, name in enumerate(AXIS_NAMES[:axes]):
                    self.graph_component.addItem(name, axis)
                self.graph_component.setCurrentIndex(FIRST_COMPONENT)
            self.graph_component.blockSignals(False)
            self.graph_header.setVisible(axes > 1)
            self.readings_tabs.tabBar().setVisible(axes > 1)
        if axes == 1 and self.readings_tabs.currentWidget() is not self.readings_panel:
            self.readings_tabs.setCurrentWidget(
                self.readings_panel
            )  # a line has no relative motion
        self.graphs.set_component(None if axes == 1 else AXIS_NAMES[self.graph_axis])
        if self.builds_scenes:  # the switch shows the scene's axes, whatever was pressed
            self.axes_actions[axes].setChecked(True)

    def _show_relative(self, snapshot):
        """The motion of the body chosen seen from the other, read by the simulation."""
        self.relative_panel.set_bodies(snapshot["objects"], self.selected)
        of, seen_from = self.relative_panel.pair()
        seen = None
        if snapshot["axes"] > 1 and None not in (of, seen_from) and of != seen_from:
            seen = readings.relative(self.scene, of=of, seen_from=seen_from)
        self.relative_panel.show_motion(seen, snapshot["axes"])

    def _show_energy(self, snapshot, body, now):
        """Tier 3's energy, shown once a body has a mass: in the Readings' Energy
        tab, the selected body's energies now and the work done on it; in the
        graphs' Energy tab, its energies against time, read from its record when
        that tab is shown (while playing, no more often than reading it allows).
        Energy is only read here: it moves and stops nothing (A3.9)."""
        masses = any("mass" in each for each in snapshot["objects"])
        self.readings_tabs.setTabVisible(2, masses)
        self.graph_tabs.setTabVisible(2, masses)
        if not masses:
            if self.readings_tabs.currentWidget() is self.energy_panel:
                self.readings_tabs.setCurrentWidget(self.readings_panel)
            if self.graph_tabs.currentWidget() is self.energy_graph:
                self.graph_tabs.blockSignals(True)
                self.graph_tabs.setCurrentIndex(0)
                self.graph_tabs.blockSignals(False)
            return
        massive = body is not None and "mass" in body
        if snapshot["gravitation"]:  # Tier 5: energy is the system's
            self.energy_panel.show_system(
                snapshot["system"],
                body,
                readings.power(self.scene, body["id"]) if massive else None,
            )
            if self.graph_tabs.currentWidget() is self.energy_graph:
                self._show_system_energy(now)
            return
        self.energy_panel.refresh(
            body,
            readings.work_done(self.scene, body["id"]) if massive else None,
            readings.power(self.scene, body["id"]) if massive else None,
        )
        if self.graph_tabs.currentWidget() is not self.energy_graph:
            return
        horizon = max(self.horizon, now)
        if not massive:
            note = (
                "Select a body with a mass: its energy is drawn here."
                if body is None
                else f"{body['name']} has no mass, and so no energy: select one that has."
            )
            self.energy_graph.show_state([], "", now, horizon, note)
            return
        if self.playing and time.monotonic() < self._energy_due:
            return
        started = time.monotonic()
        history = readings.energy_history(self.scene, body["id"])
        self._energy_due = time.monotonic() + max(0.25, 4.0 * (time.monotonic() - started))
        self.energy_graph.show_state(history, body_label(body), now, horizon)

    def _show_system_energy(self, now):
        """The system's energies against time, the run's own nominal values, read
        from the record (while playing, no more often than reading it allows)."""
        if self.playing and time.monotonic() < self._energy_due:
            return
        started = time.monotonic()
        history = readings.system_history(self.scene)
        self._energy_due = time.monotonic() + max(0.25, 4.0 * (time.monotonic() - started))
        name = (
            f"the system of {len([b for b in self.scene.objects() if b.mass is not None])} bodies"
        )
        self.energy_graph.show_state(history, name, now, max(self.horizon, now))

    def _show_error(self, body, now):
        """The error graph, when its tab is shown: the selected body's simulated
        position and velocity less the calculator's at every step, on the
        component the graphs plot, read from its record (while playing, no more
        often than reading it allows). Only read here: nothing is corrected."""
        if self.graph_tabs.currentWidget() is not self.error_graph:
            return
        horizon = max(self.horizon, now)
        if body is None:
            self.error_graph.show_state([], "", 0, ("x", "v"), now, horizon)
            return
        if body["calculator_x"] is None:  # A5.9
            note = (
                f"{body['name']} is pulled by the others' gravitation, and has no closed-form "
                "motion to measure an error from. The Readings give the system's momentum and "
                "energy, which are what is checked."
            )
            self.error_graph.show_state([], body_label(body), 0, ("x", "v"), now, horizon, note)
            return
        if self.playing and time.monotonic() < self._error_due:
            return
        axis = self.graph_axis
        if self.scene.axes == 1:
            labels = ("x", "v")
        else:
            labels = (AXIS_NAMES[axis], f"v_{AXIS_NAMES[axis]}")
        started = time.monotonic()
        history = readings.error_history(self.scene, body["id"])
        self._error_due = time.monotonic() + max(0.25, 4.0 * (time.monotonic() - started))
        self.error_graph.show_state(history, body_label(body), axis, labels, now, horizon)

    def refresh(self):
        """Read the scene back and redraw everything."""
        snapshot = readings.snapshot(self.scene)
        snapshot["gases"] = gas_readings.drawing(self.scene)  # Tier 12: drawn on the plane
        watch_rows = readings.watch_rows(self.scene)
        ids = [body["id"] for body in snapshot["objects"]]
        if self.selected not in ids:
            self.selected = ids[0] if ids else None
        now = snapshot["time"]["value"]
        axes = snapshot["axes"]
        self._show_views(axes)
        samples = self._calculator_samples()
        if axes == 1:
            extents = {}
            for body in self.scene.objects():
                xs = self.scene.trace(body.id).x
                extents[body.id] = (min(xs), max(xs))
            self.track.show_state(
                snapshot, watch_rows, self._strobe_marks(), self.selected, extents
            )
        else:
            self.scene_view().show_state(
                snapshot,
                watch_rows,
                self._paths(),
                {object_id: [x for _, x, _ in found] for object_id, found in samples.items()},
                self._strobe_marks(),
                self.selected,
                self.preview_extents,
            )
        self._show_overlay()
        traces, calculator, overlays = self._graph_data(samples)
        self.graphs.show_state(
            traces,
            calculator,
            snapshot["events"],
            now,
            max(self.horizon, now),
            self.selected,
            overlays,
        )
        self.objects_panel.refresh(snapshot["objects"], self.selected, axes)
        body = next((b for b in snapshot["objects"] if b["id"] == self.selected), None)
        at_start = snapshot["time"]["value"] == 0.0 and not snapshot["events"]
        self.inspector.refresh(
            body,
            at_start,
            readings.schedule_rows(self.scene, self.selected) if body else [],
            axes,
            snapshot["objects"],
        )
        self._show_field(snapshot, at_start)
        self._show_dynamics(snapshot, at_start)
        self.environment_panel.refresh(snapshot, at_start)
        self._warn_laws(snapshot)
        broken = [law["law"] for law in snapshot["laws"] if law["verdict"] == "BROKEN"]
        for law in snapshot["laws"]:  # A5.16: a broken promise is flagged once, with its moment
            if law["verdict"] == "BROKEN":
                when = figure_text(law["broken_at"]) if law["broken_at"] else ""
                self.assumptions_panel.flag(
                    ["A5.16"],
                    when,
                    f"The environment promises {law['law']} kept; the run breaks it",
                )
        if broken and not self.last_error:
            self._fail(
                f"The environment promises {', '.join(broken)} kept, and the run breaks it: "
                "see Environment > Laws."
            )
        self.watches_panel.refresh(watch_rows, snapshot["objects"], axes)
        self.readings_panel.refresh(snapshot)
        self._show_relative(snapshot)
        self._show_energy(snapshot, body, now)
        self._show_error(body, now)
        self.events_panel.refresh(snapshot["events"])
        kind = snapshot["collision_kind"]
        collide = kind in ("elastic", "stick") or bool(snapshot["collisions"])
        self.readings_tabs.setTabVisible(3, collide)
        if collide:
            self.collisions_panel.refresh(snapshot)
        self.readings_tabs.setTabVisible(4, kind == "contact")
        if kind == "contact":
            self.contacts_panel.refresh(readings.contact_rows(self.scene), snapshot["restitution"])
        massive = any(b.get("mass") is not None for b in snapshot["objects"])
        self.readings_tabs.setTabVisible(5, massive and snapshot["axes"] > 1)
        if massive:
            self.frame_panel.refresh(snapshot)
        gas_tab = self.readings_tabs.indexOf(self.gas_panel)
        self.readings_tabs.setTabVisible(gas_tab, bool(self.scene.gases()))
        if self.scene.gases():
            self.gas_panel.refresh(self.scene)
        self.time_bar.refresh(snapshot, watch_rows, self.playing)
        self.explainer.set_time(now, self.preset)
