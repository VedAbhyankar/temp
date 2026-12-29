"""Chapter 4's figures, "Force and mass": each drawn from a preset's run, from the engine's
own arithmetic on quantities with ranges, or from a source's printed figures, cited where
they are held (docs/book/dossiers/04.md).

Each function returns one SVG element as text, for {{svg:ch04.NAME}}.
"""

from book_figures.ch0_marks import (
    Frame,
    band,
    bar,
    decades,
    dots,
    group,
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
from mathematics.core.quantity import METRE_PER_SECOND_SQUARED, SECOND, decimal
from mathematics.core.units_dynamics import KILOGRAM
from physics.gravitation.units import EARTH_GM, EARTH_RADIUS
from simulation import presets

# --- one push, two masses (CART_AND_CAR) ---------------------------------------------------------


def _run(key):
    scene = presets.load(presets.find_preset(key))
    scene.run()
    return scene


def _velocity_rows(scene, name, every=200):
    """(t, v_x, its radius) at every `every`-th recorded step of the body named."""
    body = next(o for o in scene.objects() if o.name == name)
    trace = scene.trace(body.id)
    values, radii = trace.column("v", 0), trace.radii("v", 0)
    picked = range(0, len(trace.time), every)
    return [(trace.time[i], values[i], radii[i]) for i in picked] + [
        (trace.time[-1], values[-1], radii[-1])
    ]


def cart_and_car():
    """The cart's and the car's speeds under one push of 200 N for 2 s, each on its own
    scale: one curve, its height divided by fifty."""
    scene = _run("CART_AND_CAR")
    panels = []
    for k, (name, mass, top, step, digits) in enumerate(
        (("Cart", "20 kg", 24.0, 4.0, 0), ("Car", "1000 kg", 0.48, 0.08, 2))
    ):
        rows = _velocity_rows(scene, name)
        frame = Frame(58, 34, 196, 170, (0, 3), (0, top))
        marks = [frame.axes(ticks(0, 3, 1), ticks(0, top, step, digits=digits), "t, s", "vₓ, m/s")]
        marks.append(shade(frame, 0, 2, 0, top, "range", 0.06))
        marks.append(band(frame, [r[0] for r in rows], [r[1] - r[2] for r in rows],
                          [r[1] + r[2] for r in rows], "range", 0.2))  # fmt: skip
        marks.append(line(frame, [(0, 0), (2, top / 1.2), (3, top / 1.2)], "truth", 1.4, "5 3"))
        marks.append(line(frame, [(r[0], r[1]) for r in rows], "range", 2.0))
        end = rows[-1]
        marks.append(text(frame.x(3) - 4, frame.y(end[1]) + 16, f"{number(end[1], 3)} m/s", "end", "range", 10))
        marks.append(text(frame.x(0.08), frame.y(top) + 14, "200 N on", "start", "ink-2", 10))
        marks.append(title(58, 18, f"{name}, {mass}"))
        panels.append(group(k * 270, 0, "".join(marks)))
    legend = key(64, 252, [("range", "simulated, its range drawn as a band"),
                           ("truth", "calculator, a = F/m", "dash")])  # fmt: skip
    return svg(540, 290, "The cart's and the car's speeds under one push", "".join(panels) + legend)


# --- the equality of the two masses, tested over three centuries ---------------------------------

# Each test's sensitivity to a difference between the mass that falls and the mass that
# resists, the Eötvös ratio eta, as its authors or a review state it (dossier 04, §4.3).
ETA_TESTS = (
    (1687, 1e-3, "Newton, pendulums of 11 ft", "his own claim"),
    (1922, 5e-9, "Eötvös, Pekár, Fekete", "torsion balance"),
    (2012, 2e-13, "Eöt-Wash", "rotating torsion balance"),
    (2022, 2.75e-15, "MICROSCOPE", "two masses in orbit, 1σ"),
)


def eta_bounds():
    """The smallest difference between the two masses each test could have seen, on a
    logarithmic scale, against the year."""
    frame = Frame(78, 24, 430, 220, (1650, 2040), (1e-16, 1e-1), ylog=True)
    body = [frame.axes(ticks(1650, 2000, 50), decades(-15, -3, 3), "year", "η that could have been seen")]
    body.append(line(frame, [(year, eta) for year, eta, *_ in ETA_TESTS], "ink-3", 1.0, "3 3"))
    body.append(dots(frame, [(year, eta) for year, eta, *_ in ETA_TESTS], "range", 4.0))
    for year, eta, who, how in ETA_TESTS:
        anchor, dx = ("start", 9) if year < 2000 else ("end", -9)
        body.append(text(frame.x(year) + dx, frame.y(eta) - 4, who, anchor, "ink", 10.5))
        body.append(text(frame.x(year) + dx, frame.y(eta) + 10, f"{number(eta, 2)}, {how}", anchor, "ink-2", 9.5))
    return svg(540, 290, "The equality of the two masses, tested over three centuries", "".join(body))


# --- the elevator: a scale's reading -------------------------------------------------------------

# The ride: (start, end, the elevator's upward acceleration as decimal text, its name).
RIDE = (
    (0, 1, "0", "at rest"),
    (1, 3, "1.5", "speeding up"),
    (3, 7, "0", "steady climb"),
    (7, 9, "-1.5", "slowing"),
    (9, 11, "0", "at rest"),
)


def scale_readings(mass_text="70"):
    """The floor's push on a passenger, N = m (g + a), for each stretch of the ride, and in
    free fall, each a quantity with its range; g is the Earth's real pull at its mean
    radius, G M / R², from the engine's constants."""
    mass = decimal(mass_text, KILOGRAM)
    g = EARTH_GM / (EARTH_RADIUS * EARTH_RADIUS)
    rows = [(t0, t1, words, mass * (g + decimal(a, METRE_PER_SECOND_SQUARED))) for t0, t1, a, words in RIDE]
    rows.append((11, 13, "falling freely", mass * (g - g)))
    return g, rows


def elevator():
    """The scale's reading through a ride, step by step, with the weight m g drawn across."""
    g, rows = scale_readings()
    weight = rows[0][3]
    frame = Frame(70, 26, 440, 200, (0, 13), (0, 900))
    body = [frame.axes(ticks(0, 13, 1), ticks(0, 900, 150), "t, s", "scale reads, N")]
    body.append(shade(frame, 11, 13, 0, 900, "refuse", 0.08))
    body.append(line(frame, [(0, weight.value), (13, weight.value)], "truth", 1.2, "5 3"))
    path = []
    for t0, t1, words, push in rows:
        path += [(t0, push.value), (t1, push.value)]
        body.append(bar(frame, (t0 + t1) / 2, push.lower, push.upper, "range"))
        body.append(text(frame.x((t0 + t1) / 2), frame.y(push.value) - 8, f"{number(push.value, 4)} N", "middle", "range", 9.5))
        body.append(text(frame.x((t0 + t1) / 2), frame.y(0) - 6, words, "middle", "ink-2", 9))
    body.append(line(frame, path, "range", 2.2))
    body.append(text(frame.x(12.9), frame.y(weight.value) + 14, "m g", "end", "truth", 10))
    return svg(540, 270, "A scale's reading through an elevator ride", "".join(body))



# --- the numbers the text quotes --------------------------------------------------------------------


_FALL = {}


def fall_together():
    """MASSES_FALL_TOGETHER run to its end: each body's landing event, as readings.event_rows gives
    them (name, noticed, window, calculator, validated), cached for the build."""
    if "rows" not in _FALL:
        from simulation.observables import readings

        scene = _run("MASSES_FALL_TOGETHER")
        _FALL["rows"] = readings.event_rows(scene)
    return _FALL["rows"]


def charge_to_mass():
    """(e/m_e, e/m_p, their ratio) from the CODATA 2022 record: the electron's and the proton's
    charge per unit of inertial mass, in C/kg."""
    from physics.kinematics.records import CODATA_2022, CODATA_2022_DEFINED

    e = CODATA_2022_DEFINED["elementary charge"]
    electron = e / CODATA_2022["electron mass"].value
    proton = e / CODATA_2022["proton mass"].value
    return electron, proton, electron / proton


# --- the torsion balance of Eötvös, Pekár and Fekete, drawn -------------------------------------


def torsion_balance():
    """A schematic of the torsion balance: a horizontal beam hung by a fine wire, a body of each
    material at its ends, a mirror on the wire to read the twist, and the two directions whose
    mix a difference of the masses would change: the Earth's pull and the centrifugal share."""
    from book_figures.ch0_marks import arrow

    body = []
    cx, top, beam_y = 200.0, 30.0, 150.0
    body.append(segment(cx - 70, top, cx + 70, top, "ink", 3.0))  # the support
    body.append(segment(cx, top, cx, beam_y, "ink-2", 1.0))  # the wire
    body.append(text(cx + 8, top + 50, "fine torsion wire", "start", "ink-2", 10))
    body.append(f'<rect x="{cx - 9:.1f}" y="{beam_y - 48:.1f}" width="18" height="12" '
                'style="fill:var(--wash, #eef3fb);stroke:var(--ink-2)"/>')  # fmt: skip
    body.append(text(cx - 14, beam_y - 40, "mirror", "end", "ink-2", 10))
    body.append(segment(cx - 140, beam_y, cx + 140, beam_y, "ink", 3.0))  # the beam
    for x, words, ink in ((cx - 140, "platinum", "range"), (cx + 140, "the other material", "truth")):
        body.append(f'<circle cx="{x:.1f}" cy="{beam_y + 14:.1f}" r="12" style="fill:var(--{ink});fill-opacity:0.35;stroke:var(--{ink})"/>')
        body.append(text(x, beam_y + 44, words, "middle", ink, 10))
    body.append(text(cx, beam_y + 70, "beam about 40 cm long, rotated by 180° between readings", "middle", "ink-2", 10))
    # the directions at the right
    ox, oy = 460.0, 120.0
    body.append(arrow(ox, oy, 0, 90, "ink", 2.0, 8))
    body.append(text(ox + 6, oy + 96, "the Earth's pull", "start", "ink", 10))
    body.append(arrow(ox, oy, 26, -10, "refuse", 2.0, 7))
    body.append(text(ox + 30, oy - 12, "centrifugal share", "start", "refuse", 10))
    body.append(text(ox - 10, oy - 40, "the plumb line is their sum;", "middle", "ink-2", 10))
    body.append(text(ox - 10, oy - 26, "a body with another m_g/m_i", "middle", "ink-2", 10))
    body.append(text(ox - 10, oy - 12, "would hang along another line", "middle", "ink-2", 10))
    return svg(560, 260, "The torsion balance of Eötvös, Pekár and Fekete, in outline", "".join(body))


# --- Chapter 4 of the rewrite, "Kepler's orbits and Galileo's telescope" (tools/book_figures/part1_sky.py) ---

from book_figures.part1_sky import (  # noqa: E402,F401
    area_construction,
    equal_areas,
    equant_minus_ellipse,
    galileo_moons,
    lunula,
    moon_mountain,
    third_law_figure,
    venus_phases,
    vicarious_residuals,
)
