"""Chapter 25's figures and numbers, "Clocks in gravity": the four boxes of the equivalence
principle, the light that climbs a rocket, Pound and Rebka's tower drawn with its dimensions,
their Table I reduced, two clocks' world lines with the crests between them, the exact clock
rate beside its first order, a GPS orbit beside its world line, and the GPS clock's daily budget.

Each drawing function returns one SVG element as text, for {{svg:ch25.NAME}}; the other functions
return the numbers the text reads through {{eval}}. The clock rates are the engine's
(engine/tier15a_clocks_in_gravity), the measured figures those of simulation/datasets
(gravity_clocks.py, relativity.py), and Table I is Pound and Rebka's, as printed on page 340.
"""

import math

from book_figures.ch0_marks import (
    Frame,
    arrow,
    bar,
    decades,
    dots,
    key,
    line,
    number,
    segment,
    shade,
    svg,
    text,
    ticks,
    title,
)
from engine.tier0_kinematics_scalar.quantity import (
    DIMENSIONLESS,
    METRE,
    METRE_PER_SECOND,
    SECOND,
    Quantity,
    between,
    decimal,
    sqrt,
)
from engine.tier1_vectors.vector import Vector2
from engine.tier5_gravitation.units import EARTH_GM, EARTH_RADIUS, SIDEREAL_RATES, SUN_GM
from engine.tier15a_clocks_in_gravity import clocks, metric, schwarzschild
from engine.tier15a_clocks_in_gravity.metric import C
from engine.tier12_thermodynamics.units import DALTON, GAS_CONSTANT
from engine.tier19_stars.units import SOLAR_RADIUS
from simulation.data import compare
from simulation.datasets.gravity_clocks import GRAVITY_CLOCKS, TABLE_I_BOTTOM, TABLE_I_TOP
from simulation.datasets.relativity import RELATIVITY

TOWER = decimal("22.5", METRE)  # the flight path, Pound and Rebka's 74 ft
DAY = decimal("86400", SECOND)
ORBIT = RELATIVITY["GPS orbit's semi-major axis"].value
EQUATOR = RELATIVITY["Earth's equatorial radius in WGS-84"].value
SPIN = SIDEREAL_RATES["earth"]
CONSTANT = Quantity(0.0, clocks.CURVATURE)  # A15a.4: a constant integrand
LINE_WIDTH = 1.13e-12  # the 14.4 keV line's fractional full width at half height, p. 337


# --- the numbers the text reads ----------------------------------------------------------------


def tower_potentials():
    """Φ at the foot and the top of the tower, from the Earth's G M (A15a.2)."""
    return (
        metric.newtonian_potential(EARTH_GM, EARTH_RADIUS),
        metric.newtonian_potential(EARTH_GM, EARTH_RADIUS + TOWER),
    )


def one_way():
    """The first-order shift of the tower, (Φ_top − Φ_foot)/c², widened by its proven
    second-order bound (A15a.3)."""
    foot, top = tower_potentials()
    shift = clocks.clock_rate_shift(foot, top)
    bound = clocks.clock_rate_ratio_bound(foot, top)
    return between(shift - bound * decimal("1", DIMENSIONLESS), shift + bound * decimal("1", DIMENSIONLESS))


def one_way_bound():
    """The proven bound on what the first-order ratio leaves out at the tower (A15a.3)."""
    return clocks.clock_rate_ratio_bound(*tower_potentials())


def two_way():
    """The predicted difference of the two directions, twice the one-way shift."""
    return 2.0 * one_way()


def doppler_speed():
    """The speed whose Doppler shift equals the one-way shift, c times it, in m/s."""
    return C * one_way()


def width_over_shift():
    """How many one-way shifts fit in the line's full width at half height."""
    return LINE_WIDTH / one_way().value


def measured_two_way():
    return GRAVITY_CLOCKS["Pound and Rebka's shift, source below minus source above"]


def verdict_weak():
    """The weak field's two-way shift against Pound and Rebka's, in σ."""
    return compare("weak field", two_way(), measured_two_way())


def verdict_flat():
    """Special relativity's zero against Pound and Rebka's two-way shift, in σ."""
    return compare("flat", 0.0 * two_way(), measured_two_way())


def ratio_rows():
    """(label, value, σ) for Pound and Rebka's and Pound and Snider's ratios to prediction."""
    rows = []
    for label in ("Pound and Rebka's measured shift over the prediction",
                  "Pound and Snider's measured shift over the prediction"):  # fmt: skip
        m = GRAVITY_CLOCKS[label]
        rows.append((label, m.value.value, m.sigma.value, abs(m.value.value - 1.0) / m.sigma.value))
    return rows


def weighted(rows):
    """The weighted mean of (value, σ) rows and its σ: Σ wᵢxᵢ/Σ wᵢ and 1/√Σ wᵢ, wᵢ = 1/σᵢ²."""
    weights = [1.0 / (s * s) for _, s in rows]
    mean = sum(w * v for w, (v, _) in zip(weights, rows)) / sum(weights)
    return mean, 1.0 / math.sqrt(sum(weights))


def fixed(value, places=1):
    """A number with a fixed count of decimal places and a true minus sign: −20.0."""
    return f"{value:.{places}f}".replace("-", "−")


def table_reduction():
    """Table I reduced: the weighted means with the source below and above, their mean and
    difference (below less above, the paper's order), each (value, σ) in units of 10⁻¹⁵."""
    below = weighted([(net, s) for _, _, net, s in TABLE_I_BOTTOM])
    above = weighted([(net, s) for _, _, net, s in TABLE_I_TOP])
    mean = ((below[0] + above[0]) / 2.0, math.hypot(below[1], above[1]) / 2.0)
    difference = (below[0] - above[0], math.hypot(below[1], above[1]))  # the paper's sign
    return {"below": below, "above": above, "mean": mean, "difference": difference}


def schwarzschild_radii():
    """r_s = 2GM/c² of the Earth and of the Sun, in metres."""
    return schwarzschild.schwarzschild_radius(EARTH_GM), schwarzschild.schwarzschild_radius(SUN_GM)


def surface_ratio():
    """Φ/c² at the Earth's surface, and the proven bound on what the first-order rate leaves out."""
    phi = metric.newtonian_potential(EARTH_GM, EARTH_RADIUS)
    return metric.weak_field_ratio(phi), clocks.rate_truncation(phi)


def _tau(gm, radius, speed):
    """The proper time a clock counts in a day at `radius` from the centre, moving at `speed`
    on a circle (A15a.4: a constant integrand, so the range is proven)."""
    motion = lambda t: (Vector2(radius, 0.0 * METRE), Vector2(0.0 * METRE_PER_SECOND, speed))
    return clocks.proper_time_along(gm, motion, 0.0 * SECOND, DAY, panels=64, curvature=CONSTANT)


def gps_budget():
    """The satellite clock's gain over the ground clock in a day, in μs, by share: the height
    (both clocks at rest), the satellite's speed, the ground's speed, and the net."""
    still = 0.0 * METRE_PER_SECOND
    orbit_speed = sqrt(EARTH_GM / ORBIT)
    ground_speed = SPIN * EQUATOR
    orbit_rest = _tau(EARTH_GM, ORBIT, still)
    orbit_moving = _tau(EARTH_GM, ORBIT, orbit_speed)
    ground_rest = _tau(EARTH_GM, EQUATOR, still)
    ground_moving = _tau(EARTH_GM, EQUATOR, ground_speed)
    micro = 1e6
    return {
        "height": (orbit_rest - ground_rest) * micro,
        "satellite speed": (orbit_moving - orbit_rest) * micro,
        "ground speed": (ground_rest - ground_moving) * micro,
        "net": (orbit_moving - ground_moving) * micro,
        "orbit speed": orbit_speed,
        "ground speed m/s": ground_speed,
    }


def ashby_daily():
    """Ashby's rate offset, equation 35, as microseconds a day gained (its sign turned)."""
    return -RELATIVITY["GPS clock's fractional rate offset"].value.value * 86400.0 * 1e6


def speed_alone_daily():
    """What the speeds alone give a day, in μs: the satellite's loss less the ground's."""
    budget = gps_budget()
    return (budget["satellite speed"] + budget["ground speed"]).value


def nts2():
    """NTS-2's measured and predicted rates over the ground clocks, in parts in 10¹²."""
    return (RELATIVITY["NTS-2 clock's rate over clocks on the ground"].value.value * 1e12,
            RELATIVITY["general relativity's predicted rate for NTS-2"].value.value * 1e12)  # fmt: skip


def factory_frequency():
    """The frequency a GPS clock is set to before launch, in Hz (Ashby, equation 36)."""
    return RELATIVITY["GPS clock's frequency set before launch"].value.value


ELECTRONVOLT = 1.602176634e-19  # J, exact in the SI of 2019
GAMMA_ENERGY = 14.4e3  # eV, the line of ⁵⁷Fe, as Pound and Rebka give it (p. 337)
IRON_MOLAR_MASS = 55.845e-3  # kg a mole, IUPAC's standard atomic weight of iron, 55.845(2)


def recoil_share():
    """The fraction of the γ ray's energy a free ⁵⁷Fe nucleus would take as recoil, E/(2Mc²),
    with M taken as 57 daltons (the mass's last 0.1 % does not matter here); and that fraction
    over the line's width."""
    mass = 57.0 * DALTON.value
    share = GAMMA_ENERGY * ELECTRONVOLT / (2.0 * mass * C.value**2)
    return share, share / LINE_WIDTH


def temperature_coefficient():
    """The second-order Doppler shift per kelvin of a harmonic lattice at high temperature,
    c_v/(2c²) with Dulong and Petit's c_v = 3R/M for iron, as a fraction per kelvin."""
    specific_heat = 3.0 * GAS_CONSTANT.value / IRON_MOLAR_MASS  # J/(kg K)
    return specific_heat, specific_heat / (2.0 * C.value**2)


def temperature_residual():
    """What 0.03 °C, the paper's reading of the mean difference, leaves in the shift."""
    return 0.03 * temperature_coefficient()[1]


def uniform_share():
    """h/R at the tower: the uniform field's share of error in the potential difference,
    g h²/R over g h (equation 7.uniform-bound)."""
    return TOWER.value / EARTH_RADIUS.value


def tidal_difference():
    """The difference in the pull between the foot and the top of the tower, 2 g h/R, in m/s²."""
    g = EARTH_GM.value / EARTH_RADIUS.value**2
    return g, 2.0 * g * TOWER.value / EARTH_RADIUS.value


def sun_surface_ratio():
    """G M/(R c²) at the Sun's surface: Einstein's "about two millionths" of 1907."""
    return SUN_GM.value / (SOLAR_RADIUS * C.value**2)


def rocket_second_order():
    """(g h/c²)² at the tower, g the pull at the Earth's mean radius: the size of the term that the
    rocket's crossing, carried to first order in g h/c², leaves out."""
    g = tidal_difference()[0]
    return (g * TOWER.value / C.value**2) ** 2


def doppler_mm_an_hour():
    """The speed of doppler_speed in millimetres an hour."""
    return doppler_speed().value * 3600.0 * 1000.0


def shift_over_bound():
    """The one-way shift over the proven bound on what its first order leaves out: the bound is
    one part in this many of the shift."""
    return one_way().value / one_way_bound()


def temperature_share():
    """What 0.03 °C leaves in a period's shift, as a share of the final two-way σ, 0.51 × 10⁻¹⁵."""
    return temperature_residual() / measured_two_way().sigma.value


def preset_rows():
    """The four rows POUND_REBKA_1960 sets beside its records, as the sandbox shows them: the flat
    clocks, the weak field both ways, and the two ratios."""
    from book_figures.ch24 import evidence

    return evidence("POUND_REBKA_1960")


def flat_row():
    """The preset's flat row: its prediction's radius (the scene's clock bound, doubled to meet the
    two-way record), its separation at the midpoint, and the least separation its range allows."""
    row = preset_rows()[0]
    return row["prediction"]["radius"], row["separation"], row["least"], row["verdict"]


def earth_in_schwarzschild_radii():
    """The Earth's mean radius and a GPS orbit's semi-major axis, each in Schwarzschild radii of the
    Earth: the two uprights of the rate-bound figure."""
    r_s = schwarzschild_radii()[0].value
    return EARTH_RADIUS.value / r_s, ORBIT.value / r_s


def space_share_on_orbit():
    """v²|Φ|/c⁴ on a GPS orbit: the order at which the share of space in the metric reaches a clock
    that moves at the orbit's speed."""
    speed = gps_budget()["orbit speed"].value
    return speed**2 * (EARTH_GM.value / ORBIT.value) / C.value**4


def nts2_shortfall():
    """How far NTS-2's measured rate falls short of the prediction, as a share of the prediction."""
    measured, predicted = nts2()
    return (predicted - measured) / predicted


QUADRUPOLE_SHARE = 3.76e-13  # the quadrupole term at the geoid over c², Ashby (2003), eq. 18


def quadrupole_daily():
    """Ashby's quadrupole term of the geoid's potential, 3.76 × 10⁻¹³ of c², in μs a day."""
    return QUADRUPOLE_SHARE * 86400.0 * 1e6


def mercury_speed():
    """Mercury's mean orbital speed √(G M/a) about the Sun, in km/s, from the Tier 15b preset's
    G M and a."""
    from simulation.presets import tier15b

    return math.sqrt(tier15b.GM / tier15b.A) / 1000.0


def clemence_residual():
    """Clemence's residual of Mercury's perihelion after the planets, arcseconds a century, the record."""
    from simulation.datasets.mercury_perihelion import MERCURY_PERIHELION

    return MERCURY_PERIHELION["Mercury's perihelion advance not explained by the planets"]


# --- drawings ---------------------------------------------------------------------------------


def _box(x, y, w, h, lines):
    body = (
        f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" '
        f'style="fill:none;stroke:var(--ink-2, #444);stroke-width:1.6"/>'
    )
    for k, words in enumerate(lines):
        body += text(x + w / 2, y + h + 50 + 14 * k, words, "middle", "ink-2", 10)
    return body


def four_boxes():
    """The equivalence principle in four boxes: at rest on the ground and accelerated in empty
    space (the ball falls in both), falling freely and drifting in empty space (it floats)."""
    body = []
    w, h, gap = 120, 130, 56
    captions = (
        (("at rest", "on the ground"), "ground"),
        (("pushed at g", "in empty space"), "rocket"),
        (("falling freely", "near the ground"), "falling"),
        (("drifting", "in empty space"), "drift"),
    )
    for k, (words, kind) in enumerate(captions):
        x = 46 + k * (w + gap)
        y = 40
        body.append(_box(x, y, w, h, words))
        ball_x, ball_y = x + w / 2, y + 45
        body.append(f'<circle cx="{ball_x:.1f}" cy="{ball_y:.1f}" r="9" style="fill:#1d5fc8"/>')
        if kind in ("ground", "rocket"):
            body.append(arrow(ball_x, ball_y + 14, 0, 40, "#1d5fc8", 1.8))
            body.append(text(ball_x + 8, ball_y + 44, "g", "start", "#1d5fc8", 12, italic=True))
        if kind == "ground":
            body.append(segment(x - 10, y + h + 2, x + w + 10, y + h + 2, "ink", 3))
            body.append(arrow(x - 16, y + 30, 0, 60, "ink-3", 1.4))
            body.append(text(x - 16, y + 20, "field", "middle", "ink-3", 10))
        if kind == "rocket":
            body.append(arrow(x + w / 2, y + h + 34, 0, -30, "#c2185b", 2.2))
            body.append(text(x + w / 2 + 8, y + h + 26, "push", "start", "#c2185b", 10))
        if kind == "falling":
            body.append(segment(x - 10, y + h + 34, x + w + 10, y + h + 34, "ink", 3))
            body.append(arrow(x - 18, y + 40, 0, 50, "ink-3", 1.4))
            body.append(text(x - 18, y + 30, "falls", "middle", "ink-3", 10))
        if kind in ("falling", "drift"):
            body.append(text(ball_x, ball_y + 30, "floats", "middle", "#1d5fc8", 10))
    body.append(text(46 + w + gap / 2, 24, "the ball falls to the floor", "middle", "ink-2", 11))
    body.append(text(46 + 3 * w + 2.5 * gap, 24, "the ball floats", "middle", "ink-2", 11))
    return svg(740, 250, "Four boxes: the ball falls on the ground and in a pushed rocket; it floats "
               "in a falling box and in a drifting one", "".join(body))


def rocket_light():
    """Light sent up a rocket of height h pushed at g: by the time it arrives, the top moves
    at g h/c, and the light reaches it shifted toward the red by g h/c²."""
    frame = Frame(80, 30, 420, 230, (0.0, 1.25), (0.0, 1.45))
    body = [frame.axes(
        [(0, "0"), (1, "h/c")], [(0, "0"), (1, "h")],
        xlabel="time t, in the frame where the rocket started at rest",
        ylabel="height z")]  # fmt: skip
    a = 0.25  # g h/c², exaggerated
    steps = [k / 40 * 1.2 for k in range(41)]
    body.append(line(frame, [(t, 0.5 * a * t * t) for t in steps], "ink-2", 2.0))
    body.append(line(frame, [(t, 1.0 + 0.5 * a * t * t) for t in steps], "ink-2", 2.0))
    t_hit = (1.0 - math.sqrt(1.0 - 2.0 * a)) / a  # the light's c t equals the roof's h + ½ g t²
    body.append(line(frame, [(0.0, 0.0), (t_hit, t_hit)], "#c2185b", 2.0, "6 4"))
    body.append(dots(frame, [(0.0, 0.0), (t_hit, t_hit)], "#c2185b", 4.0))
    body.append(text(frame.x(0.04), frame.y(0.0) - 10, "sent at the floor", "start", "#c2185b", 10))
    body.append(text(frame.x(t_hit) - 10, frame.y(t_hit) - 8, "received at the roof", "end", "#c2185b", 10))
    body.append(text(frame.x(1.22), frame.y(0.5 * a * 1.44) + 16, "floor", "end", "ink-2", 10))
    body.append(text(frame.x(1.22), frame.y(1.0 + 0.5 * a * 1.44) + 16, "roof", "end", "ink-2", 10))
    vx, vy = frame.x(t_hit), frame.y(t_hit)
    body.append(arrow(vx, vy, 40, -40 * a * t_hit, "#17734a", 1.8))
    body.append(text(vx + 44, vy - 10, "roof moves at g t ≈ g h/c", "start", "#17734a", 10))
    for k, words in enumerate(("curvature drawn with", "g h/c² = 0.25; in the", "tower it is 2.5 × 10⁻¹⁵")):
        body.append(text(frame.x(0.04), frame.y(1.40) + 13 * k, words, "start", "ink-3", 10))
    return svg(700, 300, "Light sent from the floor of a pushed rocket reaches a roof that has "
               "gained speed g h/c", "".join(body))


def tower():
    """Pound and Rebka's apparatus in the Jefferson tower, drawn with its dimensions: the
    74 ft (22.5 m) path, the helium bag, the source on its transducer and the absorber over
    the detector, the monitor 3 ft from the source, the thermocouples. Widths are not to scale."""
    body = []
    top, bottom = 60, 440  # the source and the absorber, 22.5 m apart
    left_wall, right_wall, cx = 150, 330, 240
    label_x = 372

    def note(y, lines, ink, feature_x, feature_y):
        parts = [segment(feature_x, feature_y, label_x - 6, y - 4, ink, 0.8)]
        for k, words in enumerate(lines):
            parts.append(text(label_x, y + 13 * k, words, "start", ink, 10))
        return "".join(parts)

    body.append(segment(left_wall, 30, left_wall, bottom + 40, "ink-3", 2.4))
    body.append(segment(right_wall, 30, right_wall, bottom + 40, "ink-3", 2.4))
    body.append(text(cx, 20, "the tower of the Jefferson Physical Laboratory", "middle", "ink-2", 11))
    body.append(f'<rect x="{cx - 30}" y="{top - 16}" width="60" height="12" '
                f'style="fill:#b06d00;fill-opacity:0.35;stroke:#b06d00"/>')
    body.append(f'<rect x="{cx - 25}" y="{top - 4}" width="50" height="5" style="fill:#c2185b"/>')
    body.append(note(top - 22, ["transducer, 10 to 50", "cycles a second"], "#b06d00", cx + 30, top - 10))
    body.append(note(top + 14, ["source: 0.4 Ci of ⁵⁷Co", "in an iron disk, 2 in."], "#c2185b", cx + 25, top))
    body.append(f'<rect x="{cx + 52}" y="{top + 22}" width="24" height="9" style="fill:none;stroke:#17734a"/>')
    body.append(note(top + 52, ["monitor absorber and", "counter, 3 ft away"], "#17734a", cx + 76, top + 27))
    body.append(f'<rect x="{cx - 50}" y="{top + 40}" width="100" height="{bottom - top - 70}" rx="14" '
                f'style="fill:#1d5fc8;fill-opacity:0.08;stroke:#1d5fc8;stroke-width:1.2"/>')
    body.append(note(200, ["Mylar bag 16 in. across,", "helium flowing at", "30 litres an hour"],
                     "#1d5fc8", cx + 50, 200))  # fmt: skip
    for dx in (-22, 0, 22):
        body.append(arrow(cx + dx, top + 6, 0, bottom - top - 18, "#c2185b", 1.0, 6))
    body.append(note(290, ["14.4 keV γ rays,", "rising or falling"], "#c2185b", cx + 22, 290))
    body.append(segment(cx - 25, top + 1, left_wall + 10, top + 1, "ink-3", 1, "3 3"))
    body.append(segment(cx - 45, bottom - 3, left_wall + 10, bottom - 3, "ink-3", 1, "3 3"))
    body.append(segment(left_wall + 10, top + 1, left_wall + 10, bottom - 3, "ink-3", 1, "3 3"))
    body.append(note(360, ["thermocouple, one junction", "at each end, its mean", "read to 0.03 °C"],
                     "ink-3", left_wall + 10, 360))  # fmt: skip
    body.append(f'<rect x="{cx - 45}" y="{bottom - 6}" width="90" height="5" style="fill:#17734a"/>')
    body.append(f'<rect x="{cx - 45}" y="{bottom - 1}" width="90" height="24" '
                f'style="fill:none;stroke:#17734a;stroke-width:1.4"/>')
    body.append(note(bottom + 4, ["absorber: seven iron films,", "31.9 % ⁵⁷Fe, each over a",
                                  "NaI scintillator, 3 in."], "#17734a", cx + 45, bottom))  # fmt: skip
    dx = 110
    body.append(segment(dx, top, dx, bottom - 3, "ink", 1.2))
    body.append(segment(dx - 6, top, dx + 6, top, "ink", 1.2))
    body.append(segment(dx - 6, bottom - 3, dx + 6, bottom - 3, "ink", 1.2))
    body.append(text(dx - 8, (top + bottom) / 2 - 6, "74 ft", "end", "ink", 12))
    body.append(text(dx - 8, (top + bottom) / 2 + 9, "22.5 m", "end", "ink", 12))
    body.append(text(300, bottom + 66, "Heights to scale, widths enlarged. Source and absorber", "middle", "ink-3", 10))
    body.append(text(300, bottom + 79, "were interchanged to send the rays down.", "middle", "ink-3", 10))
    return svg(600, 535, "Pound and Rebka's tower: source above, absorber and detector 22.5 m below, "
               "a helium bag between", "".join(body))


def table_i():
    """Table I, the net fractional shifts of the first four days of counting, each with its σ,
    with the source at the foot (left) and at the top (right), and the weighted means."""
    reduced = table_reduction()
    frame = Frame(80, 30, 520, 250, (0.0, 16.0), (-28.0, -6.0))
    body = [frame.axes([], ticks(-28, -8, 4), ylabel="net shift × 10¹⁵")]
    for k, (_, _, net, s) in enumerate(TABLE_I_BOTTOM):
        body.append(bar(frame, k + 1.0, net - s, net + s, "#1d5fc8"))
        body.append(dots(frame, [(k + 1.0, net)], "#1d5fc8", 3.5))
    for k, (_, _, net, s) in enumerate(TABLE_I_TOP):
        body.append(bar(frame, k + 8.0, net - s, net + s, "#c2185b"))
        body.append(dots(frame, [(k + 8.0, net)], "#c2185b", 3.5))
    for (mean, s), x0, x1, ink in ((reduced["below"], 0.5, 6.5, "#1d5fc8"),
                                   (reduced["above"], 7.5, 15.5, "#c2185b")):  # fmt: skip
        body.append(shade(frame, x0, x1, mean - s, mean + s, ink, 0.18))
        body.append(line(frame, [(x0, mean), (x1, mean)], ink, 1.4, "5 3"))
    body.append(text(frame.x(3.5), frame.y(-6.0) + 14, "source at the foot: rays rise", "middle", "#1d5fc8", 11))
    body.append(text(frame.x(11.75), frame.y(-6.0) + 14, "source at the top: rays fall", "middle", "#c2185b", 11))
    below, above = reduced["below"], reduced["above"]
    body.append(text(frame.x(3.5), frame.y(-27.0), f"weighted mean {fixed(below[0])} ± {fixed(below[1])}", "middle", "#1d5fc8", 10))
    body.append(text(frame.x(11.75), frame.y(-27.0), f"weighted mean {fixed(above[0])} ± {fixed(above[1])}", "middle", "#c2185b", 10))
    body.append(text(frame.x(8.0), frame.top + frame.height + 18, "counting periods of 22 to 25 February 1960, in the order printed", "middle", "ink-3", 10))
    return svg(640, 320, "Pound and Rebka's Table I: net shifts with the source below and above, "
               "and their weighted means", "".join(body))


def world_lines():
    """Two clocks at rest at two heights, drawn as world lines in the (z, t) plane, with two
    crests of light between them: the crests leave Δt apart and arrive Δt apart in the time
    of the coordinates, and each clock turns Δt into its own time at its own rate."""
    frame = Frame(200, 30, 400, 260, (0.0, 1.0), (0.0, 1.6))
    body = [frame.axes([(0.1, "foot"), (0.9, "top")], [(0.0, "0"), (0.4, "Δt"), (1.2, "")],
                       xlabel="height z", ylabel="coordinate time t")]  # fmt: skip
    body.append(line(frame, [(0.1, 0.0), (0.1, 1.6)], "#1d5fc8", 2.6))
    body.append(line(frame, [(0.9, 0.0), (0.9, 1.6)], "#c2185b", 2.6))
    for t0, words in ((0.0, "first crest"), (0.4, "second crest")):
        body.append(line(frame, [(0.1, t0), (0.9, t0 + 0.8)], "#b06d00", 1.6, "6 4"))
        body.append(text(frame.x(0.5) - 10, frame.y(t0 + 0.4) - 14, words, "end", "#b06d00", 10))
    body.append(segment(frame.x(0.1) - 14, frame.y(0.0), frame.x(0.1) - 14, frame.y(0.4), "#1d5fc8", 1.4))
    body.append(text(frame.x(0.1) - 18, frame.y(0.2) + 4, "Δτ₁ = √(1 + 2u₁) Δt", "end", "#1d5fc8", 10))
    body.append(segment(frame.x(0.9) + 14, frame.y(0.8), frame.x(0.9) + 14, frame.y(1.2), "#c2185b", 1.4))
    body.append(text(frame.x(0.9) + 18, frame.y(1.0) + 4, "Δτ₂ = √(1 + 2u₂) Δt", "start", "#c2185b", 10))
    body.append(text(frame.x(0.1) + 6, frame.y(1.55), "clock 1, world line", "start", "#1d5fc8", 10))
    body.append(text(frame.x(0.9) - 6, frame.y(1.55), "clock 2, world line", "end", "#c2185b", 10))
    return svg(780, 330, "Two clocks at rest drawn as vertical world lines, with two light crests "
               "sent Δt apart that arrive Δt apart", "".join(body))


def rate_bound():
    """What the first-order rate 1 + Φ/c² leaves out of the exact √(1 − rₛ/r), against r/rₛ,
    with the proven bound beside it (left), and the ratio of the two (right); the Earth's
    surface and a GPS orbit marked."""
    xs = [10.0 ** (0.5 + k * 0.1) for k in range(96)]  # r/rₛ from 3.2 to 2.8e10
    gaps, bounds = [], []
    for x in xs:
        u = -1.0 / (2.0 * x)
        exact = math.sqrt(1.0 + 2.0 * u)
        gaps.append(u * u / (exact + 1.0 + u))  # (1 + 2u) − (1 + u)² = −u², with no cancellation
        bounds.append(0.5 * u * u * (1.0 - 2.0 * abs(u)) ** -1.5)
    rs_earth = schwarzschild_radii()[0].value
    marks = ((EARTH_RADIUS.value / rs_earth, "Earth"), (ORBIT.value / rs_earth, "GPS"))
    left = Frame(70, 40, 260, 220, (1.0, 1e11), (1e-24, 1.0), xlog=True, ylog=True)
    body = [left.axes(decades(0, 10, 5), decades(-24, 0, 4), xlabel="r / rₛ",
                      ylabel="what 1 + Φ/c² leaves out")]  # fmt: skip
    body.append(line(left, list(zip(xs, bounds)), "#c2185b", 3.0, "6 4"))
    body.append(line(left, list(zip(xs, gaps)), "#1d5fc8", 1.6))
    right = Frame(420, 40, 260, 220, (1.0, 1e11), (0.0, 1.05), xlog=True)
    body.append(right.axes(decades(0, 10, 5), ticks(0, 1, 0.25), xlabel="r / rₛ",
                           ylabel="what it leaves out, over the bound"))  # fmt: skip
    body.append(line(right, [(x, g / bd) for x, g, bd in zip(xs, gaps, bounds)], "#1d5fc8", 2.0))
    body.append(line(right, [(1.0, 1.0), (1e11, 1.0)], "#c2185b", 1.4, "6 4"))
    for frame, top in ((left, left.top), (right, right.top)):
        for k, (x, words) in enumerate(marks):
            body.append(segment(frame.x(x), top, frame.x(x), top + frame.height, "ink-3", 1, "3 3"))
            body.append(text(frame.x(x) - 3, top + frame.height - 8 - 14 * k, words, "end", "ink-3", 10))
    body.append(key(80, 326, [("#1d5fc8", "|√(1 − rₛ/r) − (1 + Φ/c²)|"),
                              ("#c2185b", "the bound ½u²(1 − 2|u|)^(−3/2)", "dash")]))  # fmt: skip
    return svg(720, 366, "The first-order clock rate's error against distance in Schwarzschild radii, "
               "with its proven bound, and their ratio", "".join(body))


def orbit_and_world_line():
    """A GPS orbit drawn twice: as a circle in the equatorial plane, where time is hidden,
    and as a world line, the x coordinate against time over one day, where it is an axis."""
    a = ORBIT.value / 1e6
    period = 2.0 * math.pi * math.sqrt(ORBIT.value ** 3 / EARTH_GM.value) / 3600.0
    left = Frame(40, 30, 240, 240, (-30.0, 30.0), (-30.0, 30.0))
    body = [left.axes(ticks(-20, 20, 20), ticks(-20, 20, 20), xlabel="x, 1000 km", ylabel="y, 1000 km")]
    circle = [(a * math.cos(2 * math.pi * k / 120), a * math.sin(2 * math.pi * k / 120)) for k in range(121)]
    body.append(line(left, circle, "#1d5fc8", 2.0))
    earth = [(6.378 * math.cos(2 * math.pi * k / 60), 6.378 * math.sin(2 * math.pi * k / 60)) for k in range(61)]
    body.append(line(left, earth, "ink-2", 1.6))
    body.append(text(left.x(0), left.y(0) + 4, "Earth", "middle", "ink-2", 10))
    body.append(text(left.x(a * 0.7), left.y(a * 0.7) - 8, "orbit", "start", "#1d5fc8", 10))
    right = Frame(370, 30, 250, 240, (-30.0, 30.0), (0.0, 24.0))
    body.append(right.axes(ticks(-20, 20, 20), ticks(0, 24, 6), xlabel="x, 1000 km", ylabel="t, hours"))
    hours = [24.0 * k / 240 for k in range(241)]
    body.append(line(right, [(a * math.cos(2 * math.pi * h / period), h) for h in hours], "#1d5fc8", 2.0))
    body.append(line(right, [(6.378, 0.0), (6.378, 24.0)], "ink-2", 1.4, "4 3"))
    body.append(text(right.x(6.378) + 4, right.y(0.8), "ground clock", "start", "ink-2", 10))
    body.append(text(right.x(-a) + 4, right.y(3.0), "satellite", "start", "#1d5fc8", 10))
    return svg(640, 320, "A GPS orbit as a circle in space and as a world line in x and t over a day",
               "".join(body))


def gps_bars():
    """The day's budget of a GPS clock against a ground clock on the equator: the height's
    gain, the satellite's speed's loss, the ground's speed's gain, the net, and Ashby's figure."""
    budget = gps_budget()
    rows = [
        ("height", budget["height"].value, "#17734a"),
        ("satellite's speed", budget["satellite speed"].value, "#c2185b"),
        ("ground clock's speed", budget["ground speed"].value, "#b06d00"),
        ("net, point-mass Earth", budget["net"].value, "#1d5fc8"),
        ("Ashby, equation 35", ashby_daily(), "ink-2"),
    ]
    frame = Frame(190, 20, 400, 200, (-10.0, 50.0), (0.0, 5.0))
    body = [frame.axes(ticks(-10, 50, 10), [], xlabel="μs a day, the satellite clock ahead")]
    for k, (words, value, ink) in enumerate(rows):
        y0, y1 = 4.8 - k, 4.2 - k
        body.append(shade(frame, 0.0, value, y0, y1, ink, 0.55))
        body.append(text(frame.left - 8, frame.y((y0 + y1) / 2) + 4, words, "end", "ink", 11))
        place = frame.x(max(value, 0.0)) + 6
        body.append(text(place, frame.y((y0 + y1) / 2) + 4, f"{value:+.3f}".replace("-", "−"), "start", ink, 10))
    body.append(segment(frame.x(0), frame.top, frame.x(0), frame.top + frame.height, "ink", 1.2))
    return svg(640, 270, "The GPS clock's day: the height gains, the speeds lose, and the net beside Ashby's",
               "".join(body))
