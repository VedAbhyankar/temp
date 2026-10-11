"""Chapter 2's figures, each drawn from numbers the engine works out as the chapter is
built: runs of the chapter's thought-experiment presets, with their ranges, and the
measurements of the FALLING dataset beside the engine's prediction.

Derivations: docs/tier_notes/tier2.md.
"""

from engine.tier0_kinematics_scalar.quantity import (
    METRE,
    METRE_PER_SECOND,
    SECOND,
    Quantity,
)

from book_figures._draw import (
    SERIES,
    Frame,
    band,
    bar,
    clipped,
    dots,
    label,
    legend,
    line,
    nice,
    segment,
    shade,
    superscript,
    svg,
    ticks,
)


def _run(key):
    """A preset's scene, run to its stop."""
    from simulation.presets import find_preset, load

    scene = load(find_preset(key))
    scene.run()
    return scene


def _named(scene):
    return {body.name: body for body in scene.objects()}


def _along(trace, role, axis, index):
    """One recorded component as a quantity with its range: the engine's own number."""
    unit = METRE if role == "x" else METRE_PER_SECOND
    return Quantity(trace.column(role, axis)[index], unit, trace.radii(role, axis)[index])


# --- mass by pushing ---------------------------------------------------------------------------


def mass_by_pushing():
    """WEIGHED_WITHOUT_WEIGHT run to 2 s. Left: the velocities along x of the standard
    kilogram and the 3.7 kg body under springs A (10 N for 0.5 s) and B (40 N for
    0.25 s). Right: each pair's ratio −v₁/v₂ at 2 s, worked from the two velocities and
    their ranges: 3.7, 3.7, 2 and 7.4."""
    scene = _run("WEIGHED_WITHOUT_WEIGHT")
    named = _named(scene)
    left = Frame(58, 24, 300, 250, (0, 2), (-4, 11))
    parts = [left.axes(ticks(0, 2, 0.5, " s"), ticks(-3, 9, 3), "time", "velocity along x, m/s")]
    marks = [segment(left.x(0), left.y(0), left.x(2), left.y(0), "ink-3", 1.0)]
    for spring, ink in (("A", SERIES[0]), ("B", SERIES[1])):
        for who, dash in (("Standard kilogram", None), ("Unknown body", "6 4")):
            trace = scene.trace(named[f"{who}, spring {spring}"].id)
            points = list(zip(trace.time, trace.column("v", 0)))
            marks.append(line(left, points, ink, 2.2, dash))
    parts.append(clipped(left, "mass-left", "".join(marks)))
    parts.append(
        label(left.x(1.05), left.y(5) - 6, "spring A: 10 N for 0.5 s", ink=SERIES[0], size=10)
    )
    parts.append(
        label(left.x(1.05), left.y(10) - 6, "spring B: 40 N for 0.25 s", ink=SERIES[1], size=10)
    )
    parts.append(legend(left.x(0.95), left.y(3.1), [("ink-2", "standard kilogram, solid"),
                                                   ("ink-2", "3.7 kg body, dashed")]))  # fmt: skip

    rows = (
        ("A", "Standard kilogram, spring A", "Unknown body, spring A"),
        ("B", "Standard kilogram, spring B", "Unknown body, spring B"),
        ("C", "Unknown body, spring C", "Second unknown, spring C"),
        ("D", "Standard kilogram, spring D", "Second unknown, spring D"),
    )
    right = Frame(440, 24, 240, 250, (0.4, 4.6), (0, 8.5))
    parts.append(right.axes([(k + 1, f"spring {r[0]}") for k, r in enumerate(rows)],
                            ticks(0, 8, 2), "", "−v₁ / v₂ at 2 s"))  # fmt: skip
    for k, (spring, first, second) in enumerate(rows, start=1):
        v1 = scene.reading(named[first].id).v[0]
        v2 = scene.reading(named[second].id).v[0]
        ratio = -(v1 / v2)
        mass = named[second].mass / named[first].mass
        parts.append(bar(right, k, ratio.lower, ratio.upper, "range", 1.6, 5))
        parts.append(dots(right, [(k, ratio.value)], "range", 4.0))
        parts.append(dots(right, [(k, mass.value)], "truth", 7.0, hollow=True))
        parts.append(label(right.x(k), right.y(ratio.value) - 12, nice(ratio.value, 5), "middle",
                           ink="range", size=11, weight=600))  # fmt: skip
        parts.append(label(right.x(k), right.y(0.35), f"± {ratio.radius:.0e}", "middle",
                           ink="range", size=9))  # fmt: skip
    parts.append(legend(right.x(0.55), right.y(6.6), [("range", "from the run"),
                                                     ("truth", "m₂/m₁, ring")]))  # fmt: skip
    return svg(700, 310, "Mass found by pushing: two springs, one ratio", "".join(parts))


# --- the third law switched off --------------------------------------------------------------------


def _centre(scene, heavy, light):
    """The pair's centre of mass along x at every recorded step, with its range,
    (m₁x₁ + m₂x₂)/(m₁ + m₂) in the engine's arithmetic."""
    first, second = scene.trace(heavy.id), scene.trace(light.id)
    total = heavy.mass + light.mass
    found = []
    for i in range(len(first.time)):
        x = (heavy.mass * _along(first, "x", 0, i) + light.mass * _along(second, "x", 0, i)) / total
        found.append(x)
    return list(first.time), found


def third_law_pairs():
    """THIRD_LAW_SWITCHED_OFF run to 3 s: each puck's place along x and the pair's centre
    of mass. Left, the honest pair: the centre stays at 1/3 m. Right, the push on the
    light puck alone: the centre rises as a parabola for 1 s, then as a line at 2 m/s."""
    scene = _run("THIRD_LAW_SWITCHED_OFF")
    named = _named(scene)
    parts = []
    for k, (side, title) in enumerate((("honest pair", "the honest pair"),
                                       ("one-sided pair", "the push on one puck alone"))):  # fmt: skip
        frame = Frame(58 + k * 360, 50, 270, 240, (0, 3), (-9, 17))
        parts.append(frame.axes(ticks(0, 3, 1, " s"), ticks(-8, 16, 4), "time",
                                "place along x, m"))  # fmt: skip
        parts.append(label(frame.x(1.5), 16, title, "middle", ink="ink", size=12, weight=600))
        heavy, light = named[f"Heavy puck, {side}"], named[f"Light puck, {side}"]
        marks = [shade(frame, 0, 1, -9, 17, "#b06d00", 0.07)]
        for body, dash in ((light, None), (heavy, "6 4")):
            trace = scene.trace(body.id)
            marks.append(
                line(frame, list(zip(trace.time, trace.column("x", 0))), "range", 2.0, dash)
            )
        times, centre = _centre(scene, heavy, light)
        marks.append(band(frame, times, [c.lower for c in centre], [c.upper for c in centre],
                          "truth", 0.25))  # fmt: skip
        marks.append(line(frame, list(zip(times, [c.value for c in centre])), "truth", 2.4))
        parts.append(clipped(frame, f"pairs-{k}", "".join(marks)))
        end = centre[-1]
        parts.append(label(frame.x(2.95), frame.y(end.value) - 8,
                           f"centre {nice(end.value, 6)} ± {end.radius:.0e} m", "end", ink="truth",
                           size=10))  # fmt: skip
        parts.append(
            label(frame.x(0.5), frame.y(-8.2), "the push", "middle", ink="#b06d00", size=10)
        )
        if k == 0:
            parts.append(legend(frame.x(0.12), frame.y(14.5), [("range", "light puck, 1 kg"),
                                                              ("range", "heavy puck, 2 kg, dashed"),
                                                              ("truth", "centre of mass")]))  # fmt: skip
    return svg(700, 340, "Two pairs of pucks pushed apart, one by an equal and opposite pair of forces and one by a push on one puck",
               "".join(parts))  # fmt: skip


# --- the mass that weighs and the mass that resists ------------------------------------------------


def _power(value):
    """A positive number as 9.7 × 10⁻¹⁵, or as written where it needs no power."""
    mantissa, exponent = f"{value:.1e}".split("e")
    exponent = int(exponent)
    if -3 <= exponent <= 0:
        return f"{value:.2g}"
    return f"{mantissa} × 10{superscript(exponent)}"


def equal_falls():
    """The largest size of the Eötvös ratio each test allows, on a log scale, from the
    FALLING dataset: Newton's and Bessel's pendulums (their bounds, printed with no
    confidence); Eötvös, Pekár and Fekete's mean, Eöt-Wash and MICROSCOPE (each measured
    value with three standard uncertainties either side); and the engine's eta for the
    hammer and the feather, the range of its rounding."""
    from simulation.datasets import find
    from simulation.presets import find_preset, load

    preset = find_preset("HAMMER_AND_FEATHER")
    scene = load(preset)
    (_, predicted, _), _ = preset.evidence(scene)
    tests = find("FALLING")

    def widest(label):
        reach = tests[label].range
        return max(abs(reach.lower), abs(reach.upper))

    rows = [
        ("1687", "Newton's pendulums, gold and wood: his bound",
         tests["Newton's pendulums, eta"].value.value, "range"),
        ("1832", "Bessel's pendulums, twelve substances: his bound",
         tests["Bessel's pendulums, eta"].value.value, "range"),
        ("1922", "Eötvös, Pekár and Fekete's torsion balance, the mean",
         widest("Eotvos, Pekar and Fekete, mean Delta kappa"), "range"),
        ("2008", "Eöt-Wash torsion balance, beryllium and titanium",
         widest("Eot-Wash, eta(Be, Ti)"), "range"),
        ("2022", "MICROSCOPE, titanium and platinum", widest("MICROSCOPE, eta(Ti, Pt)"), "range"),
        ("engine", "η of the hammer and the feather, its rounding",
         max(abs(predicted.lower), abs(predicted.upper)), "truth"),
    ]  # fmt: skip
    count = len(rows)
    frame = Frame(60, 20, 560, 34 * count + 20, (1e-17, 1e-1), (0.4, count + 0.7), xlog=True)
    decades = [(10.0**k, f"10{superscript(k)}") for k in range(-17, 0, 2)]
    parts = [frame.axes(decades, [], "largest |η| allowed", "")]
    for k, (when, words, reach, ink) in enumerate(rows, start=1):
        y = count + 1 - k
        parts.append(f'<rect x="{frame.x(1e-17):.1f}" y="{frame.y(y + 0.28):.1f}" '
                     f'width="{frame.x(reach) - frame.x(1e-17):.1f}" '
                     f'height="{frame.y(y - 0.28) - frame.y(y + 0.28):.1f}" '
                     f'style="fill:var(--{ink});fill-opacity:0.35;stroke:var(--{ink})"/>')  # fmt: skip
        parts.append(label(frame.x(reach) + 6, frame.y(y) + 4, f"{when}: {_power(reach)}", ink=ink,
                           size=11, weight=600))  # fmt: skip
        parts.append(label(frame.x(1e-17) + 2, frame.y(y + 0.36), words, size=10))
    return svg(700, 34 * count + 80,
               "The Eötvös ratio allowed by five tests of three centuries, and by the engine",
               "".join(parts))  # fmt: skip


# --- the falling elevator ---------------------------------------------------------------------------


def falling_elevator():
    """FALLING_ELEVATOR run to 4 s: the apple's place along x seen from the passenger, less
    the 0.8 m it began at, in micrometres, every 0.1 s with its range; beside it the tidal
    prediction ½ Δa t², Δa the difference of the planet's pull along x at the two
    starting places, worked by the scene's field."""
    scene = _run("FALLING_ELEVATOR")
    named = _named(scene)
    apple, passenger = scene.trace(named["Apple"].id), scene.trace(named["Passenger"].id)
    start = _along(apple, "x", 0, 0) - _along(passenger, "x", 0, 0)
    from simulation.presets import find_preset, load

    fresh = load(find_preset("FALLING_ELEVATOR"))
    fresh_named = _named(fresh)
    pulls = [fresh.field_at(fresh.reading(fresh_named[n].id).x)[0] for n in ("Apple", "Passenger")]
    tide = pulls[0] - pulls[1]
    times, drift, lows, highs, expected = [], [], [], [], []
    micro = 1e6
    for i in range(0, len(apple.time), 50):
        gap = _along(apple, "x", 0, i) - _along(passenger, "x", 0, i) - start
        t = Quantity(apple.time[i], SECOND)
        times.append(t.value)
        drift.append(gap.value * micro)
        lows.append(gap.lower * micro)
        highs.append(gap.upper * micro)
        expected.append((tide * t * t * 0.5).value * micro)
    frame = Frame(70, 24, 560, 240, (0, 4), (-11, 1))
    parts = [frame.axes(ticks(0, 4, 0.5, " s"), ticks(-10, 0, 2), "time",
                        "apple seen from the passenger, along x, less 0.8 m: µm")]  # fmt: skip
    marks = [segment(frame.x(0), frame.y(0), frame.x(4), frame.y(0), "ink-3", 1.0, "3 3"),
             line(frame, list(zip(times, expected)), "truth", 2.0),
             band(frame, times, lows, highs, "range", 0.25)]  # fmt: skip
    marks += [bar(frame, t, lo, hi, "range", 1.2, 2.5) for t, lo, hi in zip(times, lows, highs)]
    marks.append(dots(frame, list(zip(times, drift)), "range", 2.4))
    parts.append(clipped(frame, "elevator", "".join(marks)))
    parts.append(label(frame.x(2.3), frame.y(-9.6), f"{nice(drift[-1], 4)} µm at 4 s", ink="range",
                       size=11, weight=600))  # fmt: skip
    parts.append(
        label(frame.x(0.1), frame.y(0) - 8, "a uniform pull: no drift", ink="ink-2", size=10)
    )
    parts.append(legend(frame.x(0.2), frame.y(-6), [("range", "the run, with its range"),
                                                   ("truth", f"½ Δa t², Δa = {nice(tide.value, 4)} m/s²")]))  # fmt: skip
    return svg(680, 310, "The apple drifts toward the passenger in the falling elevator: the tides",
               "".join(parts))  # fmt: skip
