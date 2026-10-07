"""Tier 12's lesson figures, each drawn from numbers the engine works out as the lesson is
built: Ornstein's walk, Perrin's rings beside Gauss's law, Maxwell's twelve decrements
against the pressure, and the structure factor that sets a count's wandering.

Derivations: docs/tier_notes/tier12.md.
"""

import math

from engine.tier12_thermodynamics import brownian, fluctuations
from simulation.datasets.brownian import RINGS_1916
from simulation.datasets.transport import AIR_SHARE, TABLE_IV, residuals

from book_figures._draw import (
    SERIES,
    Frame,
    bar,
    dots,
    label,
    legend,
    line,
    powers,
    shade,
    svg,
    ticks,
)

GREEN, AMBER = SERIES[2], SERIES[3]


def walk_crossover():
    """Ornstein's mean square displacement of a kicked, dragged grain, in units of 2 D τ,
    against t/τ: the straight flight (kT/m) t² below τ and Einstein's walk 2 D t above, from
    brownian.mean_square."""
    frame = Frame(70, 24, 520, 260, (1e-3, 1e3), (1e-7, 1e3), xlog=True, ylog=True)
    times = [10 ** (k / 20.0) for k in range(-60, 61)]
    parts = [frame.axes(powers(-3, 3), powers(-7, 3), "time over the grain's memory, t / τ",
                        "⟨x²⟩ / (2 D τ)")]  # fmt: skip
    full = [(t, brownian.mean_square(1, 0.5, t, 1.0)) for t in times]  # 2 D τ = 1 with D = ½
    parts.append(line(frame, [(t, 0.5 * t * t) for t in times if 0.5 * t * t < 1e3], "truth",
                      1.4, "4 3"))  # fmt: skip
    parts.append(line(frame, [(t, t) for t in times if t > 1e-3], GREEN, 1.4, "4 3"))
    parts.append(line(frame, full, "range", 2.4))
    parts.append(legend(frame.x(2e-3), frame.y(3e1), [
        ("range", "Ornstein: 2D [t − τ (1 − e^(−t/τ))]"),
        ("truth", "flight: (kT/m) t²"),
        (GREEN, "walk: 2 D t"),
    ]))  # fmt: skip
    parts.append(label(frame.x(2.0), frame.y(2e-6),
                       "Perrin's grains: τ = 3.6 × 10⁻⁸ s, the marks 8 × 10⁸ τ apart", ink="ink",
                       size=10))  # fmt: skip
    return svg(640, 330, "Ornstein's walk: flight below the grain's memory, a walk above",
               "".join(parts))  # fmt: skip


def perrin_rings():
    """Perrin's 500 displacements of 30 s (Atoms, 1916, p. 119) counted in rings e/4 wide,
    beside Gauss's law with his e = 7.84 µm (brownian.ring_shares), each count's bar its
    counting error √n."""
    e = RINGS_1916["root mean square"]
    edges = [j * e / 4 for j in range(10)]
    expected = [500 * p for p in brownian.ring_shares(2, edges, e / math.sqrt(2))]
    found = RINGS_1916["observed"]
    frame = Frame(70, 24, 520, 250, (0, 9 * e / 4), (0, 130))
    parts = [frame.axes(ticks(0, 18, 2, " µm"), ticks(0, 120, 20), "length of a displacement",
                        "displacements in the ring")]  # fmt: skip
    for j, n in enumerate(found):
        low, high = edges[j], edges[j + 1]
        parts.append(shade(frame, low + 0.05, high - 0.05, 0, n, "range", 0.25))
        middle = 0.5 * (low + high)
        parts.append(bar(frame, middle, n - math.sqrt(n), n + math.sqrt(n), "range", 1.4, 3.0))
        parts.append(dots(frame, [(middle, expected[j])], "truth", 3.4))
    chi, degrees, tail = brownian.shape_test(list(found) + [0], expected + [
        500 * brownian.ring_shares(2, [edges[-1], math.inf], e / math.sqrt(2))[0]], fitted=1)  # fmt: skip
    parts.append(legend(frame.x(9.5), frame.y(118), [
        ("range", "Perrin's count, ± √n"),
        ("truth", "Gauss's law, his e = 7.84 µm"),
    ]))  # fmt: skip
    parts.append(label(frame.x(9.5), frame.y(80), f"χ² = {chi:.2f} on {degrees} degrees, "
                       f"tail {tail:.2f}", ink="ink", size=10))  # fmt: skip
    return svg(640, 320, "Perrin's 500 displacements in rings, beside Gauss's law",
               "".join(parts))  # fmt: skip


def maxwell_viscosity():
    """Maxwell's twelve decrements (Phil. Trans. 1866, Table IV), each (L − L')/L', the
    observed against the calculated on the hypothesis of a viscosity free of the density,
    against the pressure; the band their scatter, ±1σ; the line a viscosity in proportion
    to the density would draw, leaving the frame by a factor of 50."""
    found = residuals()
    mean = math.fsum(found) / len(found)
    sigma = math.sqrt(math.fsum((r - mean) ** 2 for r in found) / (len(found) - 1))
    frame = Frame(80, 24, 520, 250, (0.3, 50), (-0.04, 0.06), xlog=True)
    parts = [frame.axes([(0.5, "0.5"), (1, "1"), (2, "2"), (5, "5"), (10, "10"), (20, "20")],
                        ticks(-0.04, 0.06, 0.02), "pressure, inches of mercury",
                        "(L − L′) / L′")]  # fmt: skip
    parts.append(shade(frame, 0.3, 50, -sigma, sigma, "range", 0.12))
    parts.append(line(frame, [(0.3, 0.0), (50, 0.0)], "truth", 1.4, "4 3"))
    parts.append(dots(frame, [(row[2], r) for row, r in zip(TABLE_IV, found)], "range", 3.4))
    low = math.fsum(row[2] for row in TABLE_IV[:3]) / 3
    rise = [(p, AIR_SHARE * (p / low - 1.0)) for p in (low, low * 1.02, low * 1.05, low * 1.07)]
    parts.append(line(frame, rise, AMBER, 2.0))
    parts.append(label(frame.x(0.62), frame.y(0.055),
                       "η ∝ density: +53.6 at 29 inches, off the frame", ink=AMBER, size=10))  # fmt: skip
    parts.append(legend(frame.x(3), frame.y(-0.022), [
        ("range", "Maxwell's twelve experiments, 1865"),
        ("truth", "kinetic theory: η free of the density"),
    ]))  # fmt: skip
    return svg(660, 320, "Maxwell's decrements against the pressure: one viscosity",
               "".join(parts))  # fmt: skip


def structure_factor():
    """S(0) = 1 / d(η Z)/dη against the packing, for Henderson's discs and Carnahan and
    Starling's spheres (fluctuations.structure_factor): the share of the binomial variance
    a part of a box keeps."""
    frame = Frame(70, 24, 520, 250, (0, 0.45), (0, 1.05))
    parts = [frame.axes(ticks(0, 0.4, 0.1), ticks(0, 1, 0.2), "packing η",
                        "S(0) = variance / N p (1 − p)")]  # fmt: skip
    etas = [k / 200.0 for k in range(0, 90)]
    parts.append(line(frame, [(e, fluctuations.structure_factor(2, e)) for e in etas], "range"))
    parts.append(line(frame, [(e, fluctuations.structure_factor(3, e)) for e in etas], GREEN))
    for axes, eta, ink in ((2, 0.02, "range"), (2, 0.15, "range"), (3, 0.05, GREEN)):
        value = fluctuations.structure_factor(axes, eta)
        parts.append(dots(frame, [(eta, value)], ink, 4.0))
        parts.append(label(frame.x(eta) + 7, frame.y(value) - 6, f"{value:.3f}", ink=ink,
                           size=10))  # fmt: skip
    parts.append(legend(frame.x(0.22), frame.y(0.9), [
        ("range", "discs, Henderson"),
        (GREEN, "spheres, Carnahan and Starling"),
    ]))  # fmt: skip
    return svg(640, 320, "How much a count wanders: the structure factor against the packing",
               "".join(parts))  # fmt: skip
