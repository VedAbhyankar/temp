"""Tier 15b's presets: Mercury's perihelion, the Schwarzschild orbit beside Newton's twin.

The build function places the Sun and Mercury at perihelion with Newton's velocity, using the Scene's
public calls only: the Newtonian twin of the run. The evidence function computes the advance per
century from the Schwarzschild orbit (engine/tier15b_geodesics) and sets it beside Clemence's residual
(simulation/datasets/mercury_perihelion.py).
"""

import math

from engine.tier0_kinematics_scalar.quantity import (
    DIMENSIONLESS,
    METRE,
    METRE_PER_SECOND,
    Quantity,
)
from engine.tier1_vectors.vector import Vector2
from engine.tier5_gravitation.units import GM as GM_DIMENSION
from engine.tier5_gravitation.units import SUN_GM
from engine.tier15b_geodesics import orbit, perihelion
from simulation.datasets.mercury_perihelion import MERCURY_PERIHELION
from simulation.presets.preset import Preset

ASTRONOMICAL_UNIT = 149597870700.0  # metres, exact (IAU 2012 B2)
A_AU = float(MERCURY_PERIHELION["Mercury's semi-major axis, J2000"].value)
E = float(MERCURY_PERIHELION["Mercury's eccentricity, J2000"].value)
A = A_AU * ASTRONOMICAL_UNIT  # metres
GM = float(SUN_GM.value)  # m^3/s^2, IAU 2015 nominal
ZERO = 0.0 * METRE
MERCURY_GM = 2.2031868551e13  # m^3/s^2, JPL DE440 (simulation/datasets/files/jpl_astro_par.txt)
STEPS_PER_ORBIT = 2000  # RK4 steps a revolution at h; the reported run is at h/2, 4000 steps (A15b.4)


def _perihelion_velocity():
    """Newton's speed at perihelion, v^2 = GM (1 + e) / (a (1 - e)): the twin's start (A15b.1)."""
    return math.sqrt(GM * (1.0 + E) / (A * (1.0 - E)))


def mercury_perihelion(scene):
    """The Sun and Mercury at perihelion with Newton's velocity: Tier 5's two-body orbit, a closed
    ellipse whose perihelion does not advance (the Newtonian twin of the Schwarzschild run)."""
    scene.set_axes(2)
    scene.add_body("Sun", Vector2(ZERO, ZERO), Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
                   gm=SUN_GM)  # fmt: skip
    scene.add_body("Mercury", Vector2(Quantity(A * (1.0 - E), METRE), ZERO),
                   Vector2(0.0 * METRE_PER_SECOND, Quantity(_perihelion_velocity(), METRE_PER_SECOND)),
                   gm=Quantity(MERCURY_GM, GM_DIMENSION))


def _advances():
    """The Schwarzschild run's advance per century at h/2 with its declared error, and the twin's
    floor, arcseconds a century (A15b.4): the step-doubling estimate of the h/2 run's error, and the
    twin's own shift at h/2, the RK4 phase error on an orbit that closes."""
    orbit.check_test_particle(MERCURY_GM, GM)  # A15b.1: Mercury is a test particle of the Sun
    fine, estimate = perihelion.step_doubling(GM, A, E, steps_per_orbit=STEPS_PER_ORBIT)
    twin_angles, _ = perihelion.run(GM, A, E, round(perihelion.orbits_per_century(GM, A)),
                                    2 * STEPS_PER_ORBIT, relativistic=False)  # fmt: skip
    floor = perihelion.per_century_arcseconds(perihelion.advance_per_orbit(twin_angles), GM, A)
    return fine, abs(estimate) + abs(floor), floor


def _mercury_evidence(scene):
    """The Schwarzschild run and the Newtonian twin, each beside the residual after the planets.

    Einstein's 1915 orbit, from its own equation, runs a century (415 revolutions); its declared
    error is the step-doubling estimate and the twin's floor (A15b.4). The residual is Clemence's
    42.56 ± 0.94 arcseconds a century, after the planets (Clemence 1947, Table 2)."""
    residual = MERCURY_PERIHELION["Mercury's perihelion advance not explained by the planets"]  # A15b.3
    run, radius, floor = _advances()
    return [
        ("Tier 15b, the Schwarzschild orbit, from the run", Quantity(run, DIMENSIONLESS, radius=radius),
         residual),  # fmt: skip
        ("Newton's twin, the same run without GR", Quantity(0.0, DIMENSIONLESS, radius=floor),
         residual),  # fmt: skip
    ]


def _preset(key, name, description, build, focus, view="plane", evidence=None):
    return Preset(key, name, description, build, focus=focus, view=view, tier="15b",
                  evidence=evidence)  # fmt: skip


TIER15B_PRESETS = [
    _preset(
        "MERCURY_PERIHELION",
        "Mercury's perihelion: 43 arcseconds a century after the planets",
        "The Sun and Mercury on Newton's orbit, which does not advance; Einstein's orbit from the "
        "Schwarzschild metric advances about 42.98 arcseconds a century, and Clemence's residual "
        "after the planets is 42.56 ± 0.94.",
        mercury_perihelion,
        "Mercury",
        evidence=_mercury_evidence,
    ),
]
