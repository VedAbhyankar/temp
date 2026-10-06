"""Appendix A's figures, drawn from the engine's arithmetic as the book is built.

Derivations: docs/book/src/appendix-a-the-engines-arithmetic.md.
"""

from fractions import Fraction

from engine.tier0_kinematics_scalar.quantity import SECOND, decimal

from book_figures._draw import Frame, dots, label, legend, line, number, superscript, svg


def _tenths(most=10000):
    """[(n, the sum's radius, its true error)] for the decimal 0.1 s added n times by the
    engine: the radius the engine gives the sum, and the distance from the float it holds
    to n/10 s, worked in exact fractions."""
    step = decimal("0.1", SECOND)
    total = 0.0 * SECOND
    rows = []
    marks = sorted({round(10 ** (k / 8)) for k in range(0, 33)})
    for n in range(1, most + 1):
        total = total + step
        if n in marks:
            error = abs(Fraction(total.value) - Fraction(n, 10))
            rows.append((n, total.radius, float(error)))
    return rows


def tenths_summed():
    """The decimal 0.1 s, whose range holds a tenth of a second exactly, added to itself
    up to 10 000 times by the engine. Left: the radius the engine gives the sum (blue
    line) and the true error of the float it holds (pink dots), on logarithmic axes.
    Right: the true error over the radius: always below 1, so the range holds the exact
    sum, and above 0.3 from the tenth sum on, so the range is never loose by more than
    a few times."""
    rows = _tenths()
    left = Frame(70, 24, 270, 240, (1, 1e4), (1e-18, 1e-9), xlog=True, ylog=True)
    xticks = [(10.0**k, f"10{superscript(k)}") for k in range(0, 5)]
    yticks = [(10.0**k, f"10{superscript(k)} s") for k in range(-18, -8, 3)]
    parts = [left.axes(xticks, yticks, "terms added, n", "size, s")]
    parts.append(line(left, [(n, r) for n, r, _ in rows], "range", 2.0))
    shown = [(n, e) for n, _, e in rows if e > 0]
    parts.append(dots(left, shown, "truth", 2.8))
    parts.append(legend(left.x(1.4), left.y(2e-10), [("range", "the engine's radius"),
                                                    ("truth", "the true error")], 16))  # fmt: skip

    right = Frame(430, 24, 250, 240, (1, 1e4), (0, 1.1), xlog=True)
    parts.append(right.axes(xticks, [(v, f"{v:g}") for v in (0, 0.25, 0.5, 0.75, 1.0)],
                            "terms added, n", "true error ÷ radius"))  # fmt: skip
    parts.append(line(right, [(1, 1.0), (1e4, 1.0)], "ink-3", 1.0, "5 4"))
    ratios = [(n, e / r) for n, r, e in rows if r > 0]
    parts.append(line(right, ratios, "ink-2", 1.0))
    parts.append(dots(right, ratios, "truth", 2.8))
    worst = max(ratio for _, ratio in ratios)
    parts.append(label(right.x(1.3), right.y(1.0) - 6, f"1: the range's edge; the largest ratio {number(worst, 3)}",
                       ink="ink-2", size=10))  # fmt: skip
    return svg(700, 310, "The radius of a sum of tenths beside its true error", "".join(parts))
