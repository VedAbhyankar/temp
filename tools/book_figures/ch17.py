"""Chapter 17's figures, "Charges at rest and in motion": Coulomb's three trials beside the
inverse square read two ways, the field inside a shell under a bent law and the bounds on the
bend from 1773 to 1971, the lines and equipotentials of a pair of charges, Earnshaw's saddle
at the centre of a square of charges, the field of a straight wire against Biot and Savart's
1/d, Boris's polygon and its proven errors, and Millikan's e beside the SI's.

Each function returns one SVG element as text, for {{svg:ch17.NAME}}. Every field, potential,
step and verdict is the engine's (physics/electromagnetism/charge: electrostatics, magnetic, lorentz;
simulation.data.compare; the datasets INVERSE_SQUARE and ELECTRON), worked as the book is
built. Field lines and equipotentials are drawing (A11.16), traced by
simulation.charge_readings from the engine's fields.
"""

import math

from book_figures.part3_action import (  # noqa: F401
    brachistochrone_curves,
    hamilton_jacobi_action,
    liouville_phase_area,
)
from book_figures.ch0_marks import (
    Frame,
    arrow,
    bar,
    clipped,
    colour,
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
from mathematics.core.quantity import DIMENSIONLESS, METRE, METRE_PER_SECOND, Quantity, decimal
from mathematics.geometry.vector import Vector2, Vector3
from physics.electromagnetism.charge import electrostatics, lorentz, magnetic
from physics.electromagnetism.charge.coulomb import Law
from physics.electromagnetism.charge.units import (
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
from simulation.observables import charge_readings
from simulation import presets
from simulation.epistemic.data import compare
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
    body.append(text(450, 130, f"at 1 cm: {small:+.3f} μJ in the plane,".replace("-", "−"), "start", "ink-2", 10))
    body.append(text(450, 144, f"{small_z:+.3f} μJ across it".replace("-", "−"), "start", "ink-2", 10))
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


# --- the contested experiment, as an argument map ----------------------------------------------


def _box(x, y, width, lines, ink):
    """A box of short lines of words, its border in `ink`: drawing, with no numbers worked."""
    height = 16 * len(lines) + 12
    out = [f'<rect x="{x}" y="{y}" width="{width}" height="{height}" rx="5" '
           f'style="fill:var(--paper, #fff);stroke:{colour(ink)};stroke-width:1.4"/>']  # fmt: skip
    for k, words in enumerate(lines):
        out.append(text(x + 8, y + 19 + 16 * k, words, "start", "ink", 10.5, "600" if k == 0 else None))
    return "".join(out), height


def coulomb_exponents():
    """The exponent n of a force 1/r^n that each pair of Coulomb's trials implies, through the
    chord between the balls and the arm cos(θ/2): n = ln[(cos(b/2)/cos(a/2)) T_a/T_b] /
    ln[sin(b/2)/sin(a/2)], the torsions T as the sums of his printed readings (D11a.1)."""
    rows = coulomb_rows()
    out = []
    for (a, ta, *_), (b, tb, *_) in ((rows[0], rows[1]), (rows[1], rows[2])):
        half_a, half_b = math.radians(a) / 2.0, math.radians(b) / 2.0
        out.append(math.log(math.cos(half_b) / math.cos(half_a) * ta / tb)
                   / math.log(math.sin(half_b) / math.sin(half_a)))  # fmt: skip
    return out


def contested_map():
    """The dispute over Coulomb's three trials: the claim, the objection from a replica, the
    reply from another replica, and what three trials can decide."""
    n12, n23 = coulomb_exponents()
    left, right, width = 10, 340, 290
    claim, h1 = _box(left, 14, width, [
        "Coulomb, 1785: the inverse square",
        "trials 36°, 18°, 8½° apart; twists",
        "36°, 144°, 575½° (printed 576°)",
        f"implied n = {n12:.3f} and {n23:.3f}"], "truth")  # fmt: skip
    objection, h2 = _box(right, 14, width, [
        "Heering, 1992: not by measurement",
        "his replica wanders 2 to 3°, and nears",
        "the law only inside a cage; 567° is",
        "past the 300° the memoir allows"], "refuse")  # fmt: skip
    row = 14 + max(h1, h2) + 30
    reply, h3 = _box(right, row, width, [
        "Martínez, 2006: obtainable",
        "silver wire, bare polished pith:",
        "mean n of 18 runs 2.055; the pair",
        "567°, 8½° recurs; 300° is the limit",
        "of the thicker wire"], "pass")  # fmt: skip
    status, h4 = _box(left, row, width, [
        "What three trials can decide",
        "no σ printed; the trials' scatter is",
        "7%: they place n near 2, within 0.1;",
        "the null test of the shell decides",
        "it (§17.3)"], "range")  # fmt: skip
    body = [claim, objection, reply, status]
    body.append(arrow(left + width + 6, 14 + h1 / 2, right - left - width - 12, 0, "refuse", 1.6, 6))
    body.append(text((left + width + right) / 2, 14 + h1 / 2 - 7, "objects", "middle", "refuse", 9))
    body.append(arrow(right + width / 2, 14 + h2 + 4, 0, 22, "pass", 1.6, 6))
    body.append(text(right + width / 2 + 8, 14 + h2 + 19, "replies", "start", "pass", 9))
    body.append(arrow(right - 6, row + h3 / 2, -(right - left - width - 12), 0, "range", 1.6, 6))
    height = row + max(h3, h4) + 14
    return svg(640, height, "The dispute over Coulomb's three trials, as an argument map", "".join(body))


# --- opposite curves -------------------------------------------------------------------------


def opposite_run():
    """OPPOSITE_CURVES run at its own step (Ω dt = 0.01, 315 steps): the two protons' places in
    centimetres, and their places at the end with ranges, from the scene's traces."""
    scene = presets.load(presets.find_preset("OPPOSITE_CURVES"))
    scene.run()
    paths, ends = [], []
    for body in [o for o in scene.objects() if o.mass is not None]:
        trace = scene.trace(body.id)
        xs, ys = trace.column("x", 0), trace.column("x", 1)
        paths.append([(100 * xs[i], 100 * ys[i]) for i in range(0, len(xs), 5)] + [(100 * xs[-1], 100 * ys[-1])])
        ends.append((body.name, scene.reading(body.id).x))
    return paths, ends, scene.time


def opposite_curves():
    """Two protons leave the origin at ±10⁶ m/s across 1 T and bend to opposite sides."""
    paths, ends, _ = opposite_run()
    frame = Frame(150, 20, 220, 300, (-1.6, 1.6), (-2.3, 2.3))
    body = [frame.axes(ticks(-1.5, 1.5, 0.5, digits=1), ticks(-2, 2, 1), "x, cm", "y, cm")]
    marks = []
    for gx in (-1.2, -0.4, 0.4, 1.2):
        for gy in (-1.8, -0.9, 0.0, 0.9, 1.8):
            marks.append(f'<circle cx="{frame.x(gx):.1f}" cy="{frame.y(gy):.1f}" r="2.2" '
                         f'style="fill:none;stroke:{colour("ink-3")}"/>')  # fmt: skip
            marks.append(f'<circle cx="{frame.x(gx):.1f}" cy="{frame.y(gy):.1f}" r="0.7" '
                         f'style="fill:{colour("ink-3")}"/>')  # fmt: skip
    for path, ink in zip(paths, ("range", "truth")):
        marks.append(line(frame, path, ink, 2.0))
    body.append(clipped(frame, "ch17-opposite", "".join(marks)))
    body.append(arrow(frame.x(0), frame.y(0), 34, 0, "range", 2.0, 6))
    body.append(arrow(frame.x(0), frame.y(0), -34, 0, "truth", 2.0, 6))
    for k, ((name, place), ink) in enumerate(zip(ends, ("range", "truth"))):
        body.append(text(400, 60 + 60 * k, name + ", after half a turn:", "start", ink, 10))
        body.append(text(400, 74 + 60 * k, f"y = {100 * place[1].value:+.4f} cm", "start", ink, 10))
        body.append(text(400, 88 + 60 * k, f"   ± {number(100 * place[1].radius, 2)} cm", "start", ink, 10))
    body.append(text(400, 200, "B = 1 T out of the page (⊙)", "start", "ink-2", 10))
    return svg(640, 360, "Two protons from one place bend to opposite sides across one tesla", "".join(body))
