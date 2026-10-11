"""A patch of starting states carried by an integrator's map, stage by stage (A5.44).

A body held by springs moves along one axis. Its state is a point (x, p) of the phase plane:
x its place along the axis, p = m v its momentum along it. A patch is a square of such
points about the body's start, its edges sampled; each integrator is a map of the plane,
taking every state to the state one step h later, and the patch is carried by it step after
step. Its area is read at every stage by the shoelace formula.

The maps, F(x) the springs' force along the axis at the place x:

    a kick K(c):      p <- p + c h F(x)     a vertical shear: x is kept, p moves by an amount
                                            that depends on x alone
    a drift D(c):     x <- x + c h p / m    a horizontal shear
    forward Euler:    x <- x + h p / m and p <- p + h F(x), both from the step's start: the
                      drift's and the kick's moves added, no composition of shears
    symplectic Euler: K(1), then D(1)
    velocity Verlet:  K(1/2), D(1), K(1/2), the leapfrog: the World's velocity Verlet, the
                      same map in other words (x' = x + h v + h^2 a / 2 is D(1) after K(1/2))
    RK4:              Tier 10's classical Runge-Kutta, four slopes, no shear

A shear keeps area: it slides each line x = constant (a kick) or p = constant (a drift)
along itself, rigidly, so every slice of the patch keeps its length and Cavalieri's
principle keeps the area. A product of shears keeps it too. Forward Euler and RK4 are no
products of shears: for a linear force Euler multiplies every area by 1 + h^2 w^2 at each
step and RK4 by 1 - (h w)^6 / 72 + (h w)^8 / 576.

The reading works in floats in SI units, the middles of the scene's quantities: it draws a
map, and declares no range. Derivation: docs/tier_notes/tier5.md, "Phase space: a step as a
map of the plane".
"""

import math

from engine.tier0_kinematics_scalar.portable import compensated_sum
from engine.tier0_kinematics_scalar.quantity import (
    METRE,
    METRE_PER_SECOND,
    SECOND,
    Quantity,
    require,
)
from engine.tier1_vectors.vector import Vector
from engine.tier10_analytical import integrators as tier10
from engine.tier10_analytical.coordinates import State
from engine.tier2_dynamics.units import KILOGRAM

MOMENTUM = KILOGRAM * METRE_PER_SECOND
METHODS = ("explicit euler", "symplectic euler", "velocity verlet", "rk4")
NAMES = {
    "explicit euler": "forward Euler",
    "symplectic euler": "symplectic Euler",
    "velocity verlet": "velocity Verlet (the leapfrog)",
    "rk4": "classical Runge-Kutta (RK4)",
}
SIDE = 40  # points along each edge of the patch: straight edges stay straight under a linear
# force, and a curved edge is drawn and measured by its chord polygon
STEPS = 24  # steps carried when a patch does not say


class Patch:
    """What the scene was asked to show: the body, the axis, the patch's half widths in x and
    p, the map, its step and how many steps to carry."""

    __slots__ = ("body", "axis", "half_place", "half_momentum", "method", "step", "steps")

    def __init__(self, body, axis, half_place, half_momentum, method, step, steps):
        self.body, self.axis = body, axis
        self.half_place, self.half_momentum = half_place, half_momentum
        self.method, self.step, self.steps = method, step, steps


class PhasePatchMixin:
    """The Scene's calls for a patch of starting states carried by an integrator (A5.44)."""

    def show_phase_patch(self, body_id, half_place=None, half_momentum=None, method=None,
                         step=None, steps=None, axis=0):  # fmt: skip
        """Carry a square of states about the body's start through `steps` steps of `method`
        ("explicit euler", "symplectic euler", "velocity verlet" or "rk4"; the scene's
        integrator if None), each of `step` (the scene's step if None): half_place in m and
        half_momentum in kg m/s, its half widths along `axis` (None: default_widths). The patch is a reading: the
        run of the scene is stepped as before. Any moment."""
        obj = self._massive(body_id)
        if not 0 <= axis < self.axes:
            raise ValueError(f"the axis is one of the scene's {self.axes}")
        if half_place is None or half_momentum is None:
            chosen = default_widths(self, obj, axis)
            half_place = chosen[0] if half_place is None else half_place
            half_momentum = chosen[1] if half_momentum is None else half_momentum
        require(half_place, METRE, "a patch's half width in place")
        require(half_momentum, MOMENTUM, "a patch's half width in momentum")
        if half_place.value <= 0.0 or half_momentum.value <= 0.0:
            raise ValueError("a patch's half widths are above zero")
        method = self._integrator if method is None else method
        if method not in METHODS:
            raise ValueError(f"a patch is carried by one of {', '.join(METHODS)}, not {method!r}")
        step = self.step_size if step is None else step
        require(step, SECOND, "a patch's step")
        if step.value <= 0.0:
            raise ValueError("a patch's step is above zero")
        steps = STEPS if steps is None else int(steps)
        if not 1 <= steps <= 2000:
            raise ValueError("a patch is carried through 1 to 2000 steps")
        self._phase_patch = Patch(obj.id, axis, half_place, half_momentum, method, step, steps)
        self._phase_patch_cache = None

    def hide_phase_patch(self):
        """Show no patch."""
        self._phase_patch, self._phase_patch_cache = None, None

    def phase_patch(self):
        """The patch the scene shows, a Patch, or None."""
        return getattr(self, "_phase_patch", None)


def default_widths(scene, obj, axis):
    """(half_place, half_momentum) a patch takes when not given: a fifth of the start's
    distance from where the springs balance (0.01 m with none), and m w times that, w from the
    springs' slope at the start, so that the patch is square to the orbit's ellipse."""
    force = spring_force(scene, obj.id, axis)
    x = obj.start[0].components[axis].value
    mass = obj.mass.value
    k = (force(x - 1e-3) - force(x + 1e-3)) / 2e-3
    dx = 0.2 * abs(force(x) / k) if k > 0.0 else 0.0
    dx = dx if dx > 0.0 else 0.01
    dp = mass * math.sqrt(k / mass) * dx if k > 0.0 else 0.01
    return Quantity(dx, METRE), Quantity(dp, MOMENTUM)


def spring_force(scene, body_id, axis):
    """F(x): the springs' force on the body along `axis` with the body at x on it, every other
    component of its place held at the start (A5.44). The other end of each spring is its
    anchor, or the other body held at its start."""
    obj = scene._massive(body_id)
    start = obj.start[0]
    ends = []
    for record in scene.springs().values():
        if body_id not in (record.first, record.second):
            continue
        other = record.second if record.first == body_id else record.first
        there = record.anchor if other is None else scene._massive(other).start[0]
        ends.append((record.element, there))

    def force(x):
        parts = list(start.components)
        parts[axis] = Quantity(x, METRE)
        here = Vector(*parts)
        total = 0.0
        for element, there in ends:
            total += element.pull(here, there).components[axis].value  # A5.44: springs alone
        return total

    return force


def left_out(scene, body_id, axis):
    """Why the patch is outside A5.44, each reason a sentence: every force on the body at its
    start besides its springs, and a start off the axis. Empty when the patch's map is the
    scene's motion. The patch is drawn either way."""
    reasons = []
    others = scene.net_force(body_id)  # A5.44: named forces, weight, pulls: not the springs
    if any(c.value != 0.0 for c in others.components):
        size = math.sqrt(compensated_sum(c.value * c.value for c in others.components))
        reasons.append(f"forces besides the springs, {size:.4g} N at the start, are left out")
    for kind, records in (
        ("dashpot", scene.dashpots()),
        ("contact spring", scene.contact_springs()),
    ):
        for name, record in records.items():
            if body_id in (record.first, record.second):  # A5.44: a dashpot's or contact's
                reasons.append(f"the {kind} {name} is left out")
    if body_id in scene.drags() or any(key[0] == body_id for key in scene.drives()):
        reasons.append("the body's drag and drives are left out")  # A5.44
    for record in scene.springs().values():
        if body_id in (record.first, record.second) and None not in (record.first, record.second):
            reasons.append("a spring's other end is a body, held at its start")  # A5.44
            break
    v = scene._massive(body_id).start[1]
    if any(c.value != 0.0 for i, c in enumerate(v.components) if i != axis):
        reasons.append("the body starts moving off the axis")  # A5.44: one axis
    return reasons


def kick(points, force, c, h):
    """K(c): p <- p + c h F(x) for every point, x kept: a vertical shear."""
    return [(x, p + c * h * force(x)) for x, p in points]


def drift(points, mass, c, h):
    """D(c): x <- x + c h p / m for every point, p kept: a horizontal shear."""
    return [(x + c * h * p / mass, p) for x, p in points]


def euler(points, force, mass, h):
    """Forward Euler: the drift's and the kick's moves from the same start, added."""
    return [(x + h * p / mass, p + h * force(x)) for x, p in points]


def rk4(points, force, mass, h):
    """Tier 10's classical Runge-Kutta, on (x, v) with v = p / m, each point alone."""

    class Line:
        @staticmethod
        def accelerations(q, v, t):
            return [force(q[0]) / mass]

    moved = []
    for x, p in points:
        state = tier10.rk4(Line, State([x], [p / mass], 0.0), h)
        moved.append((state.q[0], mass * state.q_dot[0]))
    return moved


def stages(method, points, force, mass, h):
    """[(label, points)] of one step: each stage of the map in turn; forward Euler's has its
    drift and its kick alone from the start beside the step, dashed in the drawing."""
    if method == "velocity verlet":
        half = kick(points, force, 0.5, h)
        moved = drift(half, mass, 1.0, h)
        return [("half kick", half), ("drift", moved), ("half kick", kick(moved, force, 0.5, h))]
    if method == "symplectic euler":
        kicked = kick(points, force, 1.0, h)
        return [("kick", kicked), ("drift", drift(kicked, mass, 1.0, h))]
    if method == "explicit euler":
        return [
            ("drift alone", drift(points, mass, 1.0, h)),
            ("kick alone", kick(points, force, 1.0, h)),
            ("step: both moves added", euler(points, force, mass, h)),
        ]
    return [("step", rk4(points, force, mass, h))]


def area(points):
    """The area of the polygon through `points`, by the shoelace formula:
    1/2 |sum (x_i p_(i+1) - x_(i+1) p_i)|."""
    total = 0.0
    for (x0, p0), (x1, p1) in zip(points, points[1:] + points[:1]):
        total += x0 * p1 - x1 * p0
    return 0.5 * abs(total)


def square(cx, cp, dx, dp, side=SIDE):
    """The edge of the square [cx - dx, cx + dx] x [cp - dp, cp + dp], `side` points an edge,
    counterclockwise from the lower left corner."""
    corners = [(cx - dx, cp - dp), (cx + dx, cp - dp), (cx + dx, cp + dp), (cx - dx, cp + dp)]
    edge = []
    for (x0, p0), (x1, p1) in zip(corners, corners[1:] + corners[:1]):
        edge.extend((x0 + (x1 - x0) * i / side, p0 + (p1 - p0) * i / side) for i in range(side))
    return edge


def per_step(method, theta):
    """det of one step of `method` for a linear force, theta = h w (docs/tier_notes/tier5.md):
    forward Euler 1 + theta^2, a product of shears 1, RK4 1 - theta^6 / 72 + theta^8 / 576."""
    if method == "explicit euler":
        return 1.0 + theta**2
    if method == "rk4":
        return 1.0 - theta**6 / 72.0 + theta**8 / 576.0
    return 1.0


def reading(scene):
    """The patch the scene shows, carried; None with none. Each patch after n whole steps
    (`patches`, its points, its area and its area over the start's), the stages of the step
    in progress at the scene's time (`stages`), the step's det for a linear force beside the
    areas measured, the energy's level through the start for a linear force (`orbit`, None
    otherwise) and why the patch is outside A5.44 (`flags`)."""
    patch = scene.phase_patch()
    if patch is None:
        return None
    cached = getattr(scene, "_phase_patch_cache", None)
    obj = scene._massive(patch.body)
    key = (id(patch), repr(obj.start[0]), repr(obj.start[1]), len(scene.springs()))
    if cached is None or cached[0] != key:
        cached = (key, _carried(scene, patch))
        scene._phase_patch_cache = cached
    found = dict(cached[1])
    h = found["step"]
    now = min(patch.steps, int(scene.time.value / h + 1e-9))  # whole steps of h by now
    found["now"] = now
    found["stage_step"] = min(now, patch.steps - 1) + 1  # the step drawn stage by stage
    found["stages"] = found["all_stages"][found["stage_step"] - 1]
    return found


def _carried(scene, patch):
    obj = scene._massive(patch.body)
    mass = obj.mass.value
    h = patch.step.value
    force = spring_force(scene, patch.body, patch.axis)
    cx = obj.start[0].components[patch.axis].value
    cp = mass * obj.start[1].components[patch.axis].value
    dx, dp = patch.half_place.value, patch.half_momentum.value
    k = (force(cx - dx) - force(cx + dx)) / (2.0 * dx)  # the force's slope over the patch
    middle = force(cx)
    linear = all(  # an affine force: the slope the same across the patch, the map linear
        abs(force(cx + s * dx) - (middle - k * s * dx)) <= 1e-12 * (abs(middle) + abs(k * dx))
        for s in (-1.0, -0.5, 0.5, 1.0)
    )
    omega = math.sqrt(k / mass) if k > 0.0 else None
    theta = None if omega is None else omega * h
    det = per_step(patch.method, theta) if linear and theta is not None else None
    points = square(cx, cp, dx, dp)
    start_area = area(points)
    patches = [{"n": 0, "time": 0.0, "points": points, "area": start_area, "ratio": 1.0,
                "predicted": None if det is None else 1.0}]  # fmt: skip
    all_stages = []
    for n in range(1, patch.steps + 1):
        found = stages(patch.method, points, force, mass, h)
        all_stages.append(
            [{"label": "start", "points": points, "area": area(points)}]
            + [{"label": label, "points": moved, "area": area(moved)} for label, moved in found]
        )
        points = found[-1][1]
        a = area(points)
        patches.append({"n": n, "time": n * h, "points": points, "area": a,
                        "ratio": a / start_area, "predicted": None if det is None else det**n})  # fmt: skip
    return {
        "body": obj.name,
        "method": patch.method,
        "name": NAMES[patch.method],
        "step": h,
        "steps": patch.steps,
        "mass": mass,
        "stiffness": k,
        "omega": omega,
        "theta": theta,
        "linear": linear,
        "per_step": det,
        "centre": (cx, cp),
        "half": (dx, dp),
        "patches": patches,
        "all_stages": all_stages,
        "orbit": (
            _orbit(cx, cp, k, mass, middle) if linear else None
        ),  # a tangent ellipse is no orbit
        "flags": left_out(scene, patch.body, patch.axis),
    }


def _orbit(cx, cp, k, mass, middle, count=180):
    """The exact motion's path through the patch's centre for the force's linear part: the
    ellipse of energy p^2 / (2 m) + k (x - x_eq)^2 / 2 through (cx, cp), x_eq where the force
    is zero. None where the slope does not pull back (k <= 0)."""
    if k <= 0.0:
        return None
    balance = cx + middle / k
    energy = cp * cp / (2.0 * mass) + 0.5 * k * (cx - balance) ** 2
    if energy <= 0.0:
        return None
    reach, top = math.sqrt(2.0 * energy / k), math.sqrt(2.0 * mass * energy)
    return [
        (balance + reach * math.cos(2.0 * math.pi * i / count),
         top * math.sin(2.0 * math.pi * i / count))
        for i in range(count + 1)
    ]  # fmt: skip
