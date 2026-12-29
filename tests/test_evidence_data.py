"""The measured data behind Tiers 2 to 7's presets: each figure as its source prints it.

Each test reads a figure back from its dataset and checks it against the source's own words,
quoted in the Source's `where`, so a figure that drifts from its source fails here; and checks
that a preset sets each theory's prediction beside it with the verdict the lesson reports.
"""

import math

from mathematics.core.quantity import Dimension

from simulation import presets
from simulation.observables import readings
from simulation.datasets import find


def _rows(key, run=False):
    preset = presets.find_preset(key)
    scene = presets.load(preset)
    if run:
        scene.run()
    return [(row["theory"], row["label"], row["verdict"]) for row in readings.evidence(scene, preset)]


def test_every_new_figure_names_its_source_and_where_in_it_the_figure_stands():
    for key in ("FALLING", "COLLISIONS"):
        for measurement in find(key).measurements.values():
            source = measurement.source
            assert source.citation and source.where and source.url, measurement.label


def test_newtons_pendulums_and_microscope_as_printed():
    falling = find("FALLING")
    newton = falling["Newton's pendulums, eta"]
    assert newton.value.value == 0.001 and "thousandth part of the whole" in newton.source.where
    eta = falling["MICROSCOPE, eta(Ti, Pt)"]
    assert "[-1.5 +- 2.3 (stat) +- 1.5 (syst)] x 10^-15" in eta.source.where
    assert eta.value.value == -1.5e-15
    assert abs(eta.sigma.value - math.hypot(2.3e-15, 1.5e-15)) < 1e-30
    platinum, titanium = falling["MICROSCOPE's platinum mass"], falling["MICROSCOPE's titanium mass"]
    assert "0.401706 kg" in platinum.source.where and platinum.value.value == 0.401706
    assert "0.300939 kg" in titanium.source.where and titanium.value.value == 0.300939


def test_newtons_scholium_as_printed():
    collisions = find("COLLISIONS")
    limit = collisions["Newton's pendulums, the changes of motion unequal by"]
    assert "8, 12, or 16 feet" in limit.source.where and "an error of 3 inches" in limit.source.where
    assert limit.value.value == 3 / 96
    assert "about 5 to 9" in limit.source.where and "about 15 to 16" in limit.source.where
    assert abs(collisions["Wool, restitution"].value.value - 5 / 9) < 1e-15
    assert collisions["Glass, restitution"].value.value == 0.9375
    assert collisions["Wool, restitution"].sigma is None


def test_aristotle_disagrees_with_microscope_and_newtons_pendulums_cannot_tell_them_apart():
    rows = _rows("MASSES_FALL_TOGETHER")
    verdicts = {(theory.split(",")[0], label.split(",")[0]): v for theory, label, v in rows}
    assert verdicts[("Newton", "MICROSCOPE")] == "agrees"
    assert verdicts[("Aristotle", "MICROSCOPE")] == "disagrees"
    assert {v for (t, m), v in verdicts.items() if m == "Newton's pendulums"} == {"allowed"}


def test_pushes_without_the_third_law_are_excluded_by_newtons_pendulums_run_or_not():
    for run in (False, True):
        assert _rows("SKATERS_PUSH_APART", run)[0][2] == "allowed"
        assert _rows("SKATERS_WITHOUT_THE_THIRD_LAW", run)[0][2] == "excluded"
        assert _rows("PAIR_PUSHES_ITSELF", run)[0][2] == "excluded"


def test_galileos_folios_as_printed_and_their_powers_refitted():
    galileo = find("GALILEO")
    for n, d in zip(range(1, 9), ("32", "130", "298", "526", "824", "1192", "1620", "2104")):
        reading = galileo[f"Folio 107v, distance in time {n}"]
        assert reading.value.value == float(d) and d in reading.source.where
    for h, d in (("1000", "1500"), ("828", "1340"), ("800", "1328"), ("600", "1172"), ("300", "800")):
        reading = galileo[f"Folio 116v, distance from height {h}"]
        # printed to the whole punto: sigma is the least count, 1/(2 sqrt 3) punti (data.md)
        assert reading.value.value == float(d) and reading.basis == "least count"
        assert abs(reading.sigma.value - 1 / (2 * 3 ** 0.5)) < 1e-12
    assert "1500, 1340, 1328, 1172, 800 punti" in reading.source.where
    squares = galileo["Folio 107v, the power of the time"]
    assert abs(squares.value.value - 2.0141) < 1e-4 and abs(squares.sigma.value - 0.0036) < 1e-4
    root = galileo["Folio 116v, the power of the height"]
    assert abs(root.value.value - 0.5152) < 1e-4 and abs(root.sigma.value - 0.0148) < 1e-4


def test_folio_116v_keeps_energy_and_refuses_a_speed_in_proportion_to_height():
    assert [v for _, _, v in _rows("DROP_ENERGY")] == ["agrees", "disagrees"]


def test_collisions_keep_momentum_within_newtons_bound_and_his_ratios_decide_nothing():
    for key in ("STOP_SHOT", "GLIDERS_EXCHANGE", "GLIDERS_STICK"):
        for run in (False, True):
            assert [v for _, _, v in _rows(key, run)] == ["allowed", "undecided"], key


def test_the_planets_and_cavendish_as_printed():
    orbits = find("ORBITS")
    for name, a, t in (("Mercury", "57.909", "87.969"), ("Jupiter", "778.479", "4332.589"),
                       ("Neptune", "4514.953", "60189.018")):  # fmt: skip
        axis, period = orbits[f"{name}'s semimajor axis, 10^6 km"], orbits[f"{name}'s sidereal period, days"]
        assert axis.value.value == float(a) and period.value.value == float(t)
        assert f"{a} and {t}" in axis.source.where and "Sidereal orbit period" in axis.source.where
    power = orbits["The planets' periods, the power of the semimajor axis"]
    assert abs(power.value.value - 1.4990) < 1e-4 and abs(power.sigma.value - 0.0006) < 1e-4
    density = find("DENSITY")
    cavendish = density["Cavendish, the Earth's density over water's"]
    assert "5.48 times greater" in cavendish.source.where and "more than ,38" in cavendish.source.where
    assert cavendish.value.value == 5.48 and abs(cavendish.sigma.value - 0.38 / math.sqrt(3)) < 1e-12
    assert "4 1/2 times" in cavendish.source.where
    assert density["Maskelyne's Schehallien, as Cavendish reports it"].value.value == 4.5


def test_waters_density_range_is_tanakas_formula_over_zero_to_forty_degrees():
    from simulation.datasets.density import WATER, water_density

    assert abs(water_density(3.983035) - 999.97495) < 1e-6  # the formula's greatest value
    assert abs(water_density(0.0) - 999.84283) < 1e-4 and abs(water_density(40.0) - 992.21521) < 1e-4
    assert WATER.lower <= water_density(40.0) and WATER.upper >= water_density(3.983035)
    assert WATER.upper - WATER.lower < 7.8 and WATER.dimension == Dimension(length=-3, mass=1)


def test_the_inverse_square_keeps_keplers_third_law_and_cavendish_agrees_with_todays_g():
    assert [v for _, _, v in _rows("MERCURY_ELLIPSE")] == ["agrees", "disagrees"]
    assert [v for _, _, v in _rows("BALLS_PULL_AS_THEY_FALL")] == ["agrees", "undecided"]


def test_folio_107v_refuses_a_uniform_speed_and_holds_the_law_of_squares_in_tension():
    assert [v for _, _, v in _rows("BLOCK_ON_A_FRICTIONLESS_SLOPE")] == ["in tension", "disagrees"]


def test_katers_twelve_sets_as_printed_and_the_seconds_pendulum_inside_the_spheres_range():
    from simulation.datasets.seconds_pendulum import READINGS

    kater = find("KATER")
    shuckburgh = kater["Kater's seconds pendulum, London, Shuckburgh's scale"]
    assert "39,13860" in shuckburgh.source.where and "'Mean 39.13829'" in shuckburgh.source.where
    assert abs(shuckburgh.value.value - 39.13860 * 0.0254) < 1e-12
    mean = sum(float(text) for _, text in READINGS) / len(READINGS)
    spread = math.sqrt(sum((float(t) - mean) ** 2 for _, t in READINGS) / (len(READINGS) - 1))
    assert abs(shuckburgh.sigma.value - spread / math.sqrt(len(READINGS)) * 0.0254) < 1e-12
    assert shuckburgh.basis.startswith("scatter of the twelve runs")
    assert max(abs(float(t) - 39.13829) for _, t in READINGS) < 0.0003  # Kater's bound, each run
    assert abs(kater["Kater's latitude, degrees north"].value.value - (51 + 31 / 60 + 8.4 / 3600)) < 1e-12
    assert len(READINGS) == 12 and abs(mean - 39.13829) < 1e-4
    assert kater["Kater's seconds pendulum, London, General Roy's scale"].sigma is None
    assert [v for _, _, v in _rows("UNIFORM_FIELD_FROM_NEWTON")] == ["agrees"]


def test_allens_balls_as_printed_and_the_scenes_restitution_beside_them():
    from simulation.datasets.bounces import BASKETBALL, TENNIS

    bounces = find("BOUNCES")
    assert len(BASKETBALL) == 15 and len(TENNIS) == 7 and len(bounces.measurements) == 22
    best = bounces["Basketball at 27.7 psi, restitution"]
    assert best.value.value == 0.869 and best.sigma.value == 0.018
    assert "Table I" in best.source.where and "2.05 m" in best.source.where
    cold = bounces["Tennis ball at 251 K, restitution"]
    assert cold.value.value == 0.447 and cold.sigma.value == 0.023
    assert [v for _, _, v in _rows("BALL_BOUNCES_BACK")] == ["in tension", "disagrees"]
    lower = [v for _, _, v in _rows("BALL_BOUNCES_LOWER")]
    assert lower == ["disagrees", "disagrees", "agrees", "disagrees"]
    assert [v for _, _, v in _rows("BALL_BOUNCES_ON_THE_MOON")] == lower


def test_apollo_17s_gravimeter_as_printed_and_the_moons_sphere_carried_to_the_site_misses_it():
    gravity = find("LUNAR_GRAVITY")
    site = gravity["Apollo 17 gravimeter, the pull at the lunar module's site"]
    assert "162 694.6" in site.source.where and "+-5 mgal" in site.source.where
    assert abs(site.value.value - 1.626946) < 1e-9 and abs(site.sigma.value - 5e-5) < 1e-12
    second = gravity["Apollo 17 gravimeter, the second value after the third moonwalk"]
    assert abs(second.value.value - 1.627015) < 1e-9 and second.sigma is None
    radius = gravity["Apollo 17 lunar module site, the distance from the Moon's centre of mass"]
    assert radius.value.value == 1734773.9 and abs(radius.sigma.value - 1.64012) < 1e-4
    assert "Table 3" in radius.source.where and "Earth and Space Science" in radius.source.citation
    assert [v for _, _, v in _rows("CRATE_ON_THE_MOON")] == ["disagrees"]


def test_newtons_moon_test_as_printed_and_the_probes_minute_beside_it():
    moon = find("NEWTON_MOON")
    fall = moon["Newton's moon test, the Moon's fall in one minute"]
    # sigma is his distance's: 2 sigma_d / d, the scatter of the five astronomers with Tycho's
    # corrected (the mean's standard deviation), the fall going as 1 / d^2 (data.md, Newton's moon)
    assert "15 feet, 1 inch, and 1 line" in fall.source.where and fall.basis == "distance's scatter, propagated"
    spread = (sum((v - 300.2333333333 / 5) ** 2 for v in (59, 60, 60 + 1 / 3, 60.4, 60.5)) / 4 / 5) ** 0.5
    assert abs(fall.sigma.value - fall.value.value * 2 * spread / 60) < 1e-9
    foot = 4500 / 13853
    assert abs(fall.value.value - (15 + 13 / 144 + 4 / 9 / 144) * foot) < 1e-12  # 1 line 4/9
    assert "1 line 4/9" in fall.source.where and "8 lines 1/2" in fall.source.where
    surface = moon["Newton's moon test, a body's fall at the Earth's surface in one second"]
    assert abs(surface.value.value - (15 + 13 / 144 + 7 / 9 / 144) * foot) < 1e-12  # 1 line 7/9
    pendulum = moon["Newton's moon test, Huygens's seconds pendulum at Paris"]
    assert abs(pendulum.value.value - (3 + 8.5 / 144) * foot) < 1e-12
    # Huygens's rule, the fall in a second is pi^2 / 2 of the pendulum, holds to Newton's digits
    assert abs(math.pi**2 / 2 * pendulum.value.value - surface.value.value) < 1e-5
    assert moon["Newton's moon test, the Moon's distance in the Earth's semi-diameters"].value.value == 60
    rows = _rows("FALL_FROM_THE_MOONS_DISTANCE")
    # the comparison is at Newton's distance (60 Picard radii), where the probe's law and his fall
    # agree within his distance's about 1 per cent
    assert [v for _, _, v in rows] == ["agrees"]


def test_the_drag_bound_is_the_closed_form_of_the_ball_dropped_through_air():
    """Integrate the fall and the rise under the bound's own drag, a step at a time, and read
    sqrt(h_a / h_b) off the heights: it is the formula's value."""
    from mathematics.core.quantity import DIMENSIONLESS, decimal
    from simulation.datasets.bounces import DROP_HEIGHT
    from simulation.presets import bounce_drag
    from simulation.presets.tier5_surface import surface_pull_range

    pull = surface_pull_range()
    terms = bounce_drag.drag_terms("basketball", pull)
    e, g, a0 = 0.8, pull.value, terms.excess_over_g * pull.lower
    height, step = DROP_HEIGHT.value, 1e-6

    def slow(v):
        return g + a0 + terms.kappa * v * v

    z, v = height, 0.0
    while z > 0.0:  # the fall, to the floor
        v += (g - a0 - terms.kappa * v * v) * step
        z -= v * step
    v *= e
    top = 0.0
    while v > 0.0:  # the rise, to the top
        v -= slow(v) * step
        top += v * step
    got = math.sqrt(top / height)
    # the closed form has pull.lower in a0 / g: use its own g so the two compare
    own = bounce_drag.DragTerms("basketball", terms.kappa, a0 / g, 0, 0, 0, 0)
    assert abs(got - bounce_drag.height_ratio_root(e, own)) < 1e-4
    least = bounce_drag.rebound_range(decimal("0.8", DIMENSIONLESS), terms)
    assert least.lower - 1e-5 < got < least.upper < 0.8 + 1e-9  # the Euler steps err by 1e-6
    assert 0.04 < terms.kappa * height < 0.05  # 4 to 5 percent of the drop's energy, a ball's size


def test_the_correlations_force_rises_with_the_reynolds_number_where_the_bound_needs_it():
    from simulation.presets import bounce_drag
    from simulation.presets.tier5_surface import surface_pull_range

    drag = bounce_drag.sphere_drag_coefficient
    res = [1e-3 * 10 ** (i * 8.3 / 20000) for i in range(20001)]  # 1e-3 to 2e5
    forces = [re * drag(re) for re in res]
    assert all(later >= earlier for earlier, later in zip(forces, forces[1:]))
    for ball in ("basketball", "tennis"):
        terms = bounce_drag.drag_terms(ball, surface_pull_range())
        assert terms.top < bounce_drag.REYNOLDS_CEILING
        assert 0.39 < terms.coefficient < 0.44 and terms.force < 1e-4
    assert abs(drag(1e3) - 0.4838) < 1e-4 and abs(drag(1e5) - 0.4257) < 1e-4


def test_the_balls_limits_as_the_rulebooks_print_them():
    limits = find("BALL_LIMITS")
    basketball = limits["FIBA size 7 basketball, the greatest circumference"]
    assert "Circumference 750 - 770 mm" in basketball.source.where
    assert abs(basketball.value.value - 0.770) < 1e-12
    mass = limits["FIBA size 7 basketball, the least mass"]
    assert "Weight 580 - 620 g" in mass.source.where and abs(mass.value.value - 0.580) < 1e-12
    tennis = limits["ITF tennis ball, the greatest size (type 3)"]
    assert "7.00-7.30 cm" in tennis.source.where and abs(tennis.value.value - 0.0730) < 1e-12
    assert abs(limits["ITF tennis ball, the least mass"].value.value - 0.056) < 1e-12
    assert basketball.sigma is None and tennis.sigma is None


def test_the_drag_bound_takes_the_largest_lightest_regulation_ball_and_more_drag_lowers_it():
    # A7.22: each ball is a smooth sphere at its rules' greatest size and least mass; a greater
    # drag (a smaller or heavier ball would give less, seams or felt more) lowers the bound.
    from mathematics.core.quantity import DIMENSIONLESS, decimal
    from simulation.presets import bounce_drag
    from simulation.presets.tier5_surface import surface_pull_range

    diameter, mass = bounce_drag._ball("basketball")
    assert abs(diameter * math.pi - 0.770) < 1e-9 and abs(mass - 0.580) < 1e-12
    diameter, mass = bounce_drag._ball("tennis")
    assert abs(diameter - 0.0730) < 1e-12 and abs(mass - 0.056) < 1e-12
    terms = bounce_drag.drag_terms("basketball", surface_pull_range())
    one = decimal("1", DIMENSIONLESS)
    least = bounce_drag.rebound_range(one, terms).lower
    more = bounce_drag.DragTerms("basketball", terms.kappa * 1.4, terms.excess_over_g, 0, 0, 0, 0)
    assert bounce_drag.rebound_range(one, more).lower < least < 1.0
