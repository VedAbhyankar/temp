"""A figure's page: the SVG it accumulates, the space its marks take, and the label placer.

Every label goes through Canvas.label, which tries places around its anchor, nearest first, and
takes the first whose box overlaps no text, no registered mark and stays on the page. A label
moved off its first place gets a thin leader line to its anchor. Canvas.overlaps() lists any
text boxes that still overlap; the tests require it empty for every figure.
"""

import html
from pathlib import Path

from figures.lib import style
from figures.lib.geometry import Box, P

# The places tried around an anchor, in order: (dx, dy) on the page, y down. A caller may
# put its preferred directions first with `prefer`.
AROUND = ((1, 0), (1, -1), (0, -1), (-1, -1), (-1, 0), (-1, 1), (0, 1), (1, 1))
RADII = (1.0, 2.0, 3.5, 5.5, 8.0, 11.0, 15.0)  # in units of style.LABEL_GAP
EXTENT_MARGIN = 24.0  # page points of empty frame around the drawing


def text_box(at, words, size, anchor="start"):
    """The page Box a line of monospace text occupies, its baseline starting at `at`."""
    width = len(words) * size * style.CHAR_WIDTH
    left = at.x - {"start": 0.0, "middle": width / 2.0, "end": width}[anchor]
    top = at.y - size * style.ASCENT
    return Box(left, top, left + width, top + size * style.LINE_HEIGHT)


class Canvas:
    """One figure: width and height in pixels, a title for its aria label."""

    def __init__(self, width, height, title, margin=8.0):
        self.width, self.height, self.title = width, height, title
        self.page = Box(margin, margin, width - margin, height - margin)
        self.parts = []
        self.texts = []  # (Box, words) of every line of text drawn
        self.marks = []  # Boxes of shapes labels must avoid
        self.lines = []  # (P, P) segments labels must not cross
        self.unlabelled = []  # names of marks that the caption's key names, with no label here

    def name_mark(self, name, anchor=None, label=False, ink=style.INK, prefer=()):
        """Every mark is named: on the page beside `anchor` when `label`, else in the caption's
        key (Caption.key), which Canvas.write checks."""
        if not name:
            raise ValueError("every mark on a teaching figure is named (figures/README.md, rule 4)")
        if label:
            return self.label(anchor, name, ink=ink, size=style.SMALL, prefer=prefer)
        self.unlabelled.append(name)
        return None

    # --- what the marks register -------------------------------------------------------

    def add(self, svg):
        self.parts.append(svg)

    def avoid_box(self, box):
        self.marks.append(box)

    def avoid_segment(self, a, b):
        self.lines.append((a, b))

    def free(self, box, margin=2.0):
        """Whether a box is on the page and clear of text, marks and lines."""
        if not box.inside(self.page):
            return False
        if any(box.overlaps(other, margin) for other, _ in self.texts):
            return False
        if any(box.overlaps(other) for other in self.marks):
            return False
        grown = box.grown(margin)
        return not any(grown.crosses(a, b) for a, b in self.lines)

    # --- text --------------------------------------------------------------------------

    def text(self, at, words, size=style.TEXT, ink=style.INK, anchor="start", weight=None):
        """A line of text at a fixed place; registered so labels avoid it. Returns its Box.
        Units are typeset (style.typeset): "m/s^2" is drawn "m/s²"."""
        words = style.typeset(words)
        box = text_box(at, words, size, anchor)
        self.texts.append((box, words))
        bold = f' font-weight="{weight}"' if weight else ""
        self.add(
            f'<text x="{at.x:.1f}" y="{at.y:.1f}" font-size="{size}" text-anchor="{anchor}" '
            f'fill="{ink}"{bold}>{html.escape(words)}</text>'
        )
        return box

    def lines_of_text(self, at, lines, size=style.SMALL, ink=style.INK_2, anchor="start"):
        """Several lines at a fixed place, one under the other."""
        step = size * style.LINE_HEIGHT
        return [self.text(at + P(0, k * step), words, size, ink, anchor) for k, words in enumerate(lines)]

    def label(self, anchor, lines, ink=style.INK, size=style.TEXT, prefer=(), leader=True):
        """Lines of text placed near `anchor` where they overlap nothing; returns their Box.

        prefer: directions (dx, dy) tried first, e.g. along an arrow beyond its head."""
        lines = [lines] if isinstance(lines, str) else list(lines)
        lines = [style.typeset(w) for w in lines]
        width = max(len(w) for w in lines) * size * style.CHAR_WIDTH
        height = len(lines) * size * style.LINE_HEIGHT
        order = list(prefer) + [d for d in AROUND if d not in prefer]
        for radius in RADII:
            r = radius * style.LABEL_GAP
            for dx, dy in order:
                box = _placed(anchor, dx, dy, r, width, height)
                if not self.free(box):
                    continue
                drawn_leader = leader and radius > 2.0
                if drawn_leader and not self._leader_clear(anchor, box):
                    continue
                return self._draw_label(anchor, box, lines, ink, size, drawn_leader)
        raise ValueError(f"no free place for the label {lines[0]!r} near {anchor}")

    def _leader_clear(self, anchor, box):
        """Whether the leader from anchor to box crosses no text, no mark and no line."""
        start, end = _leader_ends(anchor, box)
        if any(other.crosses(start, end) for other, _ in self.texts):
            return False
        if any(other.crosses(start, end) for other in self.marks):
            return False
        return not any(_meet(start, end, a, b) for a, b in self.lines)

    def _draw_label(self, anchor, box, lines, ink, size, leader):
        if leader:
            start, end = _leader_ends(anchor, box)
            self.add(
                f'<line x1="{start.x:.1f}" y1="{start.y:.1f}" x2="{end.x:.1f}" y2="{end.y:.1f}" '
                f'stroke="{style.INK_3}" stroke-width="0.8"/>'
            )
        step = size * style.LINE_HEIGHT
        for k, words in enumerate(lines):
            self.text(P(box.left, box.top + size * style.ASCENT + k * step), words, size, ink)
        return box

    # --- output -------------------------------------------------------------------------

    def overlaps(self):
        """What the labels run into: pairs of text lines whose boxes overlap, and text lines that
        a mark's box or a line crosses. None in a figure that teaches; a text drawn after the
        mark it meets is found here, since the placer only checks what was drawn before it."""
        found = []
        for i, (a, wa) in enumerate(self.texts):
            for b, wb in self.texts[i + 1 :]:
                if a.overlaps(b):
                    found.append((wa, wb))
            found.extend((wa, "a mark") for mark in self.marks if a.overlaps(mark))
            found.extend((wa, "a line") for p, q in self.lines if a.grown(-0.5).crosses(p, q))
        return found

    def extent(self):
        """The Box the drawing takes: every text, mark and line, with EXTENT_MARGIN around.
        The page's own Box when nothing is drawn."""
        boxes = [box for box, _ in self.texts] + list(self.marks)
        boxes += [Box(p.x, p.y, q.x, q.y) for p, q in self.lines]
        if not boxes:
            return self.page
        left = min(b.left for b in boxes) - EXTENT_MARGIN
        top = min(b.top for b in boxes) - EXTENT_MARGIN
        right = max(b.right for b in boxes) + EXTENT_MARGIN
        bottom = max(b.bottom for b in boxes) + EXTENT_MARGIN
        return Box(left, top, right, bottom)

    def svg(self, extra="", caption=None):
        """The SVG: its viewBox is the drawing's extent, so the figure fills its frame."""
        desc = f"<desc>{html.escape(caption.text())}</desc>" if caption else ""
        view = self.extent()
        w, h = view.right - view.left, view.bottom - view.top
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{view.left:.1f} {view.top:.1f} '
            f'{w:.1f} {h:.1f}" width="{w:.0f}" height="{h:.0f}" role="img" '
            f'aria-label="{html.escape(self.title)}" font-family="{style.FONT}">'
            f"<title>{html.escape(self.title)}</title>{desc}"
            f'<rect x="{view.left:.1f}" y="{view.top:.1f}" width="{w:.1f}" height="{h:.1f}" '
            f'fill="{style.PAPER}"/>'
            f"{''.join(self.parts)}{extra}</svg>\n"
        )

    def write(self, path, caption, extra=""):
        """Write the SVG to `path` and the figure with its caption beside it (.html), refusing a
        figure whose labels overlap, or whose caption lacks what to look at or a mark's name."""
        clashes = self.overlaps()
        if clashes:
            raise ValueError(f"{self.title}: overlapping text {clashes}")
        caption.check(self)
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        drawing = self.svg(extra, caption)
        path.write_text(drawing, encoding="utf-8")
        path.with_suffix(".html").write_text(caption.figure_html(drawing), encoding="utf-8")
        return path


def _leader_ends(anchor, box):
    """A leader's two ends: from just off the anchor to the box's nearest point."""
    end = box.nearest(anchor)
    return anchor + style.LABEL_GAP * 0.5 * (end - anchor).unit(), end


def _orient(a, b, c):
    return (b.x - a.x) * (c.y - a.y) - (b.y - a.y) * (c.x - a.x)


def _meet(p1, p2, q1, q2):
    """Whether segments p1 p2 and q1 q2 cross at a point interior to both."""
    return _orient(q1, q2, p1) * _orient(q1, q2, p2) < 0.0 and _orient(p1, p2, q1) * _orient(p1, p2, q2) < 0.0


def _placed(anchor, dx, dy, r, width, height):
    """The label's box when it sits r pixels from the anchor in the direction (dx, dy)."""
    if dx > 0:
        left = anchor.x + r
    elif dx < 0:
        left = anchor.x - r - width
    else:
        left = anchor.x - width / 2.0
    if dy > 0:
        top = anchor.y + r
    elif dy < 0:
        top = anchor.y - r - height
    else:
        top = anchor.y - height / 2.0
    return Box(left, top, left + width, top + height)
