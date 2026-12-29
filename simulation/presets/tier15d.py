"""Tier 15d's presets: the Hulse-Taylor pulsar's orbit, run as Newton's two-body problem, and its
orbital decay as the quadrupole formula predicts it, set beside the measurement.

The scene is Tier 5's two-body orbit with the pulsar's masses and the orbit's period and
eccentricity (simulation/datasets/hulse_taylor.py): two orbits, which keep their period. The
decay is the engine's prediction (physics/relativity/general), the cumulative periastron shift from
1975 is its parabola (physics/relativity/general/inspiral.py). Each build function calls the Scene's
public methods and nothing else.
"""

import math

from mathematics.core.quantity import (
    DIMENSIONLESS,
    METRE,
    METRE_PER_SECOND,
    SECOND,
    Quantity,
    decimal,
)
from mathematics.geometry.vector import Vector2
from physics.gravitation.units import SUN_GM
from simulation.datasets.hulse_taylor import (
    ADVANCE,
    ECCENTRICITY,
    EINSTEIN_DELAY,
    MASS_COMPANION,
    MASS_PULSAR,
    PERIOD,
)
from physics.relativity.general.chirp import BREAKDOWN_V_OVER_C, HERTZ, time_to_coalescence
from physics.relativity.general.inspiral import timing_period_derivative
from simulation.datasets.gw150914 import PRINTED_RISE, detector_chirp_mass, detector_masses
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


GW_FREQUENCY = 35.0  # Hz, the detector frame: the gravitational-wave frequency where the signal starts
GW_STEP = decimal("0.0001", SECOND)  # 0.1 ms: about 570 steps in an orbit of 57 ms
GW_ORBITS = 2  # two orbits: Newton's orbit keeps its radius, so the sweep itself is not in the scene


def gw150914_chirp(scene):
    """Two black holes of GW150914's detector-frame masses, on a circular orbit whose gravitational-wave
    frequency is 35 Hz, under Newton's gravity, for two orbits. Tier 5's orbit keeps its radius: the sweep to
    coalescence is the leading-order formula, shown beside the run."""
    m1, m2 = detector_masses()
    total = m1 + m2
    omega = math.pi * GW_FREQUENCY  # ω = 2π f_orb = π f_gw
    a = (SUN_GM.value * total / omega**2) ** (1.0 / 3.0)  # Kepler's third law: a³ = G M / ω²
    v = omega * a  # the circular orbit's relative speed
    scene.set_axes(2)
    scene.set_step_size(GW_STEP)
    scene.set_integrator("velocity verlet")
    scene.set_gravitation(True)
    place_1 = Vector2(Quantity(m2 / total * a, METRE), Quantity(0.0, METRE))
    place_2 = Vector2(Quantity(-m1 / total * a, METRE), Quantity(0.0, METRE))
    velocity_1 = Vector2(Quantity(0.0, METRE_PER_SECOND), Quantity(m2 / total * v, METRE_PER_SECOND))
    velocity_2 = Vector2(Quantity(0.0, METRE_PER_SECOND), Quantity(-m1 / total * v, METRE_PER_SECOND))
    scene.add_body("Primary", x=place_1, v=velocity_1, gm=SUN_GM * Quantity(m1, DIMENSIONLESS))
    scene.add_body("Secondary", x=place_2, v=velocity_2, gm=SUN_GM * Quantity(m2, DIMENSIONLESS))
    scene.stop_at_time(Quantity(GW_ORBITS * 2.0 * math.pi / omega, SECOND))


def gw150914_evidence(scene):
    """The leading order's time from 35 Hz to coalescence, beside the printed rise over 0.2 s. A15d.3 refuses the
    leading order above 3.8 Hz for this binary; the row takes it past that, up to BREAKDOWN_V_OVER_C, to show it
    outside its controlled range. The printed figure has no uncertainty and spans 35 to 150 Hz: undecided."""
    tau = time_to_coalescence(  # A15d.3: the widest bound, named; the controlled one refuses 35 Hz
        detector_chirp_mass(), Quantity(GW_FREQUENCY, HERTZ), bound=BREAKDOWN_V_OVER_C
    )
    return [("Tier 15d: the leading order's time from 35 Hz to coalescence", tau, PRINTED_RISE)]


def gw150914_track(scene):
    """GW150914's binary at 35 Hz, as gw150914_chirp: the frequency track's orders and their bands are read by
    waveform.py's order_limit_frequency and sweep_rate, and shown in the explainer (A15d.4)."""
    gw150914_chirp(scene)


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
    _preset(
        "GW150914_CHIRP",
        "GW150914's chirp: the signal from 35 Hz to coalescence",
        "Two black holes of GW150914's masses circle at 35 Hz of gravitational waves, at v/c = 0.34. The "
        "leading-order sweep is controlled only below 3.8 Hz; taken past that, it gives 0.165 s from 35 Hz to "
        "coalescence, its first correction is +44 % and its next −77 %: the printed 0.2 s cannot test it.",
        gw150914_chirp,
        focus="Primary",
        evidence=gw150914_evidence,
    ),
    _preset(
        "GW150914_TRACK",
        "GW150914's frequency track: leading, 1PN and 1.5PN, and where each holds",
        "The same binary at 35 Hz of gravitational waves. The frequency track through 1.5PN, each order's band of "
        "validity by A15d.3's 10 % criterion: the leading order holds to 3.8 Hz, the 1PN order to 5.1 Hz and the "
        "1.5PN order is refused from 6.4 Hz, where its series stops decreasing, so the "
        "detected band from 35 to 150 Hz lies beyond the post-Newtonian expansion.",
        gw150914_track,
        focus="Primary",
    ),
]
