"""What experiments found when light, clocks and fast particles were measured: the data
Tier 13b's triggers and presets set beside Galileo's, Newton's and Einstein's predictions.

Each figure is copied as its source prints it, with the source's page, table or equation.
A figure no search or fetch could trace stays out, listed in docs/sources/TO_READ.md.
Conventions: docs/guides/data.md.
"""

from engine.tier0_kinematics_scalar.quantity import (
    DIMENSIONLESS,
    METRE,
    METRE_PER_SECOND,
    SECOND,
    Dimension,
)
from simulation.data import Dataset, Source, measured, stated, upper_limit

HERTZ = Dimension(time=-1)

MICHELSON_MORLEY_1887 = Source(
    "A. A. Michelson and E. W. Morley, 'On the relative motion of the Earth and the "
    "luminiferous ether', American Journal of Science (3rd series) 34(203), 333-345 (1887)",
    where="the conclusion, and the tables of noon and evening observations, July 8 to 12, 1887",
    url="https://en.wikisource.org/wiki/On_the_Relative_Motion_of_the_Earth_and_the_Luminiferous_Ether",
)
MICHELSON_MORLEY_1886 = Source(
    "A. A. Michelson and E. W. Morley, 'Influence of motion of the medium on the velocity of "
    "light', American Journal of Science (3rd series) 31(185), 377-386 (1886)",
    where="the final weighted value of the displacement, and the coefficient x drawn from it",
    url="https://en.wikisource.org/wiki/Influence_of_Motion_of_the_Medium_on_the_Velocity_of_Light",
)
BERTOZZI = Source(
    "W. Bertozzi, 'Speed and kinetic energy of relativistic electrons', American Journal of "
    "Physics 32(7), 551-555 (1964), doi 10.1119/1.1970770; the film 'The Ultimate Speed' "
    "(Educational Services Inc., 1962)",
    where="read from a scan of the printed pages (M. Richmond, RIT, "
    "spiff.rit.edu/classes/phys314/lectures/relmom/bertozzi.html, 2026-10-07): Table I, p. "
    "552, the flight times over 8.4 m; p. 553, 'an absolute error of less than 7 x 10^-10 "
    "sec'; Fig. 3's table, (v/c)^2 observed; p. 555, the calorimetry",
    url="https://doi.org/10.1119/1.1970770",
)
FRISCH_SMITH = Source(
    "D. H. Frisch and J. H. Smith, 'Measurement of the relativistic time dilation using "
    "mu-mesons', American Journal of Physics 31, 342-355 (1963)",
    where="read from the printed pages (a scan at physics.gmu.edu, 2026-10-07): the abstract; "
    "Table I and the text of p. 348 (the counts, the 6255 ft = 1907 m path, the 27 expected); "
    "p. 351 (the speeds); p. 355 (the backgrounds, the ratio and the dilation factors)",
    url="https://doi.org/10.1119/1.1969508",
)
BAILEY = Source(
    "J. Bailey, K. Borer, F. Combley, H. Drumm, F. Krienen, F. Lange, E. Picasso, W. von "
    "Ruden, F. J. M. Farley, J. H. Field, W. Flegel and P. M. Hattersley, 'Measurements of "
    "relativistic time dilatation for positive and negative muons in a circular orbit', "
    "Nature 268, 301-305 (1977)",
    where="the abstract: gamma = 29.33, the two mean lives, and tau0 of the negative muon",
    url="https://www.nature.com/articles/268301a0",
)
CERN_RING = Source(
    "CERN Archives, 'Muon g-2 experiment', the guide to the experimental physics archives",
    where="the third CERN g-2 experiment's storage ring, 14 m in diameter, its muons at the "
    "'magic' momentum 3.094 GeV/c (from search summaries)",
    url="https://scientific-info.cern/archives/CERN_archive/guide/experimental_physics/SC/isamuon",
)
HAFELE_KEATING = Source(
    "J. C. Hafele and R. E. Keating, 'Around-the-world atomic clocks: predicted relativistic "
    "time gains' and '... observed relativistic time gains', Science 177, 166-168 and 168-170 "
    "(1972)",
    where="the observed time gains of the flown clocks over the U.S. Naval Observatory's, "
    "and the predicted gains with their gravitational and kinematic parts (search summaries)",
    url="https://doi.org/10.1126/science.177.4044.168",
)
ASHBY = Source(
    "N. Ashby, 'Relativity in the Global Positioning System', Living Reviews in Relativity 6, "
    "1 (2003)",
    where="read in Europe PMC's full text (PMC5253894, 2026-10-07): equation (18), the "
    "geoid's effective potential; equations (34) to (36), the rate offset and the factory "
    "frequency; section 5, NTS-2's measured rate; section 9, the semi-major axis a0 and the "
    "Earth's equatorial radius a1",
    url="https://link.springer.com/article/10.12942/lrr-2003-1",
)
ALVAGER = Source(
    "T. Alvager, F. J. M. Farley, J. Kjellman and I. Wallin, 'Test of the second postulate of "
    "special relativity in the GeV region', Physics Letters 12(3), 260-262 (1964)",
    where="page 261: gamma rays from neutral pions of speed 0.99975 c, timed over S = 31.450 m",
    url="https://doi.org/10.1016/0031-9163(64)91095-9",
)
ROSSI_HALL = Source(
    "B. Rossi and D. B. Hall, 'Variation of the rate of decay of mesotrons with momentum', "
    "Physical Review 59, 223-228 (1941)",
    where="the mesotron's proper lifetime (search summaries of the paper)",
    url="https://doi.org/10.1103/PhysRev.59.223",
)
GW170817 = Source(
    "B. P. Abbott et al. (LIGO Scientific Collaboration, Virgo Collaboration, Fermi GBM and "
    "INTEGRAL), 'Gravitational waves and gamma-rays from a binary neutron star merger: "
    "GW170817 and GRB 170817A', Astrophysical Journal Letters 848, L13 (2017)",
    where="the abstract: the gamma-ray burst followed the merger by 1.74 +- 0.05 s",
    url="https://doi.org/10.3847/2041-8213/aa920c",
)

RAINVILLE = Source(
    "S. Rainville, J. K. Thompson, E. G. Myers et al., 'A direct test of E = mc^2', Nature 438, "
    "1096-1097 (2005)",
    where="the abstract: atomic-mass differences of silicon and sulphur isotopes in a Penning "
    "trap and the wavelengths of the gamma rays of neutron capture combine to "
    "1 - Delta(m c^2)/E = (-1.4 +- 4.4) x 10^-7 (read in PubMed's record, PMID 16371997, "
    "2026-10-19)",
    url="https://doi.org/10.1038/4381096a",
)

# Bertozzi's five runs, the kinetic energies in MeV as printed (a megaelectronvolt is
# 1.602176634e-13 J exactly, SI 2019) and v^2/c^2 as printed, in order.
BERTOZZI_ENERGIES_MEV = ("0.5", "1.0", "1.5", "4.5", "15")
BERTOZZI_SPEEDS_SQUARED = ("0.752", "0.828", "0.922", "0.974", "1.0")
BERTOZZI_FLIGHT_PATH = "8.4"  # m
# Table I, p. 552: the time for the burst to cross the 8.4 m, as printed in units of 10^-8 s.
BERTOZZI_FLIGHT_TIMES = ("3.23e-8", "3.08e-8", "2.92e-8", "2.84e-8", "2.80e-8")
# p. 555: the calorimetry at the settings of the 1.5 and 4.5 MeV runs. Galvanometer deflections
# of 12 1/2 and 36 1/2 divisions, "each division ... equivalent to about 0.80 joules"; "a total
# charge of about 6.1 x 10^-6 coulombs (80 register counts)", one count 7.6 x 10^-8 C.
BERTOZZI_CALORIMETER_RUNS_MEV = ("1.5", "4.5")
BERTOZZI_DEFLECTIONS = ("12.5", "36.5")  # divisions
BERTOZZI_JOULES_PER_DIVISION = "0.80"
BERTOZZI_COUNTS, BERTOZZI_COULOMBS_PER_COUNT = "80", "7.6e-8"

# Michelson and Morley's readings, 1887: the screw-head divisions at the seventeen marks of
# one turn (16, 1, 2, ..., 16), each the mean of six readings; one division is 0.02 of a
# wavelength. Noon: July 8, 9 and 11, turned against the hands of a watch. Evening: July 8,
# 9 and 12, turned with them.
MICHELSON_MORLEY_NOON = (
    ("44.7", "44.0", "43.5", "39.7", "35.2", "34.7", "34.3", "32.5", "28.2",
     "26.2", "23.8", "23.2", "20.3", "18.7", "17.5", "16.8", "13.7"),
    ("57.4", "57.3", "58.2", "59.2", "58.7", "60.2", "60.8", "62.0", "61.5",
     "63.3", "65.8", "67.3", "69.7", "70.7", "73.0", "70.2", "72.2"),
    ("27.3", "23.5", "22.0", "19.3", "19.2", "19.3", "18.7", "18.8", "16.2",
     "14.3", "13.3", "12.8", "13.3", "12.3", "10.2", "7.3", "6.5"),
)  # fmt: skip
MICHELSON_MORLEY_EVENING = (
    ("61.2", "63.3", "63.3", "68.2", "67.7", "69.3", "70.3", "69.8", "69.0",
     "71.3", "71.3", "70.5", "71.2", "71.2", "70.5", "72.5", "75.7"),
    ("26.0", "26.0", "28.2", "29.2", "31.5", "32.0", "31.3", "31.7", "33.0",
     "35.8", "36.5", "37.3", "38.8", "41.0", "42.7", "43.7", "44.0"),
    ("66.8", "66.5", "66.0", "64.3", "62.2", "61.0", "61.3", "59.7", "58.2",
     "55.7", "53.7", "54.7", "55.0", "58.2", "58.5", "57.0", "56.0"),
)  # fmt: skip
MICHELSON_MORLEY_DIVISION = "0.02"  # of a wavelength, "the mean value being near 50"

RELATIVITY = Dataset(
    "RELATIVITY",
    "Light, clocks and fast particles: the measurements special relativity answers",
    MICHELSON_MORLEY_1887,
    [
        upper_limit(
            "fringe shift on turning through a right angle", "0.02", "certainly",
            DIMENSIONLESS, MICHELSON_MORLEY_1887,
            note="'The actual displacement was certainly less than the twentieth part of "
            "this', of the 0.4 fringe expected.",
        ),
        upper_limit(
            "fringe shift on turning through a right angle, probably", "0.01", "probably",
            DIMENSIONLESS, MICHELSON_MORLEY_1887,
            note="'... and probably less than the fortieth part.'",
        ),
        stated(
            "fringe shift the ether predicts", "0.4", DIMENSIONLESS, MICHELSON_MORLEY_1887,
            note="'2 x 10^7 wave-lengths of yellow light; hence the displacement to be "
            "expected was 0.4 fringe': their theory's number, 2 D v^2/V^2 with v/V = 10^-4.",
        ),
        stated(
            "light path in each arm", "11", METRE, MICHELSON_MORLEY_1887,
            note="'The distance D was about eleven meters, or 2 x 10^7 wave-lengths'.",
        ),
        stated(
            "Fresnel's drag coefficient for water", "0.434", DIMENSIONLESS,
            MICHELSON_MORLEY_1886,
            note="'x = .434 with a possible error of +- .02', beside Fresnel's (n^2 - 1)/n^2 "
            "= .437; the kind of error a 'possible error' is, the paper leaves unstated.",
        ),
        *(
            stated(
                f"Bertozzi v^2/c^2 at {energy} MeV", value, DIMENSIONLESS, BERTOZZI,
                note="Fig. 3's table, (v/c)^2 observed, worked from Table I's flight time; "
                "the paper prints no error beside it, and its timing error is the flight "
                "time's, below.",
            )
            for energy, value in zip(BERTOZZI_ENERGIES_MEV, BERTOZZI_SPEEDS_SQUARED)
        ),
        *(
            measured(
                f"Bertozzi flight time at {energy} MeV", value, "7e-10", SECOND, BERTOZZI,
                kind="maximum",
                note="Table I; 'the separation between the two signals ... represents the "
                "time of flight of the electron burst with an absolute error of less than "
                "7 x 10^-10 sec' (p. 553), a maximum: sigma = a/sqrt(3).",
            )
            for energy, value in zip(BERTOZZI_ENERGIES_MEV, BERTOZZI_FLIGHT_TIMES)
        ),
        *(
            measured(
                f"Bertozzi calorimetric energy per electron in MeV, {run} MeV setting", value,
                spread, DIMENSIONLESS, BERTOZZI,
                note="'the energies indicated by this direct thermal technique were about 1.6 "
                "and 4.8 MeV. These agree with the expected energies within the experimental "
                "error (about 10%)' (p. 555); the 10% read as one standard deviation, as the "
                "dataset reads a twentieth-century error.",
            )
            for run, value, spread in (("1.5", "1.6", "0.16"), ("4.5", "4.8", "0.48"))
        ),
        measured(
            "time dilation factor of muons from Mount Washington", "8.8", "0.8",
            DIMENSIONLESS, FRISCH_SMITH,
            note="p. 355: 'an observed time dilation factor 8.8 +- 0.8 (statistical standard "
            "deviation only)', the authors adding that the over-all error 'is probably "
            "somewhat greater'.",
        ),
        measured(
            "muons an hour at the summit", "563", "10", DIMENSIONLESS, FRISCH_SMITH,
            note="Table I, the average of six one-hour runs (568, 554, 582, 527, 588, 559), "
            "its statistical standard deviation; muons of 0.9950 to 0.9954 c stopping in the "
            "scintillator.",
        ),
        measured(
            "muons an hour at sea level", "408", "9", DIMENSIONLESS, FRISCH_SMITH,
            note="Table I, the average of five one-hour runs at Cambridge (412, 403, 436, "
            "395, 393).",
        ),
        measured(
            "share of the summit's muons reaching sea level", "0.722", "0.021", DIMENSIONLESS,
            FRISCH_SMITH,
            note="p. 355: (408 +- 9 - 11 +- 2)/(563 +- 10 - 13 +- 2) = 397/550, the "
            "accidental backgrounds subtracted.",
        ),
        stated(
            "muons expected at sea level without time dilation", "27", DIMENSIONLESS,
            FRISCH_SMITH,
            note="p. 348: 568 counted in the run of Fig. 6, its chart read at 6.4 us.",
        ),
        measured(
            "muon mean life at rest used by Frisch and Smith", "2.211e-6", "0.003e-6", SECOND,
            FRISCH_SMITH, note="p. 352, 'from other experiments'.",
        ),
        stated(
            "height of the summit station above the sea-level one", "1907", METRE,
            FRISCH_SMITH, note="p. 348: 'a 6255-ft vertical path ... (1907 m)'.",
        ),
        stated("Lorentz factor of the stored muons", "29.33", DIMENSIONLESS, BAILEY),
        measured("positive muon's mean life in the ring", "64.419e-6", "0.058e-6", SECOND, BAILEY),
        measured("negative muon's mean life in the ring", "64.368e-6", "0.029e-6", SECOND, BAILEY),
        measured(
            "negative muon's mean life at rest, assuming special relativity",
            "2.1948e-6", "0.0010e-6", SECOND, BAILEY,
        ),
        stated(
            "radius of the muon storage ring", "7", METRE, CERN_RING,
            note="Half of the 14 m diameter the CERN Archives give.",
        ),
        measured(
            "time gained by clocks flown eastward", "-59e-9", "10e-9", SECOND, HAFELE_KEATING,
            note="Observed over the flight round the world, against the ground clocks.",
        ),
        measured(
            "time gained by clocks flown westward", "273e-9", "7e-9", SECOND, HAFELE_KEATING,
        ),
        stated(
            "gravitational part predicted for the eastward flight", "144e-9", SECOND,
            HAFELE_KEATING,
            note="General relativity's part, outside the engine, as the authors computed it; "
            "their predicted total was -40 +- 23 ns, the kinematic part -184 ns.",
        ),
        stated(
            "gravitational part predicted for the westward flight", "179e-9", SECOND,
            HAFELE_KEATING,
            note="Their predicted total was 275 +- 21 ns, the kinematic part 96 ns.",
        ),
        stated(
            "GPS clock's fractional rate offset", "-4.4647e-10", DIMENSIONLESS, ASHBY,
            note="Equation (35): 3 G M/(2 a c^2) + Phi_0/c^2 = +2.5046e-10 - 6.9693e-10.",
        ),
        stated(
            "GPS clock's frequency set before launch", "10.22999999543e6", HERTZ, ASHBY,
            note="Equation (36): (1 - 4.4647e-10) x 10.23 MHz.",
        ),
        stated(
            "3 G M/(2 a c^2) for a GPS orbit", "2.5046e-10", DIMENSIONLESS, ASHBY,
            note="Equation (35), its first term: of it, G M/(2 a c^2) is the speed's part "
            "v^2/(2 c^2) and G M/(a c^2) the height's.",
        ),
        stated(
            "the geoid's effective potential over c^2", "-6.9693e-10", DIMENSIONLESS, ASHBY,
            note="Equation (35)'s second term; equation (18) prints -6.96927e-10, the sum of "
            "the Earth's mass (-6.95348e-10), its quadrupole and the ground's rotation "
            "(-1.203e-12).",
        ),
        stated(
            "NTS-2 clock's rate over clocks on the ground", "442.5e-12", DIMENSIONLESS, ASHBY,
            note="Section 5: 'operated for about 20 days ... The frequency measured during "
            "that interval was +442.5 parts in 10^12 compared to clocks on the ground, while "
            "general relativity predicted +446.5 parts in 10^12', for a clock 'at 4.2 earth "
            "radii'. No uncertainty printed (Buisson et al. 1978, to read).",
        ),
        stated(
            "general relativity's predicted rate for NTS-2", "446.5e-12", DIMENSIONLESS, ASHBY,
            note="Section 5, the prediction beside NTS-2's measured rate.",
        ),
        stated(
            "GPS satellite's illustrative orbital eccentricity", "1e-2", DIMENSIONLESS, ASHBY,
            note="Section 5, after equation (39): 'For a satellite of eccentricity e = 0.01, the maximum size "
            "of this term is about 23 ns.' Illustrative: the GPS constellation's own e is not printed in this source.",
        ),
        stated(
            "Earth's equatorial radius in WGS-84", "6.3781370e6", METRE, ASHBY,
            note="Section 9 and equation (13): a1.",
        ),
        stated(
            "GPS orbit's semi-major axis", "2.656175e7", METRE, ASHBY,
            note="Section 9, among the WGS-84 values: a0 = 2.656175 x 10^7 m.",
        ),
        measured(
            "speed of gamma rays from pions at 0.99975 c", "2.9977e8", "0.0004e8",
            METRE_PER_SECOND, ALVAGER,
            note="Printed as (2.9977 +- 0.0004) x 10^10 cm/sec; the paper reads it as "
            "k = (-3 +- 13) x 10^-5 in c' = c + k v.",
        ),
        measured(
            "mesotron's proper lifetime", "2.4e-6", "0.3e-6", SECOND, ROSSI_HALL,
            note="Counted at Denver and at Echo Lake, higher up; from search summaries.",
        ),
        measured(
            "Rainville 2005: 1 - Delta(m c^2)/E", "-1.4e-7", "4.4e-7", DIMENSIONLESS, RAINVILLE,
            note="The two tests, silicon and sulphur, combined; the '+-' read as one standard "
            "uncertainty.",
        ),
        measured(
            "delay of GRB 170817A after GW170817", "1.74", "0.05", SECOND, GW170817,
            note="Gravity and light, sent together 40 Mpc away, arrived 1.7 s apart.",
        ),
    ],  # fmt: skip
    note="A '+-' in a source of the twentieth century is read as one standard deviation, "
    "the convention of its field; Michelson and Morley's 'possible error' of 1886 is left "
    "unread, its kind unstated. Figures quoted from search summaries name the summaries in their Source.",
)
