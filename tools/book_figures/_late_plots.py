"""Shared plain journal-style SVG chart helper for monograph chapters 30 and 32 through 45.

Draws crisp axes, ticks, curves, dots, legends, and annotations using `book_figures.ch0_marks`
from live pure-Python solver arrays. No gradients, glows, or bitmap images.
"""

from __future__ import annotations

import math
from typing import Sequence

from book_figures.ch0_marks import (
    SERIES,
    Frame,
    clipped,
    dots,
    key,
    line,
    segment,
    svg,
    text,
    ticks,
    title,
)


def _nice_step(span: float, count: int = 5) -> float:
    raw = max(span / max(count, 1), 1e-12)
    p = 10.0 ** math.floor(math.log10(raw))
    for m in (1.0, 2.0, 5.0, 10.0):
        if m * p >= raw:
            return m * p
    return 10.0 * p


def plot_curves(
    label: str,
    panel_title: str,
    xlabel: str,
    ylabel: str,
    curves: Sequence[tuple[str, Sequence[tuple[float, float]], str, str | None]],
    *,
    width: int = 640,
    height: int = 320,
    x_bounds: tuple[float, float] | None = None,
    y_bounds: tuple[float, float] | None = None,
    points_overlay: Sequence[tuple[str, Sequence[tuple[float, float]], str]] = (),
) -> str:
    """Render one or more `(name, [(x, y), ...], colour, dash)` curves as a book SVG figure."""
    all_pts = [pt for _, pts, _, _ in curves for pt in pts] + [pt for _, pts, _ in points_overlay for pt in pts]
    xs = [p[0] for p in all_pts if math.isfinite(p[0]) and math.isfinite(p[1])]
    ys = [p[1] for p in all_pts if math.isfinite(p[0]) and math.isfinite(p[1])]
    if not xs or not ys:
        xs, ys = [0.0, 1.0], [0.0, 1.0]
    x0, x1 = x_bounds if x_bounds is not None else (min(xs), max(xs))
    y0, y1 = y_bounds if y_bounds is not None else (min(ys), max(ys))
    if x1 <= x0:
        x1 = x0 + 1.0
    if y1 <= y0:
        pad = max(abs(y0) * 0.2, 1.0)
        y0, y1 = y0 - pad, y1 + pad
    else:
        if y_bounds is None:
            pad = 0.08 * (y1 - y0)
            y0, y1 = y0 - pad, y1 + pad

    left, top, right, bottom = 72, 42, 30, 46
    frame = Frame(left, top, width - left - right, height - top - bottom, (x0, x1), (y0, y1))
    f_right = frame.left + frame.width
    f_bottom = frame.top + frame.height
    t_size = min(11.5, max(8.5, (width - 28) / (0.64 * max(len(panel_title), 1))))
    parts = [title(14, 18, panel_title, size=round(t_size, 1))]

    # Grid and axes
    x_step = _nice_step(x1 - x0, 5)
    y_step = _nice_step(y1 - y0, 4)
    xt_start = math.ceil(x0 / x_step - 1e-9) * x_step
    yt_start = math.ceil(y0 / y_step - 1e-9) * y_step
    x_ticks = [
        t for t in (ticks(xt_start, x1, x_step) if xt_start <= x1 else [(x0, f"{x0:g}"), (x1, f"{x1:g}")])
        if x0 - 1e-9 * abs(x1 - x0) <= t[0] <= x1 + 1e-9 * abs(x1 - x0)
    ]
    y_ticks = [
        t for t in (ticks(yt_start, y1, y_step) if yt_start <= y1 else [(y0, f"{y0:g}"), (y1, f"{y1:g}")])
        if y0 - 1e-9 * abs(y1 - y0) <= t[0] <= y1 + 1e-9 * abs(y1 - y0)
    ]

    for xv, xlbl in x_ticks[:9]:
        px = frame.x(xv)
        parts.append(segment(px, frame.top, px, f_bottom, ink="grid", width=0.8))
        parts.append(segment(px, f_bottom, px, f_bottom + 4, ink="ink-3", width=1.0))
        parts.append(text(px, f_bottom + 16, xlbl, anchor="middle", ink="ink-2", size=10))
    for yv, ylbl in y_ticks[:8]:
        py = frame.y(yv)
        parts.append(segment(frame.left, py, f_right, py, ink="grid", width=0.8))
        parts.append(segment(frame.left - 4, py, frame.left, py, ink="ink-3", width=1.0))
        parts.append(text(frame.left - 8, py + 3.5, ylbl, anchor="end", ink="ink-2", size=10))

    # Box frame
    parts.append(segment(frame.left, f_bottom, f_right, f_bottom, ink="ink-2", width=1.2))
    parts.append(segment(frame.left, frame.top, frame.left, f_bottom, ink="ink-2", width=1.2))
    parts.append(segment(f_right, frame.top, f_right, f_bottom, ink="grid", width=0.9))
    parts.append(segment(frame.left, frame.top, f_right, frame.top, ink="grid", width=0.9))

    # Zero reference line if in bounds
    if y0 < 0.0 < y1:
        zy = frame.y(0.0)
        parts.append(segment(frame.left, zy, f_right, zy, ink="ink-3", width=0.9, dash="4 3"))

    inner = []
    for _name, pts, col, dash in curves:
        clean = [(x, y) for x, y in pts if math.isfinite(x) and math.isfinite(y)]
        if len(clean) >= 2:
            inner.append(line(frame, clean, ink=col, width=2.0, dash=dash))
    for _name, pts, col in points_overlay:
        clean = [(x, y) for x, y in pts if math.isfinite(x) and math.isfinite(y)]
        if clean:
            inner.append(dots(frame, clean, ink=col, radius=3.0))

    clip_id = "".join(ch if ch.isalnum() else "_" for ch in label)[:28]
    parts.append(clipped(frame, clip_id, "".join(inner)))

    # Axis labels
    parts.append(text(0.5 * (frame.left + f_right), height - 10, xlabel, anchor="middle", ink="ink", size=11))
    cy = 0.5 * (frame.top + f_bottom)
    parts.append(
        f'<g transform="rotate(-90 16 {cy:.1f})">'
        f'<text x="16" y="{cy:.1f}" text-anchor="middle" font-size="11" '
        f'style="fill:var(--ink, #1b1f24);">{ylabel}</text></g>'
    )

    # Legend
    legend_rows = []
    for name, _, col, dash in curves:
        if name:
            legend_rows.append((col, name, "dashed" if dash else "line"))
    for name, _, col in points_overlay:
        if name:
            legend_rows.append((col, name, "dot"))
    if legend_rows:
        parts.append(key(frame.left + 12, frame.top + 16, legend_rows[:4], size=10, step=15))

    return svg(width, height, label, "".join(parts))


__all__ = ["SERIES", "plot_curves"]
