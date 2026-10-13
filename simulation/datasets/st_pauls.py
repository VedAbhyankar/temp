"""Newton's drops from the dome of St Paul's: Principia, Book II, Sect. VII, Prop. XL, Scholium,
Experiments 13 (June 1710) and 14 (July 1719, Desaguliers), as Motte's translation prints them.

Read on 2026-10-13 in the archive.org text of the book (newtonspmathema00newtrich, djvu OCR, with
its running heads 351 to 354). The scans' page images were not read: where the OCR's glyph for a
printed fraction is ambiguous, the figure is flagged "printed page unread" and carries no sigma.

Experiment 13. Six pairs of glass globes, one of each pair full of quicksilver, the other of air,
let fall together from the top of St Paul's, "a height of 220 English feet" (p. 351), off a hinged
table; the same pull let go "a pendulum oscillating to seconds". The table prints each globe's
weight in grains, its diameter in inches and its time of falling in seconds and fractions.

Experiment 14. Five hogs' bladders, dried in a wooden sphere, let fall from the lantern "from a
height of 272 feet" (p. 353), with a leaden globe of "about 2 pounds troy weight". Observers on the
ground timed the lag behind the lead "by pendulums oscillating to half seconds", one with "a
machine vibrating four times in one second"; an observer at the top timed the whole fall. Each
bladder fell twice. The table's times are the first drop's as the ground observers made them.

Uncertainties. Newton prints none. Each figure therefore carries its least count: half a unit in the
last place the source prints for it (DATA.md, "least count"), a bound the reading stays within, with
sigma = least count / sqrt 3 (JCGM 100:2008, section 4.3.7), and the convention "least count: the
source prints no uncertainty". The bladders' four times each (two drops, two stations) have a sigma
from their own scatter, labelled so. The release by the hinged table, which Newton corrected by an
amount he estimated, and the bladders' fluttering, which he says lengthened some falls by half a
second to a second, add errors that only lengthen the times; no figure here bounds them.
"""

from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS, SECOND, decimal
from simulation.data import Dataset, Measurement, Source, measured, stated

MOTTE = Source(
    "I. Newton, The Mathematical Principles of Natural Philosophy, tr. A. Motte (London, "
    "1729), vol. II, Book II, Section VII, Prop. XL, Scholium, Exper. 13 and 14; as reprinted "
    "by N. W. Chittenden (New York: Adee, 1846), pp. 351-354",
    where="Book II, Sect. VII, Prop. XL, Scholium: Exper. 13 (pp. 351-352, the table of the "
    "globes) and Exper. 14 (pp. 353-354, the table of the five bladders)",
    url="https://archive.org/details/newtonspmathema00newtrich",
)
WIKISOURCE = Source(
    "Wikisource transcription of Motte (1729), Book 2, Section 7",
    where="Exper. 13 and 14, the text (its tables are not transcribed)",
    url="https://en.wikisource.org/wiki/The_Mathematical_Principles_of_Natural_Philosophy_(1729)"
    "/Book_2/Section_7",
)

LEAST = "least count: the source prints no uncertainty"


def half_unit(text):
    """Half a unit in the last decimal place printed: "5.1" gives 0.05, "860" gives 0.5."""
    places = len(text.split(".")[1]) if "." in text else 0
    return f"0.{'0' * places}5"


# The times as printed, and the least count of each printed figure (half its last printed place):
# "8 1/2" is printed to the half second's place's quarter, "8" to the second, "8 1/4" to the quarter.
TIME_LEAST = {"8 1/2": "0.25", "8": "0.5", "8 1/4": "0.125", "4": "0.5", "4 -": "0.5", "4 +": "0.5"}
# Newton's inch: half an inch in feet, 1/24 ft; his correction's third: half a third, 1/120 s.
HALF_INCH_FEET = "0.0416667"
HALF_THIRD_SECOND = "0.00833333"
SIGN_NOTE = "the sign printed in '4 -' or '4 +' says 'a little under' or 'over' 4 and is not quantified"

# weight in grains, diameter in inches, time as printed, time in seconds
# Exper. 13, the air globes, table columns "Weights", "Diameters", "Times of falling" (p. 352).
AIR_GLOBES = (
    ("510", "5.1", "8 1/2", "8.5"),
    ("642", "5.2", "8", "8"),
    ("599", "5.1", "8", "8"),
    ("515", "5.0", "8 1/4", "8.25"),
    ("483", "5.0", "8 1/2", "8.5"),
    ("641", "5.2", "8", "8"),
)
# Exper. 13, the globes full of quicksilver: weights "908 grains", diameters "0.8 of an inch",
# times "4", "4 -", "4", "4 +", "4", "4 +" (p. 352); the fifth element is the least count.
MERCURY_GLOBES = (
    ("908", "0.8", "4", "4", "0.5"),
    ("983", "0.8", "4 -", "4", "0.5"),
    ("866", "0.8", "4", "4", "0.5"),
    ("747", "0.75", "4 +", "4", "0.5"),
    ("808", "0.75", "4", "4", "0.5"),
    ("784", "0.75", "4 +", "4", "0.5"),
)
# Newton's corrected times: "8" 12'''", "7" 42'''", "7" 57'''" (p. 352), 18''' subducted.
NEWTON_CORRECTED = ("8.2", "7.7", "7.7", "7.95", "8.2", "7.7")  # 8"12''', 7"42''', 7"57'''
# Newton's theory's spaces: "226 feet 11 inch.", "230 9", "227 10", "224 5", "225 5", "230 7".
NEWTON_SPACES = ("226 ft 11 in", "230 ft 9 in", "227 ft 10 in", "224 ft 5 in",
                 "225 ft 5 in", "230 ft 7 in")  # fmt: skip
NEWTON_SPACES_FEET = ("226.917", "230.75", "227.833", "224.417", "225.417", "230.583")

# Exper. 14, weight in grains, diameter in inches, the four times: ground and top, first and second
# drop. Printed weights "128 grains", "156", "137 1/2", "97 1/2", "99 1/8" (the last three ambiguous
# in the OCR, flagged); diameters "5.28 inches", "5.19", "5.3", "5.26", "5" (p. 354).
BLADDERS = (
    ("128", "5.28", ("19", "18.75", "19.125", "19")),
    ("156", "5.19", ("17", "18.5", "17.75", "18.625")),
    ("137.5", "5.3", ("18.875", "18.25", "18.25", "18.125")),
    ("97.5", "5.26", ("22", "23.25", "22.125", "24")),
    ("99.125", "5", ("21.125", "21", "21.625", "21.25")),
)
# The table's times, from the first drop: "19", "17", "18", "22", "21 1/8" (p. 354).
BLADDER_TABLE_TIMES = ("19", "17", "18", "22", "21.125")
# Newton's theory's spaces: "271 feet 11 in.", "272 0 1/2", "272 7", "277 4", "282 0" (p. 354).
BLADDER_SPACES_FEET = ("271.917", "272.042", "272.583", "277.333", "282")
# Figures whose printed glyph the OCR does not settle: the least count from the dataset's own
# digits, the printed page unread, no sigma (so the figure stays undecided, A0.40).
UNREAD = {
    "137.5": ("0.25", "137 1/2 grains, printed 137* in the OCR"),
    "97.5": ("0.25", "97 1/2 grains, printed 97d in the OCR"),
    "99.125": ("0.0625", "99 1/8 grains, printed 99& in the OCR"),
    "21.125": ("0.0625", "21 1/8 s, printed 21| in the OCR"),
    "193.3333": ("0.166667", "193 1/3 inches, printed 193| in the OCR (pp. 352, 353)"),
}


def _mean_and_sigma(texts):
    values = [float(t) for t in texts]
    mean = sum(values) / len(values)
    spread = (sum((v - mean) ** 2 for v in values) / (len(values) - 1)) ** 0.5
    return f"{mean:.4f}", f"{spread / len(values) ** 0.5:.4f}"


def _least(label, value, least, dimension, printed, note=""):
    """A figure printed without an uncertainty: its least count, half its last printed place."""
    tail = f"; {note}" if note else ""
    return measured(label, value, least, dimension, MOTTE, kind="maximum",
                    note=f"{LEAST}; printed {printed}{tail}")  # fmt: skip


def _figure(label, value, dimension, printed, note=""):
    """A figure printed without an uncertainty: its least count from the printed figure, or flagged."""
    if value in UNREAD:
        least, text = UNREAD[value]
        return stated(label, value, dimension, MOTTE,
                      note=f"{LEAST}; least count {least} from the dataset's own digits; "
                      f"the printed page unread; printed {text}")  # fmt: skip
    return _least(label, value, half_unit(value), dimension, printed, note)


def _time(label, printed, seconds):
    """A time as printed: its least count from its printed place (TIME_LEAST)."""
    return _least(label, seconds, TIME_LEAST[printed], SECOND, f'"{printed}"')


def _scatter(label, mean, sigma, note):
    """A bladder's mean time: sigma from the scatter of its four readings, labelled so."""
    return Measurement(label, decimal(mean, SECOND), decimal(sigma, SECOND), MOTTE,
                       note=note, basis="estimated from scatter of four readings")


def _rows():
    rows = [
        _figure("Exp. 13, height of the fall, feet", "220", DIMENSIONLESS, "220 English feet"),
        _figure("Exp. 14, height of the fall, feet", "272", DIMENSIONLESS, "272 feet"),
        _least("Exp. 13, Newton's correction for the table, seconds", "0.3", HALF_THIRD_SECOND,
               SECOND, "18'''", note="18 thirds of a second, subducted from the times (p. 352); "
               "the text says 'about 18'''"),  # fmt: skip
        _figure("Exp. 13 and 14, density of rain-water over air", "860", DIMENSIONLESS,
                "1 to 860", note="p. 354, the density of air taken as 1 to 860"),
        _figure("Newton's fall in vacuo in one second, inches", "193.3333", DIMENSIONLESS,
                "193 1/3 inches"),
    ]
    for n, (weight, diameter, printed, seconds) in enumerate(AIR_GLOBES, 1):
        rows += [
            _figure(f"Exp. 13, air globe {n}, weight, grains", weight, DIMENSIONLESS,
                    f"{weight} grains"),
            _figure(f"Exp. 13, air globe {n}, diameter, inches", diameter, DIMENSIONLESS,
                    f"{diameter} inches"),
            _time(f"Exp. 13, air globe {n}, time of falling", printed, seconds),
            _least(f"Exp. 13, air globe {n}, Newton's corrected time", NEWTON_CORRECTED[n - 1],
                   HALF_THIRD_SECOND, SECOND, "corrected time, thirds"),
            _least(f"Exp. 13, air globe {n}, Newton's theory, space in feet",
                   NEWTON_SPACES_FEET[n - 1], HALF_INCH_FEET, DIMENSIONLESS,
                   NEWTON_SPACES[n - 1]),  # fmt: skip
        ]
    for n, (weight, diameter, printed, seconds, least) in enumerate(MERCURY_GLOBES, 1):
        rows += [
            _figure(f"Exp. 13, mercury globe {n}, weight, grains", weight, DIMENSIONLESS,
                    f"{weight} grains"),
            _figure(f"Exp. 13, mercury globe {n}, diameter, inches", diameter, DIMENSIONLESS,
                    f"{diameter} of an inch"),
            _least(f"Exp. 13, mercury globe {n}, time of falling", seconds, least, SECOND,
                   f'"{printed}"', note=SIGN_NOTE),  # fmt: skip
        ]
    for n, (weight, diameter, times) in enumerate(BLADDERS, 1):
        mean, sigma = _mean_and_sigma(times)
        rows += [
            _figure(f"Exp. 14, bladder {n}, weight, grains", weight, DIMENSIONLESS,
                    f"{weight} grains"),
            _figure(f"Exp. 14, bladder {n}, diameter, inches", diameter, DIMENSIONLESS,
                    f"{diameter} inches"),
            _scatter(f"Exp. 14, bladder {n}, mean time of falling", mean, sigma,
                     note="the mean of four printed times (two drops, ground and top; their "
                     "printed places are eighths, least count 1/16 s, under the scatter); "
                     "sigma = sample standard deviation / sqrt 4; flutter, which lengthens, "
                     "unbounded"),  # fmt: skip
            _figure(f"Exp. 14, bladder {n}, time in Newton's table", BLADDER_TABLE_TIMES[n - 1],
                    SECOND, f"{BLADDER_TABLE_TIMES[n - 1]} s"),
            _least(f"Exp. 14, bladder {n}, Newton's theory, space in feet",
                   BLADDER_SPACES_FEET[n - 1], HALF_INCH_FEET, DIMENSIONLESS,
                   f"{BLADDER_SPACES_FEET[n - 1]} feet"),  # fmt: skip
        ]
    return rows


ST_PAULS = Dataset(
    "ST_PAULS",
    "Newton's drops from St Paul's, 1710 and 1719",
    MOTTE,
    _rows(),
    note="Principia II, Prop. 40, Scholium, Exper. 13 and 14; Motte's translation; no figure is "
    "printed with an uncertainty, each carries its least count or its scatter",
)
