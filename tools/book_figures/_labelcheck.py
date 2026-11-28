"""A check on a drawing's words: the boxes the text marks of an SVG take, and which of them overlap
each other or leave the view box. The width of a word is 0.64 of its size per character (the book's
monospace face, measured in a browser), its height from 0.8 of the size above the baseline to 0.25
below. Text inside a rotated group is skipped (its box is not the unrotated one)."""

import html
import re


def boxes(svg):
    """(x0, y0, x1, y1, words) for each text mark of the SVG text, outside rotated groups."""
    plain = re.sub(r"<g transform=\"rotate[^>]*>.*?</g>", "", svg, flags=re.S)
    out = []
    for m in re.finditer(r"<text ([^>]*)>(.*?)</text>", plain):
        attrs = m.group(1)
        x = float(re.search(r' ?x="([-\d.]+)"', attrs).group(1))
        y = float(re.search(r' y="([-\d.]+)"', attrs).group(1))
        anchor = re.search(r'text-anchor="(\w+)"', attrs).group(1)
        size = re.search(r'font-size="([\d.]+)"', attrs)
        size = float(size.group(1)) if size else 11.0
        words = html.unescape(re.sub("<[^>]+>", "", m.group(2)))
        width = 0.64 * size * len(words)
        left = x if anchor == "start" else x - width / 2 if anchor == "middle" else x - width
        out.append((left, y - 0.8 * size, left + width, y + 0.25 * size, words))
    return out


def problems(svg):
    """Messages for each pair of overlapping words and each word beyond the view box (empty if none)."""
    view = [float(v) for v in re.search(r'viewBox="([^"]+)"', svg).group(1).split()]
    found = []
    marks = boxes(svg)
    for i, a in enumerate(marks):
        if a[0] < view[0] - 0.5 or a[2] > view[2] + 0.5 or a[1] < -0.5 or a[3] > view[3] + 0.5:
            found.append(f"{a[4]!r} leaves the view box")
        for b in marks[i + 1 :]:
            if a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]:
                found.append(f"{a[4]!r} overlaps {b[4]!r}")
    return found
