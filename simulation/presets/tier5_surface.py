"""Tier 5's surface presets: the uniform field of Tiers 2 and 3 set beside the
Newton's law it stands in for.

Two 1 kg balls are dropped side by side from 490 m. One falls in a uniform
acceleration field built from the Earth's mass and radius (gravity.surface_field,
A5.21): g = G M / R^2, its range widened to hold G M / (R + h)^2 at every height
the ball passes. The other is pulled by Newton's gravitation from an Earth body
of 5.972e24 kg whose centre lies 6371 km below the ground. The first ball has a
calculator, the closed form of a fall in a uniform field; the second has none
(A5.9), and its range is the World's estimate (A5.6). The second ball lands
inside the first one's calculated range.
Each build function calls the Scene's public methods and nothing else, written
out in full so its explainer can show the very same code.
"""

from engine.tier0_kinematics_scalar.quantity import (
    METRE,
    METRE_PER_SECOND,
    METRE_PER_SECOND_SQUARED,
    SECOND,
    Quantity,
    decimal,
)
from engine.tier1_vectors.vector import Vector2
from engine.tier2_dynamics.units import KILOGRAM
from engine.tier5_gravitation import gravity
from engine.tier5_gravitation.units import EARTH_GM, EARTH_RADIUS, SIDEREAL_RATES
from simulation.datasets.seconds_pendulum import KATER
from simulation.presets.evidence import seconds_pendulum_length
from simulation.presets.preset import Preset


def uniform_field_from_newton(scene):
    earth_mass, earth_radius = decimal("5.972e24", KILOGRAM), decimal("6371000", METRE)
    g = gravity.surface_field(earth_mass, earth_radius, decimal("490", METRE))
    scene.set_axes(2)
    scene.set_step_size(decimal("0.01", SECOND))
    scene.set_integrator("velocity verlet")
    scene.set_gravity(Vector2(0.0 * METRE_PER_SECOND_SQUARED, -g))
    scene.set_gravitation(True)
    earth = scene.add_body(
        "Earth",
        x=Vector2(0.0 * METRE, -earth_radius),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=earth_mass,
        radius=earth_radius,
    )
    uniform = scene.add_body(
        "Ball in the uniform field",
        x=Vector2(decimal("-10", METRE), decimal("490", METRE)),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=decimal("1", KILOGRAM),
    )
    newton = scene.add_body(
        "Ball pulled by the Earth",
        x=Vector2(0.0 * METRE, decimal("490", METRE)),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=decimal("1", KILOGRAM),
    )
    scene.unregister("uniform field", earth.id)
    scene.unregister("uniform field", newton.id)
    scene.unregister("gravitation", uniform.id)
    scene.watch_position(uniform.id, 0.0 * METRE, axis=1)
    scene.stop_when(scene.watch_position(newton.id, 0.0 * METRE, axis=1))


# --- evidence: what was measured (simulation.data, A0.40) ---------------------------------

# The Earth's reference ellipsoid, GRS80: its equatorial radius, the defining constant, and the
# polar radius derived from its flattening (H. Moritz, "Geodetic Reference System 1980",
# Journal of Geodesy 74, 128-162, 2000, as tabulated at en.wikipedia.org/wiki/GRS80).
EQUATORIAL_RADIUS = decimal("6378137", METRE)
POLAR_RADIUS = decimal("6356752.3141", METRE)


def surface_pull_range():
    """What Newton's law for a sphere at rest, G M / R^2, leaves out of the pull a pendulum at
    the sea-level surface feels, as a range for g: the Earth's flattening puts the surface
    between the polar radius b and the equatorial radius a, so the pull lies between G M / a^2
    and G M / b^2 (an estimate: the equatorial pull, flattened, lies a little above G M / a^2,
    inside the range); the turning takes up to Omega^2 a of it away (A5.27, decisions 9)."""
    nominal = EARTH_GM / EARTH_RADIUS / EARTH_RADIUS
    rate = SIDEREAL_RATES["earth"]
    low = EARTH_GM / EQUATORIAL_RADIUS / EQUATORIAL_RADIUS - rate * rate * EQUATORIAL_RADIUS
    high = EARTH_GM / POLAR_RADIUS / POLAR_RADIUS
    reach = max(high.upper - nominal.value, nominal.value - low.lower)
    return nominal.widened_by(Quantity(reach, nominal.dimension))


def _kater_evidence(scene):
    """The seconds pendulum Newton's law gives at the ground, beside Kater's at London. The
    three scales Kater compared differ by 3.7 parts in 10^5, which the length's range holds,
    since his inch is not read against today's."""
    scales = [KATER[f"Kater's seconds pendulum, London, {name}"].value
              for name in ("Shuckburgh's scale", "General Roy's scale", "Bird's Parliamentary standard")]  # fmt: skip
    spread = (max(v.upper for v in scales) - min(v.lower for v in scales)) / min(
        v.lower for v in scales
    )
    length = seconds_pendulum_length(surface_pull_range())
    length = length.widened_by(Quantity(spread * length.value, length.dimension))
    return [
        (
            "Newton's law, the Earth a sphere at rest, its flattening and turning in the range",
            length,
            KATER["Kater's seconds pendulum, London, Shuckburgh's scale"],
        )
    ]


TIER5_SURFACE_PRESETS = [
    Preset(
        "UNIFORM_FIELD_FROM_NEWTON",
        "Where the uniform field comes from",
        "Two 1 kg balls dropped side by side from 490 m: one in a uniform field built from the Earth's mass and radius, 9.8192 ± 0.0010 m/s², the other pulled by Newton's law from an Earth 6371 km below. Newton's ball lands at 9.9905 s, inside the uniform ball's calculated range.",
        uniform_field_from_newton,
        focus="Ball pulled by the Earth",
        view="plane",
        strobe=None,
        tier=5,
        evidence=_kater_evidence,
    ),
]
