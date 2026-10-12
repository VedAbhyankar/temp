"""Figures that move: an SVG animation of a mark along sampled page points, and a frame sequence.

The samples are equally spaced in the run's time, so the animation's pace on the page is the
body's pace in the run, scaled by one stated factor.
"""

from pathlib import Path

from figures.lib import style


def moving_dot(points, seconds, ink=style.INK, radius=5.0):
    """An SVG circle that moves through page `points` in `seconds`, looping, linear between
    samples taken at equal times; returned as text for Canvas.svg(extra=...)."""
    xs = ";".join(f"{p.x:.1f}" for p in points)
    ys = ";".join(f"{p.y:.1f}" for p in points)
    start = points[0]
    return (
        f'<circle cx="{start.x:.1f}" cy="{start.y:.1f}" r="{radius}" fill="{ink}" '
        f'stroke="{style.PAPER}" stroke-width="1.2">'
        f'<animate attributeName="cx" values="{xs}" dur="{seconds:g}s" repeatCount="indefinite"/>'
        f'<animate attributeName="cy" values="{ys}" dur="{seconds:g}s" repeatCount="indefinite"/>'
        f"</circle>"
    )


def frames(draw, count, directory, stem, caption):
    """A frame sequence: draw(k) returns frame k's Canvas; each is written as stem_000k.svg
    under the sequence's one caption."""
    directory = Path(directory)
    return [draw(k).write(directory / f"{stem}_{k:04d}.svg", caption) for k in range(count)]
