"""Chapter 17's figures, "Charges at rest and in motion": Coulomb's three trials beside the
inverse square read two ways, the field inside a shell under a bent law and the bounds on the
bend from 1773 to 1971, the lines and equipotentials of a pair of charges, Earnshaw's saddle
at the centre of a square of charges, the field of a straight wire against Biot and Savart's
1/d, Boris's polygon and its proven errors, and Millikan's e beside the SI's.

Each function returns one SVG element as text, for {{svg:ch17.NAME}}. Every field, potential,
step and verdict is the engine's (engine/tier11a_charge: electrostatics, magnetic, lorentz;
simulation.data.compare; the datasets INVERSE_SQUARE and ELECTRON), worked as the book is
built. Field lines and equipotentials are drawing (A11.16), traced by
simulation.charge_readings from the engine's fields.
"""

import math

from book_figures.ch0_marks import (
    Frame,
    arrow,
    bar,
    clipped,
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
    Quantity,
    decimal,
)
from engine.tier1_vectors.vector import Vector2, Vector3
from engine.tier11a_charge import electrostatics, lorentz, magnetic
from engine.tier11a_charge.coulomb import Law
from engine.tier11a_charge.units import (
    AMPERE,
    COULOMB,
    COULOMB_CONSTANT,
    ELEMENTARY_CHARGE,
    MU0,
    PROTON_MASS,
    SPEED_OF_LIGHT,
    TESLA,
    VOLT_PER_METRE,
)
from simulation import charge_readings, presets
from simulation.data import compare
from simulation.datasets import electrostatics as coulomb_data
from simulation.datasets import find


def _m(*values):
    """A place from decimal texts, in metres: two numbers for a plane, three for space."""
    made = [decimal(str(v), METRE) for v in values]
    return Vector2(*made) if len(made) == 2 else Vector3(*made)


# --- Coulomb's three trials ------------------------------------------------------------------


def coulomb_rows():
    """Each trial: (separation in degrees, torsion as printed, the scatter-estimated sigma,
    the inverse square with angles read as distances, the inverse square through the chord
    and the arm), both laws scaled to the first trial."""
    found = find("INVERSE_SQUARE").measurements
    rows = []
    for n, theta in enumerate(coulomb_data.SEPARATIONS):
        printed = found[f"Coulomb's trial {n + 1}, torsion at {theta:g} degrees, as printed"]
        scattered = found[f"Coulomb's trial {n + 1}, torsion at {theta:g} degrees, scatter-estimated"]
        as_angles = 36.0 * (36.0 / theta) ** 2
        chord = 36.0 * coulomb_data._balance(theta) / coulomb_data._balance(36.0)
        rows.append((theta, printed.value.value, scattered.sigma.value, as_angles, chord))
    return rows


def coulomb_trials():
    """Left: the three torsions against the separation, on logarithmic scales, with the two
    readings of the inverse square. Right: each torsion over each reading's prediction."""
    rows = coulomb_rows()
    frame = Frame(62, 50, 300, 210, (6, 50), (15, 1200), xlog=True, ylog=True)
    body = [title(20, 16, "torsion against separation")]
    body.append(frame.axes([(v, f"{v:g}°") for v in (8, 10, 15, 20, 30, 40)],
                           [(v, f"{v:g}°") for v in (20, 50, 100, 200, 500, 1000)],
                           "separation of the balls, degrees", "torsion, degrees"))  # fmt: skip
    thetas = [6 + 0.5 * k for k in range(89)]
    body.append(line(frame, [(t, 36.0 * (36.0 / t) ** 2) for t in thetas], "ink-2", 1.6, "6 4"))
    scale = 36.0 / coulomb_data._balance(36.0)
    body.append(line(frame, [(t, scale * coulomb_data._balance(t)) for t in thetas], "truth", 2.0))
    for theta, torsion, sigma, _, _ in rows:
        body.append(bar(frame, theta, torsion - sigma, torsion + sigma, "range", 1.4))
    body.append(dots(frame, [(r[0], r[1]) for r in rows], "range", 3.6))
    for n, (theta, torsion, *_rest) in enumerate(rows):
        body.append(text(frame.x(theta) + 8, frame.y(torsion) - 6, f"trial {n + 1}: {torsion:g}°", "start", "range", 10))
    body.append(key(frame.left + 10, frame.top + frame.height - 46, [
        ("truth", "chord and arm"), ("ink-2", "angles as distances", "dash"),
        ("range", "Coulomb's torsions, ± σ", "dot")], size=10))  # fmt: skip
    ratio = Frame(450, 50, 170, 210, (0.5, 3.5), (0.84, 1.04))
    body.append(title(410, 16, "torsion ÷ the law"))
    body.append(ratio.axes([(1, "1"), (2, "2"), (3, "3")],
                           ticks(0.85, 1.0, 0.05, digits=2), "trial", ""))  # fmt: skip
    body.append(segment(ratio.x(0.5), ratio.y(1.0), ratio.x(3.5), ratio.y(1.0), "ink-3", 1.0, "3 3"))
    body.append(dots(ratio, [(n + 1, r[1] / r[3]) for n, r in enumerate(rows)], "ink-2", 3.4, hollow=True))
    body.append(dots(ratio, [(n + 1, r[1] / r[4]) for n, r in enumerate(rows)], "truth", 3.4))
    last = rows[2]
    body.append(text(ratio.x(3) - 6, ratio.y(last[1] / last[4]) + 16, f"{last[1] / last[4]:.3f}", "end", "truth", 10))
    body.append(text(ratio.x(3) + 8, ratio.y(last[1] / last[3]) - 4, f"{last[1] / last[3]:.3f}", "start", "ink-2", 10))
    return svg(640, 300, "Coulomb's three trials beside the inverse square read two ways", "".join(body))


# --- the shell -------------------------------------------------------------------------------


SHELL_CHARGE = decimal("1e-6", COULOMB)
SHELL_RADIUS = decimal("0.1", METRE)


def shell_field_at(x, delta):
    """The field inside a shell of +1 μC and 0.1 m at r = x R under the law 1/r^(2 + delta),
    in units of delta k Q / R² (r₀/R)^delta: the engine's Shell, its closed form for any
    exponent, differentiated by dual numbers (A11.5). Negative points inward."""
    shell = electrostatics.Shell(_m(0, 0), SHELL_RADIUS, SHELL_CHARGE, Law(delta=delta))
    field = shell.field_at(Vector2(Quantity(x * 0.1, METRE), decimal("0", METRE)))[0]
    unit = COULOMB_CONSTANT * SHELL_CHARGE / (SHELL_RADIUS * SHELL_RADIUS)
    return (field / unit).value / (delta * (1.0 / 0.1) ** delta)


BOUNDS = (  # (year, the dataset's key)
    (1773, "Cavendish's bound on |delta|"),
    (1877, "Maxwell and MacAlister's bound on |delta|"),
    (1936, "Plimpton and Lawton's bound on |delta|"),
)


def shell_null():
    """Left: the field inside the shell in units of delta k Q/R², for two bends five hundred
    times apart. Right: the bound on |delta| by year, from the dataset."""
    xs = [0.05 * k for k in range(1, 20)]
    cavendish = [(x, shell_field_at(x, 1.0 / 50.0)) for x in xs]
    maxwell = [(x, shell_field_at(x, 1.0 / 21600.0)) for x in xs]
    frame = Frame(66, 50, 250, 210, (0, 1), (-1.1, 0.05))
    body = [title(20, 16, "field inside the shell, per unit δ")]
    body.append(frame.axes(ticks(0, 1, 0.25, digits=2), ticks(-1.0, 0, 0.25, digits=2),
                           "r / R", "E ÷ (δ k Q / R²)"))  # fmt: skip
    body.append(line(frame, maxwell, "truth", 2.2))
    body.append(line(frame, cavendish, "range", 1.6, "6 3"))
    half = shell_field_at(0.5, 1.0 / 21600.0)
    body.append(dots(frame, [(0.5, half)], "truth", 3.6))
    body.append(text(frame.x(0.5) - 8, frame.y(half) + 18, f"{half:.4f} at R/2", "end", "truth", 10))
    body.append(key(frame.left + 10, frame.top + frame.height - 40, [
        ("truth", "δ = 1/21600"), ("range", "δ = 1/50", "dash")], size=10))  # fmt: skip
    found = find("INVERSE_SQUARE").measurements
    years = Frame(420, 50, 200, 210, (1750, 2000), (1e-17, 1), ylog=True)
    body.append(title(380, 16, "the bound on |δ|"))
    body.append(years.axes(ticks(1750, 2000, 50), decades(-16, 0, 4), "year", ""))
    for year, label in BOUNDS:
        value = found[label].value.value
        body.append(dots(years, [(year, value)], "range", 3.8))
        body.append(text(years.x(year) + 7, years.y(value) + 4, number(value, 3), "start", "range", 10))
    wfh = found["Williams, Faller and Hill's delta"]
    top = wfh.value.value + wfh.sigma.value
    body.append(dots(years, [(1971, top)], "range", 3.8, hollow=True))
    body.append(text(years.x(1971) - 7, years.y(top) + 16, f"{number(top, 2)}, 1σ", "end", "range", 10))
    return svg(640, 300, "The field inside a charged shell under a bent law, and the bounds on the bend", "".join(body))


# --- a pair of charges -----------------------------------------------------------------------


def dipole_map():
    """DIPOLE_FIELD_LINES: +1 nC and −1 nC 0.2 m apart. Lines of E traced from the + charge,
    equipotentials by marching squares, both drawing (A11.16); the field at the midpoint read
    with its range."""
    scene = presets.load(presets.find_preset("DIPOLE_FIELD_LINES"))
    region = (_m("-0.3", "-0.2"), _m("0.3", "0.2"))
    frame = Frame(40, 30, 450, 300, (-0.3, 0.3), (-0.2, 0.2))
    body = [frame.axes(ticks(-0.3, 0.3, 0.1, digits=1), ticks(-0.2, 0.2, 0.1, digits=1), "x, m", "y, m")]
    marks = []
    levels = [s * v for v in (10, 20, 40, 80) for s in (1, -1)]
    for _, a, b in charge_readings.equipotentials(scene, region, 36, levels):
        marks.append(segment(frame.x(a[0]), frame.y(a[1]), frame.x(b[0]), frame.y(b[1]), "truth", 1.1))
    for k in range(12):
        angle = 2 * math.pi * (k + 0.5) / 12
        start = (-0.1 + 0.012 * math.cos(angle), 0.012 * math.sin(angle))
        points = charge_readings.field_line(scene, start, step=0.006, count=120)
        marks.append(line(frame, [tuple(p) for p in points], "range", 1.3))
    body.append(clipped(frame, "ch17-dipole", "".join(marks)))
    for x, sign, ink in ((-0.1, "+", "range"), (0.1, "−", "truth")):
        body.append(f'<circle cx="{frame.x(x):.1f}" cy="{frame.y(0):.1f}" r="7" style="fill:var(--{ink})"/>')
        body.append(text(frame.x(x), frame.y(0) + 4, sign, "middle", "var(--paper, #fff)", 11, "700"))
    middle = scene.electric_field_at(_m(0, 0))
    body.append(arrow(frame.x(0) - 16, frame.y(0), 32, 0, "ink", 2.0, 6))
    body.append(key(510, 60, [("range", "lines of E"), ("truth", "φ = ±10 … ±80 V")], size=10))
    body.append(text(510, 150, "E at the midpoint,", "start", "ink", 10))
    body.append(text(510, 164, f"{middle[0].value:.2f} ± {number(middle[0].radius, 2)} V/m", "start", "ink", 10))
    body.append(text(510, 110, "lines: drawing,", "start", "ink-2", 10))
    body.append(text(510, 124, "the midpoint rule", "start", "ink-2", 10))
    return svg(640, 370, "The field lines and equipotentials of a pair of opposite charges", "".join(body))


def dipole_midpoint():
    """The field at the midpoint of DIPOLE_FIELD_LINES, with its range."""
    scene = presets.load(presets.find_preset("DIPOLE_FIELD_LINES"))
    return scene.electric_field_at(_m(0, 0))[0]


# --- Earnshaw's saddle -----------------------------------------------------------------------


PROBE = decimal("1e-9", COULOMB)


def _corners():
    return [electrostatics.PointCharge(_m(x, y, 0), decimal("1e-6", COULOMB))
            for x, y in (("0.1", "0.1"), ("-0.1", "0.1"), ("-0.1", "-0.1"), ("0.1", "-0.1"))]  # fmt: skip


def saddle_rows(direction, offsets):
    """The probe's potential energy q φ less its value at the centre, in μJ, at each offset
    along `direction` (a unit triple), from the four corners' potentials (A11.4)."""
    corners = _corners()
    centre = (PROBE * electrostatics.potential_of(corners, _m(0, 0, 0))).value
    rows = []
    for s in offsets:
        at = Vector3(*(Quantity(s * d, METRE) for d in direction))
        rows.append((s, ((PROBE * electrostatics.potential_of(corners, at)).value - centre) * 1e6))
    return rows


def earnshaw_saddle():
    """The probe's potential energy along x, along the diagonal of the square and across its
    plane, through the centre of four +1 μC charges at (±0.1, ±0.1, 0) m."""
    offsets = [-0.06 + 0.004 * k for k in range(31)]
    root = 1.0 / math.sqrt(2.0)
    along = saddle_rows((1, 0, 0), offsets)
    diagonal = saddle_rows((root, root, 0), offsets)
    across = saddle_rows((0, 0, 1), offsets)
    frame = Frame(70, 30, 360, 250, (-0.06, 0.06), (-40, 40))
    body = [frame.axes(ticks(-0.06, 0.06, 0.02, digits=2), ticks(-40, 40, 20),
                       "distance from the centre, m", "q φ − q φ(0), μJ")]  # fmt: skip
    marks = [line(frame, along, "range", 2.2), line(frame, diagonal, "pass", 1.6, "6 3"),
             line(frame, across, "truth", 2.2)]  # fmt: skip
    body.append(clipped(frame, "ch17-saddle", "".join(marks)))
    body.append(key(450, 60, [("range", "along x, in the plane"),
                              ("pass", "along the diagonal", "dash"),
                              ("truth", "along z, across the plane")], size=10))  # fmt: skip
    small = saddle_rows((1, 0, 0), [0.01])[0][1]
    small_z = saddle_rows((0, 0, 1), [0.01])[0][1]
    body.append(text(450, 130, f"at 1 cm: {small:+.3f} μJ in the plane,", "start", "ink-2", 10))
    body.append(text(450, 144, f"{small_z:+.3f} μJ across it", "start", "ink-2", 10))
    return svg(640, 320, "Earnshaw's saddle at the centre of a square of like charges", "".join(body))


# --- the field of a wire ---------------------------------------------------------------------


def wire_rows(distances):
    """(d, B of a 2 m wire carrying 1 A at d from its middle, μ₀ I/(2π d)), in tesla, from the
    engine's segment by Biot and Savart's law (A11.9)."""
    wire = magnetic.WireSegment(_m(0, -1, 0), _m(0, 1, 0), decimal("1", AMPERE), decimal("0.001", METRE))
    rows = []
    for d in distances:
        field = wire.field_at(Vector3(Quantity(d, METRE), decimal("0", METRE), decimal("0", METRE)))
        long = MU0 * decimal("1", AMPERE) / (2.0 * math.pi * Quantity(d, METRE))
        rows.append((d, abs(field[2].value), long.value))
    return rows


def wire_field():
    """The field of a 2 m wire against the distance, beside the long wire's μ₀ I/(2π d)."""
    distances = [10 ** (-2 + 0.1 * k) for k in range(36)]
    rows = wire_rows(distances)
    frame = Frame(70, 30, 380, 250, (0.01, 30), (1e-10, 1e-4), xlog=True, ylog=True)
    body = [frame.axes(decades(-2, 1), decades(-10, -4), "distance d from the wire's middle, m",
                       "B, tesla")]  # fmt: skip
    body.append(line(frame, [(d, long) for d, _, long in rows], "truth", 1.6, "6 3"))
    body.append(line(frame, [(d, b) for d, b, _ in rows], "range", 2.2))
    body.append(segment(frame.x(1.0), frame.top, frame.x(1.0), frame.top + frame.height, "ink-3", 1.0, "2 3"))
    body.append(text(frame.x(1.0) + 4, frame.top + 12, "d = half the length", "start", "ink-2", 10))
    body.append(key(470, 60, [("range", "2 m wire, 1 A"),
                              ("truth", "μ₀ I / (2π d)", "dash")], size=10))  # fmt: skip
    near, far = wire_rows([0.01, 10.0])
    body.append(text(470, 110, f"at 1 cm: {number(near[1], 5)} T", "start", "ink-2", 10))
    body.append(text(470, 124, f"  against {number(near[2], 5)} T", "start", "ink-2", 10))
    body.append(text(470, 142, f"at 10 m: {number(far[1], 4)} T,", "start", "ink-2", 10))
    body.append(text(470, 156, f"  {far[1] / far[2]:.4f} of the long wire's", "start", "ink-2", 10))
    return svg(640, 320, "The field of a straight wire against Biot and Savart's 1/d", "".join(body))


# --- Boris's polygon -------------------------------------------------------------------------


def boris_run(omega_dt, steps):
    """A proton at 10⁶ m/s across 1 T, stepped by the engine's Boris step at Ω dt = omega_dt:
    [(x, y)] in units of the exact radius m v/(q B), and the speed after, in m/s (A11.12)."""
    field = decimal("1", TESLA)
    speed = decimal("1e6", METRE_PER_SECOND)
    omega = ELEMENTARY_CHARGE * field / PROTON_MASS
    dt = Quantity(omega_dt) / omega
    radius = (speed / omega).value
    x = _m(0, 0)
    v = Vector2(speed, decimal("0", METRE_PER_SECOND))
    places = [(0.0, 0.0)]
    for _ in range(steps):
        x, v = lorentz.boris_step(x, v, ELEMENTARY_CHARGE, PROTON_MASS, _no_e, lambda at: field, dt)
        places.append((x[0].value / radius, x[1].value / radius))
    closed, _ = lorentz.boris_orbit(_m(0, 0), Vector2(speed, decimal("0", METRE_PER_SECOND)),
                                    ELEMENTARY_CHARGE, PROTON_MASS, field, dt, steps)  # fmt: skip
    return places, (closed[0].value / radius, closed[1].value / radius), v


def _no_e(at):
    """No electric field anywhere."""
    return Vector2(Quantity(0.0, VOLT_PER_METRE), Quantity(0.0, VOLT_PER_METRE))


def _circle(points):
    """The centre and radius of the circle through three points (drawing)."""
    (ax, ay), (bx, by), (cx, cy) = points
    d = 2 * (ax * (by - cy) + bx * (cy - ay) + cx * (ay - by))
    ux = ((ax * ax + ay * ay) * (by - cy) + (bx * bx + by * by) * (cy - ay) + (cx * cx + cy * cy) * (ay - by)) / d
    uy = ((ax * ax + ay * ay) * (cx - bx) + (bx * bx + by * by) * (ax - cx) + (cx * cx + cy * cy) * (bx - ax)) / d
    return ux, uy, math.hypot(ax - ux, ay - uy)


def boris_errors(omega_dt):
    """(phase lag a turn, radius too large by), both closed forms of the engine (A11.12)."""
    q = Quantity(omega_dt)
    lag = -(2.0 * math.pi / omega_dt) * lorentz.boris_phase_error(q).value
    return lag, lorentz.boris_radius_factor(q).value - 1.0


def boris_polygon():
    """Left: eight Boris steps at Ω dt = 0.8 against the exact circle, and the circle Boris's
    vertices lie on. Right: Boris's lag a turn and radius excess against Ω dt, beside the
    phase Newton's mechanics leaves out at 10⁶ m/s."""
    omega_dt = 0.8
    places, closed, _ = boris_run(omega_dt, 9)
    frame = Frame(30, 40, 240, 240, (-1.25, 1.25), (-2.35, 0.15))
    body = [title(20, 18, "Ω dt = 0.8: nine steps")]
    circle = [(math.sin(a), math.cos(a) - 1.0) for a in [2 * math.pi * k / 120 for k in range(121)]]
    body.append(line(frame, circle, "truth", 1.8))
    cx, cy, r = _circle(places[:3])
    body.append(line(frame, [(cx + r * math.cos(a), cy + r * math.sin(a)) for a in
                             [2 * math.pi * k / 120 for k in range(121)]], "range", 1.2, "5 3"))  # fmt: skip
    body.append(line(frame, places, "range", 1.6))
    body.append(dots(frame, places, "range", 3.2))
    body.append(dots(frame, [closed], "truth", 5.0, hollow=True))
    body.append(text(frame.x(0.1), frame.y(-1.0) + 4, f"Boris's circle: {r:.4f} r", "middle", "range", 10))
    body.append(text(frame.x(0.1), frame.y(-1.0) + 18, "exact circle: r", "middle", "truth", 10))
    lag, excess = boris_errors(omega_dt)
    right = Frame(370, 40, 240, 220, (1e-3, 1), (1e-9, 1), xlog=True, ylog=True)
    body.append(title(330, 18, "errors a turn against Ω dt"))
    body.append(right.axes(decades(-3, 0), decades(-9, 0, 3), "Ω dt", ""))
    grid = [10 ** (-3 + 0.1 * k) for k in range(31)]
    rows = [(w,) + boris_errors(w) for w in grid]
    body.append(line(right, [(w, a) for w, a, _ in rows], "range", 2.0))
    body.append(line(right, [(w, b) for w, _, b in rows], "truth", 2.0))
    beta = (decimal("1e6", METRE_PER_SECOND) / SPEED_OF_LIGHT)
    newton = (2.0 * math.pi * charge_readings._short(beta)).value
    body.append(segment(right.x(1e-3), right.y(newton), right.x(1), right.y(newton), "refuse", 1.4, "5 3"))
    body.append(text(right.x(1) - 4, right.y(newton) + 14, "left out by Newton: 2π(1 − 1/γ)", "end", "refuse", 9))
    at = boris_errors(0.01)
    body.append(dots(right, [(0.01, at[0]), (0.01, at[1])], "ink", 3.2))
    body.append(key(right.left + 6, right.top + 14, [("range", "phase lag a turn, rad"),
                                                    ("truth", "radius too large by")], size=10))  # fmt: skip
    body.append(text(30, 300, f"lag a turn at 0.8: {lag:.4f} rad; radius excess {excess:.4f}", "start", "ink-2", 10))
    return svg(640, 316, "Boris's polygon at a coarse step, and its proven errors against the step", "".join(body))


# --- Millikan's e ----------------------------------------------------------------------------


def millikan_comparison():
    """The SI's e beside Millikan's, by simulation.data.compare."""
    return compare("the SI's e", ELEMENTARY_CHARGE, find("ELECTRON").measurements["Millikan's e"])


def millikan_verdict():
    """Millikan's e of 1913 with one, three and five standard uncertainties, beside the SI's."""
    found = millikan_comparison()
    value, sigma = found.measurement.value.value * 1e19, found.measurement.sigma.value * 1e19
    exact = ELEMENTARY_CHARGE.value * 1e19
    frame = Frame(40, 40, 560, 60, (1.575, 1.610), (0, 1))
    body = [frame.axes(ticks(1.58, 1.61, 0.005, digits=3), [], "e, 10⁻¹⁹ C", "")]
    body.append(shade(frame, value - 5 * sigma, value + 5 * sigma, 0, 1, "refuse", 0.08))
    body.append(shade(frame, value - 3 * sigma, value + 3 * sigma, 0, 1, "range", 0.14))
    body.append(segment(frame.x(value - sigma), frame.y(0.5), frame.x(value + sigma), frame.y(0.5), "range", 2.2))
    body.append(dots(frame, [(value, 0.5)], "range", 4.0))
    body.append(segment(frame.x(exact), frame.y(0), frame.x(exact), frame.y(1), "truth", 2.2))
    body.append(text(frame.x(value), frame.top - 8, f"Millikan, 1913: {value:.4f} ± {sigma:.4f}", "middle", "range", 10))
    body.append(text(frame.x(exact) + 4, frame.top + 12, f"SI: {exact:.6f}", "start", "truth", 10))
    body.append(text(frame.left, frame.top + frame.height + 54,
                     f"{found.separation:.3f} σ apart: {found.verdict} (3σ band blue, 5σ amber)", "start", "ink-2", 10))
    return svg(640, 170, "Millikan's e beside the SI's exact value", "".join(body))
