"""The window's actions, its menus and the Show menu, with a shortcut for each common action.

Each action is made once and offered wherever it belongs: in the menu bar, in the top bar's
Show menu, on a button. Its tooltip names its shortcut. The view settings it toggles (the
arrows, the calculator, the ranges, the fields) are settings of the sandbox, kept whatever scene
or preset is shown.
"""

import importlib.util

from PySide6.QtGui import QAction, QActionGroup, QKeySequence
from PySide6.QtWidgets import QFileDialog, QInputDialog, QMenu, QMessageBox

from simulation.epistemic import inputs
from simulation.observables import readings
from viz.chrome.help_texts import SHORTCUTS, TIERS_TEXT
from viz.views.solid_view import VIEWS as SOLID_VIEWS

SCENE_KINDS = ((1, "A line, 1 axis"), (2, "A plane, 2 axes"), (3, "Space, 3 axes"))
AXES_SWITCH = (
    (1, "Line", "A line, one axis (Tier 0); a scene with bodies keeps its own"),
    (2, "2D", "A plane, x along and y up: space flattens when every body lies in z = 0"),
    (3, "3D", "Space, z across: every body of a plane stays in z = 0"),
)  # the top bar's switch between a line, a plane and space


class Menus:
    """The window's actions and menus."""

    def _action(self, text, slot, shortcut=None, checkable=False, checked=False, tip=""):
        """An action of the window: its text, what it does, and its shortcut in its tooltip."""
        item = QAction(text, self)
        if shortcut:
            item.setShortcut(QKeySequence(shortcut))
        item.setCheckable(checkable)
        item.setChecked(checked)
        item.setToolTip(f"{tip or text} ({shortcut})" if shortcut else (tip or text))
        item.triggered.connect(slot)
        self.addAction(item)  # the shortcut works wherever the focus is in the window
        return item

    def _build_actions(self):
        a = self._action
        self.new_scene_menu = None
        self.play_action = a("Play or pause", self.toggle_play, "Space")
        self.step_action = a("Step", self.step_once, "Right", tip="Take one step")
        self.run_action = a("Run to stop", self.run_to_stop, "Ctrl+R")
        self.reset_action = a("Reset", self.reset, "R", tip="Reset to the start")
        self.slower_action = a("Slower", lambda: self.time_bar.change_speed(-1), "[")
        self.faster_action = a("Faster", lambda: self.time_bar.change_speed(1), "]")
        self.fit_action = a("Fit the view", self.fit_view, "F", tip="Show the whole scene")
        self.gallery_action = a("Presets", self.show_gallery, "P", True, tip="Show the presets")
        self.drawer_action = a("Graphs and tables", self._show_drawer, "G", True, True)
        self.remove_action = a("Remove the selected body", self.remove_selected, "Delete")
        self.remove_action.setEnabled(self.builds_scenes)  # the lessons add and remove none
        self.export_action = a("Export run as CSV...", self._export_dialog, "Ctrl+E")
        self.open_program_action = a("Open program...", self._open_program_dialog, "Ctrl+O",
                                     tip="Compile a scene-language program and run it here")
        self.save_program_action = a("Save as program...", self._save_program_dialog, "Ctrl+Shift+S",
                                     tip="Write the scene shown as a scene-language program")
        self.quit_action = a("Quit", self.close, "Ctrl+Q")
        self.help_action = a("Keyboard and mouse", self._shortcuts_dialog, "F1")
        self.vertical_action = a("Track upright", self._set_vertical, None, True, True)
        self.calculator_action = a("Calculator ring and curves", self._set_calculator, None,
                                   True, True)  # fmt: skip
        self.ranges_action = a("Error ranges", self._set_ranges, None, True, True)
        self.values_action = a("The selected body's values on the view", self._set_values,
                               None, True, False)  # fmt: skip
        self.velocity_action = a("Velocity arrows", self._set_velocity_arrows, None, True, True)
        self.acceleration_action = a("Acceleration arrows", self._set_acceleration_arrows, None,
                                     True, False)  # fmt: skip
        self.force_arrows_action = a("Force arrows", self._set_force_arrows, None, True, False)
        self.position_action = a(
            "Position r from the origin", self._set_position_arrow, None, True, False,
            "The place of each body as an arrow from the origin, to the scale of the view: it "
            "needs an origin, and a different origin gives a different arrow",
        )  # fmt: skip
        self.displacement_action = a(
            "Displacement from a start", self._set_displacement_arrow, None, True, False,
            "The change of place since the start chosen (the start time in the vector bar): "
            "the same from any origin",
        )  # fmt: skip
        self.gap_action = a(
            "Gap B - A, first body to second", self._set_gap_arrow, None, True, False,
            "The vector from the first body to the second, to the scale of the view, named with its "
            "length in the scene's norm",
        )  # fmt: skip
        self.relative_velocity_action = a(
            "Relative velocity v_B - v_A", self._set_relative_velocity_arrow, None, True, False,
            "The second body's velocity less the first's, drawn from the second at the velocity "
            "scale, named with its length in the scene's norm",
        )  # fmt: skip
        self.orbit_action = a(
            "Orbit: eccentricity vector and angular momentum", self._set_orbit, None, True,
            False,
            "Each body's orbit about the body of greatest G M besides it, read as the two alone "
            "(A5.51): the eccentricity vector e from that body, drawn as e p (p = h.h / mu), "
            "and h = r x v at the body, out of the page or into it",
        )  # fmt: skip
        self.components_action = a(
            "Components along the axes", self._set_components, None, True, False,
            "Each arrow shown resolved into arrows along x and y (and z), from its tail",
        )  # fmt: skip
        self.time_graphs_action = a(
            "x-t and y-t beside the path", self._set_time_graphs, None, True, False,
            "The place's components against time beside the path: the path hides its time, "
            "the graphs put it on an axis",
        )  # fmt: skip
        self.patch_action = a(
            "Phase-space patch", self._set_phase_patch, None, True, False,
            "A square of starting states about the selected body's start, carried by the "
            "integrator's map step by step beside the scene, its area read at every stage (A5.44)",
        )  # fmt: skip
        self.phase_portrait_action = a(
            "Phase portrait (q, p) with its flow", self._set_phase_portrait, None, True, False,
            "One panel a degree of freedom: the run's path in (q, p) with arrows in time, the flow of the "
            "equations, the fixed points and the separatrices (world.py phase draws the same)",
        )  # fmt: skip
        self.equal_arrows_action = a("Arrows of one length, size by shade", self.set_equal_arrows,
                                     None, True, False)  # fmt: skip
        self.vector_field_action = a(
            "Vector field", self.set_vector_field_shown, None, True, False,
            "The field g = -grad φ over the plane (A5.12): arrows of one length giving its "
            "direction, coloured by |g|, on a log scale where it spans decades",
        )  # fmt: skip
        self.potential_field_action = a(
            "Potential field", self.set_potential_field_shown, None, True, False,
            "The potential φ over the plane (A5.12), the potential energy per kilogram of a test "
            "body: a heat map, and equipotentials at even steps of φ",
        )  # fmt: skip
        self.slopes_action = a("Slopes on the graphs", self._set_slopes, None, True, True)
        self.strobe_action = a("Strobe interval...", self._strobe_dialog)
        self.side_views_action = a("Side views", self.solid.set_side_views, None, True, True)
        self.solid.side_button.toggled.connect(self.side_views_action.setChecked)
        self.tab_actions = [
            a(title, lambda _=False, t=title: self._raise_panel(t), f"Ctrl+{index + 1}",
              tip=f"Show the {title} panel")
            for index, title in enumerate(("Guide", "Body", "Environment", "Assumptions"))
        ]  # fmt: skip
        if self.builds_scenes:
            self.axes_actions = {}
            switch = QActionGroup(self)
            switch.setExclusive(True)
            for axes, text, tip in AXES_SWITCH:
                item = QAction(text, self)
                item.setCheckable(True)
                item.setToolTip(tip)
                item.triggered.connect(lambda _=False, n=axes: self.set_axes(n))
                switch.addAction(item)
                self.axes_actions[axes] = item

    def show_items(self):
        """The Show menu's items: what the views draw over the scene."""
        return [
            self.position_action, self.displacement_action, self.gap_action,
            self.relative_velocity_action, self.velocity_action,
            self.acceleration_action, self.force_arrows_action, self.orbit_action,
            self.components_action,
            self.time_graphs_action, self.patch_action, self.phase_portrait_action, self.equal_arrows_action, None, self.calculator_action, self.ranges_action,
            self.values_action, None, self.vector_field_action, self.potential_field_action,
            None, self.strobe_action, self.vertical_action, self.side_views_action,
        ]  # fmt: skip

    def _fill(self, menu, items):
        for item in items:
            if item is None:
                menu.addSeparator()
            else:
                menu.addAction(item)

    def _build_menus(self):
        bar = self.menuBar()
        file_menu = bar.addMenu("File")
        if self.builds_scenes:
            self.new_scene_menu = file_menu.addMenu("New scene")
            for axes, text in SCENE_KINDS:
                item = self.new_scene_menu.addAction(text)
                item.triggered.connect(lambda _=False, n=axes: self.new_scene(n))
            self._fill(file_menu, [self.gallery_action])
        self._fill(file_menu, [None, self.open_program_action, self.save_program_action, None,
                               self.export_action, None, self.quit_action])
        run_menu = bar.addMenu("Run")
        self._fill(run_menu, [self.play_action, self.step_action, self.run_action,
                              self.reset_action, None, self.slower_action, self.faster_action,
                              None])  # fmt: skip
        watch_menu = run_menu.addMenu("Warn when a law is not kept")
        self.law_check_actions = {}
        for law in ("energy", "momentum", "angular momentum"):
            item = watch_menu.addAction(law.capitalize())
            item.setCheckable(True)
            item.triggered.connect(lambda checked, n=law: self.set_law_check(n, checked))
            self.law_check_actions[law] = item
        view_menu = bar.addMenu("View")
        self._fill(view_menu, self.show_items() + [None, self.slopes_action, None, self.fit_action])
        gpu_item = QAction("Open the 3D view (GPU, prototype)", self)
        gpu_item.triggered.connect(lambda _=False: self.open_gpu3d())
        cad_item = QAction("CAD Studio...", self)
        cad_item.triggered.connect(lambda _=False: self.open_cad_studio())
        sculpt_item = QAction("Sculpt Studio...", self)
        sculpt_item.triggered.connect(lambda _=False: self.open_sculpt_studio())
        solid_menu = QMenu("Turn the solid view", self)
        for text, (azimuth, elevation) in SOLID_VIEWS:
            item = solid_menu.addAction(text)
            item.triggered.connect(lambda _=False, e=elevation, z=azimuth: self.solid.turn_to(z, e))
        if importlib.util.find_spec("PySide6.QtQuick3D") is not None:
            view_menu.addAction(gpu_item)  # with Qt Quick 3D, the GPU view is the 3D view first
            view_menu.addMenu(solid_menu)
        else:
            view_menu.addMenu(solid_menu)
            view_menu.addAction(gpu_item)
        view_menu.addAction(cad_item)
        view_menu.addAction(sculpt_item)
        self._fill(
            view_menu, [None, self.drawer_action, self.remove_action, None] + self.tab_actions
        )
        help_menu = bar.addMenu("Help")
        self._fill(help_menu, [self.help_action])
        help_menu.addAction("The tiers").triggered.connect(self._tiers_dialog)
        self.show_menu = QMenu("Show", self)  # the top bar's; View in the menu bar holds it too
        self._fill(self.show_menu, self.show_items())

    def open_gpu3d(self):
        """Open the GPU 3D view beside the solid view (owner note 156), a window the sandbox
        feeds with what it reads; where Qt Quick 3D is missing, the status line names it."""
        try:
            from viz.gpu3d.window import Gpu3DWindow

            if getattr(self, "gpu3d", None) is None:
                self.gpu3d = Gpu3DWindow()
                self.gpu3d.source = self  # it reads the Show switches and the follow from the sandbox
                view = self.gpu3d.view  # and sends what the other views send (viz.app._build_views)
                view.object_clicked.connect(self.inspect)
                view.edit_dragged.connect(self.drag_edit)
                view.drag_started.connect(self._drag_started)
                view.drag_finished.connect(self.refresh)
        except (ImportError, RuntimeError) as failure:
            self._say(f"The GPU 3D view needs PySide6 with Qt Quick 3D: {failure}")
            return None
        self.gpu3d.show()
        self.gpu3d.raise_()
        self.refresh()
        return self.gpu3d

    def open_cad_studio(self):
        """Open the parametric CSG CAD Studio window."""
        from viz.views.cad_studio import CADStudioWidget

        if getattr(self, "cad_studio", None) is None:
            self.cad_studio = CADStudioWidget()
            self.cad_studio.setWindowTitle("CAD Studio")
            self.cad_studio.resize(1100, 720)
        self.cad_studio.show()
        self.cad_studio.raise_()
        return self.cad_studio

    def open_sculpt_studio(self):
        """Open the 3D mesh Sculpt Studio window."""
        from viz.views.sculpt_studio import SculptStudioWidget

        if getattr(self, "sculpt_studio", None) is None:
            self.sculpt_studio = SculptStudioWidget()
            self.sculpt_studio.setWindowTitle("Sculpt Studio")
            self.sculpt_studio.resize(1040, 700)
        self.sculpt_studio.show()
        self.sculpt_studio.raise_()
        return self.sculpt_studio

    # --- files and dialogs ------------------------------------------------------------

    def export_csv(self, path):
        """Write the run, every body at every step, as the simulation's own CSV."""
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
        """Mark each body's place every `text` seconds of the record; 0 for none."""
        try:
            value = readings.figure(inputs.entered("time", text))["value"]
        except (ValueError, TypeError, ArithmeticError, KeyError) as refusal:
            self._fail(f"Strobe refused: {refusal}")
            return False
        self.strobe = value if value > 0 else None
        self.refresh()
        return True

    def _shortcuts_dialog(self):
        QMessageBox.information(self, "Keyboard and mouse", SHORTCUTS)

    def _tiers_dialog(self):
        QMessageBox.about(self, "The tiers", TIERS_TEXT)

    # --- the settings the views draw by ------------------------------------------------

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

    def _set_values(self, on):
        self.plane.show_values = self.solid.show_values = on
        self.refresh()

    def _set_velocity_arrows(self, on):
        self.plane.show_velocity = self.solid.show_velocity = self.stack.show_velocity = on
        self.refresh()

    def _set_acceleration_arrows(self, on):
        self.plane.show_acceleration = self.solid.show_acceleration = on
        self.stack.show_acceleration = bool(on)
        self.acceleration_action.setChecked(bool(on))
        self.refresh()

    def _set_force_arrows(self, on):
        self.plane.show_forces = self.solid.show_forces = self.stack.show_forces = on
        self.refresh()

    def _set_position_arrow(self, on):
        self.plane.show_position = self.solid.show_position = bool(on)
        self.refresh()

    def _set_displacement_arrow(self, on):
        self.plane.show_displacement = self.solid.show_displacement = bool(on)
        self.refresh()

    def _set_gap_arrow(self, on):
        self.plane.show_gap = self.solid.show_gap = bool(on)
        self.refresh()

    def _set_relative_velocity_arrow(self, on):
        self.plane.show_relative_velocity = self.solid.show_relative_velocity = bool(on)
        self.refresh()

    def _set_orbit(self, on):
        self.plane.show_orbit = self.solid.show_orbit = bool(on)
        self.refresh()

    def _set_components(self, on):
        self.plane.show_components = self.solid.show_components = bool(on)
        self.refresh()

    def _set_time_graphs(self, on):
        self.component_graphs.setVisible(bool(on) and self.scene.axes > 1)
        self.refresh()

    def _set_phase_patch(self, on):
        """Carry a patch from the selected body by the scene's integrator, or hide it."""
        scene = self.scene
        if on and scene.phase_patch() is None and self.selected is not None:
            self._attempt("A patch", lambda: scene.show_phase_patch(self.selected))
        elif not on and scene.phase_patch() is not None:
            self._attempt("Hiding the patch", scene.hide_phase_patch)
        self.refresh()

    def apply_shows(self, shows):
        """Draw what a preset asks (Preset.shows): exactly those vectors and overlays, none of the others;
        a preset that names none is drawn calm, its bodies, their paths and the ground alone."""
        chosen = set(shows)
        for action, name in ((getattr(self, "contacts_action", None), "contacts"),
                             (getattr(self, "charge_action", None), "charges")):  # fmt: skip
            if action is not None:
                action.setChecked(name in chosen)
        for view in (self.plane, self.solid, self.stack):
            view.show_velocity = "velocity" in chosen
            view.show_acceleration = "acceleration" in chosen
            view.show_forces = "forces" in chosen
            view.hidden_forces.clear()
        for view in (self.plane, self.solid):  # places and components: the views with a path
            view.show_position = "position" in chosen
            view.show_displacement = "displacement" in chosen
            view.show_components = "components" in chosen
            view.show_orbit = "orbit" in chosen
            view.show_gap = "gap" in chosen
            view.show_relative_velocity = "relative velocity" in chosen
        self.displacement_start = 0.0
        self.vector_bar.start.setText("0")
        for action, name in ((self.position_action, "position"),
                             (self.displacement_action, "displacement"),
                             (self.gap_action, "gap"),
                             (self.relative_velocity_action, "relative velocity"),
                             (self.velocity_action, "velocity"),
                             (self.acceleration_action, "acceleration"),
                             (self.force_arrows_action, "forces"),
                             (self.components_action, "components"),
                             (self.orbit_action, "orbit"),
                             (self.handedness_action, "handedness"),
                             (self.time_graphs_action, "time graphs")):  # fmt: skip
            action.setChecked(name in chosen)
        if "time graphs" in chosen and self.scene.axes == 1:  # a line has no graph beside it: the drawer's x-t
            self.panels.open("Graphs")
        if "error graph" in chosen:  # the Graphs page's Error view: simulated less calculated, with its range
            self.panels.open("Graphs")
            self.graph_tabs.setCurrentWidget(self.error_graph)
        if "compare steps" in chosen:  # the drawer's Compare: the run again at other step sizes
            self.panels.open("Compare")
        # A2: a program's `show section` gives that panel the phase view's whole area; `show phase_portrait`, for every
        # program, the directed phase diagram (viz.phase_diagram_view)
        self.phase_view.panel = next((name for name in ("phase portrait", "section", "system") if name in chosen), None)
        self.phase_portrait_action.setChecked("phase portrait" in chosen)

    def _set_phase_portrait(self, shown):
        """Show the directed phase diagram in place of the view, or the view again."""
        self.phase_portrait_action.setChecked(bool(shown))
        self.phase_diagram_view._model = None
        self.refresh()

    def set_force_shown(self, name, shown):
        """Show a force by name ("net force" for the net force), or hide it, in every view that
        draws arrows."""
        for view in (self.plane, self.solid, self.stack):
            (view.hidden_forces.discard if shown else view.hidden_forces.add)(name)
        self.refresh()

    def set_displacement_start(self, text):
        """The moment, in seconds, the displacement arrow is measured from."""
        try:
            value = readings.figure(inputs.entered("time", text))["value"]
        except (ValueError, TypeError, ArithmeticError, KeyError) as refusal:
            self._fail(f"Start refused: {refusal}")
            return False
        self.displacement_start = max(0.0, value)
        self.refresh()
        return True

    def set_equal_arrows(self, on):
        """Draw the bodies' arrows of one length, each shaded by its size, or to scale."""
        self.plane.equal_arrows = self.solid.equal_arrows = bool(on)
        self.equal_arrows_action.blockSignals(True)
        self.equal_arrows_action.setChecked(bool(on))
        self.equal_arrows_action.blockSignals(False)
        self.refresh()

    def _set_slopes(self, on):
        self.graphs.show_slopes = on
        self.refresh()

    def set_vector_field_shown(self, on):
        """Show the vector field, g = -grad phi, in every view that draws it (A5.12)."""
        self.plane.show_field = self.solid.show_field = bool(on)
        self._overlay_toggled()

    def set_potential_field_shown(self, on):
        """Show the potential field, phi, in every view that draws it: a heat map with its
        equipotentials (A5.12)."""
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
