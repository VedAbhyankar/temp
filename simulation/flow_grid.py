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
from engine.tier13a_continuum import cavity, channel, cylinder, projection
from engine.tier13a_continuum.advection import CFL_TOLERANCE, courant_number

KINDS = ("taylor_green", "cavity", "channel", "cylinder")
CHANNEL_HEIGHT = 1.0  # m: the channel's width H (A13a.3.1)
CHANNEL_FORCE = 1.0  # m/s^2: the body force G per unit mass, the pressure drop G L per unit density (A13a.3.2)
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

    def __init__(self, name, flow, n, dt, reynolds, lid, initial, nx=None, projected=True,
                 tolerance=projection.PROJECTION_TOLERANCE):
        self.name, self.flow, self.n, self.dt = name, flow, n, dt
        self.tolerance = tolerance  # 1/s: the residual the projection's sweeps stop at (A13a.2.1)
        self.projected = projected  # the universe's A13a.2.1: the vortex's pressure projection on or off
        self.nx = n if nx is None else nx  # the channel's places along the flow (A13a.3.1); n across it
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
        if self.flow == "channel":
            return channel.max_divergence(state)
        if self.flow == "cylinder":
            return cylinder.max_divergence(state)
        return cavity.max_divergence(state)

    def drag_coefficient(self):
        """C_D = F / (1/2 U^2 D) per unit length for the cylinder, the planes one diameter upstream of its centre and 2.5
        diameters downstream, U the undisturbed channel's mean speed (A13a.5.2). Re is the one the flow was made with."""
        if self.flow != "cylinder":
            raise ValueError("only a cylinder flow has a drag (A13a.5.2)")
        s = self.state
        diameter = self.diameter
        ia = int(round((s.nx * s.h * 0.25 - diameter) / s.h))
        ib = int(round((s.nx * s.h * 0.25 + 2.5 * diameter) / s.h))
        speed = cylinder.undisturbed_mean_speed(s.g, s.height, s.nu)
        return cylinder.drag_coefficient(cylinder.drag(s, ia, ib), speed, diameter)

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
            self.state = projection.project(star, self.h, self.tolerance, projected=self.projected)  # A13a.2.1, as the universe has it
        elif self.flow == "channel":  # A13a.3.1: the inflow, the body force, the outflow's pressure, the projection
            new = channel.step(self.state, dt)
            self.rate = channel.rate(self.state, new, dt)
            self.steady = self.rate <= channel.STEADY_TOLERANCE  # A13a.3.1: the steady criterion
            self.state = new
        elif self.flow == "cylinder":  # A13a.5.1: the masked channel's step, the body's staircase and its pressure solve
            new = cylinder.step(self.state, dt)
            self.rate = cylinder.rate(self.state, new, dt)
            self.steady = self.rate <= cylinder.STEADY_TOLERANCE  # A13a.5.1: the steady criterion
            self.state = new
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
        if self.flow in ("channel", "cylinder"):  # A13a.3.1: nx by n cells, each velocity the mean of its two faces either side
            for i in range(self.nx):
                for j in range(n):
                    x, y = (i + 0.5) * h, (j + 0.5) * h
                    u = 0.5 * (s.u[i][j] + s.u[i + 1][j])
                    v = 0.5 * (s.v[i][j] + s.v[i][j + 1])
                    out.append((Quantity(x, METRE), Quantity(y, METRE), _vector(u, v)))
            return out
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

    def add_flow(self, name, kind="taylor_green", n=32, Re=None, lid=None, dt=None, nu=None, diameter=None,
                 tolerance=None):
        """A flow `name` of `n` places per side (A13a.2). kind "taylor_green" starts the periodic vortex, stepped
        by its self-advection and the pressure projection; kind "cavity" starts the walled cavity at rest, with
        Reynolds number `Re` and its top wall at `lid` (metres a second, one metre a second unless given). `dt`
        is the step in seconds: the default is half a place's spacing over the vortex's peak speed, or 0.9 times
        the explicit bound for the cavity (A13a.1.1, A13a.2.2)."""
        if kind not in KINDS:  # A13a.2: the two flows named here, no others
            raise ValueError(f"a flow of kind {sorted(KINDS)}, not {kind!r} (A13a.2)")
        if kind != "taylor_green" and not self.rule("A13a.2.1"):  # A13a.2.1: the bend reaches the periodic vortex alone
            raise ValueError("a universe without the pressure projection holds the periodic vortex alone: the walled "
                             "flows' pressure is their wall's (A13a.2.1, A13a.2.2)")
        if kind != "cavity" and self.rule("A13a.2.2") != cavity.POSITIVE:  # A13a.2.2: the sign bend reaches the cavity alone
            raise ValueError("a universe with a viscosity of either sign holds the cavity alone (A13a.2.2)")
        if not isinstance(n, int) or isinstance(n, bool):
            raise TypeError(f"a number of places per side must be an integer, not {n!r}")
        if kind == "taylor_green":
            return self._add_vortex(name, n, Re, lid, dt, tolerance)
        if tolerance is not None and kind != "taylor_green":  # A13a.2.1: the vortex's Gauss-Seidel residual alone
            raise ValueError("a residual tolerance sets the periodic vortex's projection alone (A13a.2.1)")
        if kind == "channel":
            return self._add_channel(name, n, Re, lid, dt, nu)
        if kind == "cylinder":
            return self._add_cylinder(name, n, Re, lid, dt, diameter)
        return self._add_cavity(name, n, Re, lid, dt)

    def _add_channel(self, name, n, Re, lid, dt, nu):
        """A channel of height H = 1 m, n places across and 2 n along, driven by G = 1 m/s^2 (A13a.3.1, A13a.3.2).
        Its viscosity nu is given in m^2/s; a Reynolds number or a lid does not apply to it."""
        if n < 2:  # A13a.3.1: at least two places each way
            raise ValueError(f"a channel of two or more places across, not {n} (A13a.3.1)")
        if Re is not None or lid is not None:
            raise ValueError("a channel is set by its viscosity nu (A13a.3.1); a Reynolds number or a lid does not apply")
        if not isinstance(nu, (int, float)) or isinstance(nu, bool) or not nu > 0.0:
            raise ValueError(f"a channel needs a viscosity nu above zero in m^2/s (A13a.3.2), not {nu!r}")
        nx = 2 * n
        h = CHANNEL_HEIGHT / n
        bound = h * h / (4.0 * nu)  # A13a.3.4: the explicit diffusion bound
        if dt is None:
            dt = Quantity(channel.stable_time_step(nx, n, nu, CHANNEL_FORCE, CHANNEL_HEIGHT), SECOND)
        dt = _check_positive(require(dt, SECOND, "a flow's time step"), "a flow's time step")
        if dt.upper > bound:  # A13a.3.4: refused above the diffusion bound
            raise ValueError(f"the channel's step is stable only up to h^2 / (4 nu) = {bound:.6g} s (A13a.3.4), "
                             f"not {dt.value:.6g} s")
        initial = channel.start(nx, n, nu, CHANNEL_FORCE, CHANNEL_HEIGHT)
        return self.add_system(FlowField(name, "channel", n, dt, None, None, initial, nx=nx))

    def _add_cylinder(self, name, n, Re, lid, dt, diameter):
        """A solid cylinder of the given diameter (metres; the channel is one metre high) in the channel of 13a.3, n places
        across and eight diameters along. Re = U D / nu with U the undisturbed channel's mean speed G H^2 / (12 nu), so the
        viscosity follows from Re (A13a.5.2, A13a.5.3). A lid does not apply."""
        if n < 4:  # A13a.5.1: enough places across the body to be a staircase
            raise ValueError(f"a cylinder needs four or more places across the channel, not {n} (A13a.5.1)")
        if Re is None or not Re > 0.0 or lid is not None:
            raise ValueError("a cylinder needs a Reynolds number above zero and no lid (A13a.5.2)")
        if diameter is None or not 0.0 < diameter < 1.0:
            raise ValueError(f"a cylinder needs a diameter between zero and the channel's height, not {diameter!r} (A13a.5.1)")
        h = CHANNEL_HEIGHT / n
        nu = CHANNEL_HEIGHT * math.sqrt(diameter / (12.0 * Re))  # Re = U D / nu with U = H^2 / (12 nu), G = 1 (A13a.5.2)
        nx = max(2, round(8.0 * diameter / h))
        if dt is None:
            dt = Quantity(channel.stable_time_step(nx, n, nu, CHANNEL_FORCE, CHANNEL_HEIGHT), SECOND)
        dt = _check_positive(require(dt, SECOND, "a flow's time step"), "a flow's time step")
        if dt.upper > h * h / (4.0 * nu):  # A13a.5.4: the explicit diffusion bound
            raise ValueError(f"the cylinder's step is stable only up to h^2 / (4 nu) = {h * h / (4.0 * nu):.6g} s (A13a.5.4)")
        initial = cylinder.start(nx, n, nu, CHANNEL_FORCE, CHANNEL_HEIGHT, diameter)
        flow = FlowField(name, "cylinder", n, dt, Re, None, initial, nx=nx)
        flow.diameter = diameter
        return self.add_system(flow)

    def _add_vortex(self, name, n, Re, lid, dt, tolerance=None):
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
        tolerance = projection.PROJECTION_TOLERANCE if tolerance is None else tolerance
        if not isinstance(tolerance, (int, float)) or isinstance(tolerance, bool) or not tolerance > 0.0:
            raise ValueError(f"a residual tolerance above zero in 1/s (A13a.2.1), not {tolerance!r}")
        initial = projection.taylor_green(n, h)
        return self.add_system(FlowField(name, "taylor_green", n, dt, None, None, initial,
                                         projected=self.rule("A13a.2.1"), tolerance=tolerance))  # A13a.2.1, as the universe has it

    def _add_cavity(self, name, n, Re, lid, dt):
        if n < 4:  # A13a.2.2: a cavity of four or more places per side
            raise ValueError(f"a cavity of four or more places per side, not {n} (A13a.2.2)")
        signs = self.rule("A13a.2.2")  # A13a.2.2, as the universe has it: Re above zero, or of either sign
        if not isinstance(Re, (int, float)) or isinstance(Re, bool):
            raise ValueError(f"a cavity needs a Reynolds number (A13a.2.2), not {Re!r}")
        cavity.checked_reynolds(Re, signs)  # A13a.2.2: above zero in ours; nonzero where the sign is bent
        lid = Quantity(1.0, METRE_PER_SECOND) if lid is None else require(lid, METRE_PER_SECOND, "a lid's speed")
        if lid.lower <= 0.0:  # A13a.2.2: the lid moves
            raise ValueError(f"a lid's speed above zero (A13a.2.2), not {lid!r}")
        h, nu = 1.0 / n, lid.value * 1.0 / Re  # m, m^2/s: Re = U L / nu with L = 1 m
        bound = 1.0 / (2.0 * lid.value / h + 4.0 * abs(nu) / (h * h))  # A13a.2.2: the explicit bound
        if dt is None:
            dt = Quantity(cavity.stable_time_step(n, lid.value, nu), SECOND)
        dt = _check_positive(require(dt, SECOND, "a flow's time step"), "a flow's time step")
        if dt.upper > bound:  # A13a.2.2: the predictor's explicit bound
            raise ValueError(
                f"the cavity's step is stable only up to 1 / (2 U / h + 4 nu / h^2) = {bound:.6g} s (A13a.2.2), "
                f"not {dt.value:.6g} s"
            )
        initial = cavity.start(n, Re, lid.value, 1.0, signs)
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
            "nx": flow.nx,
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

