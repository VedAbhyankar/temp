"""The oscillator's closed form for a body held alone on one line (A9.25).

A body tied by springs and dashpots to fixed points that lie on one axis through it, moving
along that axis, every other force on it along that axis too, moves by m s'' = -K (s - s_eq)
- B s' + F_0 cos(Omega t + phi): K the springs' stiffnesses added, less the planet's
gradient 2 G M m / r^3 where its pull acts along the line; B the dashpots' and drag's
damping added; s_eq the place where the forces balance. Tier 9's closed forms give s(t)
exactly, in every regime. The planet's pull beyond its first two terms is declared as the
stretch's model error, grown each step by its largest size over the places the body
visits, as A5.28 grows a constant-acceleration stretch's.

Derivation: docs/tier_notes/tier9.md, "The oscillator's calculator".
"""

from engine.tier0_kinematics_scalar.quantity import (
    DIMENSIONLESS,
    METRE,
    METRE_PER_SECOND,
    METRE_PER_SECOND_SQUARED,
    Quantity,
    sqrt,
)
from engine.tier1_vectors.vector import Vector
from engine.tier9_oscillation import closed_form, linear
from engine.tier9_oscillation.spring import Spring
from engine.tier9_oscillation.units import PER_SECOND

ROUNDS = 60  # the fixed-point search for the balance in a planet's pull


def axis_vector(axes, axis):
    """The unit vector along one axis: 1 on it, exactly 0 on the others."""
    return Vector(*(Quantity(1.0 if i == axis else 0.0, DIMENSIONLESS) for i in range(axes)))


class Calculator:
    """One body's closed form over a stretch (A9.25): from t0 at s0 moving at w0 along the
    unit vector `along`, through `base` (its place with no part along the line), about the
    balance, with omega_0, gamma, the drive (f, Omega, phi) or None, and the model error
    (dx, dv) grown so far. `centre`, `planet` and `anchors` bound where its law holds."""

    __slots__ = ("t0", "s0", "w0", "along", "base", "balance", "omega0", "gamma", "drive",
                 "planet", "centre", "anchors", "model", "bound")  # fmt: skip

    def __init__(self, start, line, balance, omega0, gamma, drive, planet, centre, anchors):
        self.t0, self.s0, self.w0, self.along, self.base = *start, *line
        self.balance, self.omega0, self.gamma, self.drive = balance, omega0, gamma, drive
        self.planet, self.centre, self.anchors = planet, centre, anchors
        self.model = (Quantity(0.0, METRE), Quantity(0.0, METRE_PER_SECOND))
        self.bound = None  # the run's proven error along the line (A9.6)

    def line_state(self, t):
        """(s, w): the place along the line and the velocity along it at time t."""
        elapsed = t - self.t0
        u0, w0 = self.s0 - self.balance, self.w0
        if self.drive is None:
            u, w = closed_form.damped(u0, w0, self.omega0, self.gamma, elapsed)
        else:
            f, rate, phase = self.drive
            moment = rate * self.t0 + phase  # the drive's phase when the stretch began
            u, w = closed_form.driven(u0, w0, self.omega0, self.gamma, f, rate, moment, elapsed)
        dx, dv = self.model
        return (u + self.balance).widened_by(dx), w.widened_by(dv)

    def state(self, t):
        """(x, v) at time t, each a vector, widened by the model error (A9.25)."""
        s, w = self.line_state(t)
        return self.base + self.along * s, self.along * w

    def pull_beyond(self, scene, obj):
        """The planet's pull beyond its first two terms over the step just taken (A9.25):
        |g - g(c) - g'(c) (s - c)| <= 3 G M (s - c)^2 / r^4 at the nearest r the body reached;
        zero without a planet. A body that reaches the anchor of a spring with a rest length
        leaves the line's law, which holds on one side of it, and a ValueError is raised."""
        s = obj.particle.x.dot(self.along)
        for anchor in self.anchors:  # A9.25: Hooke's pull along the line flips at the anchor
            if s.lower <= anchor.upper and anchor.lower <= s.upper:
                raise ValueError(f"{obj.name} reached a spring's anchor, where its law turns")
        if self.planet is None:
            return Quantity(0.0, METRE_PER_SECOND_SQUARED)
        gm, radius = self.planet
        reach = Quantity(abs(s - self.centre).upper, METRE)
        nearest = radius + Quantity(min(s.lower, self.centre.lower), METRE)
        bound = gm * reach * reach * 3.0 / (nearest * nearest * nearest * nearest)
        return Quantity(bound.upper, bound.dimension)

    def advance(self, scene, obj, world, index, start, dt):
        """The body's place and velocity after the step, each widened by the run's proven error
        along the line and the model error (A9.6, A9.25): the bound carried from the run's
        own state at the step's start, `start`, with the step's rounding, the clock's range
        times the velocity, and the pull beyond the model, half of it times dt^2 on the place
        and it times dt on the velocity. The model error grows as A5.28 grows a stretch's."""
        x0, v0 = start
        x1, v1 = world.main[0][index], world.main[1][index]
        rounding_x, rounding_v = (part[index].dot(self.along) for part in world.rounding)
        beyond = self.pull_beyond(scene, obj)
        h = Quantity(dt.value, dt.dimension)
        speed = abs(v1.dot(self.along))
        extra_u = rounding_x + speed * Quantity(dt.radius, dt.dimension) + beyond * (h * h * 0.5)
        extra_w = rounding_v + beyond * h
        u, w = x0.dot(self.along) - self.balance, v0.dot(self.along)
        bound_u, bound_w = self.bound.step(u, w, Quantity(scene.time.value, dt.dimension), h,
                                           extra_u, extra_w)  # fmt: skip
        dx, dv = self.model
        self.model = (dx + dv * dt + beyond * (dt * dt * 0.5), dv + beyond * dt)
        sizes = self.along.axis_sizes()
        return x1.widened_by(sizes * (bound_u + dx)), v1.widened_by(sizes * (bound_w + dv))


def closed_forms(scene, component, bodies, previous=None):
    """{id: Calculator} for each held body alone on one line, starting now; each continues
    a previous stretch's own state where there was one (A9.25)."""
    found = {}
    for obj in bodies:
        made = _line(scene, component, obj)
        if made is None:
            continue
        if previous and obj.id in previous:
            x, v = previous[obj.id].state(scene.time)
        else:
            x, v = obj.particle.x, obj.particle.v
        calculator = _calculator(scene, component, obj, made, x, v)
        if calculator is None:
            continue
        linear.checked_step(scene.integrator, calculator.omega0, scene.step_size)  # A9.7
        drive = calculator.drive
        if drive is not None:  # the drive's phase at t = 0 of the scene's clock
            drive = (drive[0], drive[1], drive[2])
        calculator.bound = linear.LineBound(scene.integrator, calculator.omega0,
                                            calculator.gamma, drive)  # fmt: skip
        if previous and obj.id in previous and previous[obj.id].bound is not None:
            calculator.bound.error = calculator.bound.norm(*previous[obj.id].bound.bounds())
        else:  # A9.6: the error so far is the body's own range now
            radius_x, radius_v = obj.particle.x.radii(), obj.particle.v.radii()
            calculator.bound.error = calculator.bound.norm(
                radius_x.dot(calculator.along), radius_v.dot(calculator.along)
            )
        found[obj.id] = calculator
    return found


def _line(scene, component, obj):
    """(axis, links, drives, constant force, pulled): the axis a body is held on, or None
    where it is not held alone on one axis with every force along it."""
    return _find_line(scene, component, obj)[0]


def why_no_form(scene, component, obj):
    """(assumption id, cause) for a held body that cannot have a closed form now, or None
    where it can: held to another body, a contact (A9.12), a cubic spring (A9.24), a second
    drive, a force off every line (A9.25), a stiffness below zero (A9.1 bent) or a negative
    mass (A2.2 bent). It takes the decisions _line and _calculator take."""
    made, cause = _find_line(scene, component, obj)
    if made is None:
        return cause
    if _too_soft(made[1]):  # A9.1 bent: the decision _calculator takes
        return "A9.1", "has a stiffness of zero or below, so no swing and no harmonic form"
    if _runs_away(obj.mass):  # A2.2 bent: the decision _calculator takes
        return "A2.2", "has a mass that may be below zero, so k / m < 0 and it runs away, with no harmonic form"
    return None


def _runs_away(mass):
    """Whether the mass may be below zero (A2.2 bent): k / m < 0, so ω₀ = √(k / m) is no real
    rate. _calculator and why_no_form both decide by it."""
    return mass.lower < 0.0


def _too_soft(links):
    """Whether the springs' stiffnesses added are absent or may be zero or below (A9.1 bent):
    no swing, so no harmonic form. _calculator and why_no_form both decide by it."""
    stiffness = None
    for r in links:
        if isinstance(r.element, Spring):
            k = r.element.stiffness
            stiffness = k if stiffness is None else stiffness + k
    return stiffness is None or stiffness.lower <= 0.0


def _find_line(scene, component, obj):
    """(made, cause): `made` as _line has it, else None with (id, cause) saying why."""
    links = [r for r in list(component.springs.values()) + list(component.dashpots.values())
             if obj.id in (r.first, r.second)]  # fmt: skip
    if not links or any(r.second is not None for r in links):
        return None, ("A9.25", "is held to another body or by no spring, and a closed form needs one body alone on a spring")
    if obj.id in component.airs:  # A9.27: a drag as the square of the speed is not linear
        return None, ("A9.27", "feels air drag that grows as the square of its speed, which no linear law holds")
    if any(obj.id in (r.first, r.second) for r in component.contacts.values()):
        return None, ("A9.12", "is held by a contact, which pushes only while it touches and has no linear law")
    if any(isinstance(r.element, Spring) and r.element.cubic is not None for r in links):
        return None, ("A9.24", "is held by a cubic spring, whose period depends on its swing")
    drives = [d for (i, _), d in component.drives.items() if i == obj.id]
    if any(getattr(d, "phase_walkers", False) for d in drives):  # A9.29: walkers' phases are no linear law
        return None, ("A9.29", "is pushed by walkers as phase oscillators, whose force no linear law gives")
    if len(drives) > 1:
        return None, ("A9.25", "is held by more than one drive, and a closed form takes one")
    place, speed = obj.particle.x.nominal(), obj.particle.v.nominal()
    constant, pulled = scene._constant_force(obj), scene._planet_pull(obj) is not None
    for axis in range(scene.axes):
        off = [k for k in range(scene.axes) if k != axis]
        sideways = [speed, constant] + [d.amplitude for d in drives]
        if any(vector[k].value != 0.0 for vector in sideways for k in off):
            continue
        if any(r.anchor[k].value != place[k].value for r in links for k in off):
            continue
        if pulled and (axis != 1 or any(place[k].value != 0.0 for k in off)):
            continue  # the pull is along the line only on the vertical through the origin
        return (axis, links, drives, constant, pulled), None
    return None, ("A9.25", "has a velocity, a force, a drive or an anchor off every line, and the closed form is of motion on one line")


def _calculator(scene, component, obj, made, x, v):
    """The closed form of one body on its line, from (x, v) now (A9.25)."""
    axis, links, drives, constant, pulled = made
    along, mass = axis_vector(scene.axes, axis), obj.mass
    here = x.dot(along)
    stiffness, pull, anchors = None, constant.dot(along), []
    damping = component.drags.get(obj.id)
    for r in links:
        if isinstance(r.element, Spring):
            k, p = r.element.stiffness, r.anchor.dot(along)
            side = 1.0 if p.value > here.value else -1.0
            stiffness = k if stiffness is None else stiffness + k
            pull = pull + k * (p - r.element.rest_length * side)
            if r.element.rest_length.value != 0.0:
                anchors.append(p)
        else:
            damping = r.element.damping if damping is None else damping + r.element.damping
    if _too_soft(links):  # A9.1 bent: no swing, so no harmonic form
        return None
    if _runs_away(mass):  # A2.2 bent: k / m < 0, so ω₀ = √(k / m) is no real rate; it runs away
        return None
    if pulled:
        balance, centre, stiffness, planet = _balance_in_pull(scene, mass, stiffness, pull)
    else:
        balance = centre = pull / stiffness
        planet = None
    gamma = Quantity(0.0, PER_SECOND) if damping is None else damping / (mass * 2.0)
    drive = None
    if drives:
        d = drives[0]
        drive = (d.amplitude.dot(along) / mass, d.angular_frequency, d.phase)
    start = (scene.time, here, v.dot(along))
    line = (along, x - along * here)
    return Calculator(start, line, balance, sqrt(stiffness / mass), gamma, drive, planet, centre,
                      anchors)  # fmt: skip


def _balance_in_pull(scene, mass, stiffness, pull):
    """The balance on the vertical in a planet's pull, F(s) = P - K s - m G M / (R + s)^2:
    a centre c found by repeated substitution, and the linear model about it,
    K_eff = K - 2 m G M / r^3 and s_eq = c + F(c) / K_eff, F(c) worked with ranges."""
    field = scene._fields["planet"]
    gm, radius = field.gm, field.radius
    level = (pull / stiffness).value
    for _ in range(ROUNDS):
        r = radius.value + level
        level = (pull.value - mass.value * gm.value / (r * r)) / stiffness.value
    centre = Quantity(level, METRE)
    r = radius + centre
    effective = stiffness - mass * gm * 2.0 / (r * r * r)
    residual = pull - stiffness * centre - mass * gm / (r * r)
    return centre + residual / effective, centre, effective, (gm, radius)
