"""Write docs/lab/assets/cylinder_drag.svg from the recorded sweep docs/lab/assets/cylinder_sweep.json (tier 13a.5).

    python tools/figures_cli/cylinder_figure.py

The sweep's runs are recorded in the JSON (each with its grid, blockage, Re, the two plane pairs' C_D, the last step's
CG iterations and residual, and the divergence). The figure plots C_D against Re for each grid and blockage, with
Lamb's unbounded formula (physics/continuum/cylinder.py) drawn as a reference curve and labelled as one.
"""

import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from physics.continuum import cylinder  # noqa: E402

DATA = ROOT / "docs" / "lab" / "assets" / "cylinder_sweep.json"
OUT = ROOT / "docs" / "lab" / "assets" / "cylinder_drag.svg"
W, H, PAD = 640, 420, 60
RE_MIN, RE_MAX = 0.4, 5.5
CD_MIN, CD_MAX = 5.0, 150.0
SERIES = {  # (points per diameter, blockage): colour, label
    (4.0, 0.25): ("#1b5e9a", "4 places per diameter, D/H 1/4"),
    (4.0, 0.125): ("#2e7d32", "4 places per diameter, D/H 1/8"),
    (4.0, 0.0625): ("#8e24aa", "4 places per diameter, D/H 1/16"),
    (8.0, 0.25): ("#c62828", "8 places per diameter, D/H 1/4"),
}


def x_of(re):
    return PAD + (re - RE_MIN) / (RE_MAX - RE_MIN) * (W - 2 * PAD)


def y_of(cd):
    lo, hi = math.log10(CD_MIN), math.log10(CD_MAX)
    return H - PAD - (math.log10(cd) - lo) / (hi - lo) * (H - 2 * PAD)


def main():
    records = json.loads(DATA.read_text(encoding="utf-8"))
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img">',
           f'<rect width="{W}" height="{H}" fill="#ffffff"/>',
           f'<text x="{W / 2}" y="24" text-anchor="middle" font-family="sans-serif" font-size="15" fill="#111">'
           "Drag coefficient of a cylinder against Re (log scale)</text>"]
    for cd in (5, 10, 20, 50, 100):
        out.append(f'<line x1="{PAD}" x2="{W - PAD}" y1="{y_of(cd):.1f}" y2="{y_of(cd):.1f}" stroke="#ddd"/>'
                   f'<text x="{PAD - 8}" y="{y_of(cd) + 4:.1f}" text-anchor="end" font-family="sans-serif" font-size="11" fill="#111">{cd}</text>')
    for re in (0.5, 1, 2, 5):
        out.append(f'<text x="{x_of(re):.1f}" y="{H - PAD + 16}" text-anchor="middle" font-family="sans-serif" font-size="11" fill="#111">{re:g}</text>')
    out.append(f'<text x="{W / 2}" y="{H - 12}" text-anchor="middle" font-family="sans-serif" font-size="12" fill="#111">Re = U D / nu</text>')
    samples = [RE_MIN + k * (RE_MAX - RE_MIN) / 80 for k in range(81)]
    lamb = [(re, cylinder.lamb_coefficient(re)) for re in samples if re < cylinder.lamb_limit()]
    path = " ".join(f"{'M' if k == 0 else 'L'}{x_of(re):.1f},{y_of(cd):.1f}" for k, (re, cd) in enumerate(lamb))
    out.append(f'<path d="{path}" fill="none" stroke="#111" stroke-dasharray="6 4" stroke-width="1.5"/>')
    out.append(f'<text x="{x_of(3.2):.1f}" y="{y_of(10.5):.1f}" font-family="sans-serif" font-size="11" fill="#111">'
               "Lamb's unbounded formula, for reference only</text>")
    for key, (colour, label) in SERIES.items():
        pts = sorted((r["re"], r["cd"]) for r in records if (r["nd"], r["blockage"]) == key)
        if not pts:
            continue
        line = " ".join(f"{x_of(re):.1f},{y_of(cd):.1f}" for re, cd in pts)
        out.append(f'<polyline points="{line}" fill="none" stroke="{colour}" stroke-width="2"/>')
        for re, cd in pts:
            out.append(f'<circle cx="{x_of(re):.1f}" cy="{y_of(cd):.1f}" r="3.5" fill="{colour}"/>')
    for k, (colour, label) in enumerate(SERIES.values()):
        out.append(f'<text x="{PAD + 10}" y="{PAD + 14 + 16 * k}" font-family="sans-serif" font-size="11" fill="{colour}">{label}</text>')
    out.append("</svg>")
    OUT.write_text("\n".join(out) + "\n", encoding="utf-8")
    print("wrote", OUT)


if __name__ == "__main__":
    main()
