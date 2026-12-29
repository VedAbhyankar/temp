"""Tier 15c's presets: starlight grazing the Sun, Newton's massive particle at speed c beside the null orbit.

The build function places the Sun and a ray treated as a particle at speed c under Newton's law: Soldner's
half, the Newtonian twin of the run. The evidence function integrates the null orbit (physics/relativity/general)
and sets its deflection beside 1919 and VLBI (simulation/datasets/light_deflection.py), in standard
uncertainties (A0.40).
"""

from mathematics.core.quantity import DIMENSIONLESS, METRE, METRE_PER_SECOND, SECOND, Quantity
from mathematics.geometry.vector import Vector2
from physics.gravitation.units import GM as GM_DIMENSION
from physics.gravitation.units import SUN_GM
from physics.relativity.general import deflection, shapiro
from simulation.datasets.shapiro_delay import CASSINI_GAMMA, SHAPIRO_DELAY_DATA
from simulation.datasets.light_deflection import (
    PRINCIPE_1919,
    SOBRAL_1919,
    SUN_BENDS_LIGHT_DATA,
    VLBI_GAMMA,
)
from simulation.presets.preset import Preset

R_SUN = 6.957e8  # metres, IAU 2015 nominal (Prsa et al. 2016)
GM = float(SUN_GM.value)  # m^3/s^2, Tier 5's SUN_GM (IERS Conventions 2010, Table 1.1)
LIGHT_SPEED = 299792458.0  # m/s, exact
ZERO = 0.0 * METRE
START_DISTANCE = 30.0 * R_SUN  # the ray starts 30 solar radii along the axis, at impact parameter R_sun
ARCSECONDS_PER_RADIAN = deflection.ARCSECONDS_PER_RADIAN
CROSSING_STEPS = 500  # steps of the ray's crossing (decision A12.1): h c / b = 0.17 at the Sun


def _crossing(scene, distance):
    """The ray's crossing names the run's end (decision A12.1): the light time distance / c, at CROSSING_STEPS
    steps."""
    duration = distance / LIGHT_SPEED
    scene.set_step_size(Quantity(duration / CROSSING_STEPS, SECOND))
    scene.stop_at_time(Quantity(duration, SECOND))


def sun_bends_light(scene):
    """The Sun, and a ray at impact parameter R_sun moving at c, under Newton's law (Soldner 1801).

    The ray's GM is a unit test value, its mass being neglected (A15b.1 applies to it as a test particle);
    Soldner's deflection, 2GM/(c² b), is what the scene's path bends by."""
    scene.set_axes(2)
    scene.set_integrator("velocity verlet")  # the variational step of Newton's L (A10.9)
    scene.set_gravitation(True)  # the bodies pull each other by Newton's law: the twin of the GR run
    scene.add_body("Sun", Vector2(ZERO, ZERO), Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
                   gm=SUN_GM)  # fmt: skip
    scene.add_body("Ray", Vector2(Quantity(-START_DISTANCE, METRE), Quantity(R_SUN, METRE)),
                   Vector2(Quantity(LIGHT_SPEED, METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
                   gm=Quantity(1.0, GM_DIMENSION))  # fmt: skip
    _crossing(scene, 2.0 * START_DISTANCE)  # from 30 R_sun before the Sun to 30 R_sun past it


def _deflections():
    """Arcseconds: Soldner's Newtonian value, and the null orbit's run with its step-doubling estimate
    (A15b.4: the estimate is labelled as such), and the second-order term's size (Weinberg 1972, §8.7)."""
    soldner = deflection.soldner_deflection(GM, R_SUN, LIGHT_SPEED) * ARCSECONDS_PER_RADIAN
    run, estimate = deflection.null_deflection(GM, R_SUN, LIGHT_SPEED)
    series = deflection.first_order_deflection(GM, R_SUN, LIGHT_SPEED) + deflection.second_order_term(
        GM, R_SUN, LIGHT_SPEED)
    # A15b.4: the declared error is the larger of the step-doubling estimate and the gap to the series, near the
    # third-order term (docs/notes/tier_notes/tier15c.md); both are estimates, and the row's width is labelled so.
    error = max(abs(estimate), abs(run - series))
    return soldner, run * ARCSECONDS_PER_RADIAN, error * ARCSECONDS_PER_RADIAN


def _evidence(scene):
    """Both theories beside each measurement: Einstein's null orbit from the run, Soldner's from its closed
    form. Each prediction carries its declared error: the run's step-doubling estimate for the run, none
    for Soldner's closed form (its value is exact in the Newtonian limit)."""
    soldner, run, error = _deflections()
    data = SUN_BENDS_LIGHT_DATA
    rows = []
    for label in (SOBRAL_1919, PRINCIPE_1919):
        rows.append(("Tier 15c, the null orbit, the run's deflection (its width an estimate, A15b.4)",
                     Quantity(run, DIMENSIONLESS, radius=error), data[label]))
        rows.append(("Soldner's Newtonian half, 2GM/(c² b)",
                     Quantity(soldner, DIMENSIONLESS), data[label]))
    # VLBI measures γ: the run's own γ, and Soldner's (0), go beside it, with no radius in the comparison.
    first = deflection.first_order_deflection(GM, R_SUN, LIGHT_SPEED) * ARCSECONDS_PER_RADIAN
    gamma_run = deflection.ppn_gamma(run / ARCSECONDS_PER_RADIAN, GM, R_SUN, LIGHT_SPEED)
    rows.append(("Tier 15c, the null orbit, the run's γ (its width an estimate, A15b.4)",
                 Quantity(gamma_run, DIMENSIONLESS, radius=2.0 * error / first), data[VLBI_GAMMA]))
    rows.append(("Soldner's Newtonian half, γ = 0",
                 Quantity(0.0, DIMENSIONLESS),
                 data[VLBI_GAMMA]))
    return rows


GRAZING = shapiro.SHAPIRO_DELAY_CASSINI["b"]  # m, the ray's impact parameter at Cassini's conjunction


def shapiro_delay_cassini(scene):
    """The Sun, and a ray at Cassini's grazing height, 1.6 R_sun, starting at Earth's distance and moving at c
    toward the probe's side, under Newton's law (a particle at c, as in SUN_BENDS_LIGHT). The scene draws the
    ray's path; the delay of light is not Newtonian, and the run's numbers come from the null geodesic
    (physics/relativity/general/shapiro.py)."""
    scene.set_axes(2)
    scene.set_integrator("velocity verlet")  # the variational step of Newton's L (A10.9)
    scene.set_gravitation(True)  # the bodies pull each other by Newton's law: the twin of the GR run
    scene.add_body("Sun", Vector2(ZERO, ZERO), Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
                   gm=SUN_GM)  # fmt: skip
    scene.add_body("Ray", Vector2(Quantity(shapiro.AU, METRE), Quantity(GRAZING, METRE)),
                   Vector2(Quantity(-LIGHT_SPEED, METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
                   gm=Quantity(1.0, GM_DIMENSION))  # fmt: skip
    _crossing(scene, shapiro.SHAPIRO_DELAY_CASSINI["r_e"] + shapiro.SHAPIRO_DELAY_CASSINI["r_p"])  # Earth to the probe


def _shapiro_evidence(scene):
    """The metric's γ − 1, which is 0 (derived, no fit), beside Cassini's measured γ − 1 (A0.40)."""
    cassini = shapiro.cassini_evidence()
    return [("Tier 15c, the metric's γ − 1, derived: 0",
             Quantity(cassini["gamma_minus_one"], DIMENSIONLESS),
             SHAPIRO_DELAY_DATA[CASSINI_GAMMA])]


TIER15C_PRESETS = [
    Preset(
        "SUN_BENDS_LIGHT",
        "Starlight at the Sun's limb: 1.75 arcseconds, not Soldner's 0.88",
        "A ray at the Sun's radius, at c. Newton's law, treating light as a particle, bends 0.876 arcseconds "
        "(Soldner 1801); the null orbit of the Schwarzschild metric bends 1.751. The 1919 eclipse measured "
        "1.98 ± 0.12 (Sobral) and 1.61 ± 0.30 (Príncipe); VLBI measures γ = 0.99983 ± 0.00045, against the run's 1 within 3 × 10⁻¹⁰.",
        sun_bends_light,
        focus="Ray",
        view="plane",
        tier="15c",
        evidence=_evidence,
    ),
    Preset(
        "SHAPIRO_DELAY_CASSINI",
        "Radar past the Sun: about 256 microseconds near Cassini's conjunction",
        "A radar round trip past the Sun at superior conjunction, at an assumed geometry (the probe at 6 AU, the ray "
        "1.6 solar radii from the centre, both unverified), comes back late by 255.736 μs (the null geodesic, run, an "
        "estimate). Its γ is 1, and Cassini measured 1 + (2.1 ± 2.3) × 10⁻⁵.",
        shapiro_delay_cassini,
        focus="Ray",
        view="plane",
        tier="15c",
        evidence=_shapiro_evidence,
    ),
]

