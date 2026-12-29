"""Terse tool output: aligned key-value lines, aligned columns and short numbers.

keys(pairs)            one line a pair, the values aligned:      "theory     newtonian"
columns(header, rows)  one line a row, each column aligned; the header is the first line
num(x)                 a float in 2 significant digits, the exponent without its padding: 6.6e-8, 0.31, 2.0e+3
span(low, value, high) a range's value and ends to the place of the radius's leading figure: 2.0185, 2.0180, 2.0190

Standard library only.
"""

from __future__ import annotations

import math
import re

GAP = "  "
_EXPONENT = re.compile(r"e([+-])0*(\d)")


def num(x, digits: int = 2) -> str:
    """x in `digits` significant digits; an exponent written without leading zeros (1.7e-07 -> 1.7e-7)."""
    if x is None:
        return "-"
    if isinstance(x, int):
        return str(x)
    text = f"{x:.{digits}g}"
    return _EXPONENT.sub(lambda m: f"e{'' if m.group(1) == '+' else '-'}{m.group(2)}", text)


def keys(pairs) -> list:
    """Each (key, value) as one line, the values aligned after the widest key."""
    pairs = [(str(k), str(v)) for k, v in pairs]
    width = max((len(k) for k, _ in pairs), default=0)
    return [f"{k:<{width}}{GAP}{v}".rstrip() for k, v in pairs]


def columns(header, rows) -> list:
    """The header and the rows as lines, each column as wide as its widest cell. A header of None prints no header."""
    rows = [[str(c) for c in row] for row in rows]
    table = ([list(map(str, header))] if header else []) + rows
    if not table:
        return []
    count = max(len(r) for r in table)
    widths = [max(len(r[i]) if i < len(r) else 0 for r in table) for i in range(count)]
    return [GAP.join(f"{c:<{widths[i]}}" for i, c in enumerate(r)).rstrip() for r in table]


def shortest(low: float, value: float, high: float) -> str:
    """The shortest decimal in the middle half of [low, high], the value's own digits first: a range is told by its
    radius, so its value needs no more figures than it takes to land inside it."""
    near_low, near_high = value - (value - low) / 2, value + (high - value) / 2  # the middle half: the value stays central
    for digits in range(1, 18):
        text = f"{value:.{digits}g}"
        if near_low <= float(text) <= near_high:
            return _EXPONENT.sub(lambda m: f"e{'' if m.group(1) == '+' else '-'}{m.group(2)}", text)
    return repr(value)


def span(low: float, value: float, high: float) -> tuple:
    """(value, low, high) as text, each to the place of the leading figure of the radius (high - low) / 2.

    The rule is the one viz/chrome/formatting.py uses: a figure is written only where the range reaches it. At that place
    the two ends differ by two units of the last figure or more, so they are told apart. A range of no width prints
    each number in full (repr)."""
    radius = (high - low) / 2
    if not radius > 0 or not math.isfinite(radius):
        return repr(value), repr(low), repr(high)
    place = math.floor(math.log10(radius))

    def text(x):
        if x == 0:
            return f"{0:.{max(-place, 0)}f}"
        digits = max(math.floor(math.log10(abs(x))) - place + 1, 1)
        return _EXPONENT.sub(lambda m: f"e{'' if m.group(1) == '+' else '-'}{m.group(2)}", f"{x:#.{digits}g}").rstrip(".")

    return text(value), text(low), text(high)


class Header(str):
    """Header line of a rendered table, recognized by markdown renderers."""


def labelled_columns(header, rows) -> list:
    """`columns` with empty cells rendered as '-' and an empty list when `rows` is empty."""
    if not rows:
        return []
    lines = columns(header, [["-" if str(c) == "" else c for c in row] for row in rows])
    return [Header(lines[0])] + lines[1:]
