"""Tier 5's presets of Newton's world: the scenes of Kepler's, Galileo's, Romer's and Newton's
time, each set beside the figures of its time and of ours (docs/project/plans/archive/scenarios.md).

The six planets Kepler knew circle the Sun from the places JPL's mean elements give their
perihelia; a universe whose gravitation falls as 1 / r³ keeps a third law of its own, the
fourth power. Each build function calls the Scene's public methods and nothing else, written
out in full so its explainer can show the very same code. Each evidence function reads the
scene's universe and sets each law's prediction beside the measured figures (A0.40).
"""

from mathematics.core.quantity import (
    DIMENSIONLESS,
    between,
    Quantity,
    METRE,
    METRE_PER_SECOND,
    SECOND,
    decimal,
    sqrt,
)
from mathematics.special.angles import PI
from mathematics.geometry.vector import Vector2
from physics.gravitation.fields import INVERSE_SQUARE
from physics.gravitation.units import EARTH_GM, SIDEREAL_RATES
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
from simulation.presets.programs import from_programs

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


TIER5_NEWTON_PRESETS = from_programs(
    5,
    (
        "MARS_ELLIPSE_AND_EQUANT",
        "KEPLER_THIRD_LAW",
        "THIRD_LAW_INVERSE_CUBE",
        "GALILEAN_MOONS",
        "EARTH_FLATTENED",
        "ROEMER_LIGHT_TIME",
    ),
)
