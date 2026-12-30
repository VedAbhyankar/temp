"""Prologue 2's figures and numbers, "Measure and its error": worked in exact fractions where the
source's figures allow, in binary64 where a root or a sine enters, each figure from the numbers
its source prints, cited where they are held.

Each figure function returns one SVG element as text, for {{svg:pro2.NAME}}.
"""

import math
from fractions import Fraction

from book_figures.ch0_marks import Frame, segment, svg, text, ticks

# --- Kater's twelve runs (Phil. Trans. 108, 1818; simulation/datasets/seconds_pendulum.py) ---

KATER_RUNS = (
    ("A", "39.13857"), ("B", "39.13822"), ("C", "39.13804"), ("D", "39.13803"),
    ("E", "39.13837"), ("F", "39.13842"), ("G", "39.13831"), ("H", "39.13840"),
    ("I", "39.13834"), ("K", "39.13825"), ("L", "39.13819"), ("M", "39.13829"),
)  # fmt: skip
KATER_SCALES = (("Shuckburgh", "39.13860"), ("Bird", "39.13842"), ("Roy", "39.13717"))


def mean_and_spread(values):
    """(mean, s, s/√n) of a list of Fractions: the mean exact, s and s/√n in binary64
    (JCGM 100:2008, 4.2.1 to 4.2.3)."""
    n = len(values)
    mean = sum(values, Fraction(0)) / n
    s = math.sqrt(float(sum((v - mean) ** 2 for v in values) / (n - 1)))
    return mean, s, s / math.sqrt(n)


def sci(x, digits=3):
    """x as "1.55 × 10⁻⁴", with `digits` significant figures."""
    mantissa, exponent = f"{x:.{digits - 1}e}".split("e")
    sup = str.maketrans("-0123456789", "⁻⁰¹²³⁴⁵⁶⁷⁸⁹")
    return f"{mantissa} × 10{str(int(exponent)).translate(sup)}"


def kater():
    """(mean, s, u) of the twelve runs, in inches."""
    return mean_and_spread([Fraction(v) for _, v in KATER_RUNS])


def kater_halves():
    """((mean, s, u) of runs A to F, (mean, s, u) of G to M, z of their difference)."""
    runs = [Fraction(v) for _, v in KATER_RUNS]
    first, second = mean_and_spread(runs[:6]), mean_and_spread(runs[6:])
    z = float(abs(first[0] - second[0])) / math.hypot(first[2], second[2])
    return first, second, z


# --- the Earth, GRS80 (Moritz 2000) -------------------------------------------------------------

GRS80_A = 6378137.0  # m, defining
GRS80_B = 6356752.3141  # m, derived
MOON_DISTANCE = 384400e3  # m, the semimajor axis of the Moon's mean orbit, to the kilometre
AU = 149597870700.0  # m, exact (IAU 2012 Resolution B2)


def meridian_quadrant(steps=20000):
    """The length of a quarter meridian of the GRS80 ellipsoid, ∫ a(1 − e²)/(1 − e² sin²φ)^{3/2} dφ
    from 0 to π/2, by the midpoint rule (its error far below the metre at this many steps)."""
    e2 = 1 - (GRS80_B / GRS80_A) ** 2
    h = math.pi / 2 / steps
    return sum(GRS80_A * (1 - e2) / (1 - e2 * math.sin((k + 0.5) * h) ** 2) ** 1.5 for k in range(steps)) * h


def mean_radius():
    """(2a + b)/3 of GRS80, in metres."""
    return (2 * GRS80_A + GRS80_B) / 3


def sun_over_moon():
    """1 au over the Moon's mean distance."""
    return AU / MOON_DISTANCE


def half_moon_angle():
    """The angle at the Earth between the Moon at half moon and the Sun, in degrees, for the mean
    distances: arccos(Moon/Sun)."""
    return math.degrees(math.acos(MOON_DISTANCE / AU))


# --- the figures ---------------------------------------------------------------------------------


def eratosthenes():
    """Left, the Earth to scale: the Sun's rays, parallel, reach Syene and Alexandria, whose radii
    meet at the centre at 7.2° (1/50 of a circle). Right, the ground between the two places
    magnified, on a circle of radius 1350 units: the gnomons stand along the radii; at Syene the ray
    runs down the gnomon, at Alexandria it passes the tip at 7.2° to the gnomon and ends its shadow.
    Every angle drawn is the true 7.2°."""
    body = []
    angle = math.radians(7.2)
    # to scale
    cx, cy, r = 140.0, 172.0, 110.0
    body.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" style="fill:none;stroke:var(--ink);stroke-width:1.4"/>')
    syene = (cx, cy - r)
    alex = (cx - r * math.sin(angle), cy - r * math.cos(angle))
    for x, y in (syene, alex):
        body.append(segment(x, 26, x, y, "refuse", 1.0))
        body.append(segment(cx, cy, x, y, "ink-3", 1.0))
    body.append(text(syene[0] + 6, syene[1] + 22, "Syene", "start", "ink-2", 10))
    body.append(text(alex[0] - 6, alex[1] + 22, "Alexandria", "end", "ink-2", 10))
    arc_r = 64
    p0 = (cx, cy - arc_r)
    p1 = (cx - arc_r * math.sin(angle), cy - arc_r * math.cos(angle))
    body.append(f'<path d="M{p0[0]:.1f},{p0[1]:.1f} A{arc_r},{arc_r} 0 0 0 {p1[0]:.1f},{p1[1]:.1f}" '
                'style="fill:none;stroke:var(--truth);stroke-width:1.6"/>')
    body.append(text(p1[0] - 6, p1[1] + 6, "7.2°", "end", "truth", 10))
    body.append(f'<circle cx="{cx}" cy="{cy}" r="2" style="fill:var(--ink)"/>')
    body.append(text(cx, cy + 16, "the Earth's centre", "middle", "ink-2", 10))
    body.append(text(cx + 22, 40, "the Sun's rays", "start", "refuse", 10))
    # magnified: a circle of radius R, Syene at its top, Alexandria 7.2° round to the left
    big, ox, top_y, h = 1350.0, 520.0, 236.0, 100.0
    oy = top_y + big
    ground = []
    for k in range(41):
        a = math.radians(-9.0 + 10.5 * k / 40)
        ground.append(f"{ox + big * math.sin(a):.1f},{oy - big * math.cos(a):.1f}")
    body.append(f'<polyline points="{" ".join(ground)}" style="fill:none;stroke:var(--ink);stroke-width:1.4"/>')
    feet = ((ox, top_y, 0.0), (ox - big * math.sin(angle), oy - big * math.cos(angle), angle))
    for fx, fy, a in feet:
        tip = (fx - h * math.sin(a), fy - h * math.cos(a))
        body.append(segment(fx, fy, tip[0], tip[1], "ink", 2.4))  # the gnomon, along the radius
        body.append(segment(fx, fy, fx + 46 * math.sin(a), fy + 46 * math.cos(a), "ink-3", 1.0, "4 3"))  # the radius
        ground_y = oy - math.sqrt(big * big - (tip[0] - ox) ** 2)  # where the ray past the tip meets the ground
        body.append(segment(tip[0], 26, tip[0], ground_y, "refuse", 1.0))
        if a:
            body.append(segment(fx, fy, tip[0], ground_y, "ink", 3.4))  # the shadow
            ar = 62.0
            q0 = (tip[0], tip[1] + ar)
            q1 = (tip[0] + ar * math.sin(a), tip[1] + ar * math.cos(a))
            body.append(f'<path d="M{q0[0]:.1f},{q0[1]:.1f} A{ar},{ar} 0 0 0 {q1[0]:.1f},{q1[1]:.1f}" '
                        'style="fill:none;stroke:var(--truth);stroke-width:1.6"/>')
            body.append(text(tip[0] - 6, tip[1] + ar - 4, "7.2°", "end", "truth", 10))
            body.append(text(tip[0] - 8, tip[1] + 4, "gnomon", "end", "ink-2", 10))
            body.append(text(tip[0] - 6, ground_y + 18, "shadow", "end", "ink-2", 10))
    body.append(text(feet[0][0] + 8, top_y + 20, "Syene", "start", "ink-2", 10))
    body.append(text(feet[1][0] + 10, feet[1][1] - 8, "Alexandria", "start", "ink-2", 10))
    body.append(text((feet[0][0] + feet[1][0]) / 2 + 20, top_y - 30, "5000 stadia apart", "middle", "ink-2", 10))
    body.append(text(feet[1][0] + 10, feet[1][1] + 40, "radii, to the centre", "start", "ink-3", 10))
    body.append(text(ox + 8, 40, "the Sun's rays", "start", "refuse", 10))
    return svg(580, 296, "Eratosthenes' measurement of the Earth: parallel rays and two gnomons", "".join(body))


def half_moon():
    """Aristarchus' triangle at half moon: the Earth B, the Moon C and the Sun A, the angle at C
    right, the angle at B 87° (his hypothesis). Above, to scale, the Sun 19.1 times as far as the
    Moon; below, the corner at B and C magnified six times, where the two angles can be seen."""
    body = []
    ang = math.radians(87)
    # to scale
    bx, by, sun_len = 40.0, 66.0, 480.0
    moon_len = sun_len * math.cos(ang)
    ax, ay = bx + sun_len, by
    cx_, cy_ = bx + moon_len * math.cos(ang), by - moon_len * math.sin(ang)
    body.append(text(4, 14, "to scale", "start", "ink-2", 10))
    body.append(segment(bx, by, ax, ay, "ink", 1.4))
    body.append(segment(bx, by, cx_, cy_, "ink", 1.4))
    body.append(segment(cx_, cy_, ax, ay, "ink-3", 1.0))
    body.append(f'<circle cx="{ax:.1f}" cy="{ay:.1f}" r="6" style="fill:none;stroke:var(--refuse);stroke-width:1.6"/>')
    body.append(text(bx - 6, by + 4, "B", "end", "range", 11))
    body.append(text(cx_ - 6, cy_ + 4, "C", "end", "ink-2", 11))
    body.append(text(ax, ay + 20, "A, the Sun", "middle", "refuse", 10))
    body.append(text((bx + ax) / 2, by + 20, "BA = 19.1 BC", "middle", "ink-2", 10))
    # the corner magnified six times
    mag = 6.0
    b2 = (40.0, 278.0)
    c2 = (b2[0] + mag * moon_len * math.cos(ang), b2[1] - mag * moon_len * math.sin(ang))
    to_sun = (ax - cx_, ay - cy_)
    norm = math.hypot(*to_sun)
    u = (to_sun[0] / norm, to_sun[1] / norm)  # along CA
    body.append(text(4, 106, "the corner at B and C, magnified six times", "start", "ink-2", 10))
    body.append(segment(b2[0], b2[1], 270, b2[1], "ink", 1.4))
    body.append(segment(b2[0], b2[1], c2[0], c2[1], "ink", 1.4))
    reach = (270 - c2[0]) / u[0]
    body.append(segment(c2[0], c2[1], c2[0] + reach * u[0], c2[1] + reach * u[1], "ink-3", 1.0))
    v = ((b2[0] - c2[0]) / (mag * moon_len), (b2[1] - c2[1]) / (mag * moon_len))  # along CB
    box = 10.0
    body.append(f'<polyline points="{c2[0] + box * v[0]:.1f},{c2[1] + box * v[1]:.1f} '
                f'{c2[0] + box * (v[0] + u[0]):.1f},{c2[1] + box * (v[1] + u[1]):.1f} '
                f'{c2[0] + box * u[0]:.1f},{c2[1] + box * u[1]:.1f}" style="fill:none;stroke:var(--ink);stroke-width:1"/>')
    arc = 34.0
    body.append(f'<path d="M{b2[0] + arc:.1f},{b2[1]:.1f} A{arc},{arc} 0 0 0 {b2[0] + arc * math.cos(ang):.1f},'
                f'{b2[1] - arc * math.sin(ang):.1f}" style="fill:none;stroke:var(--truth);stroke-width:1.4"/>')
    body.append(text(b2[0] + 30, b2[1] - 28, "87°", "start", "truth", 10))
    body.append(f'<circle cx="{b2[0]:.1f}" cy="{b2[1]:.1f}" r="4" style="fill:none;stroke:var(--range);stroke-width:1.4"/>')
    body.append(f'<circle cx="{c2[0]:.1f}" cy="{c2[1]:.1f}" r="4" style="fill:none;stroke:var(--ink);stroke-width:1.2"/>')
    body.append(text(b2[0] - 6, b2[1] + 18, "B, the Earth", "start", "range", 10))
    body.append(text(c2[0] + 8, c2[1] - 6, "C, the Moon, half lit", "start", "ink-2", 10))
    body.append(text(c2[0] + 22, c2[1] + 28, "90°", "start", "ink-2", 10))
    body.append(text(272, b2[1] + 4, "to A", "start", "ink-2", 10))
    body.append(text(272, c2[1] + reach * u[1] + 4, "to A", "start", "ink-2", 10))
    body.append(text(316, 190, "BA : BC = 1 : cos 87° = 19.1", "start", "ink", 10))
    body.append(text(316, 208, "Aristarchus: between 18 and 20", "start", "ink-2", 10))
    body.append(text(316, 232, f"true angle {half_moon_angle():.2f}°: BA : BC = {sun_over_moon():.0f}", "start", "ink-2", 10))
    return svg(560, 300, "Aristarchus' triangle at half moon", "".join(body))


def ratio_curve():
    """The ratio of the Sun's distance to the Moon's, 1/cos θ, against the angle θ at half moon,
    on a logarithmic axis: Aristarchus' 87° with his bounds 18 and 20, and the true angle."""
    frame = Frame(70, 20, 440, 190, (85.0, 90.0), (1.0, 3.0))
    yt = [(math.log10(v), str(v)) for v in (10, 20, 50, 100, 200, 500, 1000)]
    body = [frame.axes(ticks(85, 90, 1, digits=0), yt, "angle at half moon θ, degrees", "Sun's distance ÷ Moon's")]
    pts = []
    th = 85.0
    while th <= 89.95:
        pts.append((th, math.log10(1 / math.cos(math.radians(th)))))
        th += 0.01
    path = " ".join(f"{frame.x(x):.1f},{frame.y(y):.1f}" for x, y in pts if 1.0 <= y <= 3.0)
    body.append(f'<polyline points="{path}" style="fill:none;stroke:var(--ink);stroke-width:1.4"/>')
    x87 = frame.x(87)
    body.append(segment(x87, frame.y(math.log10(18)), x87, frame.y(math.log10(20)), "range", 4))
    body.append(text(x87 + 8, frame.y(math.log10(19.1)) + 15, "87°: 19.1, in Aristarchus' bounds 18 to 20", "start", "range", 10))
    tx, ty = frame.x(half_moon_angle()), frame.y(math.log10(sun_over_moon()))
    body.append(f'<circle cx="{tx:.1f}" cy="{ty:.1f}" r="3.4" style="fill:var(--truth)"/>')
    body.append(text(tx - 6, ty - 2, f"{half_moon_angle():.2f}°: {sun_over_moon():.0f}", "end", "truth", 10))
    return svg(560, 250, "The ratio of distances against the angle at half moon", "".join(body))


def kater_runs():
    """Kater's twelve runs, inches by Shuckburgh's scale, each a dot with the half least count of
    its printed digits as a bar (far smaller than the dot), the mean as a line and the mean's
    standard uncertainty s/√12 as a band."""
    mean, s, u = kater()
    frame = Frame(80, 20, 430, 190, (0.5, 12.5), (39.13795, 39.13865))
    yt = [(v / 1e5, f"{v / 1e5:.5f}") for v in range(3913800, 3913866, 10)]
    xt = [(k + 1, name) for k, (name, _) in enumerate(KATER_RUNS)]
    body = [frame.axes(xt, yt, "run", "inches")]
    m = float(mean)
    body.append(f'<rect x="{frame.x(0.5):.1f}" y="{frame.y(m + u):.1f}" width="{frame.x(12.5) - frame.x(0.5):.1f}" '
                f'height="{frame.y(m - u) - frame.y(m + u):.1f}" style="fill:var(--range);opacity:0.14"/>')
    body.append(segment(frame.x(0.5), frame.y(m), frame.x(12.5), frame.y(m), "range", 1.2))
    body.append(segment(frame.x(0.5), frame.y(m + s), frame.x(12.5), frame.y(m + s), "ink-3", 0.8, "4 3"))
    body.append(segment(frame.x(0.5), frame.y(m - s), frame.x(12.5), frame.y(m - s), "ink-3", 0.8, "4 3"))
    for k, (_, v) in enumerate(KATER_RUNS):
        body.append(f'<circle cx="{frame.x(k + 1):.1f}" cy="{frame.y(float(v)):.1f}" r="3" style="fill:var(--ink)"/>')
    body.append(text(frame.x(1.35), frame.y(m) - 5, f"mean {m:.7f}", "start", "range", 10))
    body.append(text(frame.x(12.4), frame.y(m + s) - 4, "mean ± s", "end", "ink-3", 9))
    return svg(560, 250, "Kater's twelve runs, their mean and its standard uncertainty", "".join(body))


def verdict():
    """The verdict scale: the difference of two figures in units of their combined standard
    uncertainty, with Kater's two halves and his two scales placed on it."""
    frame = Frame(30, 40, 500, 60, (0.0, 8.0), (0.0, 1.0))
    body = [frame.axes(ticks(0, 8, 1, digits=0), [], "difference ÷ combined standard uncertainty")]
    for lo, hi, ink, words in ((0, 3, "pass", "agree"), (3, 5, "refuse", "undecided"), (5, 8, "fail", "disagree")):
        body.append(f'<rect x="{frame.x(lo):.1f}" y="{frame.y(1):.1f}" width="{frame.x(hi) - frame.x(lo):.1f}" '
                    f'height="{frame.y(0) - frame.y(1):.1f}" style="fill:var(--{ink});opacity:0.12"/>')
        body.append(text(frame.x((lo + hi) / 2), frame.y(1) - 6, words, "middle", ink, 10))
    _, _, z = kater_halves()
    mean, s, u = kater()
    scale_gap = (39.13860 - 39.13717) / u
    body.append(f'<circle cx="{frame.x(z):.1f}" cy="{frame.y(0.5):.1f}" r="3.4" style="fill:var(--ink)"/>')
    body.append(text(frame.x(z) + 6, frame.y(0.5) + 4, f"Kater's halves, {z:.2f}", "start", "ink", 10))
    body.append(segment(frame.x(7.4), frame.y(0.5), frame.x(7.95), frame.y(0.5), "fail", 1.6))
    body.append(text(frame.x(7.35), frame.y(0.5) + 4, f"two scales, {scale_gap:.0f} →", "end", "fail", 10))
    return svg(560, 140, "The verdict on a difference, in standard uncertainties", "".join(body))


def least_count_enclosure():
    """Plot exact interval bounds on inferred g = 2 h / t^2 for St Paul's 220-ft drop vs timing least count c."""
    from book_figures._late_plots import SERIES, plot_curves

    h_m = 220.0 * 0.3048  # 67.056 m exact
    t_meas = 4.0  # Newton's St Paul's reading (s)
    g_true = 9.8118  # London standard gravity (m/s^2)
    pts_lo, pts_hi, pts_true = [], [], []
    for i in range(120):
        c = 0.02 + 0.58 * i / 119.0  # least count from 0.02 s to 0.60 s
        t_lo = t_meas - 0.5 * c
        t_hi = t_meas + 0.5 * c
        pts_lo.append((c, 2.0 * h_m / (t_hi * t_hi)))
        pts_hi.append((c, 2.0 * h_m / (t_lo * t_lo)))
        pts_true.append((c, g_true))
    return plot_curves(
        "pro2-least-count-enclosure",
        "Interval enclosure on g = 2 h / t² (h = 67.056 m, t = 4 s) vs timing least count c",
        "pendulum timing least count c (s)",
        "inferred acceleration g (m/s²)",
        [
            ("Upper bound 2 h / (t − c/2)²", pts_hi, SERIES[0], None),
            ("Lower bound 2 h / (t + c/2)²", pts_lo, SERIES[2], "4 3"),
            ("London gravity g = 9.812 m/s²", pts_true, SERIES[1], "2 2"),
        ],
        x_bounds=(0.0, 0.60),
        y_bounds=(7.0, 10.5),
    )
