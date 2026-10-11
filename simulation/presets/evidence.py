"""What presets of several tiers read from a scene to set beside a measurement (A0.40).

Each function reads the scene's state and its record through the Scene's public methods,
after the steps, and nothing in the scene uses it (A3.9).
"""

import math

from engine.tier0_kinematics_scalar.quantity import (
    DIMENSIONLESS,
    METRE_PER_SECOND,
    SECOND,
    Quantity,
    decimal,
)
from engine.tier0_kinematics_scalar.quantity import sqrt
from engine.tier1_vectors.angles import PI
from engine.tier1_vectors.vector import Vector
from engine.tier5_gravitation.units import G
from simulation.datasets.alternate_laws import ALTERNATE_LAWS
from simulation.datasets.antimatter import ANTIMATTER
from simulation.datasets.collisions import COLLISIONS
from simulation.datasets.galileo import GALILEO

HALF_PERIOD = decimal("1", SECOND)  # a seconds pendulum swings once a second
NO_CHANGE = decimal("0", DIMENSIONLESS)
LN2 = math.log(2.0)
ANTIGRAVITY = decimal("-1", DIMENSIONLESS)  # a fall away from the pull, by definition


def named(scene, name):
    """The scene's body called `name`."""
    return next(obj for obj in scene.objects() if obj.name == name)


def start_velocity(scene, obj):
    """The body's velocity at the first sample of its record."""
    trace = scene.trace(obj.id)
    return Vector(*(Quantity(trace.column("v", k)[0], METRE_PER_SECOND, trace.radii("v", k)[0])
                    for k in range(trace.axes)))  # fmt: skip


def change_of_motion(scene, obj):
    """m (v - v0): the body's change of motion since the start of its record (A2.6)."""
    return obj.mass * (scene.reading(obj.id).v - start_velocity(scene, obj))


def imbalance(scene, first, second):
    """How unequal two bodies' changes of motion are, |dp1 + dp2| / |dp1|: zero under the
    third law. Before the run, from the forces on them now, |F1 + F2| / |F1|; None while
    neither has changed nor is pushed."""
    a, b = named(scene, first), named(scene, second)
    if scene.time.value == 0.0:
        one, other = scene.net_force(a.id), scene.net_force(b.id)
    else:
        one, other = change_of_motion(scene, a), change_of_motion(scene, b)
    size = one.magnitude()
    if size.upper == 0.0:
        return None
    return (one + other).magnitude() / size


def third_law_evidence(first, second, law="Newton's third law"):
    """Evidence: the scene's changes of motion beside Newton's pendulums, the theory named
    by whether the scene keeps the third law (A2.19)."""

    def evidence(scene):
        theory = law if scene.third_law else "Pushes without the third law"
        limit = COLLISIONS["Newton's pendulums, the changes of motion unequal by"]
        found = imbalance(scene, first, second)
        if found is None:  # nothing has changed yet: the law's own figure
            return [(theory + ", before any change", NO_CHANGE, limit)]
        return [(theory, found, limit)]

    return evidence


def restitution(scene, first, second):
    """The ratio of the speed two bodies part with to the one they met with, along their
    line, from the run; before they meet, the collision law's: 1 elastic, 0 sticking (A4.8)."""
    a, b = named(scene, first), named(scene, second)
    if scene.collisions():
        before = (start_velocity(scene, b) - start_velocity(scene, a)).magnitude()
        after = (scene.reading(b.id).v - scene.reading(a.id).v).magnitude()
        return after / before
    return decimal("1" if scene.collision_kind == "elastic" else "0", DIMENSIONLESS)


def parting_ratio(scene, first, second):
    """The speed two bodies part with over the speed they met with, read from the run once
    either has changed its motion; before, the restitution the pair meets with (A7.14)."""
    a, b = named(scene, first), named(scene, second)
    if scene.time.value == 0.0 or change_of_motion(scene, a).magnitude().upper == 0.0:
        return scene.pair_restitution(a.id, b.id)
    before = (start_velocity(scene, b) - start_velocity(scene, a)).magnitude()
    after = (scene.reading(b.id).v - scene.reading(a.id).v).magnitude()
    return after / before


def seconds_pendulum_length(g):
    """The length of the simple pendulum that swings once a second, half a period of two
    seconds: T = 2 pi sqrt(L / g) gives L = g / pi^2, small arcs; the length a reversible
    pendulum's knife edges stand apart (Kater, 1818)."""
    return g * HALF_PERIOD * HALF_PERIOD / (PI * PI)


def negative_mass_fall(scene):
    """Evidence: how the negative mass falls toward the positive one, in units of the positive
    mass's pull G M / r² there, from the scene, beside ALPHA-g's antihydrogen (A2.2 bent).

        ratio = (a · d / r) / (G M / r²),  d from the negative mass to the positive one

    Bondi's negative mass, one mass of either sign, falls toward a positive mass: ratio 1, as
    ours does. Antigravity, a negative gravitational mass with positive inertia, falls away:
    ratio -1. ALPHA-g tests the sign of antimatter's gravitational mass against its inertia,
    which is positive; a fall cannot tell Bondi's negative mass from a positive one."""
    falling = ANTIMATTER["ALPHA-g, antihydrogen's fall over g"]
    negative, positive = named(scene, "Negative mass"), named(scene, "Positive mass")
    d = positive.particle.x - negative.particle.x
    r2 = d.dot(d)
    toward = scene.acceleration_now(negative.id).dot(d) / sqrt(r2)
    ratio = toward * r2 / (G * positive.mass)
    return [
        (
            "Gravitational and inertial mass of one sign, ours or Bondi's: the run's fall",
            ratio,
            falling,
        ),
        ("Antigravity: a negative gravitational mass with positive inertia", ANTIGRAVITY, falling),
    ]


def aristotle_power(scene):
    """Evidence: the power b of d = c t^b in the heavy stone's fall, read from the run, beside
    folio 107v's power, Galileo's ball on his inclined plane (A2.3 bent).

        b = ln(d(t) / d(t / 2)) / ln 2,  d the drop from the start, t the time now

    A constant force under Aristotle's law gives a constant speed and b = 1; Galileo's plane
    dilutes the weight to a constant force along it, so his table tests the same law. Before
    a run, b is Aristotle's law itself, 1."""
    power = GALILEO["Folio 107v, the power of the time"]
    stone = named(scene, "Heavy stone")
    trace = scene.trace(stone.id)
    n = len(trace.time) - 1
    if n < 2 or n % 2:
        found = decimal("1", DIMENSIONLESS)
    else:
        y = trace.column("x", 1)
        found = decimal("1", DIMENSIONLESS) * (math.log((y[0] - y[n]) / (y[0] - y[n // 2])) / LN2)
    return [
        ("Aristotle's v = F / R: the run's fall, d as t^b", found, power),
        ("Newton's F = m a: d as t^2", decimal("2", DIMENSIONLESS), power),
    ]


def inertia_anisotropy(scene):
    """Evidence: the anisotropy δ of inertia in the scene's universe and in ours, beside
    Drever's bound (A2.21 bent). The run's δ is read from the body pushed at 45 degrees:

        tan(angle of a) = 1 / (1 + δ),  so  δ = a_x / a_y - 1"""
    bound = ALTERNATE_LAWS["Drever, the anisotropy of inertia Δm/m"]
    a = scene.acceleration_now(named(scene, "At 45 degrees").id)
    return [
        ("This universe's inertia: the run's δ = a_x / a_y - 1", a[0] / a[1] - 1.0, bound),
        ("Ours: one inertia in every direction", NO_CHANGE, bound),
    ]


def changing_g(scene):
    """Evidence: Ġ / G in the scene's universe, in Dirac's and in ours, beside lunar laser
    ranging (A5.2 bent).

        Dirac:  G ∝ 1 / t,  so  Ġ / G = -1 / t0,  t0 the universe's age now

    The scene's rate is the bend it runs; ours is zero."""
    ranging = ALTERNATE_LAWS["Lunar laser ranging, Ġ/G"]
    age = ALTERNATE_LAWS["The age of the universe"].range
    return [
        ("This universe's G: the bend the run keeps", scene.rule("A5.2"), ranging),
        ("Dirac's G ∝ 1 / t: Ġ / G = -1 / t0", -1.0 / age, ranging),
        ("Ours: G the same at every moment", 0.0 / SECOND, ranging),
    ]
