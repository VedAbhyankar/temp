"""The speed of light measured on the ground: Fizeau's toothed wheel (1849) and Foucault's
turning mirror (1862), whose figure is the speed in space ("la vitesse absolue de la lumiere
dans l'espace"); the speed of light in running water, Fizeau's fringes of 1851; and the ratio
of the speed in air to the speed in carbon disulphide, Michelson 1884.

Both were read on 2026-10-07 from the printed pages of the Comptes rendus: Fizeau's from the
scan the Academie des sciences publishes, Foucault's from the Internet Archive's scans of the
two numbers of volume 55, and Michelson's from the scan of the British Association's Report
for 1884 (checked against the page image). Fizeau printed his figure in leagues and with no uncertainty, so it
is held as printed, undecided, and left unconverted: the league of 25 to the degree is not
defined in his note. Foucault stated a bound his figure's corrections would not pass, read as
a maximum (sigma = a / sqrt(3), A0.40). Conventions: docs/DATA.md.
"""

from engine.tier0_kinematics_scalar.quantity import (
    DIMENSIONLESS,
    METRE,
    METRE_PER_SECOND,
    Dimension,
)
from simulation.data import Dataset, Source, measured, stated

HERTZ = Dimension(time=-1)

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

MICHELSON_1884 = Source(
    "A. A. Michelson, 'On the Velocity of Light in Carbon Disulphide and the Difference in "
    "Velocity of Red and Blue Light in the same', Report of the Fifty-fourth Meeting of the "
    "British Association for the Advancement of Science, held at Montreal in August and "
    "September 1884 (London: John Murray, 1885), Transactions of the Sections, p. 654",
    where="p. 654: a tube '2 feet long', 'about 300 turns per second, and a radius of 20 feet, "
    "a deflection of 1 1/2 mm'; 'The ratio of the velocity in the liquid to that in air was "
    "found to be as one to 1.75. The theoretical value is the refractive index of the "
    "liquid, or 1.65'. Read on 2026-10-07 from the page image and the text layer. This is "
    "carbon disulphide only: the water figure of Michelson's later paper is unread",
    url="https://archive.org/details/cihm_05877",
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
# Foucault, as printed: metres per second, and the bound 'des corrections', in metres per second.
FOUCAULT_SPEED = "298e6"  # 'en nombre rond, 298 millions'
FOUCAULT_BOUND = "500e3"  # 'ne devront pas s'elever au dela de 500 000 metres'
FOUCAULT_RECEIVED = "308e6"  # 'suivant les donnees recues'
FIZEAU_TUBE_DIAMETER = "5.3e-3"  # m, 'de 5mm,3'
# Michelson, as printed: liquid to air as 1 to 1.75, so the air's speed over the liquid's is 1.75.
MICHELSON_RATIO = "1.75"
MICHELSON_INDEX = "1.65"
# Foucault's series of twenty raw determinations (p. 502), in the arbitrary length he varies at each
# determination so as to keep the deflected image's displacement constant; his mean is 1026,47.
FOUCAULT_SERIES = ("1024", "1025", "1029", "1028", "1027", "1026", "1027", "1025", "1026", "1027",
                   "1026", "1026", "1026", "1025", "1026", "1028", "1028", "1027", "1026.5",
                   "1027")  # fmt: skip
FOUCAULT_LINE = "20"  # m, the line of experiment

LIGHT_SPEED = Dataset(
    "LIGHT_SPEED",
    "The speed of light on the ground: Fizeau's wheel, Foucault's mirror and Michelson's liquid",
    FIZEAU_1849,
    [
        stated(
            "Fizeau's speed of light, in leagues of 25 to the degree a second", FIZEAU_LEAGUES,
            DIMENSIONLESS, FIZEAU_1849,
            note="as printed, 'peu differente de celle qui est admise par les astronomes'; "
            "the unit is the league of 25 to the degree, left unconverted",
        ),
        stated("Fizeau's distance between the telescopes", FIZEAU_DISTANCE, METRE, FIZEAU_1849,
               note="'approximative'; Suresnes to Montmartre"),
        stated("Fizeau's teeth on the wheel", FIZEAU_TEETH, DIMENSIONLESS, FIZEAU_1849),
        stated("Fizeau's wheel at the first eclipse, turns a second", FIZEAU_FIRST_ECLIPSE,
               HERTZ, FIZEAU_1849, note="'vers 12,6 tours par seconde'"),
        stated("Fizeau's observations averaged", FIZEAU_OBSERVATIONS, DIMENSIONLESS,
               FIZEAU_1849, note="'les vingt-huit observations qui ont pu etre faites'"),
        measured(
            "Foucault's speed of light in vacuum, 1862", FOUCAULT_SPEED, FOUCAULT_BOUND,
            METRE_PER_SECOND, FOUCAULT_1862, kind="maximum",
            note="'la vitesse absolue de la lumiere dans l'espace', used with the aberration "
            "for the solar parallax: 'en nombre rond, 298 millions' of metres a second; the "
            "500 000 metres is the bound Foucault gives for the corrections the figure may "
            "undergo, read as a maximum",
        ),
        stated("Foucault's speed of light in vacuum, 1862, repeated", "298e6", METRE_PER_SECOND,
               FOUCAULT_1862_APPARATUS,
               note="'la vitesse de la lumiere dans l'espace': '298 000 kilometres par "
               "seconde de temps moyen', with no bound given beside it"),
        stated("The speed of light as received before Foucault, 1862", FOUCAULT_RECEIVED,
               METRE_PER_SECOND, FOUCAULT_1862,
               note="'suivant les donnees recues, ... 308 millions de metres par seconde'"),
        stated("Fizeau's fringe shift in running water, simple displacement, 1851", "0.23",
               DIMENSIONLESS, FIZEAU_1851,
               note="fringe widths; the mean of nineteen 'assez concordantes' observations, "
               "with no spread printed"),
        stated("Fizeau's fringe shift in running water, double displacement, 1851", "0.46",
               DIMENSIONLESS, FIZEAU_1851,
               note="fringe widths, on reversing the flow; he calls it twice the simple"),
        stated("Fizeau's speed of the water, 1851", "7.069", METRE_PER_SECOND, FIZEAU_1851,
               note="'7m,069 en une seconde'; an earlier note read 7.059"),
        stated("Fizeau's tubes' length, 1851", "1.487", METRE, FIZEAU_1851,
               note="the light crossed them twice"),
        stated("Fizeau's tubes' inner diameter, 1851", FIZEAU_TUBE_DIAMETER, METRE,
               FIZEAU_1851, note="'Le diametre interieur des tubes etait de 5mm,3' (p. 352); "
               "the tubes were of glass, the water driven through them under two atmospheres"),
        stated("Michelson's ratio of the speed in air to the speed in carbon disulphide, 1884",
               MICHELSON_RATIO, DIMENSIONLESS, MICHELSON_1884,
               note="the liquid's speed to the air's 'as one to 1.75', read as air over liquid, "
               "1.75; he gives no uncertainty, so the figure is undecided"),
        stated("Michelson's refractive index of carbon disulphide, 1884", MICHELSON_INDEX,
               DIMENSIONLESS, MICHELSON_1884,
               note="'The theoretical value is the refractive index of the liquid, or 1.65'; "
               "his figure, with no wavelength given"),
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
    note="Fizeau gave no uncertainty, so his figure decides nothing in a comparison. "
    "Foucault's figure is the speed in vacuum, so it is set beside the exact c of the metre's "
    "definition (CODATA 2018, docs/plans/decisions.md, decision 10). His bound of 500 000 "
    "metres a second is narrower than the 1.79e6 by which his figure lies below that speed: "
    "the bound was too small, and the comparison says so. Michelson's ratio is for carbon "
    "disulphide and decides nothing: no uncertainty is printed.",
)
