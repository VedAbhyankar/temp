"""The step's turn, drawn: the complex plane of time for an ellipse and a hyperbola (A5.32).

Each panel is the plane of n t, the real time line across it. The collision values, where
Kepler's equation has dt/dE = r = 0, are marked: for the ellipse e = 0.3 at 2 pi k +- i s,
s = eta - tanh eta, cosh eta = 1 / e; for the hyperbola e = 10 at i(+-c - 2 pi k), c = tan psi -
psi, cos psi = 1 / e. Filled marks lie on the branch the real motion continues to, hollow ones
on other branches; the hyperbola's slits from +-i c outward hold no point of the motion's branch.
The disc about the current time is the disc in which the motion's series in time converges,
of radius rho = sqrt(M^2 + s^2) (or c^2): a step must stay within half of it.

    python3 tools/figures_cli/turn_figure.py      writes docs/notes/tier_notes/figures/tier5_turn_radius.svg

Derivation: docs/notes/tier_notes/tier5.md, "The step's turn".
"""

import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "docs" / "notes" / "tier_notes" / "figures" / "tier5_turn_radius.svg"

INK, GREY, DISC, EDGE, MARK = "#1a1a1a", "#8a8a8a", "#dbe7f5", "#2f62b3", "#b0306a"
SIZE, PAD = 400, 30  # each panel's side and margin, in px


def ellipse_values(e, reach):
    """The ellipse's collision values (real, imaginary, on the branch) within `reach`."""
    eta = math.acosh(1.0 / e)
    s = eta - math.tanh(eta)
    found = []
    for k in range(-3, 4):
        for sign in (1.0, -1.0):
            if abs(2.0 * math.pi * k) <= reach:
                found.append((2.0 * math.pi * k, sign * s, True))
    return s, found


def hyperbola_values(e, reach):
    """The hyperbola's collision values (real, imaginary, on the branch) within `reach`: only
    k = 0 lies on the motion's branch."""
    psi = math.acos(1.0 / e)
    c = math.tan(psi) - psi
    found = []
    for k in range(-3, 4):
        for sign in (1.0, -1.0):
            y = sign * c - 2.0 * math.pi * k
            if abs(y) <= reach:
                found.append((0.0, y, k == 0))
    return c, found


def panel(x0, title, reach, values, now, rho, slit=None, notes=(), axis_note=None):
    """One panel's SVG elements: the plane of n t from -reach to reach on each axis; axis_note,
    (re, im, anchor), places the real axis's name clear of the disc."""
    scale = (SIZE - 2 * PAD) / (2.0 * reach)
    cx, cy = x0 + SIZE / 2.0, SIZE / 2.0 + 20

    def at(re, im):
        return cx + re * scale, cy - im * scale

    parts = [f'<text x="{x0 + PAD}" y="18" font-size="14" fill="{INK}">{title}</text>']
    left, _ = at(-reach, 0.0)
    right, _ = at(reach, 0.0)
    _, top = at(0.0, reach)
    _, bottom = at(0.0, -reach)
    sx, sy = at(now, 0.0)
    parts.append(f'<circle cx="{sx:.1f}" cy="{sy:.1f}" r="{rho * scale:.1f}" fill="{DISC}" '
                 f'stroke="{EDGE}" stroke-width="1.5"/>')  # fmt: skip
    parts.append(f'<line x1="{left:.1f}" y1="{cy:.1f}" x2="{right:.1f}" y2="{cy:.1f}" '
                 f'stroke="{INK}" stroke-width="1.5"/>')  # fmt: skip
    parts.append(f'<line x1="{cx:.1f}" y1="{top:.1f}" x2="{cx:.1f}" y2="{bottom:.1f}" '
                 f'stroke="{GREY}" stroke-width="0.8"/>')  # fmt: skip
    ax, ay, anchor = (
        (right - 4, cy + 36, "end") if axis_note is None else (*at(*axis_note[:2]), axis_note[2])
    )
    parts.append(f'<text x="{ax:.1f}" y="{ay:.1f}" font-size="12" fill="{INK}" '
                 f'text-anchor="{anchor}">real time, n t</text>')  # fmt: skip
    parts.append(
        f'<text x="{cx - 4:.1f}" y="{top + 10:.1f}" font-size="12" fill="{GREY}" text-anchor="end">'
        "imaginary</text>"
    )
    if slit is not None:
        for sign in (1.0, -1.0):
            _, y1 = at(0.0, sign * slit)
            _, y2 = at(0.0, sign * reach)
            parts.append(f'<line x1="{cx:.1f}" y1="{y1:.1f}" x2="{cx:.1f}" y2="{y2:.1f}" '
                         f'stroke="{MARK}" stroke-width="3" stroke-dasharray="5 3"/>')  # fmt: skip
    for re, im, on in values:
        px, py = at(re, im)
        fill = MARK if on else "white"
        stroke = MARK if on else GREY
        parts.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="4.5" fill="{fill}" '
                     f'stroke="{stroke}" stroke-width="1.5"/>')  # fmt: skip
    ex, ey = at(now + rho * math.cos(0.6), rho * math.sin(0.6))
    parts.append(f'<line x1="{sx:.1f}" y1="{sy:.1f}" x2="{ex:.1f}" y2="{ey:.1f}" '
                 f'stroke="{EDGE}" stroke-width="1.2"/>')  # fmt: skip
    parts.append(f'<circle cx="{sx:.1f}" cy="{sy:.1f}" r="3.5" fill="{EDGE}"/>')
    mx, my = at(now + 0.5 * rho * math.cos(0.6), 0.5 * rho * math.sin(0.6))
    parts.append(f'<text x="{mx + 4:.1f}" y="{my - 4:.1f}" font-size="13" fill="{EDGE}">ρ</text>')
    parts.append(f'<text x="{sx:.1f}" y="{sy + 16:.1f}" font-size="12" fill="{EDGE}" '
                 f'text-anchor="middle">now</text>')  # fmt: skip
    for re, im, text, anchor in notes:
        px, py = at(re, im)
        parts.append(f'<text x="{px:.1f}" y="{py:.1f}" font-size="12" fill="{INK}" '
                     f'text-anchor="{anchor}">{text}</text>')  # fmt: skip
    return parts


def figure():
    """The two panels as one SVG document."""
    s, ellipse = ellipse_values(0.3, 7.5)
    now_e = 1.5
    rho_e = math.hypot(now_e, s)
    c, hyperbola = hyperbola_values(10.0, 12.0)
    now_h = 3.0
    rho_h = math.hypot(now_h, c)
    parts = panel(0, f"ellipse e = 0.3: ρ = √(M² + s²) = {rho_e:.3f}", 7.5, ellipse, now_e, rho_e,
                  notes=[(-0.3, s + 0.3, f"i s, s = {s:.3f}", "end"),
                         (2.0 * math.pi, s + 0.5, "2π + i s", "middle"),
                         (-2.0 * math.pi, -s - 0.9, "−2π − i s", "middle")])  # fmt: skip
    parts += panel(SIZE, f"hyperbola e = 10: ρ = √(M² + c²) = {rho_h:.2f}", 12.0, hyperbola,
                   now_h, rho_h, slit=c,
                   notes=[(-0.8, c - 0.15, f"i c, c = {c:.3f}", "end"),
                          (0.6, c - 2.0 * math.pi - 0.3, "i(c − 2π)", "start"),
                          (-0.8, -c - 0.3, "−i c", "end"),
                          (0.6, c + 2.6, "slit to +i∞", "start")],
                   axis_note=(-11.7, 0.35, "start"))  # fmt: skip
    legend_y = SIZE + 40
    parts.append(f'<circle cx="{PAD}" cy="{legend_y - 4}" r="4.5" fill="{MARK}"/>')
    parts.append(
        f'<text x="{PAD + 10}" y="{legend_y}" font-size="12" fill="{INK}">collision on '
        "the motion's branch</text>"
    )
    parts.append(f'<circle cx="{PAD + 250}" cy="{legend_y - 4}" r="4.5" fill="white" '
                 f'stroke="{GREY}" stroke-width="1.5"/>')  # fmt: skip
    parts.append(
        f'<text x="{PAD + 260}" y="{legend_y}" font-size="12" fill="{INK}">collision on '
        "another branch</text>"
    )
    parts.append(f'<rect x="{PAD + 480}" y="{legend_y - 10}" width="14" height="10" '
                 f'fill="{DISC}" stroke="{EDGE}"/>')  # fmt: skip
    parts.append(
        f'<text x="{PAD + 500}" y="{legend_y}" font-size="12" fill="{INK}">disc where '
        "the series in time converges</text>"
    )
    slit_y, now_y = legend_y + 22, legend_y + 22
    parts.append(f'<line x1="{PAD - 6}" y1="{slit_y - 4}" x2="{PAD + 6}" y2="{slit_y - 4}" '
                 f'stroke="{MARK}" stroke-width="3" stroke-dasharray="5 3"/>')  # fmt: skip
    parts.append(
        f'<text x="{PAD + 10}" y="{slit_y}" font-size="12" fill="{INK}">slit: a path across '
        "it leaves the motion's branch</text>"
    )
    parts.append(f'<circle cx="{PAD + 480}" cy="{now_y - 4}" r="3.5" fill="{EDGE}"/>')
    parts.append(
        f'<text x="{PAD + 490}" y="{now_y}" font-size="12" fill="{INK}">now: the current time, '
        "the disc's centre</text>"
    )
    width, height = 2 * SIZE, SIZE + 78
    body = "\n  ".join(parts)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
            f'viewBox="0 0 {width} {height}" font-family="sans-serif">\n'
            f'  <rect width="{width}" height="{height}" fill="white"/>\n  {body}\n</svg>\n')  # fmt: skip


def main():
    """Write the figure."""
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(figure())
    print(OUT.relative_to(ROOT))


if __name__ == "__main__":
    main()
