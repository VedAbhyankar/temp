"""Timed falls, measured: Riccioli and Grimaldi's drops at Bologna (1640-1650), and 's Gravesande's
balls dropped into clay (1742).

Riccioli timed clay balls of eight ounces falling from the windows of the Jesuit college and from
the towers of Bologna, the Asinelli above all, in strokes of a pendulum, and found the heights for
5, 10, ..., 25 strokes (experiment I), 6, 12, ..., 26 strokes (II) and 6 1/2, 13, 19 1/2, 26 strokes
(III). The table on p. 387 is copied here as printed: strokes, seconds and thirds, squares, Roman
feet. 's Gravesande dropped three equal brass balls whose weights stand as 1 : 2 : 3 into clay from
9 and 18 inches and measured the cavities' diameters in hundredths of the ball's diameter.

Each table gives one figure that can be tested: the power b of h = c n^b (Riccioli), and the power
n of the speed in the effect m v^n (fitted as twice the power of the height, v going as the root of
the height by the law of fall). Each power's sigma comes from the source's own statement of its
precision (A0.40, docs/guides/data.md, rule 1).
"""

import math

from mathematics.core.quantity import DIMENSIONLESS, Quantity
from simulation.epistemic.data import Dataset, Measurement, Source, stated

RICCIOLI_1651 = Source(
    "G. B. Riccioli, Almagestum Novum, tomus I, pars posterior, Bologna: Benatius (1651), liber IX, "
    "sectio IV, caput XXVI, headings II and III, pp. 384-387; read in the scan of the Google Books "
    "copy at the Internet Archive, item bub_gb_KcKeqsUu7FwC, leaves n421 to n424 (read 2026-12-01)",
    where="p. 387, the table 'Ordo experimentorum': vibrationes simplices, tempus primi mobilis in "
    "secunda and tertia, numeri quadrati, spatia confecta in pedes Romani; p. 384, the pendulum "
    "'alti unciam 1 15/100' of the old Roman foot, a single vibration 10 thirds (1/6 s); the two "
    "observers' counts never differed by 'unius integrae vibratiunculae'",
    url="https://archive.org/details/bub_gb_KcKeqsUu7FwC/page/n424",
)
GRANEY_2012 = Source(
    "C. M. Graney, 'Doubting, testing, and confirming Galileo: a translation of Giovanni Battista "
    "Riccioli's experiments regarding the motion of a falling body', arXiv:1204.3267 (2012); and "
    "'Anatomy of a fall: Giovanni Battista Riccioli and the story of g', Physics Today 65 (9), 36 "
    "(2012), doi 10.1063/PT.3.1716 (both read in full 2026-12-01)",
    where="the translation of pp. 384-387, and its reduction: g = 29.8 +- 0.7 Roman ft/s^2 from the "
    "four independent rows; the Roman foot as 0.296 m, 0.312 m (Asinelli tower 312 ft, 97.38 m, the "
    "arXiv text) or 0.301 m (98.37 m, the Physics Today text): the three are not consistent",
    url="https://arxiv.org/abs/1204.3267",
)
GRAVESANDE_1742 = Source(
    "W. J. 's Gravesande, Physices elementa mathematica, experimentis confirmata, sive introductio "
    "ad philosophiam Newtonianam, editio tertia, tomus I, Leiden: Langerak and Verbeek (1742), "
    "liber II, caput 3, sections 833-835 (the machine, experiment 3) and 855 (experiment 10), "
    "pp. 243-244; read in the scan at the Internet Archive, item BUSA077-240-_116, leaf n395 "
    "(read 2026-12-01)",
    where="p. 244: 'diametri Cavitatum, hisce partibus designatae erunt, A, 65; B, 76; C, 82 1/2; "
    "D, 87; E, 93 1/2', in hundredths of the ball's diameter (1 1/2 inch); 'Segmenta ergo sunt 80, "
    "162, 243, 320, 489; proxime ut 1. 2. 3. 4. 6.'; A, B, C the first, second and third balls from "
    "9 inches, D and E the second and third from 18; the balls' weights 'as one, two, three'",
    url="https://archive.org/details/BUSA077-240-_116/page/n395",
)
GRAVESANDE_1747 = Source(
    "W. J. 's Gravesande, Mathematical elements of natural philosophy, confirm'd by experiments, "
    "translated by J. T. Desaguliers, sixth edition, vol. I, London (1747), book II, chap. 3, "
    "sections 833-835 and 855, pp. 196-204; the Internet Archive, item "
    "bim_eighteenth-century_physices-elementa-mathe_gravesande-willem-jakob_1747_1, leaf n363",
    where="p. 204, the same five diameters and segments as the Latin of 1742, in English",
    url="https://archive.org/details/bim_eighteenth-century_physices-elementa-mathe_gravesande-willem-jakob_1747_1/page/n363",
)

# Riccioli's table, p. 387, as printed: (experiment, strokes, seconds, thirds, square, Roman feet).
# The square of 19 1/2 is printed 381 (380 1/4 exactly); the strokes 13 and 26 of experiment III
# are printed "13 0" and "26 0".
TABLE_387 = (
    ("I", "5", "0", "50", "25", "10"),
    ("I", "10", "1", "40", "100", "40"),
    ("I", "15", "2", "30", "225", "90"),
    ("I", "20", "3", "20", "400", "160"),
    ("I", "25", "4", "10", "625", "250"),
    ("II", "6", "1", "0", "36", "15"),
    ("II", "12", "2", "0", "144", "60"),
    ("II", "18", "3", "0", "324", "135"),
    ("II", "24", "4", "0", "576", "240"),
    ("II", "26", "4", "20", "676", "280"),
    ("III", "6.5", "1", "5", "42", "18"),
    ("III", "13", "2", "10", "169", "72"),
    ("III", "19.5", "3", "15", "381", "162"),
    ("III", "26", "4", "20", "676", "280"),
)
# A reading of the time: the two observers' counts 'never differed by one whole stroke' (p. 385),
# a maximum of one stroke, sigma = 1/sqrt(3) stroke (A0.40, kind "maximum"). A height: printed to
# the foot, the least count; half of it a maximum, sigma = 0.5/sqrt(3) foot.
STROKE_SIGMA = 1.0 / math.sqrt(3.0)
FOOT_SIGMA = 0.5 / math.sqrt(3.0)


def riccioli_rows():
    """The distinct drops of p. 387: experiment III's last row, 26 strokes and 280 feet, is the same
    drop from the Asinelli's crown as experiment II's last ('the same ball again and often transited
    the 280 feet', p. 386), so it is counted once."""
    seen, rows = set(), []
    for _, strokes, _, _, _, feet in TABLE_387:
        if (strokes, feet) not in seen:
            seen.add((strokes, feet))
            rows.append((float(strokes), float(feet)))
    return rows


def weighted_power(xs, ys, sigmas_ln_y):
    """The power b of y = c x^b, weighted least squares in logarithms, each ln y with its sigma:

        w_i = 1/s_i^2,  b = sum w (u - u_w)(v - v_w) / S,  S = sum w (u - u_w)^2,  sigma_b = 1/sqrt(S)

    and the chi-square of the residuals, n - 2 degrees of freedom."""
    us = [math.log(x) for x in xs]
    vs = [math.log(y) for y in ys]
    ws = [1.0 / (s * s) for s in sigmas_ln_y]
    total = sum(ws)
    ubar = sum(w * u for w, u in zip(ws, us)) / total
    vbar = sum(w * v for w, v in zip(ws, vs)) / total
    spread = sum(w * (u - ubar) ** 2 for w, u in zip(ws, us))
    b = sum(w * (u - ubar) * (v - vbar) for w, u, v in zip(ws, us, vs)) / spread
    chi2 = sum(w * (v - vbar - b * (u - ubar)) ** 2 for w, u, v in zip(ws, us, vs))
    return b, 1.0 / math.sqrt(spread), chi2


def riccioli_power(rows=None):
    """b of h = c n^b over Riccioli's drops; ln h carries sqrt((2 sigma_n / n)^2 + (sigma_h / h)^2),
    the time's error carried through h ~ n^2 at the power tested."""
    rows = riccioli_rows() if rows is None else rows
    sigmas = [math.hypot(2.0 * STROKE_SIGMA / n, FOOT_SIGMA / h) for n, h in rows]
    return weighted_power([n for n, _ in rows], [h for _, h in rows], sigmas)


# The air's share, a sourced estimate of the term the law of fall in a vacuum omits: Riccioli's
# class IV, p. 387, first row: a hollow clay ball of 10 ounces and a solid one of 20, of one size,
# let go together from 280 feet; the lighter was 15 feet behind when the heavier struck. Under a
# drag that goes as the area, the lag from a vacuum fall goes as A/m: the 10-ounce ball's lag is
# twice the 20-ounce ball's, so the 20-ounce ball lags 15 feet. A solid clay ball of 8 ounces has
# A/m larger by (20/8)^(1/3): 15 (20/8)^(1/3) = 20.4 feet of 280, a share of 0.073 at 26 strokes,
# growing as the time squared to leading order.
CLASS_IV_LAG = 15.0  # feet, p. 387, class IV, row 1
CLASS_IV_HEIGHT = 280.0


def riccioli_drag_shift():
    """The change in b when each height is restored by the air's share delta (n/26)^2: the model
    error of the vacuum law's b = 2 beside Riccioli's balls, a sourced estimate."""
    share = CLASS_IV_LAG * (20.0 / 8.0) ** (1.0 / 3.0) / CLASS_IV_HEIGHT
    rows = riccioli_rows()
    vacuum = [(n, h / (1.0 - share * (n / 26.0) ** 2)) for n, h in rows]
    return abs(riccioli_power(vacuum)[0] - riccioli_power(rows)[0])


def riccioli_drag_shift_quantity():
    """riccioli_drag_shift() as a dimensionless Quantity, the size of the air's model error on Riccioli's power of the
    time (the function the scene language calls, `riccioli_drag_shift()`)."""
    from mathematics.core.quantity import DIMENSIONLESS, Quantity

    return Quantity(riccioli_drag_shift(), DIMENSIONLESS)


# 's Gravesande's cavities, p. 244: (label, weight in the first ball's, height in inches, diameter
# in hundredths of the ball's). Least count half a hundredth; half of it a maximum, sigma =
# 0.25/sqrt(3) hundredth. The weights 'as one, two, three' are taken as exact: no precision is
# printed for them (a gap).
CAVITIES_244 = (
    ("A", "1", "9", "65"),
    ("B", "2", "9", "76"),
    ("C", "3", "9", "82.5"),
    ("D", "2", "18", "87"),
    ("E", "3", "18", "93.5"),
)
SEGMENTS_244 = ("80", "162", "243", "320", "489")  # printed, in the unit of his scholium's table
DIAMETER_SIGMA = 0.25 / math.sqrt(3.0)


def segment_volume(diameter):
    """The volume of the cap a ball of diameter 100 leaves when its cavity's rim has this diameter:
    radius R = 50, depth s = R - sqrt(R^2 - (d/2)^2), V = pi s^2 (3R - s) / 3."""
    radius = 50.0
    depth = radius - math.sqrt(radius * radius - (diameter / 2.0) ** 2)
    return math.pi * depth * depth * (3.0 * radius - depth) / 3.0


def gravesande_power():
    """n of the effect m v^n: V/m = c h^(n/2), v going as sqrt(h) (Galileo's law); n is twice the
    power of h in a weighted fit, each ln V with sigma (d ln V / d d) sigma_d."""
    heights, ys, sigmas = [], [], []
    for _, weight, height, diameter in CAVITIES_244:
        d = float(diameter)
        slope = (math.log(segment_volume(d + 1e-4)) - math.log(segment_volume(d - 1e-4))) / 2e-4
        heights.append(float(height))
        ys.append(segment_volume(d) / float(weight))
        sigmas.append(slope * DIAMETER_SIGMA)
    q, sigma_q, chi2 = weighted_power(heights, ys, sigmas)
    return 2.0 * q, 2.0 * sigma_q, chi2


_b, _sigma_b, _chi2_b = riccioli_power()
_n, _sigma_n, _chi2_n = gravesande_power()

TIMED_FALLS = Dataset(
    "TIMED_FALLS",
    "Riccioli's timed drops at Bologna (1651) and 's Gravesande's balls in clay (1742)",
    RICCIOLI_1651,
    [
        Measurement(
            "Riccioli 1651, the power of the time in h = c n^b",
            Quantity(_b, DIMENSIONLESS),
            Quantity(_sigma_b, DIMENSIONLESS),
            RICCIOLI_1651,
            f"13 distinct drops of p. 387; chi-square {_chi2_b:.2f} on 11 degrees of freedom, far "
            "below 11: the heights were sought for chosen strokes and printed where they fit, so "
            "the readings are not independent draws. Unit-free: neither the stroke's length in "
            "seconds nor the Roman foot in metres enters.",
            "stated: a time reading within one stroke (p. 385), a height to the foot",
        ),
        Measurement(
            "'s Gravesande 1742, the power of the speed in the effect m v^n",
            Quantity(_n, DIMENSIONLESS),
            Quantity(_sigma_n, DIMENSIONLESS),
            GRAVESANDE_1742,
            f"five cavities of p. 244; chi-square {_chi2_n:.2f} on 3 degrees of freedom. Segment "
            "volumes worked here from the diameters stand as 80 : 163.3 : 244.0 : 322.2 : 493.2, "
            "within 0.9 per cent of the printed 80, 162, 243, 320, 489. The weights 1 : 2 : 3 are "
            "taken as exact.",
            "stated: the diameters' least count, half a hundredth of the ball's diameter",
        ),
    ]
    + [
        stated(f"Riccioli 1651, experiment {e}, {n} strokes", feet, DIMENSIONLESS, RICCIOLI_1651,
               f"In old Roman feet; the time printed {s} seconds {t} thirds; the square {sq}.")
        for e, n, s, t, sq, feet in TABLE_387
    ]  # fmt: skip
    + [
        stated(f"'s Gravesande 1742, cavity {c}, diameter", d, DIMENSIONLESS, GRAVESANDE_1742,
               f"In hundredths of the ball's diameter; ball of weight {m} from {h} inches.")
        for c, m, h, d in CAVITIES_244
    ]  # fmt: skip
    + [
        stated("Riccioli 1651, the Asinelli tower from its crown to the parapet", "280", DIMENSIONLESS,
               RICCIOLI_1651, "Old Roman feet, by plumb line (p. 385); the tower's whole height 312."),
        stated("Riccioli 1651, one stroke of the pendulum", "0.166666666666667", DIMENSIONLESS,
               RICCIOLI_1651, "In seconds: 1/6 s, 10 thirds, by Riccioli's calibration against the "
               "fixed stars (book II, chapter 21, unread); no precision printed."),
    ],  # fmt: skip
    note="The Roman foot is not converted to metres: Graney's three readings of it (0.296, 0.312 "
    "and 0.301 m, GRANEY_2012) disagree with one another, the tower's modern height is quoted "
    "twice with different digits (97.38 m, 98.37 m), and Capra et al. (2010) was not read. Both "
    "powers are unit-free and need no conversion.",
)
