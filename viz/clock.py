"""The sandbox's clock: play and pause on a timer, one step, reset, and run to the stop.

Play takes as many steps each frame as the speed asks for, at most STEPS_PER_FRAME; faster
asked, the clock falls behind. Run to stop takes steps in chunks, keeping the window alive. A
step that breaks an error bound raises ValidationError in the scene: play stops and the failure
is reported. A watched law broken at a step pauses the run there (A5.22).
"""

import time

from PySide6.QtWidgets import QApplication

from simulation import readings
from simulation.scene import ValidationError
from viz.formatting import figure_text, number

FRAME_MS = 16  # the play timer's interval
STEPS_PER_FRAME = 4000  # the most steps one frame of play takes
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
