"""Chapter 22's figures, "Entropy and time's arrow": a gas of hard discs run forward and back
in binary64 and in proven ranges, two Einstein solids counted and run, urns that wander and a
ring that returns, Szilard's engine booked turn by turn, Perrin's counts of atoms beside the
SI's, the dispute over reversibility as an argument map, and the chronology.

Each function returns one SVG element as text, for {{svg:ch22.NAME}}. Every count, run and
verdict is the engine's (physics/thermodynamics: gas.HardDiscGas and its reverse,
counting; simulation: the presets TWO_EINSTEIN_SOLIDS, FLUCTUATIONS_SHRINK,
KAC_RING_BACKWARDS, SZILARD_ENGINE, SZILARD_IN_A_HURRY, DEMON_WHO_NEVER_FORGETS and
PERRINS_RINGS, read through simulation.system_readings), worked as the book is built.
"""

import functools
import math

from book_figures.ch0_marks import (
    SERIES,
    Frame,
    bar,
    dots,
    key,
    line,
    segment,
    shade,
    svg,
    text,
    ticks,
    title,
)
from mathematics.core.quantity import METRE, decimal
from mathematics.geometry.vector import Vector
from mathematics.core.units_dynamics import KILOGRAM
from physics.thermodynamics import counting
from physics.thermodynamics.units import AVOGADRO, KELVIN
from simulation import presets
from simulation.observables import system_readings
from simulation.datasets.brownian import SERIES_1916

GREEN, AMBER, VIOLET = SERIES[2], SERIES[3], SERIES[4]

# --- a gas run backwards -----------------------------------------------------------------------

DIAMETER = 0.34e-9  # m: the argon-like discs of the gas presets
SIDE = "21.3e-9"  # m: 100 discs of 0.34 nm cover 0.020 of the square
FORWARD_PS = (5, 10, 20, 30, 40, 50, 60, 70, 80, 90, 100, 150)  # binary64 reversals
PROVEN_PS = (10, 20, 30, 40, 60, 80)  # reversals in proven ranges


def reversal_gas(arithmetic):
    """100 argon discs at 273.15 K in a square 21.3 nm a side, seed 1: the engine's gas as the
    Scene builds it (A12.23), run in `arithmetic`."""
    scene = presets.Scene()
    scene.set_axes(2)
    side = decimal(SIDE, METRE)
    gas = scene.add_gas("Argon", 100, Vector(side, side), decimal("273.15", KELVIN),
                        decimal("6.6335e-26", KILOGRAM), decimal("0.34e-9", METRE), seed=1,
                        arithmetic=arithmetic)  # fmt: skip
    return gas.engine


@functools.lru_cache(maxsize=None)
def reversal(arithmetic, picoseconds):
    """Run forward for `picoseconds`, turn every velocity round (HardDiscGas.reverse), run as
    long again, and compare each disc's place with its start.

    Returns a dict: collisions per disc at the turn; the share proven at the turn and at the
    return; the root mean square and the largest distance from the start, in diameters; and,
    of the discs still proven at the return, how many hold their start within their range."""
    gas = reversal_gas(arithmetic)
    start = [list(p) for p in gas.places()]
    turn = picoseconds * 1e-12
    gas.advance_to(turn)
    found = {"collisions": gas.collisions_per_disc(), "proven at turn": gas.proven_fraction()}
    gas.reverse()
    gas.advance_to(2 * turn)
    gaps = [math.dist(a, b) for a, b in zip(start, gas.places())]
    found["rms"] = math.sqrt(math.fsum(g * g for g in gaps) / len(gaps)) / DIAMETER
    found["largest"] = max(gaps) / DIAMETER
    found["proven at return"] = gas.proven_fraction()
    held, widest = 0, 0.0
    for disc, place in zip(gas.discs, start):
        if disc.proven:
            now = disc.place_at(gas.now)
            held += all(abs(q.value - v) <= q.radius for q, v in zip(now, place))
            widest = max(widest, max(q.radius for q in now))
    found["held"], found["widest"] = held, widest
    return found


def reversal_rows():
    """Every binary64 reversal, in order of its time."""
    return [(ps, reversal("binary64", ps)) for ps in FORWARD_PS]


def proven_rows():
    """Every reversal in proven ranges, in order of its time."""
    return [(ps, reversal("ranges", ps)) for ps in PROVEN_PS]


def growth():
    """The least-squares line through ln(rms) against the collisions per disc, over the
    returns still short of a hundredth of a diameter: (slope, intercept), the slope the
    natural logarithm of the factor a collision multiplies the return's error by."""
    points = [(r["collisions"], math.log(r["rms"])) for _, r in reversal_rows() if r["rms"] < 0.01]
    n = len(points)
    mx = math.fsum(x for x, _ in points) / n
    my = math.fsum(y for _, y in points) / n
    slope = math.fsum((x - mx) * (y - my) for x, y in points) / math.fsum(
        (x - mx) ** 2 for x, _ in points
    )
    return slope, my - slope * mx


def gas_reversed():
    """Left: the return's root-mean-square error, in diameters, against the collisions per
    disc at the turn, binary64, with the fitted line and the box's own spread. Right: the share
    of discs proven at the turn and at the return, in proven ranges."""
    rows = reversal_rows()
    slope, intercept = growth()
    frame = Frame(70, 44, 300, 220, (0, 10), (1e-15, 1e3), ylog=True)
    body = [title(20, 16, "binary64: how far the reversed gas misses its start")]
    body.append(frame.axes(ticks(0, 10, 2), [(10.0 ** k, f"10^{k}") for k in range(-15, 4, 3)],
                           "collisions per disc before the turn", "rms miss, diameters"))  # fmt: skip
    body.append(segment(frame.x(0), frame.y(1), frame.x(10), frame.y(1), "ink-3", 1.0, "4 3"))
    body.append(text(frame.x(9.8), frame.y(1) - 5, "one diameter", "end", "ink-2", 10))
    spread = 62.6 / math.sqrt(3.0)  # two places drawn at random in the square, rms apart
    body.append(
        segment(frame.x(0), frame.y(spread), frame.x(10), frame.y(spread), "ink-3", 1.0, "2 3")
    )
    body.append(
        text(frame.x(0.2), frame.y(spread) - 5, "places forgotten: L/√3", "start", "ink-2", 10)
    )
    fit = [(c, math.exp(intercept + slope * c)) for c in (0.0, 4.6)]
    body.append(line(frame, fit, "truth", 1.4, "6 3"))
    body.append(dots(frame, [(r["collisions"], r["rms"]) for _, r in rows], "range", 3.4))
    body.append(
        text(
            frame.x(1.2),
            frame.y(1e-2),
            f"× {math.exp(slope):.0f} a collision",
            "start",
            "truth",
            10,
        )
    )
    share = Frame(450, 44, 170, 220, (0, 6), (0, 1))
    body.append(title(420, 16, "proven ranges: discs still proven"))
    body.append(share.axes(ticks(0, 6, 2), ticks(0, 1, 0.25, digits=2), "collisions per disc", ""))
    proven = proven_rows()
    body.append(
        line(share, [(r["collisions"], r["proven at turn"]) for _, r in proven], GREEN, 1.6)
    )
    body.append(
        dots(share, [(r["collisions"], r["proven at turn"]) for _, r in proven], GREEN, 3.0)
    )
    body.append(
        line(share, [(r["collisions"], r["proven at return"]) for _, r in proven], "range", 1.6)
    )
    body.append(
        dots(share, [(r["collisions"], r["proven at return"]) for _, r in proven], "range", 3.0)
    )
    body.append(
        key(
            share.left + 60,
            share.top + 14,
            [(GREEN, "at the turn"), ("range", "at the return")],
            size=10,
        )
    )
    return svg(
        640,
        310,
        "A gas of discs run forward and back: the miss grows by a factor a collision",
        "".join(body),
    )


# --- counting ----------------------------------------------------------------------------------


def solids_counted():
    """Left: ln(Ω_A Ω_B) for every share of 100 quanta between solids of 300 and 200
    oscillators, from the exact counts (counting.pair_table, entropy). Right: the share the
    first solid holds, tick by tick, in TWO_EINSTEIN_SOLIDS."""
    table = counting.pair_table(300, 200, 100)
    logs = [(q, counting.entropy(w).value) for q, w in table]
    frame = Frame(66, 44, 250, 220, (0, 100), (0, 280))
    body = [title(20, 16, "ln W for each share of the quanta")]
    body.append(
        frame.axes(ticks(0, 100, 20), ticks(0, 280, 70), "quanta in the first solid, q_A", "ln W")
    )
    body.append(line(frame, logs, "truth", 2.0))
    for q, ink, words, anchor, dy in (
        (100, "range", "start", "end", 18),
        (60, GREEN, "peak", "middle", -8),
    ):
        value = dict(logs)[q]
        body.append(dots(frame, [(q, value)], ink, 4.0))
        body.append(text(frame.x(q), frame.y(value) + dy, f"{words}: {value:.2f}", anchor, ink, 10))
    scene = presets.load(presets.find_preset("TWO_EINSTEIN_SOLIDS"))
    scene.run()
    history = system_readings.counted(scene, "Solids A and B")["history"]
    run = Frame(420, 44, 200, 220, (0, 2000), (0, 105))
    body.append(title(390, 16, "the run: q_A, tick by tick"))
    body.append(run.axes(ticks(0, 2000, 500), ticks(0, 100, 20), "tick", ""))
    body.append(segment(run.x(0), run.y(60), run.x(2000), run.y(60), "ink-3", 1.0, "4 3"))
    body.append(line(run, list(zip(history["tick"], history["state"])), "range", 1.2))
    body.append(text(run.x(1990), run.y(60) + 16, "most arrangements: 60", "end", "ink-2", 10))
    return svg(
        640, 310, "Two Einstein solids: the count of arrangements and the run", "".join(body)
    )


def wandering_and_return():
    """Left: the spread of the share in the first urn against N, for FLUCTUATIONS_SHRINK's
    urns of 10, 100 and 1000 balls, beside 1/(2√N). Right: Kac's ring of 2000, turned round at
    tick 100 (KAC_RING_BACKWARDS), beside Boltzmann's count (1 − 2μ)^t."""
    scene = presets.load(presets.find_preset("FLUCTUATIONS_SHRINK"))
    scene.run()
    spreads = []
    for count in (10, 100, 1000):
        row = system_readings.counted(scene, f"{count} balls")
        spreads.append((count, row["exact"]["spread of the second half"] / count))
    frame = Frame(70, 44, 230, 220, (5, 2000), (0.005, 0.5), xlog=True, ylog=True)
    body = [title(20, 16, "how far the share wanders")]
    body.append(frame.axes([(10, "10"), (100, "100"), (1000, "1000")],
                           [(0.01, "1%"), (0.03, "3%"), (0.1, "10%"), (0.3, "30%")],
                           "balls, N", "spread of the share"))  # fmt: skip
    body.append(line(frame, [(n, 0.5 / math.sqrt(n)) for n in (5, 2000)], "truth", 1.6))
    body.append(dots(frame, spreads, "range", 4.0))
    for n, s in spreads:
        body.append(text(frame.x(n) + 7, frame.y(s) - 6, f"{100 * s:.1f}%", "start", "range", 10))
    body.append(
        key(
            frame.left + 100,
            frame.top + 14,
            [("truth", "1/(2√N)"), ("range", "the runs", "dot")],
            size=10,
        )
    )
    ring_scene = presets.load(presets.find_preset("KAC_RING_BACKWARDS"))
    ring_scene.run()
    history = system_readings.counted(ring_scene, "Ring of 2000")["history"]
    ring = Frame(410, 44, 210, 220, (0, 300), (-1.05, 0.3))
    body.append(title(370, 16, "Kac's ring, turned round at tick 100"))
    body.append(
        ring.axes(ticks(0, 300, 100), ticks(-1, 0.25, 0.25, digits=2), "tick", "(black − white)/N")
    )
    forward = [(t, p) for t, p in zip(history["tick"], history["prediction"]) if t <= 100]
    body.append(line(ring, forward, "truth", 1.4, "5 3"))
    body.append(line(ring, list(zip(history["tick"], history["state"])), "range", 1.3))
    body.append(segment(ring.x(100), ring.y(-1.05), ring.x(100), ring.y(0.3), "ink-3", 1.0, "2 3"))
    body.append(key(ring.left + 20, ring.top + ring.height - 60,
                    [("range", "the ring"), ("truth", "Boltzmann's count (0.8)^t", "dash")], size=10))  # fmt: skip
    return svg(
        640, 310, "Urns that wander by one over root N, and a ring that runs back", "".join(body)
    )


# --- the demon ---------------------------------------------------------------------------------


@functools.lru_cache(maxsize=None)
def demon_rows():
    """(label, work, erasure, net) for each engine, each a (mean, error) in units of k T ln 2,
    erasure and net None where the demon keeps its memory."""
    rows = []
    for key_, names in (("SZILARD_ENGINE", ("Szilard's engine",)),
                        ("SZILARD_IN_A_HURRY", ("At 2.5 m/s", "At 25 m/s")),
                        ("DEMON_WHO_NEVER_FORGETS", ("A demon who never forgets",))):  # fmt: skip
        scene = presets.load(presets.find_preset(key_))
        scene.run()
        for name in names:
            found = system_readings.szilard(scene, name)["averages"]
            rows.append((name, found["work"], found.get("erasure"), found.get("net")))
    return rows


def demon_books():
    """Szilard's work and Landauer's erasure a turn, in units of k T ln 2, for partitions at
    0.5, 2.5 and 25 m/s and for a demon who never erases, each with its standard error."""
    rows = demon_rows()
    labels = ("0.5 m/s", "2.5 m/s", "25 m/s", "never erases")
    frame = Frame(70, 44, 520, 230, (-0.5, 3.5), (-0.9, 1.5))
    body = [title(20, 16, "a turn's books, in units of k T ln 2")]
    body.append(frame.axes([(k, labels[k]) for k in range(4)], ticks(-0.75, 1.5, 0.25, digits=2),
                           "the partition's speed", ""))  # fmt: skip
    for y in (0.0, 1.0):
        body.append(
            segment(frame.x(-0.5), frame.y(y), frame.x(3.5), frame.y(y), "ink-3", 1.0, "4 3")
        )
    for k, (_, work, erasure, net) in enumerate(rows):
        for offset, figure, ink in (
            (-0.22, work, "range"),
            (0.0, erasure, AMBER),
            (0.22, net, GREEN),
        ):
            if figure is None:
                continue
            mean, error = figure
            body.append(shade(frame, k + offset - 0.09, k + offset + 0.09, 0.0, mean, ink, 0.45))
            body.append(bar(frame, k + offset, mean - error, mean + error, ink, 1.4))
    body.append(key(frame.left + 300, frame.top + 14, [("range", "work drawn from the bath"),
                                                       (AMBER, "heat given in erasing"),
                                                       (GREEN, "net, work less erasure")], size=10))  # fmt: skip
    return svg(
        640, 320, "Szilard's engine and Landauer's erasure, booked turn by turn", "".join(body)
    )


# --- Perrin --------------------------------------------------------------------------------------


def perrin_counts():
    """Perrin's seven N (Atoms, 1916, p. 123) with the SI's exact N_A; series VII with the
    counting floor of the dataset BROWNIAN; the mean of the seven with its scatter; and the
    count PERRINS_RINGS reads after ten intervals."""
    scene = presets.load(presets.find_preset("PERRINS_RINGS"))
    scene.run()
    run_mean, run_error = system_readings.grains(scene, "Gamboge, 0.367 um")["averages"]["avogadro"]
    values = [row[-1] / 10 for row in SERIES_1916]  # in units of 10^23
    mean = math.fsum(values) / len(values)
    scatter = math.sqrt(math.fsum((v - mean) ** 2 for v in values) / (len(values) - 1))
    frame = Frame(70, 44, 520, 230, (0.4, 9.6), (5.0, 8.4))
    body = [title(20, 16, "Avogadro's number, in units of 10^23")]
    labels = [(k + 1, row[0]) for k, row in enumerate(SERIES_1916)] + [(8.2, "mean"), (9.2, "run")]
    body.append(
        frame.axes(labels, ticks(5, 8, 0.5, digits=1), "Perrin's series (Atoms, p. 123)", "")
    )
    exact = AVOGADRO.value / 1e23
    body.append(segment(frame.x(0.4), frame.y(exact), frame.x(9.6), frame.y(exact), "truth", 1.6))
    body.append(
        text(frame.x(0.5), frame.y(exact) + 16, f"SI, exact: {exact:.8f}", "start", "truth", 10)
    )
    body.append(dots(frame, [(k + 1, v) for k, v in enumerate(values)], "range", 3.6, hollow=True))
    body.append(bar(frame, 7, 6.88 - 0.18, 6.88 + 0.18, "range", 1.6))
    body.append(dots(frame, [(7, 6.88)], "range", 3.8))
    body.append(
        bar(frame, 8.2, mean - scatter / math.sqrt(7), mean + scatter / math.sqrt(7), AMBER, 1.6)
    )
    body.append(dots(frame, [(8.2, mean)], AMBER, 3.8))
    body.append(bar(frame, 9.2, run_mean - run_error, run_mean + run_error, GREEN, 1.6))
    body.append(dots(frame, [(9.2, run_mean)], GREEN, 3.8))
    return svg(
        640, 320, "Perrin's counts of atoms beside the SI's exact Avogadro number", "".join(body)
    )


# --- the dispute and the chronology ------------------------------------------------------------


def _box(x, y, width, lines, ink="ink"):
    height = 14 * len(lines) + 10
    parts = [f'<rect x="{x}" y="{y}" width="{width}" height="{height}" rx="5" '
             f'style="fill:none;stroke:var(--ink-3, #888);stroke-width:1"/>']  # fmt: skip
    for k, words in enumerate(lines):
        parts.append(text(x + 8, y + 17 + 14 * k, words, "start", ink, 10))
    return "".join(parts), y + height


def reversibility_map():
    """The dispute over the second law and reversible mechanics, claim by objection by reply,
    as an argument map."""
    steps = [
        ("Boltzmann 1872: H can only fall; a gas tends to Maxwell's spread", "range"),
        ("Loschmidt 1876: reverse every velocity, and the course of events runs back", "truth"),
        ("Boltzmann 1877: such starts are improbable; entropy counts arrangements", "range"),
        ("Burbury, Bryan 1894: the count's assumption is not itself reversible", "ink-2"),
        ("Boltzmann 1895: H near its least most of the time, rising rarely", "range"),
        ("Zermelo 1896: a bounded mechanical state returns (Poincaré 1890)", "truth"),
        ("This chapter: a special start, and a reversal no arithmetic carries far", GREEN),
    ]
    body, y = [], 12
    for k, (words, ink) in enumerate(steps):
        part, bottom = _box(80, y, 480, [words], ink)
        body.append(part)
        if k < len(steps) - 1:
            body.append(segment(320, bottom, 320, bottom + 12, "ink-3", 1.2))
        y = bottom + 12
    return svg(640, y + 6, "The reversibility dispute as an argument map", "".join(body))


EVENTS = (
    (1824, "Carnot: the motive power of heat set by temperatures alone"),
    (1865, "Clausius names entropy"),
    (1871, "Maxwell's being who sorts molecules"),
    (1876, "Loschmidt's reversal"),
    (1877, "Boltzmann counts arrangements"),
    (1896, "Zermelo's recurrence"),
    (1905, "Einstein: the grains' wandering counts the molecules"),
    (1909, "Perrin's grains, N near 7 × 10^23"),
    (1929, "Szilard's engine of one molecule"),
    (1961, "Landauer: erasing a bit costs k T ln 2"),
    (2012, "Bérut and colleagues measure the erasure"),
)


def chronology():
    """The people and the results the chapter treats, on one axis of years."""
    frame = Frame(40, 20, 560, 10, (1820, 2020), (0, 1))
    body = [segment(frame.x(1820), 40, frame.x(2020), 40, "ink-3", 1.2)]
    for year in range(1820, 2021, 40):
        body.append(segment(frame.x(year), 36, frame.x(year), 44, "ink-3", 1.0))
        body.append(text(frame.x(year), 30, str(year), "middle", "ink-2", 10))
    for k, (year, words) in enumerate(EVENTS):
        y = 64 + 20 * k
        body.append(segment(frame.x(year), 40, frame.x(year), y - 4, "ink-3", 0.8, "2 2"))
        body.append(f'<circle cx="{frame.x(year):.1f}" cy="40" r="3" style="fill:var(--range)"/>')
        anchor = "start" if year < 1930 else "end"
        dx = 5 if anchor == "start" else -5
        body.append(text(frame.x(year) + dx, y, f"{year}  {words}", anchor, "ink", 10))
    return svg(640, 64 + 20 * len(EVENTS), "The chapter's chronology, 1824 to 2012", "".join(body))
