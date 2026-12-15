"""Mathematics in a film's captions and labels, set as mathematics: a caption's text between dollar signs,
"$tau = int sqrt(1 - v^2/c^2) dt$", is laid out with an integral sign, a radical whose bar covers its radicand, a
stacked fraction and raised exponents, in STIX Two (the face of the STIX fonts for mathematics), letters in italic.

What a formula reads:
- a Greek name (tau, gamma, beta, Delta ...) is its letter; `int` is the integral sign; `-` the minus sign, `*` a dot;
- `sqrt(...)` or `√(...)` is a radical over what the brackets hold;
- `x^2`, `x^{n+1}`, `x_0`, `x_{ab}` raise or lower; `²` and the other Unicode scripts are kept as glyphs;
- `a/b` written tight (no space on either side) stacks the atom before over the atom after; written with spaces,
  `a / b`, it is a slash;
- a lone Latin letter is italic; `d` before a letter (dt, dx) is upright; a longer word (sin, exp) is upright.

Nothing here computes: the formula is shown as written. layout() gives boxes; draw_line() paints a caption's line.
"""

from PySide6.QtCore import QPointF
from PySide6.QtGui import QFont, QFontMetricsF, QPen

MATH_FACE = "STIX Two Math"
TEXT_FACE = "STIX Two Text"
GREEK = {"alpha": "α", "beta": "β", "gamma": "γ", "delta": "δ", "epsilon": "ε", "theta": "θ", "lambda": "λ", "mu": "μ",
         "nu": "ν", "pi": "π", "rho": "ρ", "sigma": "σ", "tau": "τ", "phi": "φ", "omega": "ω", "Delta": "Δ",
         "Gamma": "Γ", "Omega": "Ω", "Phi": "Φ", "int": "∫", "approx": "≈", "inf": "∞", "times": "×", "to": "→",
         "le": "≤", "ge": "≥", "ne": "≠", "pm": "±", "cdot": "·"}
OPERATORS = set("=+−·×≈≤≥≠→<>±")


class Box:
    """A laid-out piece: width, ascent and descent in pixels, and a painter of it at (x, baseline)."""

    def __init__(self, width, ascent, descent, paint):
        self.width, self.ascent, self.descent, self.paint = width, ascent, descent, paint


def _font(size, italic=False, face=TEXT_FACE):
    font = QFont(face)
    font.setPixelSize(max(1, round(size)))
    font.setItalic(italic)
    return font


def _glyphs(text, size, italic=False, face=TEXT_FACE, scale=1.0):
    font = _font(size * scale, italic, face)
    m = QFontMetricsF(font)
    width = m.horizontalAdvance(text) + (0.06 * size if italic else 0.0)

    def paint(painter, x, y):
        painter.setFont(font)
        painter.drawText(QPointF(x, y), text)

    return Box(width, m.ascent() * 0.8, m.descent() * 0.6, paint)


def _row(boxes, gap=0.0):
    width = sum(b.width for b in boxes) + gap * max(0, len(boxes) - 1)
    ascent = max([b.ascent for b in boxes] + [0.0])
    descent = max([b.descent for b in boxes] + [0.0])

    def paint(painter, x, y):
        for b in boxes:
            b.paint(painter, x, y)
            x += b.width + gap

    return Box(width, ascent, descent, paint)


def _tokens(text):
    """Words, numbers, single symbols and the markers ^ _ ( ) { } /, each with whether a space came before it."""
    out, i, space = [], 0, False
    while i < len(text):
        c = text[i]
        if c.isspace():
            space, i = True, i + 1
            continue
        j = i + 1
        if c.isalpha() and c.isascii():
            while j < len(text) and text[j].isalpha() and text[j].isascii():
                j += 1
        elif c.isdigit() or c == ".":
            while j < len(text) and (text[j].isdigit() or text[j] == "."):
                j += 1
        out.append((text[i:j], space))
        space, i = False, j
    return out


def _parse(tokens, k, stop=None):
    """A sequence of nodes up to the closing `stop` token: ("sym", text, space before), ("script", base, up, down),
    ("frac", top, bottom), ("sqrt", seq), ("group", seq, open, close)."""
    nodes = []
    while k < len(tokens):
        text, space = tokens[k]
        if text == stop:
            return nodes, k + 1
        if text in ("^", "_") and nodes:
            k += 1
            if k < len(tokens) and tokens[k][0] == "{":
                inner, k = _parse(tokens, k + 1, "}")
            elif k < len(tokens):
                inner, k = [("sym", tokens[k][0], False)], k + 1
            else:
                inner = []
            base = nodes.pop()
            if base[0] != "script":
                base = ("script", base, None, None)
            base = ("script", base[1], inner if text == "^" else base[2], inner if text == "_" else base[3])
            nodes.append(base)
            continue
        if text in ("sqrt", "√") and k + 1 < len(tokens) and tokens[k + 1][0] == "(":
            inner, k = _parse(tokens, k + 2, ")")
            nodes.append(("sqrt", inner, space))
            continue
        if text in ("(", "{"):
            inner, k = _parse(tokens, k + 1, ")" if text == "(" else "}")
            nodes.append(("group", inner, "(" if text == "(" else "", ")" if text == "(" else "", space))
            continue
        nodes.append(("sym", text, space))
        k += 1
    return nodes, k


def _fractions(nodes):
    """A tight slash, no space on either side, stacks the node before over the node after."""
    out = []
    k = 0
    while k < len(nodes):
        node = nodes[k]
        if (node[0] == "sym" and node[1] == "/" and not node[2] and out and k + 1 < len(nodes)
                and not _space(nodes[k + 1])):
            top = out.pop()
            out.append(("frac", [_strip(top)], [_strip(nodes[k + 1])], _space(top)))
            k += 2
            continue
        out.append(node)
        k += 1
    return out


def _space(node):
    return node[-1] if node[0] in ("sym", "frac", "sqrt", "group") else _space(node[1])


def _strip(node):
    """A group's brackets are dropped where a fraction bar shows the grouping."""
    if node[0] == "group" and node[2] == "(":
        return ("group", node[1], "", "", node[4])
    return node


def _symbol(text):
    text = GREEK.get(text, text)
    return {"-": "−", "*": "·"}.get(text, text)


def _seq_box(nodes, size):
    nodes = _fractions(nodes)
    boxes = []
    for n, node in enumerate(nodes):
        box = _node_box(node, size)
        if n and _space(node):
            boxes.append(Box(0.22 * size, 0.0, 0.0, lambda p, x, y: None))
        sym = node[0] == "sym" and _symbol(node[1]) in OPERATORS
        if sym and n:
            boxes.append(Box(0.18 * size, 0.0, 0.0, lambda p, x, y: None))
        boxes.append(box)
        if sym:
            boxes.append(Box(0.18 * size, 0.0, 0.0, lambda p, x, y: None))
    return _row(boxes)


def _node_box(node, size):
    kind = node[0]
    if kind == "sym":
        text = node[1]
        if text in GREEK or not text.isascii():
            symbol = _symbol(text)
            if symbol == "∫":
                return _glyphs(symbol, size, face=MATH_FACE, scale=1.35)
            return _glyphs(symbol, size, italic=symbol in "αβγδεθλμνπρστφω", face=TEXT_FACE)
        if text.isalpha():
            if len(text) == 1:
                return _glyphs(text, size, italic=True)
            if len(text) == 2 and text[0] == "d":
                return _row([_glyphs("d", size), _glyphs(text[1], size, italic=True)])
            return _glyphs(text, size)
        return _glyphs(_symbol(text), size)
    if kind == "group":
        inner = _seq_box(node[1], size)
        if not node[2]:
            return inner
        open_, close = _glyphs(node[2], size), _glyphs(node[3], size)
        return _row([open_, inner, close])
    if kind == "script":
        base = _node_box(node[1], size)
        up = _seq_box(node[2], 0.68 * size) if node[2] else None
        down = _seq_box(node[3], 0.68 * size) if node[3] else None
        width = base.width + max(up.width if up else 0.0, down.width if down else 0.0) + 0.04 * size
        ascent = max(base.ascent, (0.42 * size + up.ascent) if up else 0.0)
        descent = max(base.descent, (0.2 * size + down.descent) if down else 0.0)

        def paint(painter, x, y):
            base.paint(painter, x, y)
            if up:
                up.paint(painter, x + base.width + 0.03 * size, y - 0.42 * size)
            if down:
                down.paint(painter, x + base.width + 0.01 * size, y + 0.2 * size)

        return Box(width, ascent, descent, paint)
    if kind == "frac":
        small = 0.78 * size
        top, bottom = _seq_box(node[1], small), _seq_box(node[2], small)
        width = max(top.width, bottom.width) + 0.24 * size
        axis = 0.28 * size  # the bar's height above the baseline

        def paint(painter, x, y):
            top.paint(painter, x + (width - top.width) / 2, y - axis - 0.12 * size - top.descent)
            bottom.paint(painter, x + (width - bottom.width) / 2, y - axis + 0.12 * size + bottom.ascent)
            pen = painter.pen()
            painter.setPen(QPen(pen.color(), max(1.0, 0.055 * size)))
            painter.drawLine(QPointF(x + 0.06 * size, y - axis), QPointF(x + width - 0.06 * size, y - axis))
            painter.setPen(pen)

        return Box(width, axis + 0.12 * size + top.descent + top.ascent, bottom.ascent + bottom.descent + 0.12 * size - axis,
                   paint)  # fmt: skip
    if kind == "sqrt":
        inner = _seq_box(node[1], size)
        lead = 0.62 * size
        ascent, descent = inner.ascent + 0.16 * size, max(inner.descent, 0.12 * size) + 0.04 * size
        width = lead + inner.width + 0.1 * size

        def paint(painter, x, y):
            pen = painter.pen()
            painter.setPen(QPen(pen.color(), max(1.0, 0.06 * size)))
            top = y - ascent
            pts = [QPointF(x + 0.02 * size, y - 0.30 * size), QPointF(x + 0.16 * size, y - 0.38 * size),
                   QPointF(x + 0.34 * size, y + descent - 0.04 * size), QPointF(x + lead - 0.06 * size, top),
                   QPointF(x + width, top)]  # fmt: skip
            for a, b in zip(pts, pts[1:]):
                painter.drawLine(a, b)
            painter.setPen(pen)
            inner.paint(painter, x + lead, y)

        return Box(width, ascent + 0.06 * size, descent, paint)
    return _glyphs("?", size)


def formula(text, size):
    """The box of one formula, the text between a pair of dollar signs."""
    nodes, _ = _parse(_tokens(text), 0)
    return _seq_box(nodes, size)


def pieces(text, size, font):
    """A caption's text as boxes, one a word of prose (in `font`) or a whole formula; a box marked `glued` follows
    the one before with no space (the comma after a formula)."""
    out = []
    m = QFontMetricsF(font)
    for n, part in enumerate(text.split("$")):
        if n % 2:
            if part.strip():
                out.append(formula(part, size * 1.08))
            continue
        for k, word in enumerate(part.split(" ")):
            if not word:
                continue

            def paint(painter, x, y, word=word):
                painter.setFont(font)
                painter.drawText(QPointF(x, y), word)

            box = Box(m.horizontalAdvance(word), m.ascent(), m.descent(), paint)
            box.glued = k == 0 and n > 0
            out.append(box)
    return out, m.horizontalAdvance(" ")


def lines(text, size, font, width):
    """The caption broken into lines no wider than `width`: [(boxes, line width)]."""
    boxes, space = pieces(text, size, font)
    found, row, used = [], [], 0.0
    for b in boxes:
        gap = 0.0 if getattr(b, "glued", False) else space
        extra = b.width + (gap if row else 0.0)
        if row and used + extra > width and not getattr(b, "glued", False):
            found.append((row, used))
            row, used = [], 0.0
            extra = b.width
        b.gap = gap if row else 0.0
        row.append(b)
        used += extra
    if row:
        found.append((row, used))
    return found, space


def draw_centred(painter, text, size, font, rect, colour, shadow=None):
    """The caption in `rect` (a QRectF), each line centred, formulas set as mathematics."""
    rows, space = lines(text, size, font, rect.width())
    height = 1.45 * size
    y = rect.center().y() - height * (len(rows) - 1) / 2 + 0.35 * size
    for row, used in rows:
        x = rect.center().x() - used / 2
        for b in row:
            x += b.gap
            if shadow is not None:
                painter.setPen(shadow)
                b.paint(painter, x, y + 2)
            painter.setPen(colour)
            b.paint(painter, x, y)
            x += b.width
        y += height

