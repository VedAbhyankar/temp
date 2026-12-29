"""The scene run again from its start: at other step sizes for Compare, and once at its own step
to preview how long the run lasts and where each body goes.

Each run is readings.compare_step_sizes, a copy of the scene stepped to its stop; the scene
shown does not move. The errors and drifts read from the runs are the simulation's own.
"""

import math
import logging
import re
import sys
import threading
import time

from PySide6.QtCore import QObject, QTimer, Signal

from simulation.language.analysis import answers
from simulation.epistemic import inputs
from simulation.observables import readings
from simulation import run_cache
from simulation.scene import ValidationError
from viz.recorded_play import Recording

logger = logging.getLogger(__name__)

REFUSED = (ValueError, TypeError, ArithmeticError, KeyError)
PREVIEW_STEPS = 100_000  # a preview whose stop is a watch runs at most this many steps (or 1000 s, if longer)


def preview_limit(scene):
    """How far the preview run goes when it never meets its stop: just past a stopping time, however long (an orbit of
    a year, a beam of nanoseconds); for a watch, readings.COMPARISON_LIMIT or PREVIEW_STEPS of the scene's steps,
    whichever is longer. The comparisons' own 1000 s cut the preview of every run longer than that short of its stop:
    the view was fitted to a part of the path and the recorded run ended early."""
    stop, step = scene.stop, scene.step_size
    if step.value <= 0.0:  # a run backward: the comparisons' limit
        return readings.COMPARISON_LIMIT
    if getattr(stop, "dimension", None) == scene.time.dimension and stop.value > 0.0:
        return stop + step * 2.0
    return readings.COMPARISON_LIMIT if readings.COMPARISON_LIMIT.value >= PREVIEW_STEPS * step.value else step * PREVIEW_STEPS
SNAPSHOTS = 32  # the most full copies of the preview run kept, for an edit at the playhead (viz.recorded_play)
PREVIEW_DELAY_MS = 600  # the pause after a load before its preview run starts
GIL_SWITCH_S = 0.0005  # how soon the window's thread takes the interpreter back from a preview's


def _read_cost(scene):
    """What reading the scene once costs, s (readings.snapshot, taken as the sandbox's refresh takes it): the
    window plays from the recorded run at once, with no live frames first, where this alone is most of a frame.
    The scene is read twice, the second time past the state's kept reading (`uncached`) and the caches the first
    filled, and the second cost is the one given. 0 where the scene cannot be read."""
    try:
        readings.snapshot(scene)
        began = time.perf_counter()
        readings._whole_snapshot.uncached(scene)  # the reading without the state's kept copy
    except Exception:  # noqa: BLE001 - a cost that cannot be measured is no reason to refuse the preview
        return 0.0
    return time.perf_counter() - began


class _PreviewDone(QObject):
    """Carries a preview run from its thread back to the window's: (generation, run or None)."""

    done = Signal(object)


class Comparisons:
    """Compare's runs and the preview; `comparisons`, `horizon` and `preview_extents` hold them.

    preview_in_background: the app sets it, so a preset loads at once and its preview run
    (a copy of the scene stepped to its stop, seconds to a minute in pure Python) goes on in a
    thread of its own; tests and scripts keep it False and read the preview as soon as the
    preset is loaded."""

    preview_in_background = False
    _preview_generation = 0
    preview_pending = False  # a preview run of the scene shown is yet to arrive (it is stepping, in its thread)
    preview_record = None  # the preview run as a Recording, which Play shows while the live scene cannot keep pace
    _preview_edits = 0  # the window's edit count when the preview now stepping was started

    @classmethod
    def previews_in_background(cls):
        """Set by the apps: previews run in a thread, and the interpreter switches threads
        often enough that the window answers while one runs."""
        cls.preview_in_background = True
        sys.setswitchinterval(GIL_SWITCH_S)

    def compare(self, text):
        """Run the scene from its start at each step size typed, to its stop."""

        def run():
            parts = [part for part in re.split(r"[,\s]+", text.strip()) if part]
            sizes = [inputs.entered("time", part) for part in parts]
            if not sizes:
                raise ValueError("type one or more step sizes")
            self.comparisons = readings.compare_step_sizes(self.scene, sizes)
            self.compare_panel.show_runs(self.comparisons)
            self.compare_panel.show_drifts(self.energy_drifts(self.comparisons))
            self.compare_panel.show_errors(self.position_errors(self.comparisons))

        return self._attempt("Comparing step sizes", run)

    @staticmethod
    def position_errors(runs):
        """Each compared run's position error at its end, for each body.

        Its simulated position less the calculator's (readings.error_history) on the axis where
        it is largest, and the error the steps declared there: [{"step", "body", "color",
        "error", "declared"}].
        """
        errors = []
        for run in runs:
            copy = run["scene"]
            for body in copy.objects():
                last = readings.error_history(copy, body.id)[-1]["x_error"]
                worst = max(last, key=lambda part: abs(part["value"]))
                errors.append({"step": run["step_size"], "body": body.name, "color": body.color,
                               "error": worst["value"], "declared": worst["radius"]})  # fmt: skip
        return errors

    @staticmethod
    def energy_drifts(runs):
        """In a field, each compared run's mechanical energy at its start and at its end, for
        each body with a mass, and the change between their nominal values (Tier 3):
        [{"step", "body", "color", "start", "end", "change"}]; none without a field."""
        drifts = []
        for run in runs:
            copy = run["scene"]
            if copy.gravity is None and copy.planet is None:  # A3.8, A5.27: no field, no potential
                continue
            for body in copy.objects():
                if body.mass is None:
                    continue
                history = readings.energy_history(copy, body.id)
                start, end = history[0]["mechanical"], history[-1]["mechanical"]
                drifts.append({"step": run["step_size"], "body": body.name, "color": body.color,
                               "start": start, "end": end,
                               "change": end["value"] - start["value"]})  # fmt: skip
        return drifts

    def _preview(self, saved=None, quiet=False):
        """How long the scene runs to its stop, for the graphs' time axis; and, in two or three
        axes, where each body goes on the way, so a fitted view shows the whole run.

        saved: a preset's saved run (simulation.presets.saved_runs), given as the preset is
        loaded and before any edit, which reads the preview from its frames up to the live stop
        and runs nothing (decision 6): a long run previewed by stepping would hold the window
        for minutes.

        quiet: the run is stepped again only to be played (an edit at the start changed it): the horizon and
        the extents the view is fitted to are left as they are, and the view is not fitted again."""
        self._preview_generation += 1  # a preview still running for an older scene is dropped
        self.preview_pending = False
        self.preview_record = None
        self._preview_edits = getattr(self, "_edits", 0)
        if not quiet:
            self.horizon = 1.0
            self.preview_extents = {}
            self.choose_speed(known=False)  # 1× until the run's length is known
        if self.scene.stop is None:
            return
        if saved is not None and not quiet and self._preview_saved(saved):
            return
        key = None if quiet else getattr(self, "loading_key", None)  # set while a preset loads, before any edit
        scene = self.scene.copy() if self.preview_in_background else self.scene

        limit = preview_limit(scene)
        asked = getattr(self.preset, "series", None)  # (questions, names): a program's series (rule 6.6.8)

        def run(cancelled=None):
            def compare():
                return readings.compare_step_sizes(scene, [scene.step_size], limit, snapshots=SNAPSHOTS,
                                                   cancelled=cancelled)

            if key is None:
                [run] = compare()
            else:  # the preset as built: its run is the preset's, from the cache
                [run] = run_cache.cached(
                    f"preview {key}",
                    {"step_size": str(scene.step_size.value), "snapshots": SNAPSHOTS, "limit": str(limit.value)},
                    compare,
                )
            if run["scene"].prescribed_paths():  # recorded play shows the paths as the simulation read them (viz.recorded_play)
                run = {**run, "samples": readings.prescribed_samples(run["scene"])}
            if asked:
                run = {**run, "series": answers.series_of(run["scene"], asked[1], asked[0])}
            return {**run, "read_s": _read_cost(run["scene"])}

        if not self.preview_in_background:
            try:
                self._take_preview(run())
            except (ValidationError, *REFUSED) as reason:
                logger.info("no preview of the run: %s", reason)
            return
        stop = self.scene.stop
        self.preview_pending = True
        if not quiet and getattr(stop, "dimension", None) == self.scene.time.dimension:
            self.horizon = stop.value  # the graphs' time axis at once; the extents follow
            self.choose_speed()
        generation = self._preview_generation
        edits = self._preview_edits
        if not hasattr(self, "_preview_done"):
            self._preview_done = _PreviewDone()
            self._preview_done.done.connect(self._preview_arrived)

        def work():
            try:  # a preview of a scene no longer shown is given up between two stretches of its run
                found = run(cancelled=lambda: generation != self._preview_generation)
            except readings.RunCancelled:
                found = None
            except (ValidationError, *REFUSED) as reason:
                logger.info("no preview of the run: %s", reason)
                found = None
            except Exception:  # noqa: BLE001 - a failed preview must not take the window down
                logger.exception("the preview run failed")
                found = None
            self._preview_done.done.emit((generation, found, edits, quiet))

        def begin():
            if generation == self._preview_generation:  # not passed over by another load
                threading.Thread(target=work, name="preview", daemon=True).start()

        QTimer.singleShot(PREVIEW_DELAY_MS, begin)  # clicks in quick succession run one preview

    def track_extents(self, extents):
        """A line's extents of each body ({id: (low, high)}), widened to the whole preview run: the track is fitted to
        the run from its start and holds still as the bodies move."""
        widened = dict(extents)
        for body_id, axes in self.preview_extents.items():
            if axes:
                low, high = axes[0]
                if body_id in widened:
                    low, high = min(low, widened[body_id][0]), max(high, widened[body_id][1])
                widened[body_id] = (low, high)
        return widened

    def _rerecord(self):
        """An edit was made, so the preview run of the scene as it was is no longer its future. A scene at its start
        that plays at a speed its steps could not keep (300 steps a second of play or more) is stepped again, in
        the thread, to be played from (the view and the horizon stay as they are)."""
        if not self.preview_in_background or self.scene.stop is None or self.scene.time.value != 0.0:
            return
        step = abs(self.scene.step_size.value)
        if self.speed is not None and step > 0.0 and self.speed / step >= 300.0:
            self._preview(quiet=True)

    def _preview_arrived(self, result):
        """A preview run back from its thread: taken if the scene it ran is still the one
        shown, the view fitted to it if the scene has not started."""
        generation, run, edits, quiet = result
        if generation != self._preview_generation:
            return
        self.preview_pending = False
        if run is None:
            return
        self._take_preview(run, edits, quiet)
        if quiet:  # the view and the panels stay as they are
            return
        if self.scene.time.value == 0.0:
            self.fit_view()
        self.refresh()

    def _take_preview(self, run, edits=None, quiet=False):
        """The horizon and each body's extents from a preview run, and the run itself, kept to be played."""
        copy = run["scene"]
        self.preview_record = Recording(
            copy, getattr(self, "_edits", 0) if edits is None else edits, run.get("samples"), run.get("read_s", 0.0),
            run.get("snapshots"),
        )
        if quiet:
            return
        self.horizon = run["time"]["value"]
        self.choose_speed()
        self.preview_series = run.get("series", [])
        self.plot_strip.show_series(self.preview_series)
        self.plot_strip.set_time(readings.figure(self.scene.time)["value"])
        self._focus_kept = None
        largest = {"v": 0.0, "a": 0.0}
        for body in copy.objects():  # one scale of each quantity for the whole run (the preview's greatest)
            trace = copy.trace(body.id)
            for role in largest:
                columns = [trace.column(role, axis) for axis in range(copy.axes)]
                if columns and len(columns[0]):
                    largest[role] = max(largest[role], max(math.sqrt(sum(v * v for v in row)) for row in zip(*columns)))
        for view in (self.plane, self.solid):
            view.seed_scales(largest["v"], largest["a"])
        if copy.axes >= 1:  # a line too: its track is fitted to the whole run from the start
            for body in copy.objects():
                trace = copy.trace(body.id)
                self.preview_extents[body.id] = [
                    (min(trace.column("x", axis)), max(trace.column("x", axis)))
                    for axis in range(copy.axes)
                ]

    def _preview_saved(self, saved):
        """The preview read from a saved run up to the scene's stop, a time: its frames, and the
        moment kept at the stop itself; False where the stop is no time or the saved run kept no
        reading at it."""
        stop = self.scene.stop
        if getattr(stop, "dimension", None) != self.scene.time.dimension:
            return False
        at_stop = [m for m in saved["moments"] if abs(m["time"]["value"] - stop.value) < 1e-9]
        if not at_stop or saved["frames"][0]["t"] != 0.0:
            return False
        self.horizon = stop.value
        self.choose_speed()
        if self.scene.axes >= 1:  # a line too
            for body in self.scene.objects():
                places = [
                    [c[0] for c in frame["x"][body.name]]
                    for frame in saved["frames"]
                    if frame["t"] <= stop.value
                ]
                for moment in at_stop:
                    for kept in moment["bodies"]:
                        if kept["name"] == body.name:
                            places.append([c["value"] for c in kept["x"]["components"]])
                self.preview_extents[body.id] = [
                    (min(p[axis] for p in places), max(p[axis] for p in places))
                    for axis in range(self.scene.axes)
                ]
        return True
