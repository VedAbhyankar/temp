"""A run recorded by the simulation, played back by the window while the live scene cannot keep pace.

The sandbox's preview run (viz.comparisons) is the scene stepped to its stop in a thread of its own: every body's
recorded x, v and a at every step, from the engine itself. Where the live scene cannot be stepped as fast as the
speed asks (a step of 1e-4 s costs the engine about 0.3 ms, so one second of play is 3 s of stepping), Play shows
that run: the playhead moves at the speed set, and each frame draws the bodies where the recorded states put them.

What is read and what is drawn:
  - The place drawn between two recorded states is their linear interpolation, for display only. It differs from
    the engine's place by less than the motion of one step (the recorded states are one step apart), and the
    velocity, the acceleration and every error radius are the recorded sample's own; only the place is interpolated.
  - A reading in a panel comes from the live scene, which the window steps up to the playhead when the run
    pauses (viz.clock): until then the panels keep what they showed when Play began.
  - Nothing here computes physics: it indexes columns the simulation recorded.

The recording is used only while it is the live scene's own future: the live trace is a prefix of it, sample for
sample (`follows`), and no edit has been made since it was started (the window's edit count).
"""

import math
from bisect import bisect_left, bisect_right

MOST_POINTS = 1500  # the most points a drawn path has: the stride is fixed for the whole run, so a path only grows


def _same(first, second):
    """Whether two array('d') columns agree at their last sample, bit for bit."""
    return first[-1] == second[-1]


def _figure(old, values, radii):
    """A figure like readings.figure's, from recorded values and radii: a line's plain
    {value, radius, unit}, or a vector's components and magnitude."""
    if "components" not in old:
        return {**old, "value": values[0], "radius": radii[0]}
    return {
        **old,
        "components": [{"value": v, "radius": r} for v, r in zip(values, radii)],
        "magnitude": {**old["magnitude"], "value": math.hypot(*values), "radius": sum(radii)},
    }


class Recording:
    """A finished run of the scene, `scene`, indexed by time; `edits` is the window's edit count when it began."""

    def __init__(self, scene, edits, samples=None, read_s=0.0, snapshots=None):
        """`samples`: what the simulation read of the run's prescribed paths and handedness at moments of the run
        (readings.prescribed_samples), None where the scene has no prescribed path. `read_s`: what one reading of the
        scene cost, s, as measured where the run was made."""
        self.scene, self.edits, self.axes = scene, edits, scene.axes
        self.samples, self.read_s = samples, read_s
        self.snapshots = snapshots or []  # [(n steps, full copy of the scene after them), ...], n rising
        self._traces = {body.id: scene.trace(body.id) for body in scene.objects()}
        ends = [trace.time[-1] for trace in self._traces.values() if len(trace.time)]
        self.end = max(ends) if ends else 0.0
        self.step = scene.step_size.value
        self._grid, self._extents = {}, {}

    # --- is it the live scene's future? ---------------------------------------------------

    def follows(self, scene, edits):
        """Whether `scene`, as it stands, is this run so far: no edit since it began, the same bodies and step,
        and every body's recorded samples, as many as the scene has, the scene's own (the last one compared
        bit for bit)."""
        if edits != self.edits or scene.axes != self.axes or scene.step_size.value != self.step:
            return False
        if scene.step_size.value <= 0.0:  # a run backward is not indexed by time
            return False
        bodies = scene.objects()
        if [b.id for b in bodies] != list(self._traces):
            return False
        for body in bodies:
            live, mine = scene.trace(body.id), self._traces[body.id]
            n = len(live.time)
            if n == 0 or n > len(mine.time):
                return False
            if live.time[n - 1] != mine.time[n - 1]:
                return False
            for role in ("x", "v"):
                for axis in range(self.axes):
                    if live.column(role, axis)[n - 1] != mine.column(role, axis)[n - 1]:
                        return False
        return True

    def samples_to(self, t):
        """How many samples (of the first body) lie at or before time `t`: the live scene steps to there."""
        trace = next(iter(self._traces.values()))
        return bisect_right(trace.time, t + 1e-12)

    def snapshot_before(self, n):
        """(n steps, a copy of the scene after them) for the latest snapshot with at most `n` samples, or None.
        The copy is the caller's: restoring it and stepping the rest of the way is the run itself."""
        best = None
        for steps, scene in self.snapshots:
            if steps <= n:
                best = (steps, scene)
        return None if best is None else (best[0], best[1].copy())

    # --- a body at a time ----------------------------------------------------------------

    def _index(self, trace, t):
        return max(0, bisect_right(trace.time, t + 1e-12) - 1)

    def state(self, body_id, t):
        """(x, v, a, x radii, v radii, a radii), each a list by axis, of the body at time t: x interpolated
        between the two recorded states that hold t, the rest the earlier state's own."""
        trace = self._traces[body_id]
        i = self._index(trace, t)
        j = min(i + 1, len(trace.time) - 1)
        span = trace.time[j] - trace.time[i]
        f = min(1.0, max(0.0, (t - trace.time[i]) / span)) if span > 0.0 else 0.0
        axes = range(self.axes)
        x = [trace.column("x", k)[i] + f * (trace.column("x", k)[j] - trace.column("x", k)[i]) for k in axes]
        return (
            x,
            [trace.column("v", k)[i] for k in axes],
            [trace.column("a", k)[i] for k in axes],
            [trace.radii("x", k)[i] for k in axes],
            [trace.radii("v", k)[i] for k in axes],
            [trace.radii("a", k)[i] for k in axes],
        )

    def display(self, base, t):
        """`base`, a snapshot of the live scene, with every body drawn as the recording has it at time `t`:
        place, velocity and acceleration (and their ranges), and the clock at t. The calculator's places stay the
        base's: the views do not draw them while a recorded run plays (viz.clock)."""
        objects = []
        for body in base["objects"]:
            x, v, a, xr, vr, ar = self.state(body["id"], t)
            moved = dict(body)
            moved["x"], moved["v"], moved["a"] = (
                _figure(body["x"], x, xr),
                _figure(body["v"], v, vr),
                _figure(body["a"], a, ar),
            )
            objects.append(moved)
        shown = {**base, "objects": objects, "time": {**base["time"], "value": t, "radius": 0.0}}
        if self.samples is not None:
            shown["paths"], shown["handedness"] = self._paths(base, t)
        return shown

    def _paths(self, base, t):
        """The prescribed paths and the handedness reading as the simulation read them at the sampled moment at
        or before `t`: the rows of that moment, each with the base's trace (one horizon's trace is every moment's)."""
        times = self.samples["times"]
        k = max(0, bisect_right(times, t + 1e-12) - 1)
        traces = {row["name"]: row["trace"] for row in base["paths"]}
        rows = [{**row, "trace": traces[row["name"]]} if row["name"] in traces else row
                for row in self.samples["paths"][k]]
        return rows, self.samples["handedness"][k]

    def strobe(self, period, t):
        """Each body's places at every strobe moment up to t, as the live scene's strobe marks read them from its
        trace: a sample within half a step of the moment. {body id: [place, ...]}."""
        marks = {}
        for body_id, trace in self._traces.items():
            found, k = [], 0
            while k * period <= t + 1e-9 and len(found) < 2000:
                i = bisect_left(trace.time, k * period - 1e-9)
                if i < len(trace.time) and abs(trace.time[i] - k * period) <= self.step / 2:
                    found.append(tuple(trace.column("x", axis)[i] for axis in range(self.axes)))
                k += 1
            marks[body_id] = found
        return marks

    # --- what is drawn behind a body ------------------------------------------------------

    def path(self, body_id, t):
        """The body's path up to time t, [(x, y[, z]), ...], thinned by a stride fixed for the whole run (so the
        path only grows, which the views' trail cache relies on) and ending at the place drawn now."""
        trace = self._traces[body_id]
        if body_id not in self._grid:
            stride = max(1, math.ceil(len(trace.time) / MOST_POINTS))
            columns = [trace.column("x", k) for k in range(self.axes)]
            points = [tuple(c[i] for c in columns) for i in range(0, len(trace.time), stride)]
            self._grid[body_id] = (stride, points)
        stride, points = self._grid[body_id]
        i = self._index(trace, t)
        found = points[: i // stride + 1]
        here = tuple(self.state(body_id, t)[0])
        if found and found[-1] != here:
            found = [*found, here]
        return found

    def extents(self, body_id, t):
        """(lowest, highest) place of the body on each axis up to time t (a line's track fits its view to them)."""
        trace = self._traces[body_id]
        i = self._index(trace, t)
        done, low, high = self._extents.get(body_id, (-1, None, None))
        if i < done:
            done, low, high = -1, None, None
        if i > done:
            low = [None] * self.axes if low is None else low
            high = [None] * self.axes if high is None else high
            for k in range(self.axes):
                part = trace.column("x", k)[done + 1 : i + 1]
                lo, hi = min(part), max(part)
                low[k] = lo if low[k] is None else min(low[k], lo)
                high[k] = hi if high[k] is None else max(high[k], hi)
            self._extents[body_id] = (i, low, high)
        return list(zip(low, high))
