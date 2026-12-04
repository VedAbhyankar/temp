"""Terse tool output: aligned key-value lines, aligned columns and short numbers.

keys(pairs)            one line a pair, the values aligned:      "theory     newtonian"
columns(header, rows)  one line a row, each column aligned; the header is the first line
num(x)                 a float in 2 significant digits, the exponent without its padding: 6.6e-8, 0.31, 2.0e+3

Standard library only.
"""

from __future__ import annotations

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
