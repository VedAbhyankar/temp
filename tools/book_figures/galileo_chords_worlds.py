"""Write Galileo's chord worlds (worlds/book/GALILEO_CHORDS_TWO_*, GALILEO_CHORDS_FOUR_*): a bead from rest at 90
degrees on a vertical circle of radius 1 m, down n equal chords inscribed in the quarter arc, each chord a world started
from the one before at its corner (docs/language/specification.md, rule 6.4.6), the last with the closed form beside
the run. Two New Sciences, Third Day, Theorem XXII and its scholium.

    python tools/book_figures/galileo_chords_worlds.py 2 GALILEO_CHORDS_TWO worlds/book
    python tools/book_figures/galileo_chords_worlds.py 4 GALILEO_CHORDS_FOUR worlds/book
"""

import math
import sys

R = 1.0
def P(deg):
    t = math.radians(deg)
    return (-R*math.sin(t), R - R*math.cos(t))
def world(name, n, k, angles, first):
    a, b = angles[k], angles[k+1]
    (x0, y0), (x1, y1) = P(a), P(b)
    L = math.hypot(x1-x0, y1-y0)
    ux, uy = (x1-x0)/L, (y1-y0)/L
    before = sum(math.hypot(P(angles[j+1])[0]-P(angles[j])[0], P(angles[j+1])[1]-P(angles[j])[1]) for j in range(k))
    last = k == n - 1
    lines = []
    title = f"Galileo's chords, {n} chords from 90 degrees: chord {k+1} of {n}, from {a:g} to {b:g} degrees"
    lines.append(f'scene "{title}"')
    desc = (f"Two New Sciences, Third Day, Theorem XXII and its scholium: a body that descends from a point of a vertical circle to its lowest point "
            f"by two chords through a point of the arc arrives sooner than by the one chord, and the more chords, the sooner. Here a bead slides without "
            f"friction from rest at 90 degrees on a circle of radius 1 m (lowest point at the origin) along {n} equal chords inscribed in the quarter arc, "
            f"in the Earth's pull computed from the planet's mass at its place. Each chord is a world; each world after the first starts from the one before "
            f"at its watch corner (rule 6.4.6), which hands on the distance travelled along the chords and its rate, so the bead keeps its speed at each corner "
            f"as Galileo assumes. A free body, Clock, moving 1 m in each second on its own line, is handed on with it and keeps the time across the hand-overs.")
    lines.append(f'  description "{desc}"')
    lines.append('  no_evidence "the turn at each corner loses no speed (Galileo\'s assumption; a real bead on a bent wire loses some); the bead is a point; the time of one chord to the lowest point is sqrt(4 R / g) = 0.638218 s whatever the chord (GALILEO_CHORDS); the arc from rest at 90 degrees takes sqrt(R/g) K(sin 45 deg) = 0.59168 s, the large-swing pendulum\'s quarter period"')
    lines.append("  view plane\n  follow Bead\n")
    lines.append("# Written by tools/book_figures/galileo_chords_worlds.py.\ntier 10\n")
    lines.append(f"axes 2\nstep 0.0002 s\nplanet earth\ntheory newtonian\n")
    if not first:
        prev = f"{name}_{k}" if k > 0 else None
        lines.append(f"start from {prev} at corner\n")
        lines.append("coordinate along\ncoordinate ticks")
    else:
        lines.append("coordinate along\n  start 0 m\n  rate 0 m/s\ncoordinate ticks\n  start 0 m\n  rate 1 m/s")
    lines.append(f"body Bead\n  mass 0.01 kg\n  place = ({x0!r} m + (along - {before!r} m) * {ux!r}, {y0!r} m + (along - {before!r} m) * {uy!r})")
    lines.append("body Clock\n  mass 1 kg\n  place = (ticks, 2 m)\n")
    if last:
        lines.append("watch bottom: Bead.y reaches 0 m\n")
        lines.append("ask total_time = Clock.x at (bottom.time) / (1 m/s)")
        lines.append("ask this_chord = bottom.time")
        lines.append("ask speed_at_bottom = Bead.v.x at (bottom.time)")
        lets = ["let pull = surface_pull(earth)", "let speed0 = 0 m/s"]
        for j in range(n):
            (xa, ya), (xb, yb) = P(angles[j]), P(angles[j+1])
            Lj = math.hypot(xb-xa, yb-ya); drop = ya - yb
            lets.append(f"let slide{j+1} = pull * {drop!r} / {Lj!r}")
            lets.append(f"let time{j+1} = (sqrt(speed{j} * speed{j} + 2 * slide{j+1} * {Lj!r} m) - speed{j}) / slide{j+1}")
            lets.append(f"let speed{j+1} = speed{j} + slide{j+1} * time{j+1}")
        total = " + ".join(f"time{j+1}" for j in range(n))
        lines.insert(4, "\n".join(lets) + "\n")
        lines.append(f"ask closed_form = {total}")
        lines.append(f'compare Clock.x at (bottom.time) / (1 m/s) / ({total}) with 1 +- 0.000001 as "the chords\' time against its closed form in the pull at the ground (first omitted term: the pull 1 m up, 1.6e-7)"')
        lines.append(f'compare Clock.x at (bottom.time) / (1 m/s) / sqrt(4 * 1 m / pull) with 0.9 +- 0.09 as "sooner than the one chord, sqrt(4 R / g): the ratio between 0.81 and 0.99"')
        lines.append("\nstop when bottom")
    else:
        lines.append(f"watch corner: Bead.y reaches {y1!r} m\n")
        lines.append("ask this_chord = corner.time")
        lines.append("\nstop when corner")
    return "\n".join(lines) + "\n"
n = int(sys.argv[1]); name = sys.argv[2]; out = sys.argv[3]
angles = [90 - 90*j/n for j in range(n+1)]
for k in range(n):
    fname = f"{out}/{name}_{k+1}.scene"
    open(fname, "w").write(world(name, n, k, angles, k == 0))
    print(fname)
