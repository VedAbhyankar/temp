"""Bodies turning in three axes in the Scene: each a system on the scene's clock (A6.21).

A body in space is the engine's SpinningBody, its centre fixed, stepped in sub-steps of its
own to the scene's time. Point masses on circular orbits about its centre may turn it by
their gradient (A6.19). Its record keeps, at every advance, its spin along its own axes, its
angular momentum in the scene's axes, its energy and its three principal axes. A free body
is checked after every advance: its angular momentum and its energy must agree with their
start, or the step fails (A6.21).

The readings at the end of this module measure the run: the moments the spin about an axis
changes sign, the turning of the long axis round the angular momentum, the swing of the long
axis about the line to an orbiter, and the turning of the spin axis round the orbit's pole.
"""

import math

from engine.tier0_kinematics_scalar.portable import compensated_sum
from engine.tier0_kinematics_scalar.quantity import (
    DIMENSIONLESS,
    METRE,
    SECOND,
    Quantity,
    agrees,
    between,
    require,
    sqrt,
)
from engine.tier1_vectors import angles
from engine.tier1_vectors.vector import Vector3
from engine.tier1_vectors.vector import agrees as vectors_agree
from engine.tier6_rotation import closed_form_space as calc
from engine.tier6_rotation.space import (
    InertiaTensor,
    Quaternion,
    SpinningBody,
    gravity_gradient_floats,
)
from engine.tier6_rotation.units import RADIAN_PER_SECOND

X = Vector3(Quantity(1.0), Quantity(0.0), Quantity(0.0))
Y = Vector3(Quantity(0.0), Quantity(1.0), Quantity(0.0))
Z = Vector3(Quantity(0.0), Quantity(0.0), Quantity(1.0))


class Orbiter:
    """A point mass on a circular orbit about the body's centre (A6.21).

    Its place at time t is r (cos u X + sin u (cos i Y + sin i Z)), u = phase + rate t: the
    orbit's plane is tilted by i about the scene's x axis.
    """

    def __init__(self, name, gm, radius, rate, phase=None, inclination=None):
        require(radius, METRE, "an orbit's radius")
        require(rate, RADIAN_PER_SECOND, "an orbit's rate")
        self.name, self.gm, self.radius, self.rate = name, gm, radius, rate
        self.phase = phase if phase is not None else Quantity(0.0)
        tilt = inclination if inclination is not None else Quantity(0.0)
        self.normal_in_plane = angles.cos(tilt) * Y + angles.sin(tilt) * Z
        self.pole = angles.cos(tilt) * Z - angles.sin(tilt) * Y  # X × the in-plane normal
        self._floats = (gm.value, radius.value, rate.value, self.phase.value,
                        tuple(c.value for c in self.normal_in_plane))  # fmt: skip

    def offset_floats(self, t):
        """offset(t) in binary64, at t seconds, for the run's own arithmetic (A6.18)."""
        _, r, rate, phase, (nx, ny, nz) = self._floats
        u = phase + rate * t
        c, s = r * math.cos(u), r * math.sin(u)
        return (c + s * nx, s * ny, s * nz)

    def offset(self, t):
        """Its place from the body's centre at time t, in the scene's axes."""
        u = angles.reduced(self.phase + self.rate * t)
        return self.radius * (angles.cos(u) * X + angles.sin(u) * self.normal_in_plane)


WATCHES = ("flip", "tumble", "swing", "pole")


class BodyInSpace:
    """A SpinningBody on the scene's clock, with its orbiters and its record (A6.21)."""

    kind = "body in space"

    def __init__(self, name, body, sub_step, orbiters=(), watch="flip"):
        if watch not in WATCHES:  # A6.21
            raise ValueError(f"a body in space is watched by one of {WATCHES} (A6.21)")
        self.watch = watch
        require(sub_step, SECOND, "a sub-step")
        if sub_step.lower <= 0.0:  # A6.21
            raise ValueError(f"a sub-step is surely positive, not {sub_step!r} (A6.21)")
        self.name, self.body, self.sub_step = name, body, sub_step
        self.orbiters = list(orbiters)
        self.start = (body.orientation, body.omega)
        self.origin = 0.0
        self._moments = tuple(i.value for i in body.tensor.moments)
        if self.orbiters:
            body.torque = self._torque
        self.reset()

    @property
    def free(self):
        """Whether no orbiter acts on it, so that its angular momentum and energy are kept."""
        return not self.orbiters

    def _torque(self, t, q):
        """The orbiters' torques at t seconds on the body turned by q, in N m (A6.19)."""
        moments = self._moments
        total = [0.0, 0.0, 0.0]
        for o in self.orbiters:
            tau = gravity_gradient_floats(o.gm.value, o.offset_floats(t), moments, q)
            total = [a + b for a, b in zip(total, tau)]
        return tuple(total)

    def begin(self, time):
        self.origin = time.value

    def reset(self):
        """Back to its start (A6.21)."""
        q, omega = self.start
        self.body.time = 0.0 * SECOND
        self.body.orientation = q
        self.body.omega = omega
        self.record = {key: [] for key in ("time", "omega", "radius", "L", "energy", "axes")}
        self._note()

    def advance_to(self, time):
        """Sub-steps to the scene's new time, then a check and a sample (A6.21)."""
        target = time.value - self.origin
        while self.body.time.value + 0.5 * self.sub_step.value < target:
            self.body.step(self.sub_step)
        if self.free:
            self.check()
        self._note()

    def check(self):
        """A free body keeps its angular momentum in space and its energy, or the step fails."""
        b = self.body
        if not vectors_agree(b.angular_momentum(), b.start_angular_momentum):  # A6.21
            raise AssertionError(f"{self.name}: angular momentum not kept (A6.21)")
        if not agrees(b.energy(), b.start_energy):  # A6.21
            raise AssertionError(f"{self.name}: energy not kept (A6.21)")

    def _note(self):
        b = self.body
        rec = self.record
        rec["time"].append(b.time.value)
        rec["omega"].append(tuple(w.value for w in b.omega))
        rec["radius"].append(max(w.radius for w in b.omega))
        rec["L"].append(tuple(c.value for c in b.angular_momentum()))
        rec["energy"].append(b.energy().value)
        rec["axes"].append(tuple(tuple(c.value for c in b.axis(k)) for k in range(3)))


class SpaceMixin:
    """The Scene's call for a body turning in three axes (A6.21)."""

    def add_body_in_space(self, name, mass, moments, omega, sub_step, orientation=None,
                          orbiters=(), shape=None, watch="flip"):  # fmt: skip
        """Hold a body turning in three axes, its centre fixed, on the scene's clock (A6.21).

        moments: its three principal moments, in kg m², rising, or None with a shape
        omega: its angular velocity along its own principal axes, in rad/s
        watch: what the readings measure: "flip", "tumble", "swing" or "pole"
        """
        tensor = InertiaTensor(moments) if moments is not None else None
        body = SpinningBody(mass, shape, omega=omega, orientation=orientation, tensor=tensor,
                            signs=self.rule("A2.2"))  # fmt: skip  # A2.2, as the universe has it
        return self.add_system(BodyInSpace(name, body, sub_step, orbiters, watch))


# --- readings of a run ------------------------------------------------------------------


def sign_changes(system, k):
    """The moments the spin about axis k changes sign, each as a window between samples."""
    rec, found = system.record, []
    times, omega = rec["time"], rec["omega"]
    for j in range(1, len(times)):
        a, b = omega[j - 1][k], omega[j][k]
        if a * b < 0.0:  # the line through the two samples meets zero here, in their window
            at = times[j - 1] + (times[j] - times[j - 1]) * a / (a - b)
            found.append(Quantity(at, SECOND, times[j] - times[j - 1]))
    return found


def _unit(v):
    size = math.sqrt(compensated_sum(c * c for c in v))
    return tuple(c / size for c in v)


def _dot(a, b):
    return compensated_sum(p * q for p, q in zip(a, b))


def _cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def azimuths(system, axis, pole):
    """The unwrapped azimuth, in radians, of a principal axis about a fixed pole, sample by
    sample, from a reference direction at right angles to the pole."""
    pole = _unit(pole)
    ref = _unit(_cross(pole, (1.0, 0.0, 0.0) if abs(pole[0]) < 0.9 else (0.0, 1.0, 0.0)))
    side = _cross(pole, ref)
    out, last = [], None
    for axes in system.record["axes"]:
        a = axes[axis]
        angle = math.atan2(_dot(a, side), _dot(a, ref))
        if last is not None:
            angle += 2.0 * math.pi * round((last - angle) / (2.0 * math.pi))
        out.append(angle)
        last = angle
    return out


def slope(times, values):
    """The least-squares slope of values against times."""
    n = len(times)
    mt, mv = compensated_sum(times) / n, compensated_sum(values) / n
    num = compensated_sum((t - mt) * (v - mv) for t, v in zip(times, values))
    return num / compensated_sum((t - mt) ** 2 for t in times)


def fitted_rate(times, values, rates):
    """The rate b of a least-squares fit a + b t + Σ (c_k sin w_k t + d_k cos w_k t): the
    secular turning, with the terms at twice each orbit's rate, the half-yearly and
    half-monthly nodding of the axis, taken out."""
    columns = [[1.0] * len(times), list(times)]
    for w in rates:
        columns.append([math.sin(w * t) for t in times])
        columns.append([math.cos(w * t) for t in times])
    n = len(columns)
    matrix = [[_dot(columns[i], columns[j]) for j in range(n)] + [_dot(columns[i], values)]
              for i in range(n)]  # fmt: skip
    for i in range(n):  # Gauss-Jordan elimination with partial pivoting
        pivot = max(range(i, n), key=lambda r: abs(matrix[r][i]))
        matrix[i], matrix[pivot] = matrix[pivot], matrix[i]
        for r in range(n):
            if r != i:
                f = matrix[r][i] / matrix[i][i]
                matrix[r] = [a - f * b for a, b in zip(matrix[r], matrix[i])]
    return matrix[1][n] / matrix[1][1]


def swing_angles(system, orbiter):
    """The angle, in radians, from the line to an orbiter to the body's long axis, measured
    round the orbit's pole, at each sample."""
    out = []
    for t, axes in zip(system.record["time"], system.record["axes"]):
        line = tuple(c.value for c in orbiter.offset(Quantity(t, SECOND)))
        pole = tuple(c.value for c in orbiter.pole)
        across = _cross(pole, _unit(line))
        a = axes[0]
        out.append(math.atan2(_dot(a, across), _dot(a, _unit(line))))
    return out


def calculator(system):
    """The closed forms the run is set beside, by its watch, as {label: proven range} (A6.20)."""
    body, out = system.body, {}
    if system.watch in ("flip", "tumble"):
        start_omega = system.start[1]
        out["polhode period"] = calc.polhode_period(body.tensor, start_omega)
    if system.watch == "swing":
        o = system.orbiters[0]
        a, b, c = body.tensor.moments
        gamma = (b - a) / c
        strength = sqrt(o.gm / (o.radius * o.radius * o.radius))
        out["small swing, the Earth's own pull"] = calc.small_swing_period(strength, gamma)
        out["small swing, n for the pull"] = calc.small_swing_period(o.rate, gamma)
    if system.watch == "pole":
        q, omega = system.start
        tilt = Quantity(math.acos(q.s.value) * 2.0)
        strengths = [o.gm / (o.radius * o.radius * o.radius) for o in system.orbiters]
        out["precession rate"] = calc.precession_rate(body.tensor, omega[2], tilt, strengths)
    return out


def measured(system):
    """What the run measures, by its watch, as {label: (value, its spread)} in SI units."""
    rec, out = system.record, {}
    times = rec["time"]
    if system.watch in ("flip", "tumble"):
        changes = sign_changes(system, 1)
        if len(changes) >= 2:
            spacing = (changes[-1].value - changes[0].value) / (len(changes) - 1)
            out["polhode period"] = (2.0 * spacing, (changes[0].radius + changes[-1].radius)
                                     * 2.0 / (len(changes) - 1))  # fmt: skip
        if system.watch == "tumble" and len(changes) >= 3:
            first, last = _index(times, changes[0]), _index(
                times, changes[-1 - (len(changes) - 1) % 2]
            )
            turned = azimuths(system, 0, rec["L"][0])
            rate = (turned[last] - turned[first]) / (times[last] - times[first])
            out["long axis round L"] = (2.0 * math.pi / abs(rate), 2.0 * (times[1] - times[0]))
    if system.watch == "swing":
        phi = swing_angles(system, system.orbiters[0])
        ups = [times[j - 1] + (times[j] - times[j - 1]) * phi[j - 1] / (phi[j - 1] - phi[j])
               for j in range(1, len(phi)) if phi[j - 1] * phi[j] < 0.0]  # fmt: skip
        if len(ups) >= 2:
            out["swing period"] = (2.0 * (ups[-1] - ups[0]) / (len(ups) - 1), times[1] - times[0])
        out["swing amplitude"] = (max(abs(p) for p in phi), 0.0)
    if system.watch == "pole" and len(times) >= 2:
        turned = azimuths(system, 2, tuple(c.value for c in system.orbiters[0].pole))
        rates = [2.0 * o.rate.value for o in system.orbiters]
        out["precession rate"] = (fitted_rate(times, turned, rates), 0.0)
    return out


def _index(times, window):
    """The sample at the upper end of a window."""
    return min(range(len(times)), key=lambda j: abs(times[j] - window.upper))


def report_lines(scene, name):
    """A body in space in words: its state now, the run's measures beside the calculator's."""
    system = scene.system(name)
    b = system.body
    lines = [
        f"  {name} ({system.watch}): t = {b.time.value:.6g} s, omega = ("
        + ", ".join(f"{w.value:.6g}" for w in b.omega)
        + f") rad/s ± {max(w.radius for w in b.omega):.2g}; L = ("
        + ", ".join(f"{c.value:.9g}" for c in b.angular_momentum())
        + f") kg m^2/s, start ("
        + ", ".join(f"{c.value:.9g}" for c in b.start_angular_momentum)
        + f"); energy {b.energy().value:.9g} J, start {b.start_energy.value:.9g} J"
    ]
    for label, value in calculator(system).items():
        lines.append(f"    calculator {label}: {value.value:.9g} ± {value.radius:.2g}")
    for label, (value, spread) in measured(system).items():
        lines.append(f"    run {label}: {value:.9g} ± {spread:.2g}")
    return lines
