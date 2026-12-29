"""Tier 15b's presets: Mercury's perihelion, the Schwarzschild orbit beside Newton's twin.

The build function places the Sun and Mercury at perihelion with Newton's velocity, using the Scene's
public calls only: the Newtonian twin of the run. The evidence function computes the advance per
century from the Schwarzschild orbit (physics/relativity/general) and sets it beside Clemence's residual
(simulation/datasets/mercury_perihelion.py).
"""

import math

from mathematics.core.quantity import DIMENSIONLESS, METRE, METRE_PER_SECOND, SECOND, Quantity
from mathematics.geometry.vector import Vector2
from physics.gravitation.units import GM as GM_DIMENSION
from physics.gravitation.units import SUN_GM
from physics.relativity.general import orbit, perihelion
from simulation.datasets.mercury_perihelion import MERCURY_PERIHELION
from simulation.datasets.third_law import gm_planet
from simulation.presets.preset import Preset

ASTRONOMICAL_UNIT = 149597870700.0  # metres, exact (IAU 2012 B2)
A_AU = float(MERCURY_PERIHELION["Mercury's semi-major axis, J2000"].value.value)  # A0.48: midpoint
E = float(MERCURY_PERIHELION["Mercury's eccentricity, J2000"].value.value)  # A0.48: midpoint
A = A_AU * ASTRONOMICAL_UNIT  # metres
GM = float(SUN_GM.value)  # m^3/s^2, IAU 2015 nominal
ZERO = 0.0 * METRE
MERCURY_GM = gm_planet("Mercury").value  # m^3/s^2, JPL DE440, the record of simulation/datasets/third_law.py
STEPS_PER_ORBIT = 2000  # RK4 steps a revolution at h; the reported run is at h/2, 4000 steps (A15b.4)
SCENE_STEPS = 1000  # the Scene's Newtonian twin, one revolution (decision A12.1): h omega at periapsis <= 0.05


def _perihelion_velocity():
    """Newton's speed at perihelion, v^2 = GM (1 + e) / (a (1 - e)): the twin's start (A15b.1)."""
    return math.sqrt(GM * (1.0 + E) / (A * (1.0 - E)))


def _revolution(gm_total, a, steps):
    """One revolution of Newton's ellipse, run at `steps` steps (decision A12.1): Kepler's third law,
    T = 2 pi sqrt(a^3 / (G (M + m))), names the run's end; the step is T / steps."""
    period = 2.0 * math.pi * math.sqrt(a ** 3 / gm_total)
    return Quantity(period / steps, SECOND), Quantity(period, SECOND)


def mercury_perihelion(scene):
    """The Sun and Mercury at perihelion with Newton's velocity: Tier 5's two-body orbit, a closed
    ellipse whose perihelion does not advance (the Newtonian twin of the Schwarzschild run). The run is one
    revolution of SCENE_STEPS steps."""
    scene.set_axes(2)
    scene.set_integrator("velocity verlet")  # the variational step of Newton's L (A10.9)
    scene.set_gravitation(True)  # the bodies pull each other by Newton's law: the twin of the GR run
    step, period = _revolution(GM + MERCURY_GM, A, SCENE_STEPS)
    scene.set_step_size(step)
    scene.add_body("Sun", Vector2(ZERO, ZERO), Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
                   gm=SUN_GM)  # fmt: skip
    scene.add_body("Mercury", Vector2(Quantity(A * (1.0 - E), METRE), ZERO),
                   Vector2(0.0 * METRE_PER_SECOND, Quantity(_perihelion_velocity(), METRE_PER_SECOND)),
                   gm=Quantity(MERCURY_GM, GM_DIMENSION))
    scene.stop_at_time(period)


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
    # The radii below are estimates (A15b.4): the step-doubling estimate and the twin's floor, held in a range's
    # field with no proof of enclosure (docs/notes/rigor/archive/tier15b_audit.md, D5); each row's name labels its width.
    return [
        ("Tier 15b, the Schwarzschild orbit, from the run (its width an estimate, A15b.4)",
         Quantity(run, DIMENSIONLESS, radius=radius), residual),  # fmt: skip
        ("Newton's twin, the same run without GR (its width the run's floor, an estimate)",
         Quantity(0.0, DIMENSIONLESS, radius=floor), residual),  # fmt: skip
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


BLACK_HOLE_SUN_MASSES = 10.0  # the black hole's mass, in solar masses (the Sun's GM times ten)
BLACK_HOLE_GM = BLACK_HOLE_SUN_MASSES * GM  # m^3/s^2
LIGHT_SPEED = 299792458.0  # m/s, exact
SCHWARZSCHILD_RADIUS = 2.0 * BLACK_HOLE_GM / (LIGHT_SPEED * LIGHT_SPEED)  # r_s, metres
BH_ECCENTRICITY = 0.7  # periapsis at 4 r_s: a = 4 r_s / (1 − e), above the ISCO (λ = 3.4 > 3)
BH_SEMI_MAJOR_AXIS = 4.0 * SCHWARZSCHILD_RADIUS / (1.0 - BH_ECCENTRICITY)  # metres


def black_hole_orbits(scene):
    """A test particle at periapsis, 4 r_s from a 10 solar-mass black hole, with Newton's speed.

    The Scene integrates Newton's law: the black hole's pull alone, with its GM. The Schwarzschild
    precession of the same orbit comes from the engine's run (physics/relativity/general), in the explainer."""
    speed = math.sqrt(BLACK_HOLE_GM * (1.0 + BH_ECCENTRICITY) / (BH_SEMI_MAJOR_AXIS * (1.0 - BH_ECCENTRICITY)))
    scene.set_axes(2)
    scene.set_integrator("velocity verlet")  # the variational step of Newton's L (A10.9)
    scene.set_gravitation(True)  # the bodies pull each other by Newton's law: the twin of the GR run
    step, period = _revolution(BLACK_HOLE_GM + 1.0, BH_SEMI_MAJOR_AXIS, SCENE_STEPS)
    scene.set_step_size(step)
    scene.add_body("Black hole", Vector2(ZERO, ZERO), Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
                   gm=Quantity(BLACK_HOLE_GM, GM_DIMENSION))  # fmt: skip
    scene.add_body("Test particle", Vector2(Quantity(4.0 * SCHWARZSCHILD_RADIUS, METRE), ZERO),
                   Vector2(0.0 * METRE_PER_SECOND, Quantity(speed, METRE_PER_SECOND)),
                   gm=Quantity(1.0, GM_DIMENSION))  # fmt: skip (its GM, 1 m^3/s^2, is 10^-21 of the hole's)
    scene.stop_at_time(period)  # one revolution of Newton's ellipse (decision A12.1)


BLACK_HOLE_PRESETS = [
    _preset(
        "BLACK_HOLE_ORBITS",
        "A 10 solar-mass black hole: an orbit at 4 r_s precesses strongly",
        "A test particle at periapsis 4 r_s from a 10 solar-mass black hole; Newton's law keeps its "
        "ellipse, and the Schwarzschild orbit precesses by 259 degrees a revolution, against 79 from "
        "the first-order formula.",
        black_hole_orbits,
        "Test particle",
    ),
]
