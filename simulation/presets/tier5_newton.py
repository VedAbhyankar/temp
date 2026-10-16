"""Tier 5's presets of Newton's world: the scenes of Kepler's, Galileo's, Romer's and Newton's
time, each set beside the figures of its time and of ours (docs/plans/scenarios.md).

The six planets Kepler knew circle the Sun from the places JPL's mean elements give their
perihelia; a universe whose gravitation falls as 1 / r³ keeps a third law of its own, the
fourth power. Each build function calls the Scene's public methods and nothing else, written
out in full so its explainer can show the very same code. Each evidence function reads the
scene's universe and sets each law's prediction beside the measured figures (A0.40).
"""

from engine.tier0_kinematics_scalar.quantity import (
    DIMENSIONLESS,
    between,
    Quantity,
    METRE,
    METRE_PER_SECOND,
    SECOND,
    decimal,
    sqrt,
)
from engine.tier1_vectors.angles import PI
from engine.tier1_vectors.vector import Vector2
from engine.tier2_dynamics.units import KILOGRAM
from engine.tier5_gravitation.fields import INVERSE_SQUARE
from engine.tier5_gravitation.units import (
    EARTH_GM,
    EARTH_MOON_GM,
    EARTH_RADIUS,
    JUPITER_GM,
    MARS_GM,
    MERCURY_GM,
    SATURN_GM,
    SIDEREAL_RATES,
    SUN_GM,
    VENUS_GM,
)
from simulation.datasets.third_law import (
    ASTRONOMICAL_UNIT,
    GM_SUN,
    PLANETS,
    THIRD_LAW,
    jpl_axis,
    jpl_period,
    kepler_distance,
    kepler_period,
)
from simulation.datasets.earth_shape import (
    EARTH_SHAPE,
    HUYGENS_RATIO,
    NEWTON_RATIO,
    ratio_flattening,
)
from simulation.datasets.light_speed import C
from simulation.datasets.roemer import ROEMER
from simulation.datasets.tycho import NUMERALS, OPPOSITIONS, TYCHO_MARS, predicted
from simulation.datasets.moons import (
    GALILEAN_MOONS,
    MOONS,
    fact_sheet_axis,
    fact_sheet_period,
    newton_period,
)
from simulation.presets.preset import Preset

TWO = decimal("2", DIMENSIONLESS)


def _power_of(ratio, power):
    """ratio^((power + 1) / 2): the period's growth with the distance in a universe whose
    gravitation falls as 1 / r^power (A5.3), for power 2, 3 or 4."""
    halves = power + 1  # the exponent in halves: 3, 4 or 5
    whole = ratio ** (halves // 2)
    return whole * sqrt(ratio) if halves % 2 else whole


def third_law_evidence(scene):
    """Each planet's period as the scene's universe predicts it, beside Kepler's 1619 table
    and JPL's mean elements (A0.40, A5.3).

    Our universe (power 2): Kepler's law with the planet's own mass left out, 2 pi sqrt(a^3 /
    G M_sun), beside JPL's periods. Newton's two-body period is the model JPL's sigma is
    estimated about, so it is not set beside them (DATA.md rule 3); Kepler's law is a
    different model, and Jupiter's mass, a thousandth of the Sun's, shows in it.
    A universe of power n: circular orbits' periods grow as a^((n + 1) / 2), the Earth's
    period and distance the unit, beside Kepler's table and JPL's."""
    power = scene.rule("A5.3")
    rows = []
    if power == INVERSE_SQUARE:  # A5.3: our universe
        for planet in PLANETS:
            a = jpl_axis(planet) * ASTRONOMICAL_UNIT
            period = TWO * PI * sqrt(a * a * a / GM_SUN)
            rows.append(
                (
                    "Kepler's law, the planet's mass left out: 2 pi sqrt(a^3 / G M_sun)",
                    period,
                    THIRD_LAW[f"JPL: {planet}'s sidereal period"],
                )
            )
        return rows
    theory = f"A universe of power {power}: T = T_earth (a / a_earth)^({power + 1}/2)"
    for planet in PLANETS[:2] + PLANETS[3:]:  # the Earth's row is the unit
        kepler = kepler_period("Earth") * _power_of(kepler_distance(planet), power)
        kept = THIRD_LAW[f"Kepler 1619: {planet}'s period"]
        rows.append((theory + ", Kepler's distances", kepler, kept))
        modern = jpl_period("Earth") * _power_of(jpl_axis(planet) / jpl_axis("Earth"), power)
        found = THIRD_LAW[f"JPL: {planet}'s sidereal period"]
        rows.append((theory + ", JPL's distances", modern, found))
    return rows


def _root(quantity, k):
    """A range holding the k-th root of every value a positive, dimensionless quantity allows.

    The float root is a guess; each end is then moved outward until its k-th power, taken in
    the engine's own interval arithmetic, provably lies beyond the quantity's end (A0.8)."""
    if quantity.lower <= 0.0:  # A0.8: a root of a range that may reach zero is refused here
        raise ValueError(f"{quantity!r} may not be positive: no root is taken")
    low = quantity.lower ** (1.0 / k)
    while (Quantity(low, DIMENSIONLESS) ** k).upper > quantity.lower:
        low *= 1.0 - 2.0**-50
    high = quantity.upper ** (1.0 / k)
    while (Quantity(high, DIMENSIONLESS) ** k).lower < quantity.upper:
        high *= 1.0 + 2.0**-50
    return Quantity(0.5 * (low + high), DIMENSIONLESS, radius=0.5 * (high - low) * (1.0 + 2.0**-50))


def _distance_power(ratio, power):
    """ratio^(2 / (power + 1)): a circle's radius grows so with its period under a pull
    falling as 1 / r^power (A5.3): cube root of the square for 2, square root for 3, fifth
    root of the square for 4."""
    if power == 3:
        return _root(ratio, 2)
    return _root(ratio * ratio, power + 1)


def moons_evidence(scene):
    """Each inner moon's distance as the scene's universe predicts it from its period, beside
    Newton's table of four observers (A0.40, A5.3): a = a_Callisto (T / T_Callisto)^(2/(n+1)),
    Callisto's measured distance entering with its range of three standard deviations; and
    Jupiter's weight, the Sun's being 1, as Newton's law reads it from each moon of the fact
    sheet beside the Earth's year, set beside Newton's 1/1067."""
    power = scene.rule("A5.3")
    callisto = GALILEAN_MOONS["Newton's table: Callisto's distance"]
    unit = callisto.range
    theory = f"Power {power}: a = a_Callisto (T / T_Callisto)^(2/{power + 1})"
    rows = []
    for moon in MOONS[:3]:
        ratio = newton_period(moon) / newton_period("Callisto")
        predicted = unit * _distance_power(ratio, power)
        rows.append((theory, predicted, GALILEAN_MOONS[f"Newton's table: {moon}'s distance"]))
    if power == INVERSE_SQUARE:  # A5.3: our universe's law gives a mass from an orbit
        year, au = jpl_period("Earth"), jpl_axis("Earth") * ASTRONOMICAL_UNIT
        sun = au * au * au / (year * year)
        for moon in MOONS:
            a, t = fact_sheet_axis(moon), fact_sheet_period(moon)
            weight = a * a * a / (t * t) / sun
            rows.append(
                (
                    f"Newton: (a^3 / T^2) of {moon} over the Earth's",
                    weight,
                    GALILEAN_MOONS["Newton: Jupiter's weight, the Sun's being 1"],
                )
            )
    return rows


def earth_shape_evidence(scene):
    """The flattening each theory gives the turning Earth, beside IERS's (A0.40).

    m = omega^2 a^3 / G M, the centrifugal pull at the equator over gravity's, from the
    Earth's rate (GRS80's nominal, A5.27), IERS's equatorial radius and G M, each with its range.
    Huygens, all weight toward the centre: f = m / 2. Newton, a uniform fluid whose parts all
    pull one another: f = 5 m / 4 (Maclaurin's spheroid to first order in m). Clairaut, any
    layered Earth whose outside field has the measured J2: f = (3 J2 + m) / 2, to first order
    in f. Each first-order formula leaves out terms of order f^2; its range is widened by its own
    f^2, an estimate, labelled in the theory's name. Huygens's and Newton's printed ratios are
    set beside it as they printed them."""
    flattening = EARTH_SHAPE["IERS 2010: the Earth's flattening"]
    omega = SIDEREAL_RATES["earth"]
    radius = EARTH_SHAPE["IERS 2010: the equatorial radius"].range
    j2 = EARTH_SHAPE["IERS 2010: J2"].range
    m = omega * omega * radius * radius * radius / EARTH_GM
    half, five_quarters = decimal("0.5", DIMENSIONLESS), decimal("1.25", DIMENSIONLESS)
    three = decimal("3", DIMENSIONLESS)
    rows = []
    for theory, f in (
        ("Huygens: f = m / 2, from today's m", half * m),
        ("Newton: f = 5 m / 4, a uniform Earth, from today's m", five_quarters * m),
        ("Clairaut: f = (3 J2 + m) / 2, from today's J2 and m", half * (three * j2 + m)),
    ):
        estimate = theory + "; f^2 left out, estimated"
        rows.append((estimate, f.widened_by(f * f), flattening))
    rows.append(
        ("Huygens 1690, as printed: 578 to 577", ratio_flattening(*HUYGENS_RATIO), flattening)
    )
    rows.append(("Newton, as printed: 230 to 229", ratio_flattening(*NEWTON_RATIO), flattening))
    return rows


AUGUST = decimal("2678400", SECOND)  # 31 days: the run starts on 1 August 1676
ROEMER_RATE = decimal("660", SECOND)  # Romer's 22 minutes for 2 au: 660 s for each au


def _separations(scene, first, second):
    """The distance between two bodies at each recorded sample, as quantities, with the
    samples' times."""
    one, other = scene.trace(first.id), scene.trace(second.id)
    places = []
    for i, t in enumerate(one.time):
        parts = [
            Quantity(other.column("x", k)[i] - one.column("x", k)[i], METRE,
                     radius=one.radii("x", k)[i] + other.radii("x", k)[i])
            for k in range(one.axes)
        ]  # fmt: skip
        places.append((t, Vector2(*parts).magnitude()))
    return places


def roemer_evidence(scene):
    """The light time the run gives beside Romer's figures (A0.40). The 9 November emersion
    came late by (D_now - D_August) / c, D the Earth-Jupiter distance and D_August any of
    August's, unnamed in the report; Romer's own rate, 22 minutes for 2 au, gives
    (D_now - D_August) x 660 s/au. Across the orbit, 2 au / c beside his 22 minutes."""
    earth = next(o for o in scene.objects() if o.name == "Earth")
    jupiter = next(o for o in scene.objects() if o.name == "Jupiter")
    late = ROEMER["Romer 1676: the emersion of 9 November late by"]
    rows = [
        (
            "Light at c: 2 au / c",
            TWO * ASTRONOMICAL_UNIT / C,
            ROEMER["Romer 1676: light across the Earth's orbit"],
        )
    ]
    samples = _separations(scene, earth, jupiter)
    august = [d for t, d in samples if t <= AUGUST.value]
    if len(samples) < 2 or samples[-1][0] <= AUGUST.value:  # the run has not left August
        return rows
    low = min(august, key=lambda d: d.lower)
    high = max(august, key=lambda d: d.upper)
    gain = samples[-1][1] - between(low, high)
    rows.append(("Light at c: (D_now - D_August) / c", gain / C, late))
    rows.append(
        ("Romer's rate, 22 minutes for 2 au: (D_now - D_August) x 660 s/au",
         gain / ASTRONOMICAL_UNIT * ROEMER_RATE, late)
    )  # fmt: skip
    return rows


def tycho_evidence(scene):
    """The circles of Kepler's predecessors beside Tycho's twelve oppositions (A0.40): the
    circle with an equant, its eccentricity bisected, and the eccentric circle uniform about
    its centre, each with the ellipse's own mean motion, perihelion and e from JPL's mean
    elements. The sigma is the places' scatter about the ellipse, so the ellipse itself is
    not set beside them (DATA.md rule 3)."""
    rows = []
    for theory, model in (
        ("Ptolemy's equant, the eccentricity bisected (JPL's e, M, perihelion)", "equant"),
        ("The eccentric circle, uniform about its centre (JPL's e, M, perihelion)", "eccentric"),
    ):
        for numeral, row in zip(NUMERALS, OPPOSITIONS):
            label = f"Tycho's opposition {numeral}, {row[0]}"
            rows.append((theory, predicted(row, model), TYCHO_MARS[label]))
    return rows


def _still():
    return Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND)


def kepler_third_law(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("21600", SECOND))
    scene.set_integrator("velocity verlet")
    scene.set_gravitation(True)
    scene.add_body(
        "Sun",
        x=Vector2(0.0 * METRE, 0.0 * METRE),
        v=Vector2(decimal("6.38847", METRE_PER_SECOND), decimal("-12.4467", METRE_PER_SECOND)),
        gm=SUN_GM,
        radius=decimal("695700000", METRE),
    )
    scene.add_body(
        "Mercury",
        x=Vector2(decimal("9.9895188e9", METRE), decimal("4.4903255e10", METRE)),
        v=Vector2(decimal("-57562.88", METRE_PER_SECOND), decimal("12794.85", METRE_PER_SECOND)),
        gm=MERCURY_GM,
    )
    scene.add_body(
        "Venus",
        x=Vector2(decimal("-7.1359707e10", METRE), decimal("8.0367401e10", METRE)),
        v=Vector2(decimal("-26359.03", METRE_PER_SECOND), decimal("-23422.79", METRE_PER_SECOND)),
        gm=VENUS_GM,
    )
    scene.add_body(
        "Earth",
        x=Vector2(decimal("-3.2934004e10", METRE), decimal("1.4336408e11", METRE)),
        v=Vector2(decimal("-29511.43", METRE_PER_SECOND), decimal("-6793.363", METRE_PER_SECOND)),
        gm=EARTH_MOON_GM,
    )
    scene.add_body(
        "Mars",
        x=Vector2(decimal("1.8887154e11", METRE), decimal("-8.3868468e10", METRE)),
        v=Vector2(decimal("10760.47", METRE_PER_SECOND), decimal("24205.72", METRE_PER_SECOND)),
        gm=MARS_GM,
    )
    scene.add_body(
        "Jupiter",
        x=Vector2(decimal("7.1634220e11", METRE), decimal("1.8830948e11", METRE)),
        v=Vector2(decimal("-3479.794", METRE_PER_SECOND), decimal("13249.23", METRE_PER_SECOND)),
        gm=JUPITER_GM,
    )
    scene.add_body(
        "Saturn",
        x=Vector2(decimal("-6.1205634e10", METRE), decimal("1.3484353e12", METRE)),
        v=Vector2(decimal("-10163.69", METRE_PER_SECOND), decimal("-474.0677", METRE_PER_SECOND)),
        gm=SATURN_GM,
    )
    scene.stop_at_time(decimal("7603200", SECOND))


def third_law_inverse_cube(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.01", SECOND))
    scene.set_integrator("velocity verlet")
    scene.set_gravitation(True)
    scene.bend("A5.3", 3)
    scene.add_body(
        "Heavy body",
        x=Vector2(0.0 * METRE, 0.0 * METRE),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=decimal("1e10", KILOGRAM),
    )
    scene.add_body(
        "Inner moon",
        x=Vector2(decimal("1", METRE), 0.0 * METRE),
        v=Vector2(0.0 * METRE_PER_SECOND, decimal("0.8169639", METRE_PER_SECOND)),
        mass=decimal("1", KILOGRAM),
    )
    scene.add_body(
        "Outer moon",
        x=Vector2(decimal("-1.25", METRE), 0.0 * METRE),
        v=Vector2(0.0 * METRE_PER_SECOND, decimal("-0.6535711", METRE_PER_SECOND)),
        mass=decimal("1", KILOGRAM),
    )
    scene.stop_at_time(decimal("12.02", SECOND))


def galilean_moons(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("900", SECOND))
    scene.set_integrator("velocity verlet")
    scene.set_gravitation(True)
    scene.add_body(
        "Jupiter",
        x=Vector2(0.0 * METRE, 0.0 * METRE),
        v=Vector2(decimal("-0.1175045", METRE_PER_SECOND), decimal("0.03383383", METRE_PER_SECOND)),
        gm=JUPITER_GM,
        radius=decimal("71492000", METRE),
    )
    scene.add_body(
        "Io",
        x=Vector2(decimal("421.8e6", METRE), 0.0 * METRE),
        v=Vector2(decimal("-0.1175045", METRE_PER_SECOND), decimal("17330.97", METRE_PER_SECOND)),
        mass=decimal("893.2e20", KILOGRAM),  # unverified: a Galilean moon's mass, its source not read
    )
    scene.add_body(
        "Europa",
        x=Vector2(0.0 * METRE, decimal("671.1e6", METRE)),
        v=Vector2(decimal("-13739.81", METRE_PER_SECOND), decimal("0.03383383", METRE_PER_SECOND)),
        mass=decimal("480.0e20", KILOGRAM),  # unverified: a Galilean moon's mass, its source not read
    )
    scene.add_body(
        "Ganymede",
        x=Vector2(decimal("-1070.4e6", METRE), 0.0 * METRE),
        v=Vector2(decimal("-0.1175045", METRE_PER_SECOND), decimal("-10879.47", METRE_PER_SECOND)),
        mass=decimal("1481.9e20", KILOGRAM),  # unverified: a Galilean moon's mass, its source not read
    )
    scene.add_body(
        "Callisto",
        x=Vector2(0.0 * METRE, decimal("-1882.7e6", METRE)),
        v=Vector2(decimal("8203.152", METRE_PER_SECOND), decimal("0.03383383", METRE_PER_SECOND)),
        mass=decimal("1075.9e20", KILOGRAM),  # unverified: a Galilean moon's mass, its source not read
    )
    scene.stop_at_time(decimal("618300", SECOND))


def skimming_the_equator(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("5", SECOND))
    scene.set_integrator("velocity verlet")
    scene.set_gravitation(True)
    scene.add_body(
        "Earth",
        x=Vector2(0.0 * METRE, 0.0 * METRE),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        gm=EARTH_GM,
        radius=EARTH_RADIUS,
    )
    scene.add_body(
        "Skimmer",
        x=Vector2(decimal("6378136.6", METRE), 0.0 * METRE),
        v=Vector2(0.0 * METRE_PER_SECOND, decimal("7905.366", METRE_PER_SECOND)),
        mass=decimal("1", KILOGRAM),
    )
    scene.stop_at_time(decimal("5070", SECOND))


def roemer_light_time(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("21600", SECOND))
    scene.set_integrator("velocity verlet")
    scene.set_gravitation(True)
    scene.add_body(
        "Sun",
        x=Vector2(0.0 * METRE, 0.0 * METRE),
        v=Vector2(decimal("-11.3126", METRE_PER_SECOND), decimal("-5.72635", METRE_PER_SECOND)),
        gm=SUN_GM,
        radius=decimal("695700000", METRE),
    )
    scene.add_body(
        "Earth",
        x=Vector2(decimal("1.0513687e11", METRE), decimal("-1.0939165e11", METRE)),
        v=Vector2(decimal("20975.07", METRE_PER_SECOND), decimal("20532.91", METRE_PER_SECOND)),
        gm=EARTH_MOON_GM,
    )
    scene.add_body(
        "Jupiter",
        x=Vector2(decimal("3.1362759e11", METRE), decimal("-7.0307446e11", METRE)),
        v=Vector2(decimal("11781.42", METRE_PER_SECOND), decimal("5932.099", METRE_PER_SECOND)),
        gm=JUPITER_GM,
    )
    scene.stop_at_time(decimal("8661600", SECOND))


def mars_ellipse_and_equant(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("43200", SECOND))
    scene.set_integrator("velocity verlet")
    scene.set_gravitation(True)
    scene.add_body(
        "Sun",
        x=Vector2(0.0 * METRE, 0.0 * METRE),
        v=Vector2(
            decimal("0.00713707", METRE_PER_SECOND), decimal("-0.00302236", METRE_PER_SECOND)
        ),
        gm=SUN_GM,
        radius=decimal("695700000", METRE),
    )
    scene.add_body(
        "Mars",
        x=Vector2(decimal("6.9331851e10", METRE), decimal("2.1825878e11", METRE)),
        v=Vector2(decimal("-22115.66", METRE_PER_SECOND), decimal("9365.412", METRE_PER_SECOND)),
        gm=MARS_GM,
    )
    scene.stop_at_time(decimal("59356800", SECOND))


TIER5_NEWTON_PRESETS = [
    Preset(
        "MARS_ELLIPSE_AND_EQUANT",
        "Kepler's Mars: the ellipse against the equant",
        "Mars from Tycho's opposition of November 1580 runs one Martian year on Newton's "
        "ellipse. Ptolemy's equant lies 1.5 to 8.6 arcminutes off it at Tycho's twelve "
        "oppositions: one at a time they cannot tell the two apart, and together, with "
        "Tycho's own solar error taken out, they put the equant 12 standard errors away.",
        mars_ellipse_and_equant,
        focus="Mars",
        view="plane",
        tier=5,
        evidence=tycho_evidence,
    ),
    Preset(
        "KEPLER_THIRD_LAW",
        "Kepler's third law, the six planets",
        "The six planets Kepler knew, each started at its perihelion from JPL's elements, "
        "circle the Sun: Mercury is back at its start after 88 days. Kepler's 1619 periods "
        "and JPL's follow a^(3/2), and Jupiter's period is 0.045% shorter than the law "
        "without its own mass gives, 22.8 standard deviations.",
        kepler_third_law,
        focus="Mercury",
        view="plane",
        tier=5,
        evidence=third_law_evidence,
    ),
    Preset(
        "THIRD_LAW_INVERSE_CUBE",
        "The third law of an inverse-cube universe",
        "Where gravitation falls as 1 / r³, two moons circling a 10¹⁰ kg body at 1 m and "
        "1.25 m take 7.69 s and 12.02 s: the period grows as the square of the distance, "
        "1.25² = 1.5625, a fourth power law a⁴ / T² that Kepler's 1619 table breaks by 46 to "
        "648 standard deviations.",
        third_law_inverse_cube,
        focus="Outer moon",
        view="plane",
        strobe=decimal("1", SECOND),
        tier=5,
        evidence=third_law_evidence,
    ),
    Preset(
        "GALILEAN_MOONS",
        "Jupiter's moons keep the third law",
        "Io, Europa, Ganymede and Callisto circle Jupiter in 1.77, 3.55, 7.15 and 16.69 days: "
        "the four observers of Newton's table found the distances the third law gives from "
        "the periods, and each moon weighs Jupiter at 1/1047 of the Sun, where Newton found "
        "1/1067.",
        galilean_moons,
        focus="Io",
        view="plane",
        tier=5,
        evidence=moons_evidence,
    ),
    Preset(
        "EARTH_FLATTENED",
        "Why the turning Earth is flattened",
        "A body skimming the equator goes round in 5069.3 s, 17 times a day: the centrifugal "
        "pull at the equator is 1/288.9 of gravity. Huygens's Earth would be flattened by "
        "1/578, Newton's uniform Earth by 1/231, Clairaut's layered Earth by 1/298.1; IERS "
        "measures 1/298.257.",
        skimming_the_equator,
        focus="Skimmer",
        view="plane",
        tier=5,
        evidence=earth_shape_evidence,
    ),
    Preset(
        "ROEMER_LIGHT_TIME",
        "Rømer times light by Io's eclipses",
        "From 1 August to 9 November 1676 the Earth draws away from Jupiter by over an "
        "astronomical unit, and Io's eclipses, seen by light that must cross that distance, "
        "fall behind: about 10 minutes, as Romer predicted and saw. The report's \"twenty two\" "
        "across the Earth's orbit, minutes as Huygens read it in 1690, is 16.6 today.",
        roemer_light_time,
        focus="Earth",
        view="plane",
        tier=5,
        evidence=roemer_evidence,
    ),
]
