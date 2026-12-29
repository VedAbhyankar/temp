"""Prescribed paths in the Scene: a body moved along r(t) in closed form, read at the scene's clock.

A prescribed path (physics/kinematics/curvilinear.py) has no integrator: the scene evaluates
r, v and a at its own time, and the readings split a along the tangent and the normal, and
about the path's pole (A1.25). rows() gives each path as plain data for the sandbox, with its
trace sampled once over the run.

Derivation: docs/notes/tier_notes/tier1.md, "Curvilinear motion".
"""

import math

from mathematics.core.quantity import IndeterminateError, Quantity, SECOND
from physics.kinematics import curvilinear, guides
from mathematics.geometry.vector import AxisCountError, Vector

PALETTE = ("#c0392b", "#7d3c98", "#1f618d", "#117a65", "#b9770e")
TRACE_SAMPLES = 160  # places sampled along a path, for drawing it
TRACE_SAG = 1e-3  # the most a drawn chord may stand off the path, as a part of the trace's extent
TRACE_DEPTH = 6  # halvings of one interval at most: 64 chords where a uniform sample had one
SHORTEST_HORIZON = 1.0  # s: the trace of a path in a scene with no stopping time


class PrescribedPath:
    """A path in the scene: its name, the engine's Path, its pole and its colour."""

    __slots__ = ("name", "path", "pole", "color", "still", "_trace", "_state")

    def __init__(self, name, path, pole, color, still=False):
        self.name, self.path, self.pole, self.color = name, path, pole, color
        self.still = still  # a guide curve (`curve`): drawn as a fixed line, with no rider
        self._trace = None  # (horizon, [[x, y(, z)], ...])
        self._state = None  # (the moment's value and ends, the path's state there): the last state read

    def state(self, t):
        """The path's state at moment t, the last one read kept: a state is a function of the moment alone, and the
        readings of one moment (the split, the handedness) each ask for it."""
        key = (t.value, t.lower, t.upper)
        if self._state is None or self._state[0] != key:
            self._state = (key, self.path.state(t))
        return self._state[1]


def _to_axes(vector, axes, what):
    """A1.14, for a path: the vector of `axes` axes. From space to a plane a z of exactly zero is required,
    and set aside; from a plane to space a z of exactly zero is added. Refused otherwise, naming `what`."""
    if vector.axes == axes:
        return vector
    if axes == 3:
        return Vector(*vector.components, Quantity(0.0, vector.dimension))
    z = vector.components[2]
    if z.value != 0.0 or z.radius != 0.0:
        raise ValueError(f"{what} has z = {z}: in a plane every body lies and moves in z = 0 (A1.14)")
    return Vector(*vector.components[:2])


def _path_in_axes(name, prescribed, axes, horizon):
    """A1.14, re-opened (Stop 1): the path read in `axes` axes. From space to a plane, each of its place,
    velocity and acceleration must have a z of exactly zero. The change is refused when the start or the
    horizon has a z; a read at any other moment that finds a z is refused by the new path itself."""
    old = prescribed.path
    what = f"the path {name!r}"
    for t in (0.0 * SECOND, Quantity(horizon, SECOND)):
        state = old.state(t)
        for role, vector in (("place", state.r), ("velocity", state.v), ("acceleration", state.a)):
            _to_axes(vector, axes, f"{what}'s {role} at {t}")
    path = curvilinear.Path(
        old.kind,
        old.parts,
        lambda t: _to_axes(old.state(t).r, axes, f"{what}'s place at {t}"),
        lambda t: _to_axes(old.state(t).v, axes, f"{what}'s velocity at {t}"),
        lambda t: _to_axes(old.state(t).a, axes, f"{what}'s acceleration at {t}"),
        lambda order, t0, t1: old.bound(order, t0, t1),
    )
    return PrescribedPath(name, path, _to_axes(prescribed.pole, axes, f"{what}'s pole"), prescribed.color, prescribed.still)


class PrescribedMixin:
    """The Scene's calls for prescribed paths (A1.25)."""

    def _paths_in_axes(self, axes):
        """The scene's paths made of `axes` axes (A1.14, A1.25), as a new registry: refused, naming the
        path, when a path lies out of a plane (a z not exactly zero), or when a line holds a path."""
        paths = self._prescribed_paths()
        if not paths:
            return {}
        if axes == 1:
            raise ValueError("a prescribed path needs a scene of two or three axes (A1.25)")
        horizon = self.path_horizon()
        return {name: _path_in_axes(name, prescribed, axes, horizon) for name, prescribed in paths.items()}

    def _prescribed_paths(self):
        if not hasattr(self, "_prescribed"):
            self._prescribed = {}
        return self._prescribed

    def add_curve(self, name, path, pole=None, color=None):
        """A still guide curve: the engine Path `path` drawn as a fixed line, with no rider on it (A1.25). It is
        a path of the scene, so its closed form, trace and readings are the path's; the view draws the line alone."""
        entry = self.add_path(name, path, pole, color)
        entry.still = True
        return entry

    def add_path(self, name, path, pole=None, color=None):
        """A body moved along `path`, an engine Path, read at the scene's clock (A1.25).

        pole: the place its polar split is taken about, the origin when None.
        """
        if self.axes == 1:  # A1.25: a path is a curve in a plane or in space
            raise ValueError("a prescribed path needs a scene of two or three axes (A1.25)")
        if not isinstance(path, curvilinear.Path):
            raise TypeError(f"a prescribed path is an engine Path, not {path!r}")
        paths = self._prescribed_paths()
        if name in paths:
            raise ValueError(f"a path named {name!r} exists")
        start = path.position(0.0 * SECOND)
        if start.axes != self.axes:  # A1.25, A1.2: the scene's number of axes
            raise AxisCountError(f"the path has {start.axes} axes; the scene has {self.axes}")
        if pole is None:
            pole = start * 0.0
        if not isinstance(pole, Vector) or pole.axes != self.axes:
            raise AxisCountError(f"a pole is a place of {self.axes} axes, not {pole!r}")
        color = color or PALETTE[len(paths) % len(PALETTE)]
        paths[name] = PrescribedPath(name, path, pole, color)
        return paths[name]

    def remove_path(self, name):
        del self._prescribed_paths()[name]

    def prescribed_paths(self):
        """The scene's prescribed paths, by name."""
        return dict(self._prescribed_paths())

    def path_state(self, name, t=None):
        """The path's r, v and a at the scene's time, or at `t` (A1.25)."""
        return self._prescribed_paths()[name].state(self.time if t is None else t)

    def path_marks(self, name, interval, limit=2000):
        """The path's places at 0, `interval`, 2 `interval`, ... up to the scene's time now (plain numbers per
        axis, in metres), for the strobe: a rider on a prescribed path leaves no trace of steps (A1.25)."""
        now = self.time.value
        count = min(int(now / interval + 1e-9) + 1, limit)
        return [[c.value for c in self.path_state(name, Quantity(k * interval, SECOND)).r] for k in range(count)]

    def path_horizon(self):
        """The time a path's trace runs to: the scene's stopping time, or the time now."""
        stop = getattr(self, "_stop", None)
        if isinstance(stop, Quantity):
            return stop.value
        return max(self.time.value, SHORTEST_HORIZON)


def _figure(value, figure):
    return None if value is None else figure(value)


def trace(scene, entry):
    """The path's places at TRACE_SAMPLES moments from 0 to the horizon, as plain numbers. A still guide curve has
    no rate and no clock: its horizon is the span of its own definition, the whole curve at once."""
    horizon = guides.span(entry.path) if entry.still else scene.path_horizon()
    if entry._trace is None or entry._trace[0] != horizon:
        def place(t):
            return [c.value for c in entry.path.position(Quantity(t, SECOND))]

        times = [horizon * k / TRACE_SAMPLES for k in range(TRACE_SAMPLES + 1)]
        places = [place(t) for t in times]
        extent = max((max(p[i] for p in places) - min(p[i] for p in places)) for i in range(len(places[0])))
        tolerance = TRACE_SAG * extent  # a fast turn (a wheel spun up) is sampled finer, so its trace stays a curve
        fine = [places[0]]
        for k in range(TRACE_SAMPLES):
            fine.extend(_refined(place, times[k], places[k], times[k + 1], places[k + 1], tolerance, TRACE_DEPTH))
        entry._trace = (horizon, fine)
    return entry._trace[1]


def _refined(place, t0, p0, t1, p1, tolerance, depth):
    """The places after p0 up to p1 inclusive: the interval halved while its midpoint stands more than
    `tolerance` off the chord from p0 to p1, at most `depth` times."""
    tm = 0.5 * (t0 + t1)
    pm = place(tm)
    off = math.sqrt(sum((m - 0.5 * (a + b)) ** 2 for m, a, b in zip(pm, p0, p1)))
    if depth <= 0 or off <= tolerance:
        return [p1]
    return _refined(place, t0, p0, tm, pm, tolerance, depth - 1) + _refined(place, tm, pm, t1, p1, tolerance, depth - 1)


def split_row(state, pole, figure, norm=None):
    """The intrinsic and polar splits of one state, as plain data; a refusal as its reason. norm: the scene's
    norm, which reads the speed (A1.26); Euclid's when None."""
    row = {"r": figure(state.r), "v": figure(state.v), "a": figure(state.a), "refused": None}
    try:
        split = curvilinear.intrinsic(state, norm)  # A1.21, A1.22, A1.26
    except IndeterminateError as refusal:
        row["refused"] = str(refusal)
        split = None
    names = ("speed", "tangent", "tangential", "normal", "along", "across", "curvature",
             "signed", "unit_normal", "radius", "centre")  # fmt: skip
    for name in names:
        row[name] = None if split is None else _figure(getattr(split, name), figure)
    row["polar"] = None
    if state.r.axes == 2:
        try:
            parts = curvilinear.polar_split(state, pole)  # A1.23
        except IndeterminateError:
            parts = None
        if parts is not None:
            row["polar"] = {name: figure(getattr(parts, name)) for name in curvilinear.Polar.__slots__}
    return row


def rows(scene, figure, t=None, with_trace=True):
    """Each prescribed path now, or at the moment `t` (a time quantity): its name, colour, kind, pole, trace and
    splits (A1.25). with_trace False leaves the trace out (it is the same for every moment of one horizon)."""
    found = []
    for name, entry in scene.prescribed_paths().items():
        state = scene.path_state(name, t)
        row = {"name": name, "color": entry.color, "kind": entry.path.kind,
               "pole": figure(entry.pole), "time": figure(state.t), "still": entry.still}  # fmt: skip
        if with_trace:
            row["trace"] = trace(scene, entry)
        found.append(row | split_row(state, entry.pole, figure, scene.norm))
    return found
