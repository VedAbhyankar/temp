"""The sandbox's clock: play and pause on a timer, one step, reset, and run to the stop.

Play takes the steps each frame the speed asks for, and no more than FRAME_BUDGET seconds of
stepping in a frame (performance.md, hot spot 1): a frame whose steps are cut short leaves the
rest owed, the run lags the speed asked, and the status bar says by how much. No step is skipped
or merged. Run to stop takes steps in chunks, keeping the window alive. A
step that breaks an error bound raises ValidationError in the scene: play stops and the failure
is reported. A watched law broken at a step pauses the run there (A5.22).
"""

import time

from PySide6.QtWidgets import QApplication

from simulation import readings
from simulation.scene import ValidationError
from viz.follow import follow
from viz.formatting import figure_text, number

FRAME_MS = 16  # the play timer's interval
FRAME_BUDGET = 0.010  # s: the most stepping one frame of play does before it refreshes (performance.md)
FRAME_S = 1.0 / 60.0  # s: the time a frame has for its stepping, its readings and its drawing together
LEAST_STEPPING = 0.002  # s: the stepping a frame always has, whatever the drawing costs
DRAWING_SHARE = 3.0  # a frame is drawn at most every this many times the drawing's own cost (a quarter of the time)
SLOWEST_STEPS = 4.0  # steps a second below which play takes one step a frame instead (a step of an hour)
RUN_CHUNK = 2000  # Run to stop takes steps in chunks of this
RUN_STEP_LIMIT = 2_000_000
RUN_TIME_LIMIT = 1000.0  # s past the present moment: Run to stop gives up there
RUN_STEPS_OF_TIME = 100_000  # or this many of the scene's steps, where that is longer


class Clock:
    """The window's run controls; the play timer is the window's `_timer`."""

    @property
    def playing(self):
        return self._timer.isActive()

    def play(self):
        self._debt, self._last_tick = 0.0, time.monotonic()
        self._refresh_s, self._drawn_at = 0.0, 0.0  # the drawing's cost, as the last frames measured it (_tick)
        self._played_from = (self._last_tick, readings.figure(self.scene.time)["value"])  # the lag note
        self._timer.start()
        self.refresh()

    def pause(self):
        self._timer.stop()
        self.refresh()

    def toggle_play(self):
        self.pause() if self.playing else self.play()

    def set_speed(self, speed):
        """Simulated seconds per second of play; None for as fast as it can."""
        self.speed = speed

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

    def _advance(self, steps, budget=None):
        """Take up to `steps` steps (any number if None), and stop early once `budget` seconds of
        wall time have passed (each step is whole; the first always runs); True if the stop was
        reached. self.steps_taken counts the steps taken."""
        self.last_error_at_step = False
        self.steps_taken = 0
        started = time.perf_counter()
        while steps is None or self.steps_taken < steps:
            if budget is not None and self.steps_taken and time.perf_counter() - started >= budget:
                break
            try:
                self.scene.step()
            except ValidationError as failure:
                self.last_error_at_step = True
                self.pause()
                self._fail(f"Validation failed: {failure}", failure)
                return False
            self.steps_taken += 1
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

    def _stepping_budget(self):
        """The wall time a frame spends stepping: what is left of its FRAME_S after the readings
        and the drawing its last frames cost, never less than LEAST_STEPPING and never more than
        FRAME_BUDGET. A scene that costs more than the frame to show lags the speed asked
        (the status bar says by how much) and keeps every frame the same length."""
        return min(FRAME_BUDGET, max(LEAST_STEPPING, FRAME_S - 1.2 * self._refresh_s))

    def _tick(self):
        now = time.monotonic()
        elapsed, self._last_tick = now - self._last_tick, now
        dt = abs(readings.figure(self.scene.step_size)["value"])  # a step run backward is as long
        due = time.perf_counter() - self._drawn_at >= DRAWING_SHARE * self._refresh_s
        budget = self._stepping_budget() if due else FRAME_S * 0.9  # no drawing this frame: all stepping
        if self.speed is None:  # as fast as it can: steps until the budget is spent
            self._advance(None, budget)
            if self.playing:
                self._lag_note(False)
        elif dt * SLOWEST_STEPS > self.speed:  # a step longer than the speed shows: one a frame
            self._advance(1, budget)
            self._debt = 0.0
            if self.playing:
                self._lag_note(False)
        else:
            self._debt += self.speed * elapsed
            steps = int(self._debt / dt)  # the steps the speed asks for, the debt carried
            if steps:
                self._advance(steps, budget)
                self._debt -= self.steps_taken * dt  # each step taken pays its own dt
            if self.playing:
                self._lag_note(self._debt >= dt)  # a whole step still owed: the budget cut the frame
        if not self.playing:  # the stop or a failure ended the run in this frame: pause drew it
            return
        if not due:
            return  # a scene that is slow to read is shown now and then; the run goes on between
        began = time.perf_counter()
        self.refresh()
        follow(self.scene_view())  # a view the person set by hand eases to keep the bodies in
        self.scene_view().repaint()  # drawn now, so the cost measured is the drawing's too
        self._drawn_at = time.perf_counter()
        spent = self._drawn_at - began
        self._refresh_s = spent if not self._refresh_s else 0.7 * self._refresh_s + 0.3 * spent

    def _lag_note(self, lagging):
        """The status bar says how fast the run goes against the speed set, while it lags."""
        bar = self.statusBar()
        if not lagging:
            if getattr(self, "_lagging", False):
                bar.clearMessage()
            self._lagging = False
            return
        began, sim_began = self._played_from
        real = max(time.monotonic() - began, 1e-9)
        ratio = (readings.figure(self.scene.time)["value"] - sim_began) / real / self.speed
        self._lagging = True
        bar.showMessage(f"running at {ratio:.3g}\u00d7 of the speed set")
