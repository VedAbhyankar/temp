"""The scene read back after every call and every frame, and shown in every view and panel.

Everything shown comes from simulation.readings: the snapshot, the watches, the schedule, the
calculator's samples, the energy and error histories, the field's samples. The graphs and the
field are read again while playing no more often than reading them allows.
"""

import time
from bisect import bisect_left

from PySide6.QtGui import QIcon

from simulation.observables import readings, system_readings
from simulation.mixins import rockets
from simulation.observables.readings import AXIS_NAMES
from simulation.epistemic import tiers as ladder
from simulation.scene import ValidationError
from viz.focus import link_pairs, names_to_ids, run_points
from viz.chrome.formatting import body_label, figure_text
from viz.views.graph_view import MOST_POINTS, thinned
from viz.chrome.icons import dot
from viz.views.space_view import force_arrows_of
from viz.views import phase_diagram_view, phase_view

REFUSED = (ValueError, TypeError, ArithmeticError, KeyError)
FIRST_COMPONENT = 1  # a flat or solid scene's graphs first show y: heights, as the upright track
CALCULATOR_SAMPLES = 160
SLOW_PANEL_PERIOD = 0.2  # s: while playing, the slow panels are read at most five times a second
STACK_AXES = 120  # the most moments at which the stacked view reads the other frame's axes


NO_ERROR = "has no closed-form motion to measure an error from."


def error_words(name, gap):
    """(note, footnote) for the Error tab from readings.closed_form_gap: the note says why no
    error is drawn; the footnote says why a drawn error stops. The cause is read from the
    state (the gap), with the assumption id that holds it."""
    kind, cause, ended = gap
    when = "" if ended is None else f" at t = {ended:.4g} s"
    if kind == "gravitation":
        return (
            f"{name} is pulled by the others' gravitation (A5.9), and {NO_ERROR} The Readings "
            "give the system's momentum and energy, which are what is checked.",
            None,
        )
    if kind == "charge":
        return f"{name} is a charge, stepped by the Boris rule (A11.12), and {NO_ERROR}", None
    if kind == "never":
        return f"{name} {cause[1]} ({cause[0]}), and {NO_ERROR}", None
    if kind == "ended":
        return None, f"{name}'s closed form ended{when}: it {cause[1]} ({cause[0]})."
    if kind == "anchor":
        return (
            f"{name} reached a spring's anchor{when}, where the line's law turns (A9.25), and "
            "its closed form ended.",
            f"{name}'s closed form ended{when}: it reached a spring's anchor (A9.25).",
        )
    if kind == "unstepped":
        return (
            f"{name} has not been stepped: its closed form begins at the first step (A9.25).",
            None,
        )
    return (  # between: a new stretch begins at the next step
        f"{name}'s closed form begins a new stretch at the next step (A9.25).",
        f"A new stretch of {name}'s closed form begins at the next step (A9.25).",
    )


class Refresh:
    """The window's reading of the scene, and the drawing of it everywhere."""

    draw_in_frame = True  # the plane and solid views draw from the chosen frame (A2.20, A6.13)
    stack_mode = False  # a scene of two axes is drawn stacked through time (viz.frame_stack)
    stack_beside = True  # a frame drawn in the stack has the scene's own frame beside it
    _frame_cache_key = None  # (rider, turning, rider's trace) the cached samples were read from
    _frame_cache = None  # {body id: (its trace, {sample index: place})}
    _axes_caches = None  # {drawn from the frame?: ((rider, turning, rider's trace), {index: axes})}

    def refresh(self):
        """Read the scene back and redraw everything."""
        due = self._slow_panels_due()  # performance.md, hot spot 5: read once a refresh
        kept = None if due else self._slow_snapshot[1]
        snapshot = readings.snapshot(self.scene, kept)
        if due:
            self._slow_snapshot = (self.scene, snapshot)  # its totals are the ones the frames between show
        watch_rows = readings.watch_rows(self.scene)
        ids = [body["id"] for body in snapshot["objects"]]
        if self.selected not in ids:
            self.selected = ids[0] if ids else None
        now, axes = snapshot["time"]["value"], snapshot["axes"]
        self._slow_due_now = due
        self._show_views(axes)
        samples = self._calculator_samples()
        self._show_scene_view(snapshot, watch_rows, samples)
        self._show_gpu3d(snapshot, watch_rows)
        self._show_vector_views(snapshot, now)
        self._show_overlay()
        shown = self.scene.phase_patch() is not None  # A5.44: the patch beside the scene
        if shown and self.patch_view.isHidden():  # the patch takes half the width when it opens
            total = sum(self.beside_split.sizes())
            self.patch_view.setVisible(True)
            sizes = self.beside_split.sizes()
            sizes[0], sizes[-1] = total // 2, total - total // 2
            self.beside_split.setSizes(sizes)
        self.patch_view.setVisible(shown)
        self.patch_action.blockSignals(True)
        self.patch_action.setChecked(shown)
        self.patch_action.blockSignals(False)
        if shown:
            self.patch_view.refresh()
        if self.graph_tabs.currentWidget() is self.spacetime:  # Tier 13b's world lines
            self.spacetime.refresh()
        traces, calculator, overlays = self._graph_data(samples)
        self.graphs.show_state(traces, calculator, snapshot["events"], now,
                               max(self.horizon, now), self.selected, overlays)  # fmt: skip
        for mini in (self.track.graph, self.plane.graph):  # the line's x(t), v(t) above it; the plane's column
            if mini is self.plane.graph:
                mini.set_component(None if axes == 1 else AXIS_NAMES[self.graph_axis])
            mini.show_state(traces, calculator, snapshot["events"], now,
                            max(self.horizon, now), self.selected, overlays)  # fmt: skip
        self.bodies_panel.refresh(snapshot["objects"], self.selected, axes)
        body = next((b for b in snapshot["objects"] if b["id"] == self.selected), None)
        self._mark_body_tab(body)
        at_start = snapshot["time"]["value"] == 0.0 and not snapshot["events"]
        schedule = readings.schedule_rows(self.scene, self.selected) if body else []
        self.inspector.refresh(body, at_start, schedule, axes, snapshot["objects"])
        self.watches_panel.refresh(watch_rows, snapshot["objects"], axes)
        if due:  # performance.md, hot spot 5: each panel keeps its own reading
            self.environment_panel.refresh(snapshot, at_start)
            universe = readings.universe(self.scene)  # A0.43: the bends, in their panel and as purple
            self.universe_panel.refresh(universe, at_start)
            self.assumptions_panel.mark_bent(universe)
            self._warn_laws(snapshot)
            self._flag_broken_laws(snapshot)
            self._flag_untrusted_estimate(snapshot)
            self.readings_panel.refresh(snapshot)
            self._show_relative(snapshot)
            self._show_energy(snapshot, body, now)
            self._show_masses(now)
        self._show_error(body, now)
        colours = {body["id"]: body["color"] for body in snapshot["objects"]}
        self.events_panel.refresh(snapshot["events"], colours)
        collide = snapshot["collision_kind"] in ("elastic", "stick") or bool(snapshot["collisions"])
        self.readings_page.set_shown("collisions", collide)
        if collide:
            self.collisions_panel.refresh(snapshot)
        self._show_additions(snapshot, due)
        self._show_evidence()
        self.time_bar.refresh(snapshot, watch_rows, self.playing)
        self.theory_band.refresh(self.scene)
        self.explainer.set_time(now, self.preset)
        self.plot_strip.set_time(now)

    def _mark_body_tab(self, body):
        """The Body tab carries the selected body's colour, wherever the tab is."""
        shown = None if body is None else body["color"]
        if shown == getattr(self, "_body_tab_colour", False):
            return
        self._body_tab_colour = shown
        for tabs in (getattr(self, "side_tabs", None), self.drawer):
            index = -1 if tabs is None else tabs.indexOf(self.body_page)
            if index >= 0:
                tabs.setTabIcon(index, QIcon() if shown is None else dot(shown))

    def _show_gpu3d(self, snapshot, watch_rows):
        """The GPU 3D view (viz.gpu3d, owner note 156), when it is open beside the solid view:
        given the scene as the solid view is, in the scene's own frame."""
        window = getattr(self, "gpu3d", None)
        if window is None or not window.isVisible() or snapshot["axes"] not in (2, 3):
            return
        window.show_state(snapshot, watch_rows, self._paths(), {}, {}, self.selected)

    def _show_scene_view(self, snapshot, watch_rows, samples):
        """The track, the plane or the solid view, given the scene as read now."""
        if snapshot["axes"] == 1:
            extents = {}
            for body in self.scene.objects():
                xs = self.scene.trace(body.id).x
                low, high = min(xs), max(xs)
                previewed = self.preview_extents.get(body.id)  # the whole run, from the preview
                if previewed and len(previewed) == 1:
                    low, high = min(low, previewed[0][0]), max(high, previewed[0][1])
                extents[body.id] = (low, high)
            self.track.show_state(
                snapshot, watch_rows, self._strobe_marks(), self.selected, self.track_extents(extents)
            )
            return
        view = {2: self.plane, 3: self.solid, 4: self.plane}[snapshot["axes"]]
        self._focus_view(view, snapshot)
        if snapshot["axes"] == 4:  # A1.14: the plane of its first two axes, as a projection
            snapshot = readings.projection(self.scene, snapshot)
            samples = {each: [(t, x[:2], v[:2]) for t, x, v in found]
                       for each, found in samples.items()}  # fmt: skip
        if snapshot["axes"] == 2 and self.stack_mode:  # a change of frame in three axes
            framed = self.framed(snapshot)
            beside = (
                (snapshot, self._stack_readings(False)) if framed and self.stack_beside else None
            )
            self.stack.show_state(
                readings.drawn_in_frame(self.scene, snapshot) if framed else snapshot,
                self._stack_readings(framed),
                beside,
            )  # the scene's own frame beside the chosen one, on the same scale
            return
        if self.framed(snapshot):  # A2.20, A6.13: drawn as the chosen frame reads it
            view.show_state(
                readings.drawn_in_frame(self.scene, snapshot),
                [],  # a watched place lies in the scene's frame
                self._paths(framed=True),
                {},  # the calculator's places are the scene's
                self._strobe_marks(framed=True),
                self.selected,
            )
            return
        view.show_state(
            snapshot,
            watch_rows,
            self._paths(),
            {object_id: [x for _, x, _ in found] for object_id, found in samples.items()},
            self._strobe_marks(),
            self.selected,
            self.preview_extents,
        )

    def _focus_view(self, view, snapshot):
        """The header's `zoom` and `link` given to the plane or solid view (viz.focus): the places the fitted view
        holds are the zoomed bodies' over the whole previewed run; a program drawn from a frame with no zoom holds
        every body's. Read from the preview's run once, and again when it or the frame changes."""
        preset = self.preset
        view.links = link_pairs(self.scene, getattr(preset, "links", ()))
        zoom = getattr(preset, "zoom", ())
        framed = self.framed(snapshot)
        if not zoom and not (framed and self.program_path is not None):
            view.focus_points = None
            return
        record = self.preview_record
        run = self.scene if record is None else record.scene
        chosen = run.frame is not None and framed
        key = (record, framed, zoom, None if record is not None else len(self.scene.objects()))
        kept = getattr(self, "_focus_kept", None)
        if record is None or kept is None or any(a is not b and a != b for a, b in zip(kept[0], key)):
            names = zoom or [body.name for body in self.scene.objects()]
            kept = self._focus_kept = (key, run_points(run, names_to_ids(run, names), chosen))
        view.focus_points = kept[1] or None

    def set_stack_mode(self, on):
        """Draw a scene of two axes stacked through time, x', y' and t, or as the plane: a
        setting of the view, the scene unchanged."""
        self.stack_mode = bool(on)
        self.stack.fit()
        self.refresh()

    def set_stack_beside(self, on):
        """Draw the scene's own frame beside the chosen one in the stack, on one scale: a setting
        of the view, the scene unchanged."""
        self.stack_beside = bool(on)
        self.refresh()

    def _show_vector_views(self, snapshot, now):
        """The vector bar, the displacement arrows and the components' graphs, for a scene of two
        or three axes drawn by the plane, the solid or the stack view (the bar's velocity, its
        acceleration and forces, which the stack draws too); none for a line (Tier 0 has no
        vectors), a lattice or a system in generalized coordinates."""
        axes = snapshot["axes"]
        drawn = self.scene_view() in (self.plane, self.solid)  # the views with a place and a path
        in_space = drawn or self.scene_view() is self.stack  # the views the bar's arrows reach
        bodies = [body for body in snapshot["objects"] if "static" not in body]
        forces, seen = [], set()
        for body in bodies:
            for kind, name, _ in force_arrows_of(body):
                if name not in seen:
                    seen.add(name)
                    forces.append((kind, name))
        drawn_axes = 2 if axes == 4 else axes  # a projection's vectors are their shadows (A1.14)
        self.vector_bar.configure(drawn_axes if in_space else 1, forces)
        for action in (self.position_action, self.displacement_action, self.components_action,
                       self.time_graphs_action, self.orbit_action, self.gap_action,
                       self.relative_velocity_action):  # fmt: skip
            action.setEnabled(drawn and axes > 1)
        if drawn and axes > 1:
            found = {}
            if (self.plane.show_displacement or self.solid.show_displacement) and not self.framed(
                snapshot
            ):
                for body in bodies:
                    found[body["id"]] = readings.displacement(
                        self.scene, body["id"], self.displacement_start, shadow=axes == 4
                    )
            wanted = self.plane.show_gap or self.plane.show_relative_velocity or self.solid.show_gap \
                or self.solid.show_relative_velocity
            self.scene_view().show_relative(
                readings.between(self.scene, shadow=axes == 4) if wanted and not self.framed(snapshot) else None
            )
            orbits = {}
            if (self.plane.show_orbit or self.solid.show_orbit) and not self.framed(snapshot):
                for body in bodies:
                    orbits[body["id"]] = readings.orbit(self.scene, body["id"])  # A5.51
            self.scene_view().show_orbits(
                {each: shown for each, shown in orbits.items() if shown is not None}
            )
            self.scene_view().show_displacements(
                {each: shown for each, shown in found.items() if shown is not None}
            )
        beside = drawn and axes > 1 and self.time_graphs_action.isChecked()
        self.component_graphs.setVisible(beside)
        if beside:
            tracks = [readings.track(self.scene, body["id"], MOST_POINTS) for body in bodies]
            horizon = max(self.horizon, now, readings.stop_moment(self.scene) or 0.0)
            self.component_graphs.show_state(
                tracks, now, horizon, self.selected, self.preview_extents
            )

    def framed(self, snapshot=None):
        """Whether the plane or solid view draws the scene from the chosen frame: one is
        chosen in the Frame tab, and drawing in it is asked (draw_in_frame)."""
        chosen = self.scene.frame if snapshot is None else snapshot["frame"]
        # a space of four axes is drawn as its own projection: a frame in four axes is not drawn
        return chosen is not None and self.draw_in_frame and 1 < self.scene.axes < 4

    def _show_views(self, axes):
        """The view, the graphs' component and the readings a scene of `axes` axes calls for."""
        view = {1: self.track, 2: self.stack if self.stack_mode else self.plane, 3: self.solid,
                4: self.plane}[axes]  # fmt: skip
        rows = system_readings.view_rows(self.scene) if self.scene.systems() else []
        if rows:  # a scene of systems the systems view draws shows them (Tier 12); induction's rings draw on bodies
            turning = [r for r in rows if r["kind"] == system_readings.BODY_IN_SPACE]
            if turning and len(turning) == len(rows):  # bodies turning in space (Tier 6): solid
                view = self.solid
            else:
                view = self.systems_view
                self.systems_view.show_state(
                    [r for r in rows if r["kind"] != system_readings.BODY_IN_SPACE]
                )
        elif self.scene.lagrangian_systems():  # systems in generalized coordinates (Tier 10)
            view = self.phase_view
            focus = None if self.preset is None else self.preset.focus
            kept = None if getattr(self, "_slow_due_now", True) else self.phase_view._model
            self.phase_view.links = getattr(self.preset, "links", ())
            self.phase_view.zoom = getattr(self.preset, "zoom", ())
            record = self.preview_record
            kept_extent = getattr(self, "_phase_extent", None)
            if record is not None and (kept_extent is None or kept_extent[0] is not record):
                kept_extent = self._phase_extent = (record, phase_view.extent_of(record.scene, focus, self.phase_view.zoom))
            self.phase_view.extent = () if record is None else kept_extent[1]
            self.phase_view.show_state(phase_view.model(self.scene, focus, kept, self.phase_view.panel))
        if getattr(self, "phase_portrait_action", None) is not None and self.phase_portrait_action.isChecked():
            view = self.phase_diagram_view  # any program's (q, p) panels with their flow, read at the slow rate
            focus = None if self.preset is None else self.preset.focus
            kept = self.phase_diagram_view._model
            due = getattr(self, "_slow_due_now", True) or kept is None
            time = self.scene.time.value if due or kept is None else kept.get("time")
            self.phase_diagram_view.show_state(phase_diagram_view.model(
                self.scene, getattr(self, "program_names", None), focus, kept, time))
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
        self.readings_page.set_shown("relative", axes > 1)  # a line has no relative motion
        self.graphs.set_component(None if axes == 1 else AXIS_NAMES[self.graph_axis])
        if self.builds_scenes:  # the switch shows the scene's axes, whatever was pressed
            if axes in self.axes_actions:
                self.axes_actions[axes].setChecked(True)
            else:  # four axes have no button: none is checked
                group = self.axes_actions[1].actionGroup()
                group.setExclusive(False)
                for action in self.axes_actions.values():
                    action.setChecked(False)
                group.setExclusive(True)

    # --- what the views draw ----------------------------------------------------------

    def _positions(self, trace):
        """A trace's recorded positions: one column on a line, one per axis otherwise; a space of
        four axes gives the two its plane is drawn on (readings.projection)."""
        count = 2 if self.scene.axes == 4 else self.scene.axes
        return [trace.column("x", axis) for axis in range(count)]

    def _strobe_marks(self, framed=False):
        """Each body's places at every strobe moment: the scene's, or read from the chosen
        frame as it stood then (readings.frame_path)."""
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
                    found.append(i)
                k += 1
            if framed:
                marks[body.id] = self._framed_points(body.id, found)
            else:
                marks[body.id] = [columns[0][i] if line else tuple(c[i] for c in columns)
                                  for i in found]  # fmt: skip
        if not framed and not line:
            for name in self.scene.prescribed_paths():  # a rider on a prescribed path has no trace of steps: its
                # places at the strobe moments come from the path itself (A1.25), drawn by the path overlay
                marks[name] = self.scene.path_marks(name, self.strobe)
        return marks

    def _paths(self, framed=False):
        """Each body's recorded positions, (x, y[, z]), thinned for drawing: the scene's, or
        read from the chosen frame as it stood at each (readings.frame_path)."""
        paths = {}
        for body in self.scene.objects():
            trace = self.scene.trace(body.id)
            count = len(trace.time)
            if framed:  # a stride of a power of two: a longer run keeps the samples read
                stride = 1
                while count > stride * MOST_POINTS:
                    stride *= 2
                kept = sorted({*range(0, count, stride), count - 1} - {-1})
                paths[body.id] = self._framed_points(body.id, kept)
                continue
            columns = self._positions(trace)
            paths[body.id] = [tuple(c[i] for c in columns) for i in thinned(count)]
        return paths

    def _framed_points(self, object_id, indices):
        """A body's samples at `indices` read from the chosen frame (readings.frame_path),
        each read once and kept while the frame and the traces stay those it was read
        from; the latest sample, which a start's edit may still replace, is read afresh."""
        frame, scene = self.scene.frame, self.scene
        rider_trace = scene.trace(frame["rider"])
        key = (
            frame["rider"],
            frame["turning"],
            rider_trace,
        )  # the trace object, so a new run is seen
        if self._frame_cache_key is None or any(
            a is not b and a != b for a, b in zip(self._frame_cache_key, key)
        ):
            self._frame_cache_key, self._frame_cache = key, {}
        trace = scene.trace(object_id)
        held = self._frame_cache.get(object_id)
        if held is None or held[0] is not trace:  # a new run has a new trace
            held = self._frame_cache[object_id] = (trace, {})
        kept = held[1]
        last = len(trace.time) - 1
        missing = [i for i in indices if i not in kept or i == last]
        for i, point in zip(missing, readings.frame_path(scene, object_id, missing)):
            if i != last:
                kept[i] = point
            else:
                latest = point
        return [latest if i == last else kept[i] for i in indices]

    def _stack_readings(self, framed):
        """What the stacked view draws besides the snapshot: each body's (x, y, t) from the frame
        it is drawn from, the other frame's axes at the rider's samples, and the run's length
        (readings.sample_times, readings.frame_axes)."""
        paths = {}
        for body in self.scene.objects():
            count = len(self.scene.trace(body.id).time)
            kept = list(thinned(count))
            if framed:
                places = self._framed_points(body.id, kept)
            else:
                columns = self._positions(self.scene.trace(body.id))
                places = [tuple(c[i] for c in columns) for i in kept]
            times = readings.sample_times(self.scene, body.id, kept)
            paths[body.id] = [(x, y, t) for (x, y), t in zip(places, times)]
        axes = self._stack_axes(framed)
        stops = self.horizon
        return {"paths": paths, "axes": axes, "from_frame": framed, "horizon": stops}

    def _stack_axes(self, framed):
        """The other frame's axes at the rider's samples (readings.frame_axes), a stride of a power
        of two apart so that a sample once read stays; each is read once while the frame and the
        run stay those it was read from, the latest afresh. Each drawing (from the chosen frame or
        from the scene's own) keeps its own samples, so the pair beside each other reads both."""
        frame = self.scene.frame
        if frame is None:
            return []
        trace = self.scene.trace(frame["rider"])
        key = (frame["rider"], frame["turning"], trace)
        if self._axes_caches is None:
            self._axes_caches = {}
        held = self._axes_caches.get(framed)
        if held is None or any(a is not b and a != b for a, b in zip(held[0], key)):
            held = self._axes_caches[framed] = (key, {})
        cache = held[1]
        count, stride = len(trace.time), 1
        while count > stride * STACK_AXES:
            stride *= 2
        kept = sorted({*range(0, count, stride), count - 1} - {-1})
        last = count - 1
        missing = [i for i in kept if i not in cache or i == last]
        for i, row in zip(missing, readings.frame_axes(self.scene, missing, framed)):
            if i != last:
                cache[i] = row
            else:
                latest = row
        return [latest if i == last else cache[i] for i in kept]

    def _calculator_samples(self):
        """The calculator's (t, x, v) for each body, when its curves are shown. Drawing only
        (performance.md, hot spot 4): the curves sit on a fixed grid, each moment computed once and
        kept while the scene is the same (`_attempt` forgets them when the window changes the scene);
        no reading is taken from them."""
        if not self.graphs.show_calculator:
            return {}
        view = self.scene_view()
        if getattr(view, "dragging", lambda: False)():  # mid-drag the start changes at every move: read at its release
            return {}
        if getattr(self, "_curves_scene", None) is not self.scene:
            self._curves_scene, self._curves = self.scene, {}
        return {
            body.id: readings.calculator_curve_grid(
                self.scene, body.id, CALCULATOR_SAMPLES, self._curves.setdefault(body.id, {})
            )
            for body in self.scene.objects()
        }

    def _slow_panels_due(self):
        """While playing, the slow panels (readings that recompute pair forces, gas energy and the
        laws) are read at most SLOW_PANEL_PERIOD s apart (performance.md, hot spot 5); a panel
        keeps the reading it showed, which carries its own time. Paused, every refresh reads them."""
        kept = getattr(self, "_slow_snapshot", None)  # (the scene, its snapshot with every reading)
        if not self.playing or kept is None or kept[0] is not self.scene:
            return True
        if readings.figure(self.scene.time)["value"] < kept[1]["time"]["value"]:  # a reset
            return True
        now = time.monotonic()
        if now < getattr(self, "_slow_due", 0.0):
            return False
        self._slow_due = now + SLOW_PANEL_PERIOD
        return True

    # --- the environment's potential and field (A5.12) --------------------------------

    def _show_overlay(self):
        """The potential and the field sampled for the view drawing the scene, over the region
        the plane shows or on the plane the solid view faces; read again when the field or that
        region changes, and while playing no more often than reading it allows."""
        view = self.scene_view()
        if view is self.systems_view or view is self.phase_view:  # no field to sample
            return
        if self.scene.axes == 4:  # a projection draws no field (A1.14): none is sampled
            if view.field_samples is not None:
                view.show_field_samples(None)
            return
        for other in (self.plane, self.solid):
            if other is not view and other.field_samples is not None:
                other.show_field_samples(None)
        if view is self.track or not view.overlay_shown() or self.framed():  # the scene's field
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
            self.scene, request["bounds"], request["count"], across=request["across"],
            potential=view.show_potential, field=view.show_field, plane=request["plane"],
        )  # fmt: skip
        self._field_due = time.monotonic() + max(0.2, 3.0 * (time.monotonic() - started))
        self._field_key = key
        view.show_field_samples(samples, request)

    def _region_changed(self):
        """A view zoomed, panned, turned or resized: its samples are read again once the
        pointer rests, so a drag across the view is not held up by them."""
        if self.scene_view() is not self.track and self.scene_view().overlay_shown():
            self._region_timer.start()

    # --- the graphs -------------------------------------------------------------------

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
                curves = {
                    b.id: (copy.trace(b.id).time, copy.trace(b.id).column("x", axis))
                    for b in copy.objects()
                }
                overlays.append(
                    {"label": f"dt = {figure_text(run['step_size'])}", "curves": curves}
                )
        return traces, calculator, overlays

    def _show_relative(self, snapshot):
        """The motion of the body chosen seen from the other, read by the simulation."""
        self.relative_panel.set_bodies(snapshot["objects"], self.selected)
        of, seen_from = self.relative_panel.pair()
        seen = None
        if snapshot["axes"] > 1 and None not in (of, seen_from) and of != seen_from:
            seen = readings.relative(self.scene, of=of, seen_from=seen_from)
        self.relative_panel.show_motion(seen, snapshot["axes"])

    def _due(self, attribute):
        """Whether a graph read while playing may be read again now."""
        return not self.playing or time.monotonic() >= getattr(self, attribute)

    def _read(self, attribute, read):
        """`read()`, timed: the graph is read again no sooner than four times as long later."""
        started = time.monotonic()
        found = read()
        setattr(self, attribute, time.monotonic() + max(0.25, 4.0 * (time.monotonic() - started)))
        return found

    def _show_masses(self, now):
        """Tier 4: each rocket's mass against time, while the Mass graph is shown (A4.15)."""
        held = self.scene.rockets()
        self.graphs_page.set_shown("mass", bool(held))
        if not held or self.graph_tabs.currentWidget() is not self.mass_graph:
            return
        colors = {o.id: o.color for o in self.scene.objects()}
        self.mass_graph.show_state(rockets.rows(self.scene), colors, now, max(self.horizon, now))

    def _show_energy(self, snapshot, body, now):
        """Tier 3's energy, shown once a body has a mass: the selected body's energies now and
        the work done on it, and its energies against time when the Energy graph is shown.
        Energy is only read here: it moves and stops nothing (A3.9)."""
        masses = any("mass" in each for each in snapshot["objects"])
        if self.preset is not None and ladder.position(str(self.preset.tier)) < ladder.position("3"):
            masses = False  # energy is Tier 3's: a preset of Tier 0, 1 or 2 stands on the planet's pull and a mass, and shows none
        self.readings_page.set_shown("energy", masses)
        self.graphs_page.set_shown("energy", masses)
        if not masses:
            return
        massive = body is not None and "mass" in body
        rates = readings.power(self.scene, body["id"]) if massive else None
        pulled = massive and snapshot["system"] and body.get("pulled")
        if snapshot["gravitation"] or pulled:  # Tier 5, Tier 9's springs, 11a: the system's
            self.energy_panel.show_system(snapshot["system"], body, rates)
            if self.graph_tabs.currentWidget() is self.energy_graph and self._due("_energy_due"):
                history = self._read("_energy_due", lambda: readings.system_history(self.scene))
                bodies = len([b for b in self.scene.objects() if b.mass is not None])
                name = f"the system of {bodies} bodies"
                self.energy_graph.show_state(history, name, now, max(self.horizon, now))
            return
        # a spring's or a string's pull depends on where the bodies are, and the work it does
        # is not counted stretch by stretch (readings.work_done refuses): no account is shown
        counted = massive and not self.scene.pulled(body["id"])
        account = readings.work_done(self.scene, body["id"]) if counted else None
        self.energy_panel.refresh(body, account, rates)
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
        elif self._due("_energy_due"):
            history = self._read(
                "_energy_due", lambda: readings.energy_history(self.scene, body["id"])
            )
            self.energy_graph.show_state(history, body_label(body), now, horizon)

    def _show_evidence(self):
        """The preset's measurements beside its theories (A0.40), read while their page is
        open, and while playing no more often than reading them allows."""
        if self.drawer.is_folded or self.drawer.currentWidget() is not self.evidence_panel:
            return
        if not self._due("_evidence_due"):
            return
        try:
            found = self._read("_evidence_due", lambda: readings.evidence(self.scene, self.preset))
        except (ValidationError, *REFUSED) as reason:
            self.evidence_panel.refresh([], f"The evidence could not be read: {reason}.")
            return
        self.evidence_panel.refresh(found)

    def _show_error(self, body, now):
        """The error graph, when shown: the selected body's simulated position and velocity
        less the calculator's at every step, on the component the graphs plot. Only read
        here: nothing is corrected."""
        if self.graph_tabs.currentWidget() is not self.error_graph:
            return
        horizon = max(self.horizon, now)
        if body is None:
            self.error_graph.show_state([], "", 0, ("x", "v"), now, horizon)
            return
        gap = readings.closed_form_gap(self.scene, body["id"])
        footnote = None
        if gap is not None:
            note, footnote = error_words(body["name"], gap)
            if gap[2] is None:  # no stretch ended: nothing to draw
                self.error_graph.show_state([], body_label(body), 0, ("x", "v"), now, horizon, note)
                return
        if not self._due("_error_due"):
            return
        axis = self.graph_axis
        labels = ("x", "v") if self.scene.axes == 1 else (AXIS_NAMES[axis], f"v_{AXIS_NAMES[axis]}")
        history = self._read("_error_due", lambda: readings.error_history(self.scene, body["id"]))
        self.error_graph.show_state(
            history, body_label(body), axis, labels, now, horizon, footnote=footnote
        )
