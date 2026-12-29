"""What was measured of light in matter: the data Tier 11d's presets set beside Snell's,
Fresnel's, Brewster's and Young's predictions (the register D11d.1 to D11d.11 of
docs/project/plans/archive/tier11d.md).

Each figure is copied as its source prints it, and each source's "where" names the page or
table it was read from on 2026-10-06. Ptolemy's tables carry the half degree his translator
states as their accuracy; Brewster's table carries the scatter of its observed angles about
his own calculated ones; the rest are statements without an uncertainty. Water's index is the
IAPWS formulation and air's the modified Edlen equation, each with its stated accuracy.
Conventions: docs/guides/data.md. Untraced figures: docs/project/sources/TO_READ.md.
"""

import math

from mathematics.core.quantity import DIMENSIONLESS, METRE, Quantity, decimal, sqrt
from mathematics.special import trigonometric as functions
from physics.electromagnetism.optics.indices import Dispersion, sellmeier
from simulation.epistemic.data import Dataset, Source, measured, scatter_estimated, stated

PTOLEMY = Source(
    "Ptolemy, Optics, Book V (2nd century), in A. M. Smith, 'Ptolemy's theory of visual "
    "perception: an English translation of the Optics with introduction and commentary', "
    "Transactions of the American Philosophical Society 86(2) (1996)",
    where="p. 233, Book V, paragraph 11 and Table V.1 (air to water); p. 236, paragraph 18 and "
    "Table V.2 (air to glass); footnotes 8 and 9, pp. 233-234: 'to within around half a degree' "
    "and the constant second differences. Read from the scan. The scan of Table V.1 is unclear "
    "at 40 degrees; the text reads 29",
    url="https://archive.org/details/ptolemys-theory-of-visual-perception",
)
NEWTON_OPTICKS = Source(
    "I. Newton, Opticks: or, a Treatise of the Reflections, Refractions, Inflections and "
    "Colours of Light, the fourth edition, corrected (London, 1730)",
    where="Book II, Part I, Observation 6: the first dark ring 1/88739 and 1/88850 of an inch "
    "with two object glasses, and 1/89000 for perpendicular rays; Book II, Part II: the brightest "
    "parts of the first six rings at 1, 3, 5, 7, 9, 11 / 178000 of an inch",
    url="https://www.gutenberg.org/ebooks/33504",
)
NEWTON_PRISM = Source(
    "I. Newton, Opticks, the fourth edition, corrected (London, 1730)",
    where="Book I, Part I, Proposition II, Experiment 3: a prism of refracting angle 64 "
    "degrees, the image 18 1/2 feet away, its breadth about 2 1/8 inches, its length about "
    "10 1/4, its rectilinear sides about 8; the prism set so that the refractions at entry and "
    "exit were equal",
    url="https://www.gutenberg.org/ebooks/33504",
)
YOUNG_1802 = Source(
    "T. Young, 'The Bakerian Lecture: On the theory of light and colours', read 12 November "
    "1801, Philosophical Transactions of the Royal Society 92, 12-48 (1802)",
    where="Proposition VIII, the table of the length of an undulation in parts of an inch, in "
    "air, from extreme red to extreme violet",
    url="https://www.gutenberg.org/ebooks/79490",
)
ARAGO = Source(
    "A. Fresnel, 'Memoire sur la diffraction de la lumiere' (couronne 1819), Note I, in "
    "Oeuvres completes d'Augustin Fresnel, vol. 1 (Paris, Imprimerie imperiale, 1866)",
    where="No. XIV, Note I, section 7, p. 369: Poisson's theorem, verified by Arago on the "
    "shadow of a screen 2 millimetres in diameter, stuck by its centre to a glass plate with a "
    "little soft wax (footnote 1); Arago's report, No. XIII, pp. 229-246, from Annales de "
    "chimie et de physique 11, 5 (1819)",
    url="https://archive.org/details/bub_gb_3QgAAAAAMAAJ",
)
DESCARTES = Source(
    "R. Descartes, Les Meteores, Discours VIII, De l'arc-en-ciel (Leiden, 1637), in Oeuvres "
    "de Descartes, ed. C. Adam and P. Tannery, vol. 6 (Paris, 1902)",
    where="p. 337 (1637 edition, pp. 262-263): water's refraction 'comme de 187 a 250'; p. 340 "
    "(1637, p. 266): the greatest angle 41 degrees 30 minutes and the least 51 54, and with 17 "
    "minutes for the Sun's semi-diameter, 41 47 for the inner bow and 51 37 for the outer",
    url="https://archive.org/details/uvresdedescartes06desc",
)
SCHOTT_N_BK7 = Source(
    "SCHOTT AG, Optical Glass Datasheet Collection (2022), datasheet SCHOTT N-BK7, "
    "517642.251, as of 01-Feb-2014",
    where="the refractive indices at 20 wavelengths, n_d, n_e, nu_d, and the constants of "
    "the dispersion formula B1 to C3 (C in square micrometres); the explanations page: the "
    "formula holds from the near ultraviolet to 2.3 micrometres",
    url="https://media.schott.com/api/public/content/38cbbe876d324e03b1881d33f3d26635",
)
IAPWS = Source(
    "IAPWS R9-97, 'Release on the refractive index of ordinary water substance as a function "
    "of wavelength, temperature and pressure' (Erlangen, 1997); P. Schiebener, J. Straub, "
    "J. M. H. Levelt Sengers and J. S. Gallagher, J. Phys. Chem. Ref. Data 19, 677 (1990)",
    where="Eq. (1) and Table 1, the coefficients; Table 2: 1.5e-5, the largest departure of the "
    "validated data, for 0.40 to 0.70 micrometres, 5 to 60 degrees C, liquid at ambient "
    "pressure; Table 3, the values for checking a program",
    url="https://iapws.org/technical-guidance/release/Rindex",
)
WATER_DENSITY = Source(
    "E. W. Lemmon, I. H. Bell, M. L. Huber and M. O. McLinden, 'Thermophysical properties of "
    "fluid systems', NIST Chemistry WebBook, SRD 69, water by the IAPWS-95 formulation",
    where="isobar at 0.101325 MPa, 5 to 30 degrees C in steps of 5, read 2026-10-06",
    url="https://webbook.nist.gov/chemistry/fluid/",
)
NIST_AIR = Source(
    "J. A. Stone and J. H. Zimmerman, 'Index of refraction of air', NIST Engineering Metrology "
    "Toolbox: the Edlen equation of B. Edlen, Metrologia 2, 71 (1966), as updated by K. P. Birch "
    "and M. J. Downs, Metrologia 30, 155 (1993) and 31, 315 (1994), with NIST's water term",
    where="Appendix A-IV, Eqs. (A42) to (A49); section VI: Birch and Downs's 3-sigma 3e-8; "
    "section VII: Edlen and Ciddor differ by at most 1.6e-7 for dry air from -40 to 100 degrees "
    "C, 60 to 120 kPa and 300 to 1700 nm",
    url="https://emtoolbox.nist.gov/Wavelength/Documentation.asp",
)
BREWSTER = Source(
    "D. Brewster, 'On the laws which regulate the polarisation of light by reflexion from "
    "transparent bodies', Philosophical Transactions of the Royal Society 105, 125-159 (1815)",
    where="the law, 'the index of refraction is the tangent of the angle of polarisation', and "
    "the table of calculated and observed polarising angles of eighteen bodies (air left out "
    "here: observed '45 or 47'), from the transcription of the JSTOR scan",
    url="https://jimclifford.ca/philosophical-transactions-ocr-1665-1869/articles/jstor-107362/",
)
FIZEAU_BREGUET = Source(
    "H. Fizeau and L. Breguet, 'Note sur l'experience relative a la vitesse comparative de la "
    "lumiere dans l'air et dans l'eau', Comptes rendus hebdomadaires des seances de l'Academie "
    "des sciences 30, 562-563 (seance du 6 mai 1850)",
    where="pp. 562-563: the rotating apparatus's mirror 12 millimetres across, 'pres de 2000 "
    "tours par seconde', 1200 and 1500 'facilement'; the tubes, 'pour l'eau une longueur de 3 "
    "metres, pour l'air une longueur de 2,25', in the ratio 4 to 3. The note reports no result: "
    "the weather had not allowed the observation. Read from the Internet Archive's scan",
    url="https://archive.org/details/comptes-rendus-hebdomadaires-academie-des-sciences_1850-05-06_30_18",
)
DODGE = Source(
    "M. J. Dodge, 'Refractive properties of magnesium fluoride', Applied Optics 23(12), "
    "1980-1985 (1984), doi 10.1364/AO.23.001980",
    where="Table I, the constants of the three-term Sellmeier-type equation n^2 - 1 = sum "
    "A_j lambda^2 / (lambda^2 - lambda_j^2) for the ordinary ray, in micrometres; the abstract: "
    "a commercial single crystal, minimum deviation on a precision spectrometer near 19 "
    "degrees C, selected wavelengths from 0.2026 to 7.04 micrometres. Read from the abstract "
    "page; Table II's indices and any stated accuracy are unread",
    url="https://opg.optica.org/abstract.cfm?URI=ao-23-12-1980",
)
FOUCAULT = Source(
    "L. Foucault, 'Methode generale pour mesurer la vitesse de la lumiere dans l'air et les "
    "milieux transparents. Vitesses relatives de la lumiere dans l'air et dans l'eau', Comptes "
    "rendus de l'Academie des sciences 30, 551-560 (seance du 6 mai 1850)",
    where="pp. 555-557: the deviation after air less than after water, the deviations nearly "
    "proportional to the indices; deviations over 4 metres observable to a thirtieth of their "
    "size; the water column at most 3 metres",
    url="https://archive.org/details/comptesrendusheb30acad",
)

# D11d.1: Ptolemy's pairs, incidence and refraction in degrees, as printed in Smith's text.
PTOLEMY_INCIDENCE = ("10", "20", "30", "40", "50", "60", "70", "80")
PTOLEMY_REFRACTION = ("8", "15.5", "22.5", "29", "35", "40.5", "45.5", "50")
PTOLEMY_GLASS = ("7", "13.5", "19.5", "25", "30", "34.5", "38.5", "42")
PTOLEMY_ACCURACY_DEGREES = "0.5"  # Smith, n. 9: 'to within around half a degree', a maximum
# D11d.2: the air's thickness at the brightest parts of the first six rings, inch / 178 000;
# Observation 6's first dark ring with each object glass, as 1 / (the figure) of an inch.
NEWTON_RING_ODD_PARTS = (1, 3, 5, 7, 9, 11)
NEWTON_RING_UNIT_INCH = "178000"
NEWTON_DARK_RING = (("first object glass", "88739"), ("second object glass", "88850"))
INCH = decimal("0.0254", METRE)  # exact, by the international yard and pound agreement, 1959
# D11d.2: Newton's spectrum, Experiment 3: (label, figure as printed, unit).
NEWTON_SPECTRUM = (
    ("refracting angle", "64", "degree"), ("distance to the image", "18.5", "foot"),
    ("breadth of the image", "2.125", "inch"), ("length of the image", "10.25", "inch"),
    ("length of the rectilinear sides", "8", "inch"),
)  # fmt: skip
FOOT = decimal("0.3048", METRE)  # exact, by the same agreement
# D11d.3: Young's lengths of an undulation in air, in inches, as printed.
YOUNG_UNDULATIONS = (
    ("extreme red", "0.0000266"), ("red", "0.0000256"), ("red-orange", "0.0000246"),
    ("orange", "0.0000240"), ("orange-yellow", "0.0000235"), ("yellow", "0.0000227"),
    ("yellow-green", "0.0000219"), ("green", "0.0000211"), ("green-blue", "0.0000203"),
    ("blue", "0.0000196"), ("blue-indigo", "0.0000189"), ("indigo", "0.0000185"),
    ("indigo-violet", "0.0000181"), ("violet", "0.0000174"), ("extreme violet", "0.0000167"),
)  # fmt: skip
# D11d.5: Descartes's water, its refraction 'as 187 to 250', and his angles in degrees, minutes.
DESCARTES_WATER = ("187", "250")
DESCARTES_ANGLES = (
    ("greatest angle ONP, primary", 41, 30), ("least angle SQR, secondary", 51, 54),
    ("primary bow radius", 41, 47), ("secondary bow radius", 51, 37),
)  # fmt: skip
SUN_SEMIDIAMETER_MINUTES = 17  # Descartes's 'environ 17 minutes'
# D11d.6: N-BK7, SCHOTT's constants (C in square micrometres) and its printed indices.
N_BK7_STRENGTHS = ("1.039612120", "0.231792344", "1.010469450")
N_BK7_RESONANCES_UM2 = ("0.006000699", "0.0200179144", "103.56065300")
N_BK7_RANGE_UM = ("0.3126", "2.3254")  # the span of its printed indices
N_BK7_INDICES = (
    ("2325.4", "1.48921"), ("1970.1", "1.49495"), ("1529.6", "1.50091"), ("1060.0", "1.50669"),
    ("1014.0", "1.50731"), ("852.1", "1.50980"), ("706.5", "1.51289"), ("656.3", "1.51432"),
    ("643.8", "1.51472"), ("632.8", "1.51509"), ("589.3", "1.51673"), ("587.6", "1.51680"),
    ("546.1", "1.51872"), ("486.1", "1.52238"), ("480.0", "1.52283"), ("435.8", "1.52668"),
    ("404.7", "1.53024"), ("365.0", "1.53627"), ("334.1", "1.54272"), ("312.6", "1.54862"),
)  # fmt: skip
# D11d.11: MgF2's ordinary ray, Dodge's Table I: A_j, and lambda_j in micrometres.
MGF2_STRENGTHS = ("0.48755108", "0.39875031", "2.3120353")
MGF2_RESONANCES_UM = ("0.04338408", "0.09461442", "23.793604")
MGF2_RANGE_UM = ("0.2026", "7.04")  # the abstract's span of wavelengths
# D11d.7: IAPWS R9-97, Table 1, and the stated accuracy of Table 2.
IAPWS_A = (
    "0.244257733", "9.74634476e-3", "-3.73234996e-3", "2.68678472e-4",
    "1.58920570e-3", "2.45934259e-3", "0.900704920", "-1.66626219e-2",
)  # fmt: skip
IAPWS_UV, IAPWS_IR = "0.2292020", "5.432937"
IAPWS_ACCURACY = 1.5e-5  # Table 2, 0.40 to 0.70 um, 5 to 60 degrees C
WATER_DENSITIES = (
    ("5", "999.9666"),
    ("10", "999.7025"),
    ("15", "999.1026"),
    ("20", "998.2072"),
    ("25", "997.0476"),
    ("30", "995.6495"),
)  # kg/m^3
# D11d.8: Brewster's table: body, calculated and observed polarising angle (degrees, minutes).
BREWSTER_ANGLES = (
    ("water", (53, 11), (52, 45)), ("fluor spar", (55, 9), (54, 50)),
    ("obsidian", (56, 6), (56, 3)), ("birdlime", (56, 40), (56, 46)),
    ("sulphate of lime", (56, 45), (56, 28)), ("rock crystal", (56, 58), (57, 22)),
    ("opal coloured glass", (58, 33), (58, 1)), ("topaz", (58, 34), (58, 40)),
    ("mother of pearl", (58, 50), (58, 47)), ("Iceland spar", (58, 51), (58, 23)),
    ("orange coloured glass", (59, 28), (59, 12)), ("spinelle ruby", (60, 25), (60, 16)),
    ("zircon", (63, 0), (63, 8)), ("glass of antimony", (64, 30), (64, 45)),
    ("sulphur", (63, 45), (64, 10)), ("diamond", (68, 1), (68, 2)),
    ("chromate of lead", (68, 3), (67, 42)),
)  # fmt: skip
# D11d.9: the modified Edlen equation's constants, (A42) to (A44), and its stated accuracy.
EDLEN = {"A": "8342.54", "B": "2406147", "C": "15998", "D": "96095.43",
         "E": "0.601", "F": "0.00972", "G": "0.003661"}  # fmt: skip
EDLEN_ACCURACY = 1.9e-7  # Edlen against Ciddor, 1.6e-7, and Birch and Downs's 3e-8, added


def minutes(degrees_and_minutes):
    """An angle printed as (degrees, minutes), in minutes of arc: a conversion in code."""
    whole, part = degrees_and_minutes
    return 60 * whole + part


def snell_refraction(incidence_degrees, n):
    """Snell's refraction angle in degrees from air into a medium of index n."""
    angle = functions.PI * incidence_degrees / 180.0
    return functions.degrees(functions.asin(functions.sin(angle) / n))


def ptolemy_fitted_index(table=PTOLEMY_REFRACTION):
    """The index fitted to one of Ptolemy's tables: least squares of r = ln(table / Snell), the
    residuals DATA.md uses, by a search in steps of 1e-5 (a float, the fit's own figure)."""

    def misfit(n):
        total = 0.0
        for i, r in zip(PTOLEMY_INCIDENCE, table):
            snell = math.degrees(math.asin(math.sin(math.radians(float(i))) / n))
            total += math.log(float(r) / snell) ** 2
        return total

    return min((misfit(1.2 + k * 1e-5), 1.2 + k * 1e-5) for k in range(40000))[1]


def descartes_index():
    """Descartes's index of water, 250 / 187, the ratio he printed."""
    sine_in_water, sine_in_air = (decimal(x, DIMENSIONLESS) for x in DESCARTES_WATER)
    return sine_in_air / sine_in_water


def n_bk7():
    """N-BK7's index against the vacuum wavelength, by SCHOTT's Sellmeier formula (A11.62)."""
    strengths = [decimal(b, DIMENSIONLESS) for b in N_BK7_STRENGTHS]
    resonances = [decimal(c, METRE * METRE) * 1e-12 for c in N_BK7_RESONANCES_UM2]
    low, high = (decimal(x, METRE) * 1e-6 for x in N_BK7_RANGE_UM)
    return Dispersion("N-BK7", sellmeier(strengths, resonances), low, high)


def mgf2():
    """Magnesium fluoride's ordinary-ray index against the vacuum wavelength near 19 degrees C,
    by Dodge's Sellmeier-type equation (A11.62), Table I. Dodge's accuracy is unread, so the
    formula carries no spread; the resonances are his wavelengths lambda_j, squared here."""
    strengths = [decimal(a, DIMENSIONLESS) for a in MGF2_STRENGTHS]
    resonances = [(decimal(x, METRE) * 1e-6) ** 2 for x in MGF2_RESONANCES_UM]
    low, high = (decimal(x, METRE) * 1e-6 for x in MGF2_RANGE_UM)
    return Dispersion("MgF2, ordinary ray", sellmeier(strengths, resonances), low, high)


def water(celsius="20"):
    """Liquid water's index against the vacuum wavelength at 0.101325 MPa, by IAPWS R9-97:

        (n^2 - 1)/(n^2 + 2) / rho = a0 + a1 rho + a2 T + a3 L^2 T + a4/L^2
                                    + a5/(L^2 - L_uv^2) + a6/(L^2 - L_ir^2) + a7 rho^2

    T, rho, L in units of 273.15 K, 1000 kg/m^3 and 0.589 um. Its range carries the release's
    1.5e-5 (A11.62). celsius: one of the tabulated densities' temperatures, 5 to 30."""
    density = dict(WATER_DENSITIES).get(celsius)
    if density is None:  # A11.62: the density is read from IAPWS-95 at these temperatures
        raise ValueError(f"water's density is tabulated at {[t for t, _ in WATER_DENSITIES]} °C")
    a = [decimal(x, DIMENSIONLESS) for x in IAPWS_A]
    temperature = (decimal(celsius, DIMENSIONLESS) + decimal("273.15", DIMENSIONLESS)) / 273.15
    rho = decimal(density, DIMENSIONLESS) / 1000.0
    uv, ir = (decimal(x, DIMENSIONLESS) ** 2 for x in (IAPWS_UV, IAPWS_IR))
    unit = decimal("0.589e-6", METRE)

    def index(wavelength):
        square = (wavelength / unit) ** 2
        terms = a[0] + a[1] * rho + a[2] * temperature + a[3] * square * temperature
        terms = terms + a[4] / square + a[5] / (square - uv) + a[6] / (square - ir)
        lorentz = rho * (terms + a[7] * rho * rho)
        return sqrt((lorentz * 2.0 + 1.0) / (1.0 - lorentz))

    low, high = decimal("0.4e-6", METRE), decimal("0.7e-6", METRE)
    return Dispersion(f"water at {celsius} °C", index, low, high, spread=IAPWS_ACCURACY)


def air(celsius="20", pascals="101325", vapour_pascals="0"):
    """Air's index against the vacuum wavelength, by the modified Edlen equation, (A45)-(A49):

        n_s = 1 + 1e-8 (A + B/(130 - S) + C/(38.9 - S)),  S = 1/lambda^2 in um^-2
        n = 1 + p (n_s - 1) X / D - 1e-10 (292.75/(t + 273.15)) (3.7345 - 0.0401 S) p_v

    X = (1 + 1e-8 (E - F t) p)/(1 + G t), t in degrees C and p, p_v in pascals, the formula's
    own units, as decimal texts. Its range carries 1.9e-7 (A11.62)."""
    t, p, pv = (decimal(x, DIMENSIONLESS) for x in (celsius, pascals, vapour_pascals))
    if not (-40.0 <= t.value <= 100.0 and 60e3 <= p.value <= 120e3):  # A11.62: Edlen's range
        raise ValueError("the Edlen equation is checked from -40 to 100 °C and 60 to 120 kPa")
    k = {name: decimal(text, DIMENSIONLESS) for name, text in EDLEN.items()}
    scale = (1.0 + (k["E"] - k["F"] * t) * p * 1e-8) / (1.0 + k["G"] * t)
    vapour = (decimal("292.75", DIMENSIONLESS) / (t + 273.15)) * pv * 1e-10

    def index(wavelength):
        s = 1.0 / (wavelength / decimal("1e-6", METRE)) ** 2
        standard = k["A"] + k["B"] / (130.0 - s) + k["C"] / (decimal("38.9", DIMENSIONLESS) - s)
        return 1.0 + p * standard * 1e-8 * scale / k["D"] - vapour * (3.7345 - s * 0.0401)

    low, high = decimal("0.3e-6", METRE), decimal("1.7e-6", METRE)
    return Dispersion(f"air at {celsius} °C", index, low, high, spread=EDLEN_ACCURACY)


def _ptolemy():
    pairs = [("water", PTOLEMY_REFRACTION), ("glass", PTOLEMY_GLASS)]
    return [
        measured(f"Ptolemy's refraction into {medium} at {i} degrees", r,
                 PTOLEMY_ACCURACY_DEGREES, DIMENSIONLESS, PTOLEMY, kind="maximum",
                 note="degrees; the accuracy is Smith's, read as a bound")
        for medium, table in pairs
        for i, r in zip(PTOLEMY_INCIDENCE, table)
    ]  # fmt: skip


def _brewster():
    labels = [f"Brewster's polarising angle, {body}" for body, _, _ in BREWSTER_ANGLES]
    observed = [str(minutes(seen)) for _, _, seen in BREWSTER_ANGLES]
    calculated = [Quantity(float(minutes(c))) for _, c, _ in BREWSTER_ANGLES]
    return scatter_estimated(
        labels, observed, DIMENSIONLESS, "Brewster's law with his indices", calculated, 0,
        BREWSTER, note="minutes of arc, observed; sigma from the scatter about his calculated "
        "angles, so it cannot test the tangent law itself",
    )  # fmt: skip


def _statements():
    rows = [
        stated(
            f"Newton's ring {k}, air's thickness in inches",
            str(k),
            DIMENSIONLESS,
            NEWTON_OPTICKS,
            note=f"{k}/178000 of an inch: the numerator",
        )
        for k in NEWTON_RING_ODD_PARTS
    ]
    rows += [
        stated(
            f"Newton's first dark ring, {glass}",
            figure,
            DIMENSIONLESS,
            NEWTON_OPTICKS,
            note=f"1/{figure} of an inch, the rays about 4 degrees from perpendicular",
        )
        for glass, figure in NEWTON_DARK_RING
    ]
    rows += [
        stated(f"Newton's spectrum, {label}", value, DIMENSIONLESS, NEWTON_PRISM,
               note=f"in {unit}s as printed; Newton's 'about'")
        for label, value, unit in NEWTON_SPECTRUM
    ]  # fmt: skip
    rows += [
        stated(
            f"Young's undulation, {colour}",
            value,
            DIMENSIONLESS,
            YOUNG_1802,
            note="inches; Young drew it from Newton's rings",
        )
        for colour, value in YOUNG_UNDULATIONS
    ]
    rows += [
        stated(
            f"Descartes's {name}",
            str(60 * d + m),
            DIMENSIONLESS,
            DESCARTES,
            note=f"minutes of arc: {d} degrees {m} minutes as printed",
        )
        for name, d, m in DESCARTES_ANGLES
    ]
    rows += [
        stated(
            "Descartes's water, parts in water",
            DESCARTES_WATER[0],
            DIMENSIONLESS,
            DESCARTES,
            note="refraction 'comme de 187 a 250'",
        ),
        stated(
            "Descartes's water, parts in air",
            DESCARTES_WATER[1],
            DIMENSIONLESS,
            DESCARTES,
            note="refraction 'comme de 187 a 250'",
        ),
    ]
    rows += [
        stated(
            f"N-BK7 n at {nm} nm",
            n,
            DIMENSIONLESS,
            SCHOTT_N_BK7,
            note="the catalogue's nominal index; a melt's tolerance is unstated here",
        )
        for nm, n in N_BK7_INDICES
    ]
    rows += [
        stated("N-BK7 nu_d", "64.17", DIMENSIONLESS, SCHOTT_N_BK7, note="Abbe number"),
        stated(
            "Arago's disc diameter",
            "0.002",
            METRE,
            ARAGO,
            note="a bright spot seen at the centre of its shadow: an observation",
        ),
        stated(
            "Foucault's path in air",
            "4",
            METRE,
            FOUCAULT,
            note="deviations over it observable to a thirtieth of their size",
        ),
        stated(
            "Fizeau and Breguet's water column",
            "3",
            METRE,
            FIZEAU_BREGUET,
            note="beside 2.25 m of air, the lengths in the ratio 4 to 3; no result reported",
        ),
        stated(
            "Fizeau and Breguet's air column",
            "2.25",
            METRE,
            FIZEAU_BREGUET,
            note="beside 3 m of water; no result reported",
        ),
        stated(
            "Fizeau and Breguet's mirror diameter",
            "12e-3",
            METRE,
            FIZEAU_BREGUET,
            note="'12 millimetres de diametre'",
        ),
        stated(
            "Foucault's water column, at most",
            "3",
            METRE,
            FOUCAULT,
            note="crossed twice; the deviation after water the larger",
        ),
    ]
    return rows  # fmt: skip


OPTICS = Dataset(
    "OPTICS",
    "Light in matter: refraction, rings, undulations, the spot, the bow and polarisation",
    PTOLEMY,
    _ptolemy() + _brewster() + _statements(),
    note="Ptolemy's accuracy is his translator's half degree, read as a bound; Brewster's sigma "
    "is estimated from scatter; the rest are statements without an uncertainty, which every "
    "comparison leaves undecided. Water's and air's indices are formulas: water() and air().",
)
