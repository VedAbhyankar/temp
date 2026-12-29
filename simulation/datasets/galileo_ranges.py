"""Galileo's two tables of ranges, as printed in the Fourth Day of *Two New Sciences* (1638), Propositions XII and XIII.

The tables stand on p. 284 to 285 of Crew and de Salvio's translation (Macmillan, 1914; Ed. Naz. VIII, [304]), read
on the page images of archive.org `dialoguesconcern00galiuoft`, leaves n317 and n318, on 2026-12-01. The first
gives "Amplitudes of semi-parabolas described with the same initial speed" for elevations of 45° to 89°, each entry
serving also for the complementary elevation printed beside it (44° to 1°); the second gives "Altitudes of
semi-parabolas described with the same initial speed" for 1° to 90°. Galileo takes 10 000 as "the greatest
amplitude for a parabola whose angle of elevation is 45°" (p. 282), the semi-parabola's amplitude, equal to the sum
of its sublimity and altitude; in modern form the amplitude at an elevation θ is 10 000 sin 2θ and the altitude
10 000 sin² θ, each in units of v²/(2g) / 10 000.

Least count: every entry is a whole number, so its least count is one unit; an entry rounded from the exact value
lies within half a unit of it. No uncertainty is printed: the entries are computations from a table of tangents
whose tangent of 45° is 10 000 (p. 282), and their errors are those of that table, of the arithmetic, and of the
printing.
"""

from simulation.epistemic.data import Source

TWO_NEW_SCIENCES_TABLES = Source(
    "Galileo Galilei, Dialogues Concerning Two New Sciences (Leiden, 1638), trans. H. Crew and A. de Salvio "
    "(Macmillan, 1914), Fourth Day, Propositions XII and XIII",
    where="pp. 284-285 (Ed. Naz. VIII, [304]): the tables of amplitudes and of altitudes",
    url="https://archive.org/details/dialoguesconcern00galiuoft/page/284/mode/2up",
)

# Elevation in degrees : amplitude of the semi-parabola, as printed (p. 284 for 45° to 69°, p. 285 for 70° to 89°).
# The entry for θ serves also for 90° − θ, printed beside it.
AMPLITUDES = {
    45: 10000, 46: 9994, 47: 9976, 48: 9945, 49: 9902, 50: 9848, 51: 9782, 52: 9704, 53: 9612, 54: 9511,
    55: 9396, 56: 9272, 57: 9136, 58: 8989, 59: 8829, 60: 8659, 61: 8481, 62: 8290, 63: 8090, 64: 7880,
    65: 7660, 66: 7431, 67: 7191, 68: 6944, 69: 6692, 70: 6428, 71: 6157, 72: 5878, 73: 5592, 74: 5300,
    75: 5000, 76: 4694, 77: 4383, 78: 4067, 79: 3746, 80: 3420, 81: 3090, 82: 2756, 83: 2419, 84: 2079,
    85: 1736, 86: 1391, 87: 1044, 88: 698, 89: 349,
}  # fmt: skip

# Elevation in degrees : altitude of the semi-parabola, as printed (1° to 25° and 46° to 70° on p. 284, the rest on
# p. 285).
ALTITUDES = {
    1: 3, 2: 13, 3: 28, 4: 50, 5: 76, 6: 108, 7: 150, 8: 194, 9: 245, 10: 302,
    11: 365, 12: 432, 13: 506, 14: 585, 15: 670, 16: 760, 17: 855, 18: 955, 19: 1060, 20: 1170,
    21: 1285, 22: 1402, 23: 1527, 24: 1685, 25: 1786, 26: 1922, 27: 2061, 28: 2204, 29: 2351, 30: 2499,
    31: 2653, 32: 2810, 33: 2967, 34: 3128, 35: 3289, 36: 3456, 37: 3621, 38: 3793, 39: 3962, 40: 4132,
    41: 4302, 42: 4477, 43: 4654, 44: 4827, 45: 5000, 46: 5173, 47: 5346, 48: 5523, 49: 5698, 50: 5868,
    51: 6038, 52: 6207, 53: 6379, 54: 6546, 55: 6710, 56: 6873, 57: 7033, 58: 7190, 59: 7348, 60: 7502,
    61: 7649, 62: 7796, 63: 7939, 64: 8078, 65: 8214, 66: 8346, 67: 8474, 68: 8597, 69: 8715, 70: 8830,
    71: 8940, 72: 9045, 73: 9144, 74: 9240, 75: 9330, 76: 9415, 77: 9493, 78: 9567, 79: 9636, 80: 9698,
    81: 9755, 82: 9806, 83: 9851, 84: 9890, 85: 9924, 86: 9951, 87: 9972, 88: 9987, 89: 9998, 90: 10000,
}  # fmt: skip

SCALE = 10000  # the amplitude at 45°, and the sum of sublimity and altitude, as Galileo sets it (p. 282)
LEAST_COUNT = 1  # one unit of the last printed place
