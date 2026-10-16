"""A two-dimensional flow in the Scene: the engine's velocity field of Tier 13a.2 and 13a.2.2, on the scene's clock.

add_flow takes a kind:

"taylor_green": the periodic vortex u = sin x cos y, v = -cos x sin y on the box [0, 2 pi]^2 (A13a.2.1). Its step is
the engine's projection.project(projection.advect_self(...)): the self-advection of 13a.1 component by component, then
the pressure projection. The box is 2 pi metres on a side, the wavenumber 1 m^-1 and the speed 1 m/s at the peak; the
argument of the sine is taken as a number, the engine's convention for the vortex in its own units. The periodic
projection has no viscous term (A13a.2.1), so Re is refused for this kind, and so is a lid.

"cavity": the walled square of side one metre, its top wall moving at the lid speed (A13a.2.2). Re = U L / nu is
required. Its step is cavity.step: the predictor, the SOR pressure with the Neumann condition, the corrector. Its
step is refused above the explicit bound of the predictor, 1 / (2 U / h + 4 nu / h^2) (A13a.2.2).

A flow advances in whole ticks of its own step dt, as a dye grid does (A12.66); the flow stands at the last whole tick
at or before the scene's time, and reset returns it to rest or to its vortex (A12.67). Its readings give the velocity
at each place as a Vector of Quantities, the largest divergence after the step, and for the vortex the largest
divergence the upwind step left before the projection (A13a.2.1). The places are the cell centres of the grid; for
the cavity each velocity is the mean of the two faces either side of the centre.

The calls a preset and the sandbox make are FlowMixin's; the Scene inherits them.
"""

import math

from engine.tier0_kinematics_scalar.quantity import (
    DIMENSIONLESS,
    METRE,
    METRE_PER_SECOND,
    SECOND,
    UNIT_ROUNDOFF,
    Quantity,
    require,
)
from engine.tier1_vectors.vector import Vector2
from engine.tier13a_continuum import cavity, projection
from engine.tier13a_continuum.advection import CFL_TOLERANCE, courant_number

KINDS = ("taylor_green", "cavity")
TAYLOR_GREEN_BOX = 2.0 * math.pi  # m: the periodic box's side (A13a.2.1)
TAYLOR_GREEN_PEAK = 1.0  # m/s: the vortex's speed at its peak, max |sin x cos y| = 1
TAYLOR_GREEN_COURANT = 0.5  # the default step: a Courant number of one half at the peak (A13a.1.1)
PER_SECOND = DIMENSIONLESS / SECOND  # 1/s: a divergence
# Every figure a flow reads is computed in floats and is a labelled estimate (rigor_sweep.md,
# rule 1; docs/rigor/tier13a_audit.md, D1): the radius a velocity carries is its last rounding alone. Its error is the
# grid's, first order in h, near 0.02 m/s at the cavity's centreline minimum at N = 24 (the Richardson record of
# tests/test_tier13a_cavity.py), and the face-to-centre mean adds an O(h^2) interpolation error.
ESTIMATE = (
    "estimates computed in floats: the grid's first-order error, near 0.02 m/s at N = 24, exceeds the radius shown"
)


def _vector(u, v):
    """A velocity (u, v) as a Vector of Quantities, the radius one binary64 rounding each (A13a.2.1): the storage's
    rounding alone, so the value is a labelled estimate (ESTIMATE) of the flow's velocity."""
    return Vector2(*(Quantity(c, METRE_PER_SECOND, UNIT_ROUNDOFF * abs(c)) for c in (u, v)))


class FlowField:
    """A two-dimensional flow of n places per side, advanced in whole ticks of dt (A12.66)."""

    kind = "flow"

    def __init__(self, name, flow, n, dt, reynolds, lid, initial):
        self.name, self.flow, self.n, self.dt = name, flow, n, dt
        self.reynolds, self.lid = reynolds, lid  # the cavity's Re and lid speed in m/s; None for the vortex
        self.h = (TAYLOR_GREEN_BOX if flow == "taylor_green" else 1.0) / n  # m: the spacing of the places
        self.initial = initial
        self.reset()

    def begin(self, time):
        self.origin = time.value

    def reset(self):
        """The flow as it was made, from its first tick (A12.67)."""
        self.state = self.initial  # a VelocityField, or a CavityState; neither is changed by a step
        self.ticks = 0
        self.predicted = None  # the vortex: the largest divergence before the projection, 1/s
        self.divergence = self._divergence(self.state)  # 1/s, after the step
        self.rate = None  # the cavity: the largest rate of change of a face velocity, m/s^2
        self.steady = False

    def _divergence(self, state):
        if self.flow == "taylor_green":
            return projection.max_divergence(state, self.h)
        return cavity.max_divergence(state)

    def advance_to(self, time):
        """Every whole tick due by `time` (A12.66)."""
        due = math.floor((time.value - self.origin) / self.dt.value + 1e-9)
        while self.ticks < due:
            self._tick()

    def _tick(self):
        dt = self.dt.value
        if self.flow == "taylor_green":  # A13a.2.1: the self-advection, then the projection
            star = projection.advect_self(self.state, self.h, dt)
            self.predicted = projection.max_divergence(star, self.h)
            self.state = projection.project(star, self.h)
        else:  # A13a.2.2: the predictor, the Poisson solve and the corrector
            new = cavity.step(self.state, dt)
            self.rate = cavity.rate(self.state, new, dt)
            self.steady = self.rate <= cavity.STEADY_TOLERANCE  # A13a.2.2: the steady criterion
            self.state = new
        self.divergence = self._divergence(self.state)
        self.ticks += 1

    def time(self):
        """The flow's own clock: its whole ticks, in seconds."""
        return Quantity(self.ticks * self.dt.value, SECOND)

    def velocities(self):
        """(x, y, velocity) for each place, row by row (i, then j), in metres and metres a second."""
        n, h, s = self.n, self.h, self.state
        out = []
        for i in range(n):
            for j in range(n):
                if self.flow == "taylor_green":
                    x, y = i * h, j * h
                    velocity = projection.VelocityField(s.u, s.v, METRE_PER_SECOND).at(i, j)
                else:
                    x, y = (i + 0.5) * h, (j + 0.5) * h
                    u = 0.5 * (s.u[i][j] + s.u[i + 1][j])
                    v = 0.5 * (s.v[i][j] + s.v[i][j + 1])
                    velocity = _vector(u, v)
                out.append((Quantity(x, METRE), Quantity(y, METRE), velocity))
        return out


def _check_positive(value, role):
    if value.lower <= 0.0:
        raise ValueError(f"{role} must be a surely positive time, not {value!r}")
    return value


class FlowMixin:
    """The Scene's calls for two-dimensional flows."""

    def add_flow(self, name, kind="taylor_green", n=32, Re=None, lid=None, dt=None):
        """A flow `name` of `n` places per side (A13a.2). kind "taylor_green" starts the periodic vortex, stepped
        by its self-advection and the pressure projection; kind "cavity" starts the walled cavity at rest, with
        Reynolds number `Re` and its top wall at `lid` (metres a second, one metre a second unless given). `dt`
        is the step in seconds: the default is half a place's spacing over the vortex's peak speed, or 0.9 times
        the explicit bound for the cavity (A13a.1.1, A13a.2.2)."""
        if kind not in KINDS:  # A13a.2: the two flows named here, no others
            raise ValueError(f"a flow of kind {sorted(KINDS)}, not {kind!r} (A13a.2)")
        if not isinstance(n, int) or isinstance(n, bool):
            raise TypeError(f"a number of places per side must be an integer, not {n!r}")
        if kind == "taylor_green":
            return self._add_vortex(name, n, Re, lid, dt)
        return self._add_cavity(name, n, Re, lid, dt)

    def _add_vortex(self, name, n, Re, lid, dt):
        if n < 3:  # A13a.2.1: a periodic grid of three or more places per side
            raise ValueError(f"a periodic grid of three or more places per side, not {n} (A13a.2.1)")
        if Re is not None:  # A13a.2.1: the periodic projection has no viscous term
            raise ValueError("the periodic projection has no viscous term (A13a.2.1), so Re does not apply to the vortex")
        if lid is not None:
            raise ValueError("the periodic vortex has no lid (A13a.2.1)")
        h = TAYLOR_GREEN_BOX / n
        if dt is None:
            dt = Quantity(TAYLOR_GREEN_COURANT * h, SECOND)
        dt = _check_positive(require(dt, SECOND, "a flow's time step"), "a flow's time step")
        courant = courant_number(TAYLOR_GREEN_PEAK, dt.upper, h)  # A13a.1.1: |u| dt / h at most one
        if courant > 1.0 + CFL_TOLERANCE:
            raise ValueError(f"the upwind step is stable only for |u| dt / h <= 1 (A13a.1.1), not {courant:.6g}")
        initial = projection.taylor_green(n, h)
        return self.add_system(FlowField(name, "taylor_green", n, dt, None, None, initial))

    def _add_cavity(self, name, n, Re, lid, dt):
        if n < 4:  # A13a.2.2: a cavity of four or more places per side
            raise ValueError(f"a cavity of four or more places per side, not {n} (A13a.2.2)")
        if not isinstance(Re, (int, float)) or isinstance(Re, bool) or not Re > 0.0:
            raise ValueError(f"a cavity needs a Reynolds number above zero (A13a.2.2), not {Re!r}")
        lid = Quantity(1.0, METRE_PER_SECOND) if lid is None else require(lid, METRE_PER_SECOND, "a lid's speed")
        if lid.lower <= 0.0:  # A13a.2.2: the lid moves
            raise ValueError(f"a lid's speed above zero (A13a.2.2), not {lid!r}")
        h, nu = 1.0 / n, lid.value * 1.0 / Re  # m, m^2/s: Re = U L / nu with L = 1 m
        bound = 1.0 / (2.0 * lid.value / h + 4.0 * nu / (h * h))  # A13a.2.2: the explicit bound
        if dt is None:
            dt = Quantity(cavity.stable_time_step(n, lid.value, nu), SECOND)
        dt = _check_positive(require(dt, SECOND, "a flow's time step"), "a flow's time step")
        if dt.upper > bound:  # A13a.2.2: the predictor's explicit bound
            raise ValueError(
                f"the cavity's step is stable only up to 1 / (2 U / h + 4 nu / h^2) = {bound:.6g} s (A13a.2.2), "
                f"not {dt.value:.6g} s"
            )
        initial = cavity.start(n, Re, lid.value, 1.0)
        return self.add_system(FlowField(name, "cavity", n, dt, float(Re), lid.value, initial))

    def flow_names(self):
        """The names of the scene's flows, in the order added (A13a.2)."""
        return [s.name for s in self.systems() if s.kind == FlowField.kind]

    def flow_readings(self, name):
        """A flow now: its places and the velocity at each as a Vector of Quantities, its own time, the largest
        divergence after the step, the largest divergence before the projection (the vortex), and the cavity's
        steady rate and flag (A13a.2.1, A13a.2.2). Every figure is a labelled estimate ("estimate", ESTIMATE)."""
        flow = self._flow(name)
        places = flow.velocities()
        return {
            "name": name,
            "flow": flow.flow,
            "n": flow.n,
            "re": flow.reynolds,
            "lid": Quantity(flow.lid, METRE_PER_SECOND) if flow.lid is not None else None,
            "time": flow.time(),
            "h": Quantity(flow.h, METRE),
            "places": places,
            "max_divergence": Quantity(flow.divergence, PER_SECOND),
            "predicted_divergence": None if flow.predicted is None else Quantity(flow.predicted, PER_SECOND),
            "rate": None if flow.rate is None else Quantity(flow.rate, METRE_PER_SECOND / SECOND),
            "steady": flow.steady,
            "estimate": ESTIMATE,
        }

    def _flow(self, name):
        system = self.system(name)  # KeyError if the scene holds no system of this name
        if not isinstance(system, FlowField):
            raise ValueError(f"the system {name!r} is not a flow")
        return system

