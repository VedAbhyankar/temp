"""Prescribed paths in the Scene: a body moved along r(t) in closed form, read at the scene's clock.

A prescribed path (engine/tier1_vectors/curvilinear.py) has no integrator: the scene evaluates
r, v and a at its own time, and the readings split a along the tangent and the normal, and
about the path's pole (A1.25). rows() gives each path as plain data for the sandbox, with its
trace sampled once over the run.

Derivation: docs/tier_notes/tier1.md, "Curvilinear motion".
"""

from engine.tier0_kinematics_scalar.quantity import IndeterminateError, Quantity, SECOND
from engine.tier1_vectors import curvilinear
from engine.tier1_vectors.vector import AxisCountError, Vector

PALETTE = ("#c0392b", "#7d3c98", "#1f618d", "#117a65", "#b9770e")
TRACE_SAMPLES = 160  # places sampled along a path, for drawing it
SHORTEST_HORIZON = 1.0  # s: the trace of a path in a scene with no stopping time


class PrescribedPath:
    """A path in the scene: its name, the engine's Path, its pole and its colour."""

    __slots__ = ("name", "path", "pole", "color", "_trace")

    def __init__(self, name, path, pole, color):
        self.name, self.path, self.pole, self.color = name, path, pole, color
        self._trace = None  # (horizon, [[x, y(, z)], ...])


class PrescribedMixin:
    """The Scene's calls for prescribed paths (A1.25)."""

    def _prescribed_paths(self):
        if not hasattr(self, "_prescribed"):
            self._prescribed = {}
        return self._prescribed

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
        return self._prescribed_paths()[name].path.state(self.time if t is None else t)

    def path_horizon(self):
        """The time a path's trace runs to: the scene's stopping time, or the time now."""
        stop = getattr(self, "_stop", None)
        if isinstance(stop, Quantity):
            return stop.value
        return max(self.time.value, SHORTEST_HORIZON)


def _figure(value, figure):
    return None if value is None else figure(value)


def trace(scene, entry):
    """The path's places at TRACE_SAMPLES moments from 0 to the horizon, as plain numbers."""
    horizon = scene.path_horizon()
    if entry._trace is None or entry._trace[0] != horizon:
        places = []
        for k in range(TRACE_SAMPLES + 1):
            t = Quantity(horizon * k / TRACE_SAMPLES, SECOND)
            places.append([c.value for c in entry.path.position(t)])
        entry._trace = (horizon, places)
    return entry._trace[1]


def split_row(state, pole, figure):
    """The intrinsic and polar splits of one state, as plain data; a refusal as its reason."""
    row = {"r": figure(state.r), "v": figure(state.v), "a": figure(state.a), "refused": None}
    try:
        split = curvilinear.intrinsic(state)  # A1.21, A1.22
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


def rows(scene, figure):
    """Each prescribed path now: its name, colour, kind, pole, trace and splits (A1.25)."""
    found = []
    for name, entry in scene.prescribed_paths().items():
        state = scene.path_state(name)
        found.append(
            {"name": name, "color": entry.color, "kind": entry.path.kind,
             "pole": figure(entry.pole), "time": figure(state.t),
             "trace": trace(scene, entry)}  # fmt: skip
            | split_row(state, entry.pole, figure)
        )
    return found
