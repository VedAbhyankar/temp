"""The sandbox window: owns the Scene, draws it, and turns every control into
one of the Scene's own public calls, the calls a preset makes and code can
make directly. After each call it reads the scene back through
simulation.readings and refreshes every view and panel.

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
from PySide6.QtGui import QAction, QKeySequence
from PySide6.QtWidgets import (
    QApplication,
    QDockWidget,
    QFileDialog,
    QInputDialog,
    QMainWindow,
    QMessageBox,
    QSplitter,
    QToolBar,
)

from simulation import inputs, presets, readings
from simulation.scene import Scene, ValidationError
from viz.formatting import figure_text, number
from viz.graph_view import GraphView
from viz.guide_panels import ComparePanel, ExplainerPanel, PresetsPanel, TimeBar
from viz.panels import (
    AssumptionsPanel,
    EventsPanel,
    InspectorPanel,
    ObjectsPanel,
    ReadingsPanel,
    WatchesPanel,
)
from viz.track_view import TrackView

logger = logging.getLogger(__name__)

TITLE = "Physics engine sandbox: Tier 0, scalar kinematics"
FRAME_MS = 16  # the play timer's interval
STEPS_PER_FRAME = (
    4000  # the most steps one frame of play takes; faster asked, the clock falls behind
)
RUN_CHUNK = 2000  # Run to stop takes steps in chunks of this, keeping the window responsive
RUN_STEP_LIMIT = 2_000_000
RUN_TIME_LIMIT = 1000.0  # s past the present moment: Run to stop gives up there
CALCULATOR_SAMPLES = 160
REFUSED = (ValueError, TypeError, ArithmeticError, KeyError)
SETTERS = {
    "position": "set_position",
    "velocity": "set_velocity",
    "acceleration": "set_acceleration",
}


class SandboxWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.scene = Scene()
        self.selected = None
        self.preset = None
        self.speed = 1.0
        self.strobe = None
        self.comparisons = []
        self.horizon = 1.0
        self.last_message = ""
        self.last_error = ""
        self.last_error_at_step = False
        self._debt = 0.0
        self._last_tick = None
        self._timer = QTimer(self)
        self._timer.setInterval(FRAME_MS)
        self._timer.timeout.connect(self._tick)

        self.track = TrackView()
        self.graphs = GraphView()
        splitter = QSplitter(Qt.Orientation.Vertical)
        splitter.addWidget(self.track)
        splitter.addWidget(self.graphs)
        splitter.setSizes([380, 520])
        self.setCentralWidget(splitter)
        self.track.object_clicked.connect(self.select)

        self.objects_panel = ObjectsPanel(self)
        self.inspector = InspectorPanel(self)
        self.watches_panel = WatchesPanel(self)
        self.readings_panel = ReadingsPanel()
        self.events_panel = EventsPanel()
        self.explainer = ExplainerPanel()
        self.presets_panel = PresetsPanel(self, presets.ALL)
        self.compare_panel = ComparePanel(self)
        self.assumptions_panel = AssumptionsPanel(readings.assumptions_held())
        self.time_bar = TimeBar(self)
        self.time_toolbar = QToolBar("Time")
        self.time_toolbar.setMovable(False)
        self.time_toolbar.addWidget(self.time_bar)
        self.addToolBar(self.time_toolbar)

        self.docks = {}
        self._build_docks()
        self._build_menus()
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
            ("Explainer", self.explainer, right),
            ("Presets", self.presets_panel, right),
            ("Compare", self.compare_panel, right),
            ("Assumptions", self.assumptions_panel, right),
            ("Events", self.events_panel, right),
            ("Readings", self.readings_panel, bottom),
        ):
            self._add_dock(title, widget, area)
        self.tabifyDockWidget(self.docks["Inspector"], self.docks["Watches"])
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
        action(file_menu, "Export run as CSV...", self._export_dialog, "Ctrl+E")
        action(file_menu, "Quit", self.close, "Ctrl+Q")
        run_menu = bar.addMenu("Run")
        action(run_menu, "Play / Pause", self.toggle_play, "Space")
        action(run_menu, "Step", self.step_once, "Right")
        action(run_menu, "Run to stop", self.run_to_stop, "Ctrl+R")
        action(run_menu, "Reset", self.reset, "R")
        view_menu = bar.addMenu("View")
        self.vertical_action = action(
            view_menu, "Track upright", self._set_vertical, None, True, True
        )
        action(view_menu, "Calculator ring and curves", self._set_calculator, None, True, True)
        action(view_menu, "Error ranges", self._set_ranges, None, True, True)
        action(view_menu, "Slopes on the graphs", self._set_slopes, None, True, True)
        action(view_menu, "Strobe interval...", self._strobe_dialog)
        action(view_menu, "Fit the track", self.track.fit, "F")
        panels_menu = bar.addMenu("Panels")
        for dock in self.docks.values():
            panels_menu.addAction(dock.toggleViewAction())
        help_menu = bar.addMenu("Help")
        action(help_menu, "About Tier 0", self._about)

    # --- the one place every edit goes through ----------------------------------------

    def _attempt(self, what, call):
        """Make one Scene call; on refusal change nothing and say why."""
        try:
            result = call()
        except ValidationError as failure:
            self._fail(f"Validation failed: {failure}")
            self.pause()
            return False
        except REFUSED as refusal:
            self._fail(f"{what} refused: {refusal}")
            return False
        self.refresh()
        return result if result is not None else True

    def _say(self, message):
        self.last_message = message
        self.statusBar().setStyleSheet("")
        self.statusBar().showMessage(message, 8000)
        logger.info(message)

    def _fail(self, message):
        self.last_error = message
        self.statusBar().setStyleSheet("color: #b3261e;")
        self.statusBar().showMessage(message)
        logger.warning(message)

    # --- bodies -----------------------------------------------------------------------

    def add_object(self, name=None):
        name = name or f"Body {len(self.scene.objects()) + 1}"

        def add():
            body = self.scene.add_object(
                name,
                x=inputs.entered("position", "0"),
                v=inputs.entered("velocity", "0"),
                a=inputs.entered("acceleration", "0"),
            )
            self.selected = body.id
            return body.id

        return self._attempt("Adding a body", add)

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

    def schedule(self, object_id, when, acceleration):
        return self._attempt(
            "Scheduling a change",
            lambda: self.scene.schedule_acceleration(
                object_id,
                inputs.entered("time", when),
                inputs.entered("acceleration", acceleration),
            ),
        )

    def unschedule(self, change):
        return self._attempt("Removing a change", lambda: self.scene.unschedule(change))

    # --- watches and the stop ---------------------------------------------------------

    def add_watch(self, kind, object_ids, text=""):
        def add():
            if kind == "meeting":
                return self.scene.watch_meeting(*object_ids)
            ask = self.scene.watch_position if kind == "position" else self.scene.watch_velocity
            return ask(object_ids[0], inputs.entered(kind, text))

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
        self._attempt("Reset", self.scene.reset)

    def run_to_stop(self):
        """Step until the scene's stop, in chunks, keeping the window alive."""
        if self.scene.stop is None:
            self._fail("Choose a stop first: a time, or a watch to wait for.")
            return False
        self.pause()
        started = readings.figure(self.scene.time)["value"]
        taken = 0
        while taken < RUN_STEP_LIMIT:
            stopped = self._advance(RUN_CHUNK)
            taken += RUN_CHUNK
            if stopped or self.last_error_at_step:
                break
            if readings.figure(self.scene.time)["value"] - started > RUN_TIME_LIMIT:
                self._fail(f"No stop within {number(RUN_TIME_LIMIT)} s of simulated time.")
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
                self._fail(f"Validation failed: {failure}")
                return False
            if self.scene.stopped:
                self.pause()
                self._say(
                    f"Stopped {readings.stop_label(self.scene)}, "
                    f"t = {figure_text(readings.figure(self.scene.time), 8)}."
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
        self.scene = presets.load(preset)
        self.preset = preset
        focus = [body.id for body in self.scene.objects() if body.name == preset.focus]
        self.selected = focus[0] if focus else None
        self.strobe = None if preset.strobe is None else readings.figure(preset.strobe)["value"]
        self.comparisons = []
        self.compare_panel.table.setRowCount(0)
        self.compare_panel.sizes.setText(
            ", ".join(number(readings.figure(size)["value"], 10) for size in preset.compare)
        )
        self.track.set_vertical(preset.view == "vertical")
        self.vertical_action.setChecked(preset.view == "vertical")
        self.track.fit()
        self.explainer.show_preset(preset)
        self.presets_panel.select(key)
        self.docks["Explainer"].raise_()
        self.setWindowTitle(f"{TITLE}: {preset.name}")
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

        return self._attempt("Comparing step sizes", run)

    def _preview(self):
        """How long the scene runs to its stop, for the graphs' time axis."""
        self.horizon = 1.0
        if self.scene.stop is None:
            return
        try:
            [run] = readings.compare_step_sizes(self.scene, [self.scene.step_size])
        except (ValidationError, *REFUSED) as reason:
            logger.info("no preview of the run: %s", reason)
            return
        self.horizon = run["time"]["value"]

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

    def _set_vertical(self, on):
        self.track.set_vertical(on)

    def _set_calculator(self, on):
        self.track.show_calculator = self.graphs.show_calculator = on
        self.refresh()

    def _set_ranges(self, on):
        self.track.show_ranges = self.graphs.show_ranges = on
        self.refresh()

    def _set_slopes(self, on):
        self.graphs.show_slopes = on
        self.refresh()

    # --- reading the scene back -------------------------------------------------------

    def _strobe_marks(self):
        if not self.strobe:
            return {}
        marks = {}
        step = readings.figure(self.scene.step_size)["value"]
        for body in self.scene.objects():
            trace = self.scene.trace(body.id)
            found, k = [], 0
            while trace.time and k * self.strobe <= trace.time[-1] + 1e-9 and len(found) < 2000:
                i = bisect_left(trace.time, k * self.strobe - 1e-9)
                if i < len(trace.time) and abs(trace.time[i] - k * self.strobe) <= step / 2:
                    found.append(trace.x[i])
                k += 1
            marks[body.id] = found
        return marks

    def _graph_data(self):
        traces, calculator = {}, {}
        for body in self.scene.objects():
            trace = self.scene.trace(body.id)
            traces[body.id] = {
                "name": body.name, "color": body.color, "time": trace.time, "x": trace.x,
                "x_radius": trace.x_radius, "v": trace.v, "v_radius": trace.v_radius, "a": trace.a,
            }  # fmt: skip
            if self.graphs.show_calculator:
                calculator[body.id] = readings.calculator_samples(
                    self.scene, body.id, CALCULATOR_SAMPLES
                )
        overlays = []
        if self.compare_panel.overlay.isChecked():
            for run in self.comparisons:
                copy = run["scene"]
                overlays.append(
                    {
                        "label": f"dt = {figure_text(run['step_size'])}",
                        "curves": {
                            b.id: (copy.trace(b.id).time, copy.trace(b.id).x)
                            for b in copy.objects()
                        },
                    }
                )
        return traces, calculator, overlays

    def refresh(self):
        """Read the scene back and redraw everything."""
        snapshot = readings.snapshot(self.scene)
        watch_rows = readings.watch_rows(self.scene)
        ids = [body["id"] for body in snapshot["objects"]]
        if self.selected not in ids:
            self.selected = ids[0] if ids else None
        now = snapshot["time"]["value"]
        extents = {}
        for body in self.scene.objects():
            xs = self.scene.trace(body.id).x
            extents[body.id] = (min(xs), max(xs))
        self.track.show_state(snapshot, watch_rows, self._strobe_marks(), self.selected, extents)
        traces, calculator, overlays = self._graph_data()
        self.graphs.show_state(
            traces,
            calculator,
            snapshot["events"],
            now,
            max(self.horizon, now),
            self.selected,
            overlays,
        )
        self.objects_panel.refresh(snapshot["objects"], self.selected)
        body = next((b for b in snapshot["objects"] if b["id"] == self.selected), None)
        at_start = snapshot["time"]["value"] == 0.0 and not snapshot["events"]
        self.inspector.refresh(
            body, at_start, readings.schedule_rows(self.scene, self.selected) if body else []
        )
        self.watches_panel.refresh(watch_rows, snapshot["objects"])
        self.readings_panel.refresh(snapshot)
        self.events_panel.refresh(snapshot["events"])
        self.time_bar.refresh(snapshot, watch_rows, self.playing)
        self.explainer.set_time(now, self.preset)
