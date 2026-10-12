"""Tier 15d's presets: the Hulse-Taylor pulsar's orbit, run as Newton's two-body problem, and its
orbital decay as the quadrupole formula predicts it, set beside the measurement.

The scene is Tier 5's two-body orbit with the pulsar's masses and the orbit's period and
eccentricity (simulation/datasets/hulse_taylor.py): two orbits, which keep their period. The
decay is the engine's prediction (engine/tier15d_waves), the cumulative periastron shift from
1975 is its parabola (engine/tier15d_waves/inspiral.py). Each build function calls the Scene's
public methods and nothing else.
"""

import math

from engine.tier0_kinematics_scalar.quantity import (
    DIMENSIONLESS,
    METRE,
    METRE_PER_SECOND,
    SECOND,
    Quantity,
    decimal,
)
from engine.tier1_vectors.vector import Vector2
from engine.tier5_gravitation.units import SUN_GM
from engine.tier15d_waves.hulse_taylor import (
    ADVANCE,
    ECCENTRICITY,
    EINSTEIN_DELAY,
    MASS_COMPANION,
    MASS_PULSAR,
    PERIOD,
)
from engine.tier15d_waves.inspiral import timing_period_derivative
from simulation.datasets.hulse_taylor import HULSE_TAYLOR
from simulation.presets.preset import Preset

STEP = decimal("120", SECOND)  # two minutes: about 233 steps in an orbit of 7.75 h
ORBITS = 1  # the scene runs one orbit: the period is the same at each periastron
NEWTON = Quantity(0.0, DIMENSIONLESS)  # Tier 5: energy conservation fixes a, so Ṗ = 0 exactly


def _total_mass():
    return MASS_PULSAR.value + MASS_COMPANION.value


def _relative_orbit():
    """The relative orbit at periastron: its separation and speed, in SI, from Kepler's law."""
    gm = SUN_GM.value * _total_mass()
    a = (gm * (PERIOD.value / (2.0 * math.pi)) ** 2) ** (1.0 / 3.0)  # a³ = G M (P/2π)²
    e = ECCENTRICITY.value
    r_p = a * (1.0 - e)
    v_p = math.sqrt(gm * (1.0 + e) / r_p)  # the vis-viva speed at periastron
    return r_p, v_p


def hulse_taylor_decay(scene):
    """Two bodies of the pulsar's masses in the centre-of-mass frame, at periastron, with the
    relative orbit's speed, under Newton's gravity, run for two orbits."""
    r_p, v_p = _relative_orbit()
    m1, m2 = MASS_PULSAR.value, MASS_COMPANION.value
    total = m1 + m2
    scene.set_axes(2)
    scene.set_step_size(STEP)
    scene.set_integrator("velocity verlet")
    scene.set_gravitation(True)
    # each body moves about the centre of mass, the other way from the other, by its mass ratio
    place_1 = Vector2(Quantity(m2 / total * r_p, METRE), Quantity(0.0, METRE))
    place_2 = Vector2(Quantity(-m1 / total * r_p, METRE), Quantity(0.0, METRE))
    along_y_1 = Quantity(m2 / total * v_p, METRE_PER_SECOND)
    along_y_2 = Quantity(-m1 / total * v_p, METRE_PER_SECOND)
    velocity_1 = Vector2(Quantity(0.0, METRE_PER_SECOND), along_y_1)
    velocity_2 = Vector2(Quantity(0.0, METRE_PER_SECOND), along_y_2)
    scene.add_body("Pulsar", x=place_1, v=velocity_1, gm=SUN_GM * MASS_PULSAR)
    scene.add_body("Companion", x=place_2, v=velocity_2, gm=SUN_GM * MASS_COMPANION)
    scene.stop_at_time(Quantity(ORBITS * PERIOD.value, SECOND))


def _decay_evidence(scene):
    """The intrinsic orbital decay beside Tier 5's zero and Tier 15d's prediction."""
    measurement = HULSE_TAYLOR["intrinsic period derivative Ṗ_b^intr"]
    prediction = timing_period_derivative(ADVANCE, EINSTEIN_DELAY, PERIOD, ECCENTRICITY)
    return [
        ("Tier 5: Newton's two-body orbit keeps its period, Ṗ_b = 0", NEWTON, measurement),
        ("Tier 15d: the quadrupole formula, Peters and Mathews", prediction, measurement),
    ]


def _preset(key, name, description, build, focus, evidence=None):
    return Preset(
        key, name, description, build, focus=focus, view="plane", tier="15d", evidence=evidence
    )


TIER15D_PRESETS = [
    _preset(
        "HULSE_TAYLOR_DECAY",
        "The Hulse-Taylor pulsar's orbit shrinks",
        "PSR B1913+16 circles its companion in 7.75 h; Newton's orbit keeps its period, while the "
        "quadrupole formula predicts the decay that the timing measured, to about one σ.",
        hulse_taylor_decay,
        focus="Pulsar",
        evidence=_decay_evidence,
    ),
]
