"""Chapter 27's figures and numbers, "Light past the Sun": Soldner's Newtonian deflection checked on his
own printed numbers, Einstein's values of 1911 and 1915, the null orbit's run, and the 1919 plates as
Dyson, Eddington and Davidson (1920) recorded and reduced them.

The deflections are the engine's (physics/relativity/general/deflection.py) at b = R_sun (IAU 2015 nominal) with
the Sun's GM of Tier 5; the 1919 figures are transcribed from the paper's printed pages (the Internet
Archive scan philtrans06337895: section 21, p. 306; section 37, pp. 327-328; section 39, pp. 331-332).
"""

import math
from functools import lru_cache

from physics.relativity.general import deflection
from physics.relativity.general.shapiro import R_SUN
from physics.gravitation.units import SUN_GM

ARCSEC = deflection.ARCSECONDS_PER_RADIAN
C = deflection.C_SPEED
PE_TO_SIGMA = 0.6745  # a probable error is 0.6745 σ for a normal distribution (docs/guides/data.md)


def gm():
    """The Sun's GM, m³/s², Tier 5's value."""
    return SUN_GM.value


# --- the theories ------------------------------------------------------------------------------


def soldner():
    """2GM/(c² R_sun) in arcseconds: a corpuscle at c under Newton's law, the whole deflection."""
    return deflection.soldner_deflection(gm(), R_SUN, C) * ARCSEC


def first_order():
    """4GM/(c² R_sun) in arcseconds, the first-order deflection of general relativity."""
    return deflection.first_order_deflection(gm(), R_SUN, C) * ARCSEC


@lru_cache(maxsize=None)
def run():
    """The null orbit's deflection at R_sun, arcseconds, and its step-doubling estimate (A15b.4)."""
    delta, estimate = deflection.null_deflection(gm(), R_SUN, C)
    return delta * ARCSEC, abs(estimate) * ARCSEC


def second_order():
    """(15π/4)(GM/(c² R_sun))² in arcseconds."""
    return deflection.second_order_term(gm(), R_SUN, C) * ARCSEC


def schwarzschild_over_radius():
    """2GM/(c² R_sun), the Sun's Schwarzschild radius over its radius, dimensionless."""
    return 2.0 * gm() / (C * C * R_SUN)


# --- Soldner's own numbers ----------------------------------------------------------------------

SOLDNER_G = 0.000000575231  # Earth radii, his g for the Earth, as printed
SOLDNER_V = 15.562085  # Earth radii in a decimal second, his v, as printed
SOLDNER_EARTH = 0.0009798  # sexagesimal seconds, his ω for the Earth, as printed


def soldner_earth_check():
    """2g/v² in seconds of arc from Soldner's printed g and v: the first-order form of his ω."""
    return 2.0 * SOLDNER_G / SOLDNER_V**2 * ARCSEC


# Soldner's inputs as the scan of the Jahrbuch prints them (pp. 169-170, read 2026-10-20): the light
# time from the Sun in decimal seconds (the scan reads 564″,8; the Wikisource transcription has 564″,6),
# Laplace's fall in the first decimal second and the Earth's radius, both in metres.
SOLDNER_LIGHT_TIME = 564.8  # decimal seconds, as the scan prints it
SOLDNER_FALL = 3.66394  # m, "die Beschleunigung der Schwere daselbst", Laplace's Traité, vol. I, p. 118
SOLDNER_RADIUS = 6369514.0  # m, the Earth's radius at the latitude whose sine squared is 1/3
DECIMAL_SECOND = 86400.0 / 100000.0  # s, exact: the hundred-thousandth part of a day


def soldner_g_from_fall():
    """g in Earth radii from Laplace's 3.66394 m and the radius 6 369 514 m: his printed 0.000000575231."""
    return SOLDNER_FALL / SOLDNER_RADIUS


def soldner_acceleration():
    """The surface acceleration his 2g stands for, in m/s²: 2 × 3.66394 m/(0.864 s)²."""
    return 2.0 * SOLDNER_FALL / DECIMAL_SECOND**2


def soldner_tang_earth():
    """ω from his exact formula tang ω = 2g/(v√(v² − 4g)) with his printed g and v, in arcseconds."""
    g, v = SOLDNER_G, SOLDNER_V
    return math.atan(2.0 * g / (v * math.sqrt(v * v - 4.0 * g))) * ARCSEC


def soldner_speed():
    """His v in m/s: 15.562085 Earth radii in a decimal second."""
    return SOLDNER_V * SOLDNER_RADIUS / DECIMAL_SECOND


def soldner_c_ratio():
    """c over his v."""
    return C / soldner_speed()


def earth_one_arm():
    """Today's one-arm angle GM/(R c²) at his Earth radius, in arcseconds (Tier 5's Earth GM)."""
    from physics.gravitation.units import EARTH_GM

    return EARTH_GM.value / (SOLDNER_RADIUS * C * C) * ARCSEC


def soldner_sun_distance():
    """The Sun's distance his light time and v imply, in Earth radii: 564.8 × 15.562085."""
    return SOLDNER_LIGHT_TIME * SOLDNER_V


def modern_sun_distance():
    """The astronomical unit in his Earth radii (IAU 2012 B2, exact in metres)."""
    from physics.relativity.general.shapiro import AU

    return AU / SOLDNER_RADIUS


def parallax(distance_in_radii):
    """The Earth's radius seen from the Sun, in arcseconds, at a distance given in Earth radii."""
    return math.asin(1.0 / distance_in_radii) * ARCSEC


def light_time_ratio():
    """His light time over today's AU/c."""
    from physics.relativity.general.shapiro import AU

    return SOLDNER_LIGHT_TIME * DECIMAL_SECOND / (AU / C)


def sun_one_arm_his_light_time():
    """GM/(R v²) for the Sun with v = A/τ for his τ: the scale A cancels (GM = 4π²A³/T², R = Aθ), so
    it is today's one-arm value times (τ_his/τ_today)², in arcseconds."""
    return soldner() / 2.0 * light_time_ratio() ** 2


def sun_one_arm_his_v():
    """GM/(R v²) for the Sun with today's GM and R and his Earth v, in arcseconds."""
    return soldner() / 2.0 * soldner_c_ratio() ** 2


# --- Einstein's printed values ------------------------------------------------------------------


def einstein_1911():
    """4 × 10⁻⁶ rad in seconds of arc, Einstein's printed value of 1911 before his rounding to 0.83."""
    return 4e-6 * ARCSEC


# --- the 1919 plates ----------------------------------------------------------------------------

SOBRAL_AT_50 = 0.625  # arcseconds, the 4-inch plates' deflection at 50′ from the centre (§21, p. 306)
SOBRAL_DISTANCE = 50.0  # arcminutes
SUN_RADIUS_1919 = 15.8  # arcminutes, the Sun's radius on 29 May 1919 (§21)
SOBRAL_PE_SHARE = 0.06  # "about 6 per cent" (§22, p. 306)
SOBRAL = (1.98, 0.12)  # the limb, and its probable error (§39, p. 331)
SOBRAL_DEC_RA = (1.94, 2.06)  # from declinations, from right ascensions (§39)
ASTROGRAPHIC = (0.86, 0.93)  # the mean of a (§24) and the deflection given in §39
PRINCIPE_FOUR = {"X − G": 1.94, "X − H": 1.44, "W − D": 1.55, "W − I": 1.67}  # §37, p. 327
PRINCIPE_MEAN = 1.65  # as printed
PRINCIPE_CORRECTION = -0.04  # the orientation correction (§36)
PRINCIPE_PE_PARTS = (0.25, 0.14)  # accidental, and the scale's (§37, p. 328)
PRINCIPE = (1.61, 0.30)  # as printed
STARS = (  # star, Einstein's calculated radial displacement, observed, arcseconds (§39, pp. 331-332)
    (11, 0.32, 0.20), (10, 0.33, 0.32), (6, 0.40, 0.56), (5, 0.53, 0.54), (4, 0.75, 0.84),
    (2, 0.85, 0.97), (3, 0.88, 1.02),
)  # fmt: skip


def sobral_limb():
    """0.625″ at 50′ scaled as 1/distance to the limb at 15′.8."""
    return SOBRAL_AT_50 * SOBRAL_DISTANCE / SUN_RADIUS_1919


def sobral_weighted():
    """The declination and right-ascension results, the first of double weight."""
    dec, ra = SOBRAL_DEC_RA
    return (2.0 * dec + ra) / 3.0


def principe_mean():
    """The plain mean of the four determinations."""
    return sum(PRINCIPE_FOUR.values()) / len(PRINCIPE_FOUR)


def principe_pe():
    """The two probable errors added in quadrature, as independent parts."""
    a, b = PRINCIPE_PE_PARTS
    return math.hypot(a, b)


def stars_ratio():
    """Observed over Einstein's calculated displacement, the least-squares slope through the origin."""
    return sum(c * o for _, c, o in STARS) / sum(c * c for _, c, o in STARS)


def stars_limb():
    """The slope times 1.75″, the deflection at the limb the stars' table gives."""
    return 1.75 * stars_ratio()


def sigma(pe):
    """The standard uncertainty of a probable error."""
    return pe / PE_TO_SIGMA


def z(measured, pe, predicted):
    """(measured − predicted)/σ, with σ from the probable error."""
    return (measured - predicted) / sigma(pe)


# --- the figure ---------------------------------------------------------------------------------


def stars_figure():
    """The seven stars of the Sobral 4-inch plates: observed displacement against Einstein's calculated
    one, with the lines of Einstein's law, of the half deflection, and of the stars' own slope."""
    from book_figures.ch0_marks import Frame, dots, key, line, svg, text, ticks, title

    frame = Frame(70, 48, 430, 220, (0, 1.0), (0, 1.2))
    body = [title(70, 16, "Sobral, 4-inch lens: the seven stars, arcseconds")]
    body.append(frame.axes(ticks(0, 1.0, 0.2), ticks(0, 1.2, 0.2), "displacement Einstein's law predicts",
                           "displacement measured"))  # fmt: skip
    body.append(line(frame, [(0, 0), (1.0, 1.0)], "range", 2.0))
    body.append(line(frame, [(0, 0), (1.0, 0.5)], "fail", 2.0, "5 4"))
    k = stars_ratio()
    body.append(line(frame, [(0, 0), (1.0, k)], "ink", 1.2))
    body.append(dots(frame, [(c, o) for _, c, o in STARS], "ink", 4.0))
    for star, c, o in STARS:
        body.append(text(frame.x(c) + 6, frame.y(o) - 4, str(star), "start", "ink", 10))
    body.append(key(90, 74, [("range", "Einstein, 1915: slope 1"), ("fail", "the half deflection: slope ½"),
                             ("ink", f"the stars' slope {k:.3f}")]))  # fmt: skip
    return svg(540, 314, "The Sobral stars against the two predictions", "".join(body))


# --- the second half: VLBI, the delay, the lens -------------------------------------------------

# Lambert and Le Poncin-Lafitte (2009), Table 1, read in arXiv:0903.1615v1 (the LaTeX source): the time span, the
# number of 24-hour sessions, of delays, and γ with its standard error as printed.
LAMBERT_TABLE = (
    ("1979–2008", 3937, 4386112, 0.99984, 0.00015),
    ("1984–2008", 3852, 4348913, 0.99986, 0.00015),
    ("1984–2002", 3040, 2857624, 0.99993, 0.00017),
    ("1979–1999", 2598, 2115509, 0.99983, 0.00020),
    ("1996–2002", 753, 1024322, 0.99940, 0.00022),
    ("1994–1997", 650, 849084, 0.99968, 0.00024),
    ("1998–2002a", 650, 953882, 1.00017, 0.00032),
    ("1998–2002b", 595, 873827, 1.00031, 0.00035),
)


def lambert_extremes():
    """The smallest and largest γ of Lambert's Table 1, and their difference over the larger of their two σ."""
    rows = sorted(LAMBERT_TABLE, key=lambda r: r[3])
    lo, hi = rows[0], rows[-1]
    return lo[3], hi[3], (hi[3] - lo[3]) / math.hypot(lo[4], hi[4])


def deflection_from_gamma(gamma):
    """((1 + γ)/2) 4GM/(c² R_sun) in arcseconds: eq:gamma-deflection at the limb."""
    return 0.5 * (1.0 + gamma) * first_order()


@lru_cache(maxsize=None)
def cassini():
    """The engine's round trip at the record's Cassini geometry (b = 1.6 R_sun, r_P = 6 AU, taken as illustrative):
    the evidence dict of shapiro.cassini_evidence, seconds."""
    from physics.relativity.general import shapiro

    return shapiro.cassini_evidence()


def cassini_geometry():
    """b in metres and in solar radii, r_E and r_P in AU, of the record SHAPIRO_DELAY_CASSINI."""
    from physics.relativity.general import shapiro

    p = shapiro.SHAPIRO_DELAY_CASSINI
    return p["b"], p["b_over_r_sun"], p["r_e_au"], p["r_p_au"]


def four_gm_over_c3():
    """4GM/c³ of the Sun, seconds: the delay's unit."""
    return 4.0 * gm() / C**3


def doppler_estimate(b_rate=3.0e4):
    """The fractional frequency shift (1 + γ)(4GM/c³)(db/dt)/b, γ = 1, at the record's b, for a rate db/dt of the
    order of the Earth's orbital speed, 3 × 10⁴ m/s: an estimate of the size Cassini measured; its geometry is unread."""
    b = cassini_geometry()[0]
    return 2.0 * four_gm_over_c3() * b_rate / b


@lru_cache(maxsize=None)
def lens_example():
    """The Sun as a point lens at D_l = 1 kpc with a source at D_s = 2 kpc (lens.einstein_radius_range_example), and a
    source at u = β/θ_E = 0.5: θ_E, θ_+, θ_- in milliarcseconds, and the magnifications μ_+, μ_-, total."""
    from physics.relativity.general import lens

    theta_e = lens.einstein_radius_range_example()
    images = lens.image_angles(0.5, theta_e)
    mags = lens.magnifications(0.5)
    mas = ARCSEC * 1e3
    return {"theta_e": theta_e.value * mas, "theta_e_radius": theta_e.radius * mas,
            "plus": images["plus"].value * mas, "minus": images["minus"].value * mas,
            "mu_plus": mags["plus"].value, "mu_minus": mags["minus"].value, "total": mags["total"].value}  # fmt: skip


def lens_impact_parameter():
    """D_l θ_E for the example, in AU: how close the lensed rays pass the Sun at 1 kpc."""
    from physics.relativity.general import lens

    return lens.KPC_M * lens.einstein_radius_range_example().value / lens.AU
