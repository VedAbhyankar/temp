"""Newton's drops from the dome of St Paul's: Principia, Book II, Prop. 40, Scholium,
Experiments 13 (June 1710) and 14 (July 1719, Desaguliers), as Motte's translation prints them.

Experiment 13. Six pairs of glass globes, one of each pair full of quicksilver, the other of
air, were let fall together from the top of St Paul's, 220 English feet, off a hinged table
whose pin an iron wire pulled out; the same pull let go a pendulum beating seconds. The table
prints each globe's weight in grains, its diameter in inches and its time of falling in
seconds and halves ("4 -", "4 +" for a little under and over 4). Newton found the
quicksilver globes slow against Galileo's 3" 42''' for 220 ft and took the hinged table to
have held every globe back by about 18''' (thirds, sixtieths of a second), and subtracted it.

Experiment 14. Five hogs' bladders, dried in a wooden sphere, were let fall from the lantern,
272 ft, beside a leaden globe of about 2 lb troy that took about 4 1/4 s. Observers on the
ground timed the bladders' lag behind the lead with machines beating four times a second;
an observer at the top timed the whole fall. Each bladder fell twice. Newton gives every
time; his table uses the first drop's times as the ground observers made them.

Uncertainties. Newton prints none. The instrument of Exper. 13 is cited: "a pendulum oscillating
to seconds" let go by the same pull as the table (p. 352). Its resolution is the beat, one second,
so each time of falling is taken as within half a beat of the true time (a maximum, sigma =
0.5 / sqrt 3 = 0.29 s, A0.40), the same for every time in the table whatever fraction it prints;
the halves and the signs in "4 -" and "4 +" are the observer's estimate within a beat, which the
text does not bound. The bladders' four times each (two drops, two stations; Exper. 14 names
"pendulums oscillating to half seconds" and machines "vibrating four times in one second", p. 353)
give a sigma from their own scatter. The weights, diameters and heights are printed without an
uncertainty and no balance or rule is described, so they are stated, sigma None (DATA.md: the
digits a source prints are no measure of its precision). These are used with caution: the
release by the hinged table, which Newton corrected by an amount he estimated, and the
bladders' fluttering, which he says lengthened some falls by half a second to a second, add
errors that only lengthen the times and that no figure here bounds.

Reading. Three scans of Motte's translation were read (OCR of the 1729 volume II; Chittenden's
1846 and 1848 American editions); the fractions of the bladders' weights, 137 1/2, 97 1/2
and 99 1/8 grains, are ambiguous in the OCR and are read as Chittenden's edition prints them
in its type (docs/sources/TO_READ.md: the page image to check). The third bladder's time in
the table is 18", where the text gives 18 7/8" for the same drop; both are kept.
"""

from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS, SECOND
from simulation.data import Dataset, Source, measured, stated

MOTTE = Source(
    "I. Newton, The Mathematical Principles of Natural Philosophy, tr. A. Motte (London, "
    "1729), vol. II, Book II, Section VII, Prop. XL, Scholium, Exper. 13 and 14; as reprinted "
    "by N. W. Chittenden (New York: Adee, 1846), pp. 351-354",
    where="the two tables of Exper. 13 (globes of mercury and of air; theory against "
    "experiment), the text and table of Exper. 14 (five bladders)",
    url="https://archive.org/details/newtonspmathema00newtrich",
)
WIKISOURCE = Source(
    "Wikisource transcription of Motte (1729), Book 2, Section 7",
    where="Exper. 13 and 14, the text (its tables are not transcribed)",
    url="https://en.wikisource.org/wiki/The_Mathematical_Principles_of_Natural_Philosophy_(1729)"
    "/Book_2/Section_7",
)

BEAT = "0.5"  # half the beat of "a pendulum oscillating to seconds" (p. 352): a maximum, A0.40

# weight in grains, diameter in inches, time as printed, time in seconds
AIR_GLOBES = (
    ("510", "5.1", "8 1/2", "8.5"),
    ("642", "5.2", "8", "8"),
    ("599", "5.1", "8", "8"),
    ("515", "5.0", "8 1/4", "8.25"),
    ("483", "5.0", "8 1/2", "8.5"),
    ("641", "5.2", "8", "8"),
)
MERCURY_GLOBES = (
    ("908", "0.8", "4", "4", BEAT),
    ("983", "0.8", "4 -", "4", BEAT),
    ("866", "0.8", "4", "4", BEAT),
    ("747", "0.75", "4 +", "4", BEAT),
    ("808", "0.75", "4", "4", BEAT),
    ("784", "0.75", "4 +", "4", BEAT),
)
# Newton's corrected times (18''' taken off) and the spaces his theory gives in them
NEWTON_CORRECTED = ("8.2", "7.7", "7.7", "7.95", "8.2", "7.7")  # 8"12''', 7"42''', 7"57'''
NEWTON_SPACES = ("226 ft 11 in", "230 ft 9 in", "227 ft 10 in", "224 ft 5 in",
                 "225 ft 5 in", "230 ft 7 in")  # fmt: skip
NEWTON_SPACES_FEET = ("226.917", "230.75", "227.833", "224.417", "225.417", "230.583")

# weight in grains, diameter in inches; the four times: ground and top, first and second drop
BLADDERS = (
    ("128", "5.28", ("19", "18.75", "19.125", "19")),
    ("156", "5.19", ("17", "18.5", "17.75", "18.625")),
    ("137.5", "5.3", ("18.875", "18.25", "18.25", "18.125")),
    ("97.5", "5.26", ("22", "23.25", "22.125", "24")),
    ("99.125", "5", ("21.125", "21", "21.625", "21.25")),
)
BLADDER_TABLE_TIMES = ("19", "17", "18", "22", "21.125")  # the table's, from the first drop
BLADDER_SPACES_FEET = ("271.917", "272.042", "272.583", "277.333", "282")  # 271 ft 11 in, ...


def _mean_and_sigma(texts):
    values = [float(t) for t in texts]
    mean = sum(values) / len(values)
    spread = (sum((v - mean) ** 2 for v in values) / (len(values) - 1)) ** 0.5
    return f"{mean:.4f}", f"{spread / len(values) ** 0.5:.4f}"


def _rows():
    rows = [
        stated("Exp. 13, height of the fall, feet", "220", DIMENSIONLESS, MOTTE),
        stated("Exp. 14, height of the fall, feet", "272", DIMENSIONLESS, MOTTE),
        stated("Exp. 13, Newton's correction for the table, seconds", "0.3", DIMENSIONLESS,
               MOTTE, note="18 thirds of a second, from the quicksilver globes' lag behind "
               "Galileo's 3\" 42''' for 220 ft"),  # fmt: skip
        stated("Exp. 13 and 14, density of rain-water over air", "860", DIMENSIONLESS, MOTTE),
        stated("Newton's fall in vacuo in one second, inches", "193.3333", DIMENSIONLESS,
               MOTTE, note="193 1/3 inches, as Prop. 40 uses it"),  # fmt: skip
    ]
    for n, (weight, diameter, printed, seconds) in enumerate(AIR_GLOBES, 1):
        rows += [
            stated(f"Exp. 13, air globe {n}, weight, grains", weight, DIMENSIONLESS, MOTTE),
            stated(f"Exp. 13, air globe {n}, diameter, inches", diameter, DIMENSIONLESS, MOTTE),
            measured(f"Exp. 13, air globe {n}, time of falling", seconds, BEAT, SECOND,
                     MOTTE, kind="maximum", note=f"printed {printed}\"; timed by a pendulum oscillating to "
                     "seconds (p. 352), within half a beat either way"),  # fmt: skip
            stated(f"Exp. 13, air globe {n}, Newton's corrected time", NEWTON_CORRECTED[n - 1],
                   SECOND, MOTTE),  # fmt: skip
            stated(f"Exp. 13, air globe {n}, Newton's theory, space in feet",
                   NEWTON_SPACES_FEET[n - 1], DIMENSIONLESS, MOTTE,
                   note=f"printed {NEWTON_SPACES[n - 1]}"),  # fmt: skip
        ]
    for n, (weight, diameter, printed, seconds, bound) in enumerate(MERCURY_GLOBES, 1):
        rows += [
            stated(f"Exp. 13, mercury globe {n}, weight, grains", weight, DIMENSIONLESS, MOTTE),
            stated(f"Exp. 13, mercury globe {n}, diameter, inches", diameter, DIMENSIONLESS,
                   MOTTE),  # fmt: skip
            measured(f"Exp. 13, mercury globe {n}, time of falling", seconds, bound, SECOND,
                     MOTTE, kind="maximum", note=f"printed {printed}\""),  # fmt: skip
        ]
    for n, (weight, diameter, times) in enumerate(BLADDERS, 1):
        mean, sigma = _mean_and_sigma(times)
        rows += [
            stated(f"Exp. 14, bladder {n}, weight, grains", weight, DIMENSIONLESS, MOTTE),
            stated(f"Exp. 14, bladder {n}, diameter, inches", diameter, DIMENSIONLESS, MOTTE),
            measured(f"Exp. 14, bladder {n}, mean time of falling", mean, sigma, SECOND, MOTTE,
                     note="the mean of four times (two drops, ground and top); sigma from "
                     "their scatter over sqrt 4; flutter, which lengthens, unbounded"),  # fmt: skip
            stated(f"Exp. 14, bladder {n}, time in Newton's table", BLADDER_TABLE_TIMES[n - 1],
                   SECOND, MOTTE),  # fmt: skip
            stated(f"Exp. 14, bladder {n}, Newton's theory, space in feet",
                   BLADDER_SPACES_FEET[n - 1], DIMENSIONLESS, MOTTE),  # fmt: skip
        ]
    return rows


ST_PAULS = Dataset(
    "ST_PAULS",
    "Newton's drops from St Paul's, 1710 and 1719",
    MOTTE,
    _rows(),
    note="Principia II, Prop. 40, Scholium, Exper. 13 and 14; Motte's translation",
)
