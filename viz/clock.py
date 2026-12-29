"""The sandbox's clock: play and pause on a timer, one step, reset, and run to the stop.

Play takes the steps each frame the speed asks for, and no more than FRAME_BUDGET seconds of
stepping in a frame (performance.md, hot spot 1): a frame whose steps are cut short leaves the
rest owed, the run lags the speed asked, and the status bar says by how much. No step is skipped
or merged. Run to stop takes steps in chunks, keeping the window alive. A
step that breaks an error bound raises ValidationError in the scene: play stops and the failure
is reported. A watched law broken at a step pauses the run there (A5.22).

Recorded play (viz.recorded_play): where the engine cannot be stepped as fast as the speed asks (the cost of a
step, measured as the run plays, times the steps a second the speed needs, takes more than RECORDED_SHARE of the
time, or one frame's readings and drawing take over two frames), and the scene's preview run is the live scene's own future, Play moves a playhead at the speed set and draws
the bodies from the preview's recorded states, interpolated between two of them for display only. The live scene is
then behind the playhead: it is stepped up to it, in slices that keep the window alive, when the run pauses, and
at once, before anything else, when a step, a reset, an edit or a reading of a panel needs it (`_finish_catch_up`).
The status bar says while the playhead is ahead of the live scene. A scene of prescribed paths is played the same
way: the recording holds the simulation's reading of each path, and of the handedness, at sampled moments of the run
(readings.prescribed_samples), and a frame shows the sample at or before the playhead.
"""

import math
import time

from PySide6.QtWidgets import QApplication

from simulation.observables import readings
from simulation.scene import ValidationError
from viz.follow import follow
from viz.chrome.formatting import figure_text, number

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
RECORDED_SHARE = 0.55  # the share of the time the stepping may take before Play shows the recorded run instead
RECORDED_READ = 0.010  # s: a scene that takes this long to read once is played from the recorded run from the first frame
RECORDED_REFRESH = 0.025  # s: a refresh (the scene read and drawn) dearer than this is shown from the recorded run too
LAG_TO_RECORDED = 0.25  # s of the speed owed (simulated time behind, over the speed) at which Play turns to the recording
MOST_ELAPSED = 0.1  # s: a frame after a stall moves the playhead by no more than this
CATCH_UP_SLICE = 0.012  # s: the stepping one slice of the live scene's catching up does before the window is served
RECORDED_NOTE = "playing the recorded run; the live scene follows"
CATCHING_NOTE = "the live scene is catching up to the playhead"
EDIT_WAIT = 0.25  # s: the longest an edit waits for the live scene to catch up to the playhead (_ready_for_edit)
FASTEST_RECORDED = 1000.0  # simulated s a second: "fastest" plays a recorded run at this, above every speed listed


PLAY_WALL_S = 10.0  # s: the wall time a run to its stop plays in at the speed a scene opens with
PLAY_WALL_RANGE = (5.0, 20.0)  # s: a run this long plays at 1x


def paced_speed(horizon):
    """The speed (1, 2 or 5 times a power of ten) at which a run of `horizon` simulated seconds plays in about
    PLAY_WALL_S seconds: within a factor 1.6 of it, so between 6 and 16 s; 1 where 1x already plays it in
    PLAY_WALL_RANGE, or for no horizon."""
    if horizon <= 0.0 or not math.isfinite(horizon) or PLAY_WALL_RANGE[0] <= horizon <= PLAY_WALL_RANGE[1]:
        return 1.0
    wanted = horizon / PLAY_WALL_S
    power = math.floor(math.log10(wanted))
    mantissa = wanted / 10.0**power
    nice = min((1.0, 2.0, 5.0, 10.0), key=lambda m: abs(math.log(mantissa / m)))
    return float(f"{nice * 10.0**power:.3g}")


class Clock:
    """The window's run controls; the play timer is the window's `_timer`."""

    _playhead = None  # s: where recorded play has got to; None while the live scene is what is shown
    _catching = False  # the live scene is being stepped up to the playhead, slice by slice
    _base = None  # the live scene's snapshot when recorded play began: what a recorded frame is drawn on
    _base_watches = ()
    _step_cost = 0.0  # s: what one step of the live scene costs, as the last frames measured it
    _held_calculators = None  # {view: show_calculator} while the views draw a recorded run (it has no calculator)

    @property
    def playing(self):
        return self._timer.isActive()

    def shown_time(self):
        """The moment of the run as shown, s: the playhead while it is ahead of the live scene, else the scene's."""
        if self._playhead is not None:
            return self._playhead
        return readings.figure(self.scene.time)["value"]

    def play(self):
        resume = self._playhead is not None and self._recorded_ok()  # a recorded run paused goes on from the playhead
        if self._playhead is not None and not resume:
            self._finish_catch_up()
        if resume:
            self._catch_timer.stop()
            self._catching = False
        self._debt, self._last_tick = 0.0, time.monotonic()
        self._refresh_s, self._drawn_at = 0.0, 0.0  # the drawing's cost, as the last frames measured it (_tick)
        self._played_from = (self._last_tick, self.shown_time())  # the lag note
        self._timer.start()
        self.refresh()
        record = self.preview_record
        if self._playhead is None and record is not None and not self._step_cost and self._recorded_ok():
            self._advance(1)  # what a step costs is known at the click, so the first frame need not find it out
        if self._playhead is None and record is not None and (record.read_s > RECORDED_READ or self._step_cost) and self._wants_recorded():
            self._enter_recorded()  # a scene that is dear to read plays from the recording from the click on
            self._draw_recorded()  # its first frame is drawn here, at the click, where the first drawing's cost is not a hitch

    def pause(self):
        self._timer.stop()
        if self._playhead is not None:  # recorded play: the live scene is stepped up to the playhead
            if not self._catching:
                self._begin_catch_up()
            return
        self.refresh()

    def refresh(self):
        """Everything read back from the scene; while the playhead is ahead of it, a frame of the recorded run
        while playing, and the live scene brought up to the playhead first when not."""
        if self._playhead is not None:
            if self.playing or self._catching:  # a click while the live scene catches up redraws the recorded frame:
                self._draw_recorded()  # it never waits on the catching up, which ends with a full refresh
                return
            self._finish_catch_up()
        self._report_refusals()
        super().refresh()

    def _report_refusals(self):
        """A0.11: a refusal the scene met while stepping is shown in the window as the others are."""
        for _watch, reason in self.scene.take_refusals():
            self._fail(f"The calculator refused a watch: {reason}", reason)
            self._refusal_note = self.last_error

    def toggle_play(self):
        self.pause() if self.playing else self.play()

    def set_speed(self, speed):
        """Simulated seconds per second of play; None for as fast as it can. A speed set by hand stays for the
        scene shown."""
        self.speed = speed
        self._speed_by_hand = True

    def choose_speed(self, known=True):
        """The speed a scene opens with: the run to its stop (the horizon, from the preview) plays in about
        PLAY_WALL_S seconds, at 1, 2 or 5 times a power of ten, whether the run lasts nanoseconds or years; 1x where
        it lasts PLAY_WALL_RANGE already, or has no stop, or while the run's length is not `known` (the speed fitted
        to the scene before is not kept). A speed set by hand is kept."""
        if getattr(self, "_speed_by_hand", False):
            return
        horizon = abs(self.horizon) if known and self.scene.stop is not None and self.horizon else 0.0
        self.speed = paced_speed(horizon)
        self.time_bar.show_speed(self.speed)

    def step_once(self):
        self._finish_catch_up()
        self._advance(1)
        self.refresh()

    def reset(self):
        self._drop_playhead()  # a reset is the start of the run: nothing is owed
        self.pause()
        self._warned = {key for key in self._warned if key[1] != "run"}  # a new run warns anew
        self._refusal_note = ""
        self._attempt("Reset", self.scene.reset)

    def run_to_stop(self):
        """Step until the scene's stop, in chunks, keeping the window alive."""
        if self.scene.stop is None:
            self._fail("Choose a stop first: a time, or a watch to wait for.")
            return False
        self.pause()
        self._finish_catch_up()
        if self.scene.stopped:  # at the stop already (a recorded run played to its end): a step would pass it
            self.refresh()
            return True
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
        try:
            return self._take_steps(steps, budget, started)
        finally:
            if self.steps_taken:  # what a step costs, as this frame found it: whether Play can keep pace
                cost = (time.perf_counter() - started) / self.steps_taken
                self._step_cost = cost if not self._step_cost else 0.7 * self._step_cost + 0.3 * cost

    def _take_steps(self, steps, budget, started):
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
            except Exception as failure:  # noqa: BLE001 - a step that raises stops the run and displays the error
                self.last_error_at_step = True
                self.pause()
                self.program_failed(failure, f"it ran, at t = {figure_text(readings.figure(self.scene.time))}")
                return False
            self.steps_taken += 1
            if self.law_checks and self._watched_law_broken():  # A5.22: stop at that step
                self.pause()
                return False
            if self.scene.stopped:
                self.pause()
                self._say(
                    f"Stopped {readings.stop_label(self.scene)}; the clock reads "
                    f"{figure_text(readings.figure(self.scene.time), 8, terse=True)}{self._register_text()}."
                )
                self._report_refusals()
                if getattr(self, "_refusal_note", ""):  # the refusal met on the way stays on the bar at the stop
                    self._fail(f"{self.last_message} {self._refusal_note}")
                return True
        return False

    def _register_text(self):
        """The time a clock register gives and its lag behind the clock (A0.46), or nothing
        where the scene keeps no register or stops between its ticks."""
        if getattr(self.scene, "clock_register", lambda: None)() is None:
            return ""
        try:
            held, lag = self.scene.register_time(), self.scene.register_lag()
        except ValueError:  # A0.46: the register counts whole ticks only
            return ""
        return (f"; the register reads {figure_text(readings.figure(held), 10)}, "
                f"{figure_text(readings.figure(lag), 4)} behind")

    def _stepping_budget(self):
        """The wall time a frame spends stepping: what is left of its FRAME_S after the readings
        and the drawing its last frames cost, between LEAST_STEPPING and FRAME_BUDGET. A scene that costs more than the frame to show lags the speed asked
        (the status bar says by how much) and keeps every frame the same length."""
        return min(FRAME_BUDGET, max(LEAST_STEPPING, FRAME_S - 1.2 * self._refresh_s))

    def _tick(self):
        now = time.monotonic()
        elapsed, self._last_tick = now - self._last_tick, now
        if self._playhead is None and self._wants_recorded():
            self._enter_recorded()
        if self._playhead is not None:
            self._recorded_tick(elapsed)
            return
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
            if self.playing and self._debt > LAG_TO_RECORDED * self.speed and self._recorded_ok():
                self._enter_recorded()  # the stepping and the drawing together fall behind the speed: the recording plays
                self._debt = 0.0
                self._draw_recorded()
                return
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

    # --- recorded play ----------------------------------------------------------------------------------

    def _recordable_view(self):
        """Whether the view shown is one a recorded run is drawn in: the line, the plane or space, drawn from the
        scene's own frame, with no systems beside it; prescribed paths only where the recording holds the
        simulation's reading of them (Recording.samples)."""
        if self.scene_view() not in (self.track, self.plane, self.solid):
            return False
        scene = self.scene
        if not 1 <= scene.axes <= 3 or self.framed() or self.stack_mode:
            return False
        if scene.systems() or scene.lagrangian_systems() or not scene.objects():
            return False
        return not scene.prescribed_paths() or self.preview_record.samples is not None

    def _recorded_ok(self):
        """Whether the preview run is the live scene's own future, and can be shown here."""
        record = self.preview_record
        if record is None or self.scene.stopped:
            return False
        if self._playhead is None and record.end <= self.shown_time():
            return False
        return record.follows(self.scene, self._edits) and self._recordable_view()

    def _wants_recorded(self):
        """Whether Play should show the recorded run now: the engine's step costs more than the speed leaves it, a
        refresh takes over two frames, or one reading of the scene (as measured with the recording) is most of one."""
        record = self.preview_record
        if record is None:
            return False
        if self.speed is None:  # as fast as it can: the recording is always faster than stepping the scene live
            return self._recorded_ok()
        dt = abs(readings.figure(self.scene.step_size)["value"])
        if dt <= 0.0:
            return False
        if record.read_s > RECORDED_READ:  # known before a single live frame
            return self._recorded_ok()
        if not self._step_cost:
            return False
        rate = self.speed / dt if dt * SLOWEST_STEPS <= self.speed else 1.0 / FRAME_S  # steps a second asked
        slow_to_read = self._refresh_s > RECORDED_REFRESH  # reading and drawing the scene takes over two frames
        return (rate * self._step_cost >= RECORDED_SHARE or slow_to_read) and self._recorded_ok()

    def _enter_recorded(self):
        """Start showing the recorded run from where the live scene is: the panels keep what Play's own refresh
        showed, and the frames after it are drawn from the recording on a reading of the scene taken here."""
        self._base = readings.snapshot(self.scene)
        self._base_watches = readings.watch_rows(self.scene)
        self._playhead = readings.figure(self.scene.time)["value"]
        self._held_calculators = {}
        for view in (self.track, self.plane, self.solid):  # a recorded run has no calculator beside it
            self._held_calculators[view] = view.show_calculator
            view.show_calculator = False
        self._lagging = False
        self.statusBar().showMessage(RECORDED_NOTE)

    def _recorded_tick(self, elapsed):
        record = self.preview_record
        if record is None:  # the run changed under us
            self._finish_catch_up()
            return
        speed = FASTEST_RECORDED if self.speed is None else self.speed
        self._playhead = min(record.end, self._playhead + speed * min(elapsed, MOST_ELAPSED))
        self._draw_recorded()
        if self._playhead >= record.end:
            self.pause()  # the end of the run: the live scene follows to its stop

    def _draw_recorded(self):
        """One frame of the recorded run at the playhead, in the view shown."""
        record, t = self.preview_record, self._playhead
        if record is None or self._base is None:
            return
        shown = record.display(self._base, t)
        view = self.scene_view()
        if view is self.track:
            extents = {body["id"]: record.extents(body["id"], t)[0] for body in shown["objects"]}
            strobe = self._recorded_strobe(record, t)
            view.show_state(shown, self._base_watches, strobe, self.selected, self.track_extents(extents))
        else:
            paths = {body["id"]: record.path(body["id"], t) for body in shown["objects"]}
            view.show_state(shown, self._base_watches, paths, {}, self._recorded_strobe(record, t),
                            self.selected, self.preview_extents)  # fmt: skip
        follow(view)
        view.repaint()
        self.time_bar.show_time(t)
        self.plot_strip.set_time(t)
        self.explainer.set_time(t, self.preset)
        bar = self.statusBar()
        if not bar.currentMessage():
            bar.showMessage(CATCHING_NOTE if self._catching else RECORDED_NOTE)

    def _recorded_strobe(self, record, t):
        if not self.strobe:
            return {}
        marks = record.strobe(self.strobe, t)
        if self.scene.axes == 1:
            return {each: [place[0] for place in places] for each, places in marks.items()}
        return marks

    def _steps_owed(self):
        """The steps the live scene lacks of the playhead."""
        record = self.preview_record
        if record is None or self._playhead is None:
            return 0
        first = self.scene.objects()[0].id
        return record.samples_to(self._playhead) - len(self.scene.trace(first).time)

    def _begin_catch_up(self):
        """Paused with the playhead ahead: the live scene is stepped up to it in slices, the window kept alive."""
        self._catching = True
        self._catch_total = max(1, self._steps_owed())
        self.statusBar().showMessage(f"{CATCHING_NOTE}: 0%")
        self._draw_recorded()
        self._catch_timer.start()

    def _catch_slice(self):
        if not self._catching or self._playhead is None or self._adopt_recorded_end():
            return
        owed = self._steps_owed()
        if owed > 0:
            self._advance(owed, CATCH_UP_SLICE)
        owed = self._steps_owed()
        if owed <= 0 or self.last_error_at_step or self.scene.stopped:
            self._catch_done()
            return
        done = 1.0 - owed / self._catch_total
        self.statusBar().showMessage(f"{CATCHING_NOTE}: {100.0 * done:.0f}%")
        self._catch_timer.start()

    def _finish_catch_up(self):
        """Step the live scene up to the playhead now, whatever it takes (the caller needs the engine's own
        state); a no-op when the live scene is what is shown."""
        if self._playhead is None:
            return
        if self._adopt_recorded_end():
            return
        self._catch_timer.stop()
        self._catching = True  # a stop or a failure on the way pauses without starting another catching up
        owed = self._steps_owed()
        if owed > 0:
            self._advance(owed)
        self._catch_done()

    def _ready_for_edit(self):
        """Before an edit: the live scene is brought up to the playhead, where that is quick (EDIT_WAIT) at once;
        where it would hold the window longer, the live scene is restored from the recording's snapshot nearest at
        or before the playhead and stepped the few steps left, so the edit is made at the playhead, which does not
        jump back. A recording with no snapshot to restore from (or none nearer than the live scene) is stepped."""
        if self._playhead is None or self._adopt_recorded_end():
            return
        owed = self._steps_owed()
        if self._step_cost and owed * self._step_cost > EDIT_WAIT:
            self._restore_near_playhead()
        self._finish_catch_up()

    def _restore_near_playhead(self):
        """The live scene becomes a copy of the recording's latest snapshot at or before the playhead, if that is
        ahead of the live scene (Recording.follows has shown the live trace is a prefix of the recording's)."""
        record = self.preview_record
        if record is None:
            return
        first = self.scene.objects()[0].id
        have = len(self.scene.trace(first).time)
        found = record.snapshot_before(record.samples_to(self._playhead))
        if found is None or found[0] <= have:
            return
        self._catch_timer.stop()
        self.scene = found[1]

    def _adopt_recorded_end(self):
        """With the playhead at the recorded run's end, the live scene becomes a copy of the recorded scene, which
        `Recording.follows` shows is this scene's own run carried to its stop, step for step: no step is taken
        again. True when it was adopted, with the stop said as a stop reached by stepping says it."""
        record = self.preview_record
        if record is None or self._playhead is None or self._playhead < record.end or record.scene is self.scene:
            return False
        if not record.scene.stopped or not record.follows(self.scene, getattr(self, "_edits", 0)):
            return False
        self._catch_timer.stop()
        self.scene = record.scene.copy()  # the record stays the record: a reset of the live scene leaves it whole
        self._say(f"Stopped {readings.stop_label(self.scene)}; the clock reads "
                  f"{figure_text(readings.figure(self.scene.time), 8, terse=True)}{self._register_text()}.")
        self._catch_done()
        return True

    def _catch_done(self):
        self._drop_playhead()
        self.refresh()

    def _drop_playhead(self):
        """Forget the recorded run's place: the live scene is the run, whatever it owed."""
        self._catch_timer.stop()
        self._catching = False
        bar = self.statusBar()
        if self._playhead is not None and bar.currentMessage().startswith((RECORDED_NOTE, CATCHING_NOTE)):
            bar.clearMessage()
        self._playhead, self._base = None, None
        for view, shown in (self._held_calculators or {}).items():
            view.show_calculator = shown
        self._held_calculators = None
