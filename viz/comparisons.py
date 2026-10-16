"""The scene run again from its start: at other step sizes for Compare, and once at its own step
to preview how long the run lasts and where each body goes.

Each run is readings.compare_step_sizes, a copy of the scene stepped to its stop; the scene
shown does not move. The errors and drifts read from the runs are the simulation's own.
"""

import logging
import re

from simulation import inputs, readings, run_cache
from simulation.scene import ValidationError

logger = logging.getLogger(__name__)

REFUSED = (ValueError, TypeError, ArithmeticError, KeyError)


class Comparisons:
    """Compare's runs and the preview; `comparisons`, `horizon` and `preview_extents` hold them."""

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

    def _preview(self, saved=None):
        """How long the scene runs to its stop, for the graphs' time axis; and, in two or three
        axes, where each body goes on the way, so a fitted view shows the whole run.

        saved: a preset's saved run (simulation.presets.saved_runs), given as the preset is
        loaded and before any edit, which reads the preview from its frames up to the live stop
        and runs nothing (decision 6): a long run previewed by stepping would hold the window
        for minutes."""
        self.horizon = 1.0
        self.preview_extents = {}
        if self.scene.stop is None:
            return
        if saved is not None and self._preview_saved(saved):
            return
        try:
            key = getattr(self, "loading_key", None)  # set while a preset loads, before any edit
            if key is None:
                [run] = readings.compare_step_sizes(self.scene, [self.scene.step_size])
            else:  # the preset as built: its run is the preset's, from the cache
                [run] = run_cache.cached(
                    f"preview {key}",
                    {"step_size": str(self.scene.step_size.value)},
                    lambda: readings.compare_step_sizes(self.scene, [self.scene.step_size]),
                )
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
        if self.scene.axes > 1:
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
