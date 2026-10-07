"""The speed of light as it was measured, from Rømer's eclipses of Io to Evenson's laser, the
bench's ratio of units, and the apparatus printed beside the figures: the data Tier 11c sets
beside Maxwell's 1/sqrt(mu0 eps0) (D11c.1 to D11c.5, D11c.7) and Tier 11d sets beside the
exact c (D11d.10).

Two datasets, kept apart on purpose. LIGHT_SPEED holds speeds alone (and Rømer's time across
the orbit), each one evidence: a preset may set every row of it beside a prediction of light's
speed. LIGHT_SPEED_APPARATUS holds what the same pages print beside the speeds: Fizeau's teeth,
distance and rate of eclipse, his figure in leagues, his tubes of 1851, Foucault's line and his
raw determinations. None of these is a speed in metres a second, and no comparison takes them.

Fizeau's 1849 note and Foucault's two notes of 1862 were read on 2026-10-07 from the printed
pages of the Comptes rendus: Fizeau's from the scan the Academie des sciences publishes,
Foucault's from the Internet Archive's scans of the two numbers of volume 55. They replace the
figures that summaries had given (315 300 km/s for Fizeau, "298 000 km/s in air, accurate to
about 500 km/s" for Foucault). Foucault's figure is the speed in space, "la vitesse absolue de
la lumiere dans l'espace" (p. 501; p. 796), so it is set beside the exact c itself. He
bounds its corrections at 500 000 m/s, read as a maximum (sigma = a / sqrt(3), A0.40). Fizeau
printed his figure in leagues of 25 to the degree, a league his note does not define, so it is
held unconverted with the apparatus. Rømer's 22 minutes, Maxwell's quotation and Weber and
Kohlrausch's ratio are as Tier 11c recorded them. Conventions: docs/DATA.md.
"""

from engine.tier0_kinematics_scalar.quantity import (
    DIMENSIONLESS,
    METRE,
    METRE_PER_SECOND,
    SECOND,
    Dimension,
    between,
    decimal,
)
from simulation.data import Dataset, Source, measured, stated
from simulation.datasets.induction import WEBER_KOHLRAUSCH

HERTZ = Dimension(time=-1)
MINUTE = decimal("60", SECOND)

# The SI since 1983: the metre is the length light travels in 1/299 792 458 s, so c is exact.
C = decimal("299792458", METRE_PER_SECOND)
# The astronomical unit, exact by the IAU's resolution B2 of 2012.
ASTRONOMICAL_UNIT = decimal("149597870700", METRE)
# Air's index for visible light, 1.00025 to 1.00031 in a laboratory's dry air (the modified
# Edlén equation, D11d.9, from 400 to 700 nm, 0 to 30 °C, 95 to 105 kPa); with vacuum besides,
# n from 1 to 1.00032. No row of LIGHT_SPEED is now a speed in air; in_air stays for a reader
# who asks what Foucault's figure would say were it one.
AIR_INDEX = between(decimal("1", DIMENSIONLESS), decimal("1.00032", DIMENSIONLESS))

ROEMER = Source(
    "O. Rømer, 'Démonstration touchant le mouvement de la lumière trouvé par M. Römer de "
    "l'Académie royale des sciences', Journal des sçavans, 7 December 1676, pp. 233-236",
    where="the announcement: the eclipse of Io of 9 November 1676 ten minutes late, and light "
    "about 22 minutes crossing the diameter of the Earth's orbit (the 22 minutes as summaries "
    "quote it; the article's own words to read)",
    url="https://www.persee.fr/collection/jds",
)
FIZEAU_1849 = Source(
    "H. Fizeau, 'Sur une experience relative a la vitesse de propagation de la lumiere', "
    "Comptes rendus hebdomadaires des seances de l'Academie des sciences 29, 90-92 (seance du "
    "23 juillet 1849)",
    where="pp. 91-92: the telescopes 'a une distance approximative de 8633 metres', 'le disque "
    "portant sept cent vingt dents', 'la premiere eclipse se produit vers 12,6 tours par "
    "seconde', and 'la moyenne deduite des vingt-huit observations qui ont pu etre faites "
    "jusqu'ici donne, pour cette valeur, 70948 lieues de 25 au degre'. Read from the scan",
    url="https://www.academie-sciences.fr/pdf/dossiers/Fizeau/Fizeau_pdf/CR1849_p90.pdf",
)
FOUCAULT_1862 = Source(
    "L. Foucault, 'Determination experimentale de la vitesse de la lumiere; parallaxe du "
    "Soleil', Comptes rendus hebdomadaires des seances de l'Academie des sciences 55, 501-503 "
    "(seance du 22 septembre 1862)",
    where="p. 501, the first paragraph: the turning mirror 'servirait a mesurer la vitesse "
    "absolue de la lumiere dans l'espace'; p. 502: 'la vitesse de la lumiere se trouve "
    "notablement diminuee. Suivant les donnees recues, cette vitesse serait de 308 millions "
    "de metres par seconde, et l'experience nouvelle du miroir tournant donne, en nombre "
    "rond, 298 millions', and 'les corrections qu'il pourra subir ne devront pas s'elever au "
    "dela de 500 000 metres'; the line of experiment 'portee de 4 a 20 metres'; the "
    "determinations whose 'variations extremes ne depassent pas 1/100' and whose series "
    "'s'accordent a 1/500 pres'; the twenty raw determinations, mean 1026,47. Read from the "
    "Internet Archive's scan, and the page image of p. 502",
    url="https://archive.org/details/comptes-rendus-hebdomadaires-academie-des-sciences_1862-09-22_55_12",
)
FOUCAULT_1862_APPARATUS = Source(
    "L. Foucault, 'Determination experimentale de la vitesse de la lumiere; description des "
    "appareils', Comptes rendus hebdomadaires des seances de l'Academie des sciences 55, "
    "792-796 (seance du 24 novembre 1862)",
    where="p. 796, the last lines: 'le nouveau chiffre qui me parait devoir exprimer, a peu de "
    "chose pres, la vitesse de la lumiere dans l'espace, a savoir: 298 000 kilometres par "
    "seconde de temps moyen'. Read from the Internet Archive's scan",
    url="https://archive.org/details/comptes-rendus-hebdomadaires-academie-des-sciences_1862-11-24_55_21",
)
MAXWELL_1865 = Source(
    "J. C. Maxwell, 'A dynamical theory of the electromagnetic field', Philosophical "
    "Transactions of the Royal Society 155, 459-512 (1865), Part VI",
    where="the table of the velocity of light beside Weber and Kohlrausch's ratio: Fizeau "
    "314 858 000 m/s, Foucault 298 000 000 m/s, the ratio 310 740 000 m/s (as quoted by M. "
    "Longair, Phil. Trans. R. Soc. A 373, 20140473 (2015))",
    url="https://doi.org/10.1098/rstl.1865.0008",
)
EVENSON_1972 = Source(
    "K. M. Evenson, J. S. Wells, F. R. Petersen, B. L. Danielson and G. W. Day, 'Speed of "
    "light from direct frequency and wavelength measurements of the methane-stabilized "
    "laser', Physical Review Letters 29, 1346-1349 (1972)",
    where="the abstract: the frequency of methane times its measured wavelength gives "
    "299 792 456.2 (1.1) m/sec",
    url="https://tf.nist.gov/general/pdf/312.pdf",
)
FIZEAU_1851 = Source(
    "H. Fizeau, 'Sur les hypotheses relatives a l'ether lumineux, et sur une experience qui "
    "parait demontrer que le mouvement des corps change la vitesse avec laquelle la lumiere se "
    "propage dans leur interieur', Comptes rendus hebdomadaires des seances de l'Academie des "
    "sciences 33, 349 ff. (seance du 29 septembre 1851)",
    where="pp. 352-353: the tubes 'Le diametre interieur des tubes etait de 5mm,3, leur "
    "longueur de 1,487'; 'par une moyenne deduite de "
    "dix-neuf observations assez concordantes, 0,23 pour le deplacement simple, ce qui donne "
    "0,46 pour le deplacement double, la largeur d'une frange etant prise pour l'unite. La "
    "vitesse de l'eau etait de 7m,069 en une seconde'. Read from the Internet Archive's scan "
    "(its text layer and the page image agree on 7,069)",
    url="https://archive.org/details/comptes-rendus-hebdomadaires-academie-des-sciences_1851-09-29_33_13",
)

# Fizeau, as printed.
FIZEAU_LEAGUES = "70948"  # lieues of 25 to the degree, per second, the mean of 28 observations
FIZEAU_DISTANCE = "8633"  # m, 'approximative'
FIZEAU_TEETH = "720"
FIZEAU_FIRST_ECLIPSE = "12.6"  # turns per second
FIZEAU_OBSERVATIONS = "28"
FIZEAU_TUBE_DIAMETER = "5.3e-3"  # m, 'de 5mm,3'
# Foucault, as printed: metres per second, and the bound 'des corrections', in metres per second.
FOUCAULT_SPEED = "298e6"  # 'en nombre rond, 298 millions'
FOUCAULT_BOUND = "500e3"  # 'ne devront pas s'elever au dela de 500 000 metres'
FOUCAULT_RECEIVED = "308e6"  # 'suivant les donnees recues'
# Foucault's series of twenty raw determinations (p. 502), in the arbitrary length he varies at each
# determination so as to keep the deflected image's displacement constant; his mean is 1026,47.
FOUCAULT_SERIES = ("1024", "1025", "1029", "1028", "1027", "1026", "1027", "1025", "1026", "1027",
                   "1026", "1026", "1026", "1025", "1026", "1028", "1028", "1027", "1026.5",
                   "1027")  # fmt: skip
FOUCAULT_LINE = "20"  # m, the line of experiment


def _roemer():
    """Rømer's 22 minutes, printed in minutes and converted to seconds in code."""
    row = stated(
        "Rømer: light across the Earth's orbit",
        "22",
        SECOND,
        ROEMER,
        note="in minutes as printed, converted here; no uncertainty, and the orbit's size in "
        "1676 itself uncertain: history, its comparisons undecided",
    )
    row.value = row.value * MINUTE / decimal("1", SECOND)
    return row


LIGHT_SPEED = Dataset(
    "LIGHT_SPEED",
    "The speed of light measured, and the bench's ratio of units",
    MAXWELL_1865,
    [
        _roemer(),
        stated(
            "Fizeau 1849, as Maxwell quoted it", "314858000", METRE_PER_SECOND, MAXWELL_1865,
            note="Maxwell's conversion of Fizeau's 70948 leagues of 25 to the degree a second "
            "(LIGHT_SPEED_APPARATUS); the league is not defined in Fizeau's note, and Fizeau "
            "printed no uncertainty, so the figure decides nothing",
        ),
        measured(
            "Foucault's speed of light in vacuum, 1862", FOUCAULT_SPEED, FOUCAULT_BOUND,
            METRE_PER_SECOND, FOUCAULT_1862, kind="maximum",
            note="'la vitesse absolue de la lumiere dans l'espace', used with the aberration "
            "for the solar parallax: 'en nombre rond, 298 millions' of metres a second; the "
            "500 000 metres is the bound Foucault gives for the corrections the figure may "
            "undergo, read as a maximum, sigma = 500 000 / sqrt 3 m/s",
        ),
        stated("Foucault's speed of light in vacuum, 1862, repeated", "298e6", METRE_PER_SECOND,
               FOUCAULT_1862_APPARATUS,
               note="'la vitesse de la lumiere dans l'espace': '298 000 kilometres par "
               "seconde de temps moyen', with no bound given beside it"),
        stated("The speed of light as received before Foucault, 1862", FOUCAULT_RECEIVED,
               METRE_PER_SECOND, FOUCAULT_1862,
               note="'suivant les donnees recues, ... 308 millions de metres par seconde': "
               "the astronomers' figure Foucault set his own against, with no uncertainty"),
        stated(
            "Weber and Kohlrausch: the ratio of the units of charge", "310740000",
            METRE_PER_SECOND, WEBER_KOHLRAUSCH,
            note="a ratio of an electrostatic and an electrodynamic measure of one charge, "
            "with the dimensions of a speed: the bench's prediction of light's speed",
        ),
        measured(
            "Evenson 1972, the methane laser", "299792456.2", "1.1", METRE_PER_SECOND,
            EVENSON_1972,
            note="one standard deviation, as the parenthesis prints it; the last measurement "
            "before the metre's definition of 1983 fixed c",
        ),
    ],  # fmt: skip
    note="Speeds only, each one evidence beside a prediction of light's speed. Foucault's "
    "figure is the speed in vacuum, set beside the exact c of the metre's definition (CODATA "
    "2018, docs/plans/decisions.md, decision 10): his bound of 500 000 m/s is narrower than the "
    "1.79e6 m/s by which his figure lies below c, so the bound was too small, and the "
    "comparison says so. The rows printed without an uncertainty are history: every "
    "comparison with them is undecided until their separate readings are read "
    "(docs/sources/TO_READ.md).",
)

LIGHT_SPEED_APPARATUS = Dataset(
    "LIGHT_SPEED_APPARATUS",
    "Fizeau's and Foucault's apparatus and figures as printed beside their speeds",
    FIZEAU_1849,
    [
        stated(
            "Fizeau's speed of light, in leagues of 25 to the degree a second", FIZEAU_LEAGUES,
            DIMENSIONLESS, FIZEAU_1849,
            note="as printed, 'peu differente de celle qui est admise par les astronomes'; "
            "the unit is the league of 25 to the degree, which the note does not define, so "
            "the figure is left unconverted and no comparison uses it",
        ),
        stated("Fizeau's distance between the telescopes", FIZEAU_DISTANCE, METRE, FIZEAU_1849,
               note="'approximative'; Suresnes to Montmartre"),
        stated("Fizeau's teeth on the wheel", FIZEAU_TEETH, DIMENSIONLESS, FIZEAU_1849),
        stated("Fizeau's wheel at the first eclipse, turns a second", FIZEAU_FIRST_ECLIPSE,
               HERTZ, FIZEAU_1849, note="'vers 12,6 tours par seconde'"),
        stated("Fizeau's observations averaged", FIZEAU_OBSERVATIONS, DIMENSIONLESS,
               FIZEAU_1849, note="'les vingt-huit observations qui ont pu etre faites'"),
        stated("Fizeau's fringe shift in running water, simple displacement, 1851", "0.23",
               DIMENSIONLESS, FIZEAU_1851,
               note="fringe widths; the mean of nineteen 'assez concordantes' observations, "
               "with no spread printed"),
        stated("Fizeau's fringe shift in running water, double displacement, 1851", "0.46",
               DIMENSIONLESS, FIZEAU_1851,
               note="fringe widths, on reversing the flow; he calls it twice the simple"),
        stated("Fizeau's speed of the water, 1851", "7.069", METRE_PER_SECOND, FIZEAU_1851,
               note="'7m,069 en une seconde'; an earlier note read 7.059; the water's speed, "
               "not light's"),
        stated("Fizeau's tubes' length, 1851", "1.487", METRE, FIZEAU_1851,
               note="the light crossed them twice"),
        stated("Fizeau's tubes' inner diameter, 1851", FIZEAU_TUBE_DIAMETER, METRE,
               FIZEAU_1851, note="'Le diametre interieur des tubes etait de 5mm,3' (p. 352); "
               "the tubes were of glass, the water driven through them under two atmospheres"),
        stated("Foucault's extreme variations between determinations, 1862", "0.01",
               DIMENSIONLESS, FOUCAULT_1862,
               note="'les variations extremes ne depassent pas 1/100', a share of the figure"),
        stated("Foucault's agreement between series, 1862", "0.002", DIMENSIONLESS,
               FOUCAULT_1862, note="'des series qui s'accordent a 1/500 pres', a share of the "
               "figure"),
        stated("Foucault's mean of twenty raw determinations, 1862", "1026.47", DIMENSIONLESS,
               FOUCAULT_1862, note="p. 502, the series 'choisie parmi celles dont la moyenne "
               "concorde le mieux avec la moyenne generale', in an arbitrary length of the "
               "apparatus"),
        stated("Foucault's line of experiment, 1862", FOUCAULT_LINE, METRE, FOUCAULT_1862,
               note="'portee de 4 a 20 metres' by multiple reflections"),
    ],  # fmt: skip
    note="Not evidence: the apparatus and the figures printed beside the speeds in "
    "LIGHT_SPEED, held as printed for the presets that rebuild the experiments.",
)


def in_air(c):
    """Light's speed in a laboratory's air, c / n, n from 1 to 1.00032."""
    return c / AIR_INDEX


def across_the_orbit(c):
    """Light's time across the diameter of the Earth's orbit, taken as a circle of 1 au,
    2 au / c (Rømer's 22 minutes is a historical statement and decides nothing)."""
    return 2.0 * ASTRONOMICAL_UNIT / c
