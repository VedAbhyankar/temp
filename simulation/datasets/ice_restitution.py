"""The coefficient of restitution of ice spheres against their impact speed, as the 1984 and 1988 papers print it.

Bridges, Hatzes and Lin (1984, Paper I) swung ice spheres of 2.75 cm radius, with an uncontrolled
surface crystal structure, against ice on a pendulum at T ~ 170 K and atmospheric pressure, and
fitted the coefficient of restitution e against the normal speed u as a power law, e = C u^(-p), with

    C = 0.32 and p = 0.24, u in cm/s, for u > 0.05 cm/s          (Paper I, as quoted in Paper II, p. 1092)

Hatzes, Bridges and Lin (1988, Paper II) quote that fit as Paper I's, and show that the surface decides
the value: frost and roughness lower e by 10 to 30 per cent, and for most runs an exponential law
C exp(-γ v) fits their data better (section 3.3). Frosted spheres at about 120 K give the power law
again, e = 0.48 u^(-0.20) (section 3.5, Fig. 14), and Paper II concludes that Paper I's law holds for
spheres covered with frost at temperatures near 200 K. Their power law for very smooth spheres
(section 3.2) is not used here.

The law's constants are "quoted" figures (A0.40): their source does not state a precision, so
each is held to half a unit of its last printed digit, and the scatter of the runs about the
fit, which the papers describe but do not print as a number in the text read, is not entered.
Their comparison with a measurement is therefore undecided wherever a verdict needs the scatter.

The same law in reviews. Tiscareno (2013, "Planetary Rings", section 4.2, eq. 15, arXiv:1112.3305)
writes the 1984 law as e = (v/v_c)^(-0.234), v_c = 0.0077 cm/s, for frosty spheres near 200 K. Since
0.0077^0.234 = 0.320, that form has the same C = 0.32 with the exponent to three figures; at 0.05 cm/s
it gives 0.645 where the printed pair gives 0.657. The Nature text is not open, so the exponent is
Paper II's printed 0.24 (v_c = 0.0087 cm/s). Goldsmith's steel spheres (Impact, 1960) are not traced
and are left out.

Figures are copied as printed; the conversion from cm/s to m/s is done in code, and is exact
(one centimetre a second is 0.01 metre a second).
"""

from decimal import Decimal

from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS, METRE_PER_SECOND, decimal, quoted
from engine.tier7_collision.restitution import SpeedLaw
from simulation.data import Dataset, Source, stated

BRIDGES_1984 = Source(
    "F. G. Bridges, A. Hatzes and D. N. C. Lin, 'Structure, stability and evolution of Saturn's "
    "rings', Nature 309, 333-335 (1984)",
    where="the fit e(u) = 0.32 u^(-0.24) for u > 0.05 cm/s, as Hatzes, Bridges and Lin (1988) "
    "quote it at their section 1, p. 1092; the abstract read on the publisher's page: 'some "
    "preliminary results from an experiment designed to measure the coefficient of restitution "
    "of ice particles colliding at impact velocities relevant to Saturn's rings'; the rings' "
    "thickness deduced to be below 5 m. The full text is not open: the fit is read through Paper II",
    url="https://www.nature.com/articles/309333a0",
)

HATZES_1988 = Source(
    "A. P. Hatzes, F. G. Bridges and D. N. C. Lin, 'Collisional properties of ice spheres at low "
    "impact velocities', Monthly Notices of the Royal Astronomical Society 231, 1091-1115 (1988)",
    where="section 1 (p. 1092): the Paper I fit as quoted, Paper I at T ~ 170 K, and its estimate "
    "of the ring's thickness, 'less than 5 m'; section 3.5 (pp. 1109-1110): frosted spheres at "
    "about 120 K, e = 0.48 v^(-0.20), Paper I's law 'valid for ice spheres covered with a layer of "
    "frost and at temperatures ~200 K'; section 3 (pp. 1100-1107): the "
    "experiments at 85 K (Summary) to 210 K (Fig. 14), the velocities 0.015 to 2 cm/s (Summary), the frost effects "
    "(section 3.1), the exponential and power-law fits (section 3.3)",
    url="https://articles.adsabs.harvard.edu/pdf/1988MNRAS.231.1091H",
)

SPEED_UNIT = decimal("0.01", METRE_PER_SECOND)  # 1 cm/s, exact

C_PRINTED = "0.32"  # the coefficient C of e = C u^(-p), u in cm/s, as Paper I prints it
P_PRINTED = "0.24"  # the exponent p, as Paper I prints it
LOWEST_CM_PER_S = "0.05"  # the least speed the fit is stated for: u > 0.05 cm/s
HIGHEST_CM_PER_S = "2"  # Paper II's greatest impact speed (Summary); Paper I's is not quoted: an estimate

C = quoted(C_PRINTED, DIMENSIONLESS)
P = quoted(P_PRINTED, DIMENSIONLESS)


def metres_per_second(text):
    """A speed printed in cm/s, as the metres per second it stands for, exact (A0.10)."""
    metres = format(Decimal(text) * Decimal("0.01"), "f")
    return decimal(metres, METRE_PER_SECOND)


LOWEST = metres_per_second(LOWEST_CM_PER_S)
HIGHEST = metres_per_second(HIGHEST_CM_PER_S)

PRECISION = (
    "printed without its precision: the law holds each constant to half a unit of its last "
    "printed digit (quoted()); the scatter about the fit is not entered"
)

ICE_RESTITUTION = Dataset(
    "ice_restitution",
    "Ice spheres: the coefficient of restitution against the normal impact speed",
    BRIDGES_1984,
    [
        stated("Bridges et al. (1984): C in e = C u^(-p), u in cm/s", C_PRINTED, DIMENSIONLESS,
               BRIDGES_1984, note=PRECISION),  # fmt: skip
        stated("Bridges et al. (1984): p in e = C u^(-p)", P_PRINTED, DIMENSIONLESS,
               BRIDGES_1984, note=PRECISION),  # fmt: skip
        stated("Bridges et al. (1984): the least speed the fit holds for, cm/s", LOWEST_CM_PER_S,
               DIMENSIONLESS, BRIDGES_1984, note="u > 0.05 cm/s, as Paper II quotes it"),
        stated("Hatzes et al. (1988): the greatest impact speed, cm/s", HIGHEST_CM_PER_S,
               DIMENSIONLESS, HATZES_1988, note="velocities 0.015 to 2 cm/s (Summary)"),
    ],
    note="The impact speeds and restitutions are read from the figures of Hatzes et al. (1988) "
    "and not entered as data; the constants are the fit of Paper I, as Paper II quotes it.",
)


def ice_law():
    """The law of Bridges, Hatzes and Lin's fit as a restitution the Scene takes (A7.23).

    Its constants are quoted to half a unit of their last digit; its speeds run from the fit's
    stated 0.05 cm/s to 2 cm/s, Paper II's greatest speed, taken as the fit's upper end (an estimate).
    """
    return SpeedLaw(C, P, SPEED_UNIT, LOWEST, HIGHEST)
