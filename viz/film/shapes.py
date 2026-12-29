"""The surfaces of a film's scene: boxes, spoked wheels and clock dials, built as lists of corners and triangles in
metres, in the frame of the body that carries them (or of the lab, for a `shape` line). The language rows that name
them are read by simulation/language/lowering/film.py (read_view); viz/film/seen.py places each corner in the lab, or where
its light left it, and the renderer (render3d.py, its mesh pass) lights the triangles.

A corner is (offset, colour, glow, motion, centre): offset in metres from the body's place; motion 0 for a rigid
corner, 1 for a corner of a wheel (turned about the body's y axis through `centre` as the wheel rolls), 2 for a
corner of a dial's hand (turned about the y axis through `centre` by the body's proper time). Colours, window
patterns and glows are pictures; the places come from the run.
"""

import math

MATERIALS = {
    "brick": (0.50, 0.22, 0.16), "stone": (0.60, 0.57, 0.52), "concrete": (0.46, 0.47, 0.50),
    "glass": (0.20, 0.30, 0.42), "steel": (0.58, 0.61, 0.66), "red": (0.78, 0.10, 0.08), "blue": (0.12, 0.28, 0.66),
    "yellow": (0.92, 0.68, 0.12), "green": (0.16, 0.46, 0.28), "cream": (0.88, 0.82, 0.68), "white": (0.92, 0.92, 0.92),
    "dark": (0.07, 0.07, 0.08), "brass": (0.82, 0.60, 0.24), "asphalt": (0.07, 0.07, 0.08),
    "pavement": (0.32, 0.31, 0.30), "grass": (0.10, 0.26, 0.10), "rail": (0.40, 0.40, 0.42), "wood": (0.42, 0.28, 0.16),
}
DEFAULT = "concrete"
LIT = (1.0, 0.78, 0.42)  # a lit window
UNLIT = (0.10, 0.13, 0.18)
WHEEL = 1
HAND = 2


class Surfaces:
    """Corners and triangles: corners[i] = (offset, colour, glow, motion, centre); triangles (i, j, k)."""

    def __init__(self):
        self.corners, self.triangles, self.normals = [], [], []

    def corner(self, at, colour, glow=0.0, motion=0, centre=None, normal=None):
        self.corners.append((tuple(at), tuple(colour), glow, motion, centre))
        self.normals.append(normal)
        return len(self.corners) - 1

    def quad(self, a, b, c, d, colour, glow=0.0, motion=0, centre=None, cells=(1, 1), normal=None):
        """The quad a b c d (in order round it), cut into cells[0] by cells[1] so a bent picture of it bends; `normal`
        the face's outward normal (a box's), or None (a wheel's or a dial's: lit from either side)."""
        nu, nv = max(1, cells[0]), max(1, cells[1])
        grid = []
        for i in range(nu + 1):
            u = i / nu
            row = []
            for j in range(nv + 1):
                v = j / nv
                p = [(1 - u) * (1 - v) * a[k] + u * (1 - v) * b[k] + u * v * c[k] + (1 - u) * v * d[k] for k in range(3)]
                row.append(self.corner(p, colour, glow, motion, centre, normal))
            grid.append(row)
        for i in range(nu):
            for j in range(nv):
                self.triangles.append((grid[i][j], grid[i + 1][j], grid[i + 1][j + 1]))
                self.triangles.append((grid[i][j], grid[i + 1][j + 1], grid[i][j + 1]))


def _hash(*xs):
    h = 0
    for x in xs:
        h = (h * 1000003 + int(round(x * 7.0))) & 0xFFFFFFFF
    h ^= h >> 13
    h = (h * 0x5BD1E995) & 0xFFFFFFFF
    return ((h ^ (h >> 15)) & 0xFFFF) / 65535.0


def box(out, centre, sides, material=None, windows=False, lamps=False, cell=3.0, most=40):
    """A box of `sides` about `centre`, its faces cut into cells near `cell` metres. Windows: rows of panes on the
    four upright faces (floors 3.2 m apart on a box taller than 6 m, else one band); lamps: two white on the +x face
    and two red on the -x face."""
    colour = MATERIALS.get(material or DEFAULT, MATERIALS[DEFAULT])
    cx, cy, cz = centre
    hx, hy, hz = sides[0] / 2, sides[1] / 2, sides[2] / 2

    def cells(a, b):
        return (min(most, max(1, round(a / cell))), min(most, max(1, round(b / cell))))

    x0, x1, y0, y1, z0, z1 = cx - hx, cx + hx, cy - hy, cy + hy, cz - hz, cz + hz
    out.quad((x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1), colour, cells=cells(sides[0], sides[1]), normal=(0, 0, 1))
    out.quad((x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), colour, cells=cells(sides[0], sides[1]), normal=(0, 0, -1))
    out.quad((x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1), colour, cells=cells(sides[0], sides[2]), normal=(0, -1, 0))
    out.quad((x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1), colour, cells=cells(sides[0], sides[2]), normal=(0, 1, 0))
    out.quad((x0, y0, z0), (x0, y1, z0), (x0, y1, z1), (x0, y0, z1), colour, cells=cells(sides[1], sides[2]), normal=(-1, 0, 0))
    out.quad((x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1), colour, cells=cells(sides[1], sides[2]), normal=(1, 0, 0))
    if windows:
        tall = sides[2] > 6.0
        floors = [z0 + 1.2 + 3.2 * k for k in range(int((sides[2] - 1.6) // 3.2))] if tall else [cz - 0.1]
        pane_h = 1.6 if tall else min(1.1, 0.35 * sides[2])
        pane_w = 1.4 if tall else 1.3
        step = 3.0 if tall else 2.0
        lift = 0.03
        for face, (along, length, fixed) in enumerate(((0, sides[0], y0 - lift), (0, sides[0], y1 + lift),
                                                      (1, sides[1], x0 - lift), (1, sides[1], x1 + lift))):
            n = int((length - 0.8) // step)
            if n < 1:
                continue
            start = (cx if along == 0 else cy) - (n - 1) * step / 2
            for f, zb in enumerate(floors):
                for k in range(n):
                    m = start + k * step
                    lit = not tall or _hash(cx, cy, face, f, k) > 0.45
                    tint = LIT if lit else UNLIT
                    glow = (1.1 + 0.8 * _hash(k, f, cx)) if lit else 0.0
                    a, b = m - pane_w / 2, m + pane_w / 2
                    outward = ((0, -1, 0), (0, 1, 0), (-1, 0, 0), (1, 0, 0))[face]
                    if along == 0:
                        out.quad((a, fixed, zb), (b, fixed, zb), (b, fixed, zb + pane_h), (a, fixed, zb + pane_h), tint, glow,
                                 normal=outward)
                    else:
                        out.quad((fixed, a, zb), (fixed, b, zb), (fixed, b, zb + pane_h), (fixed, a, zb + pane_h), tint, glow,
                                 normal=outward)
    if lamps:
        for x, tint, outward in ((x1 + 0.04, (1.0, 0.95, 0.85), (1, 0, 0)), (x0 - 0.04, (1.0, 0.08, 0.04), (-1, 0, 0))):
            for y in (cy - 0.32 * sides[1], cy + 0.32 * sides[1]):
                z = z0 + 0.25 * sides[2]
                out.quad((x, y - 0.22, z - 0.22), (x, y + 0.22, z - 0.22), (x, y + 0.22, z + 0.22), (x, y - 0.22, z + 0.22),
                         tint, 6.0, normal=outward)


def _slab(out, a, b, width, colour, glow=0.0, motion=0, centre=None, y=0.0):
    """A flat bar from a to b in the x-z plane at depth y (both faces drawn: the mesh pass lights both sides)."""
    dx, dz = b[0] - a[0], b[1] - a[1]
    n = math.hypot(dx, dz) or 1.0
    px, pz = -dz / n * width / 2, dx / n * width / 2
    out.quad((a[0] + px, y, a[1] + pz), (b[0] + px, y, b[1] + pz), (b[0] - px, y, b[1] - pz), (a[0] - px, y, a[1] - pz),
             colour, glow, motion, centre)


def wheel(out, centre, radius, material=None, spokes=8, segments=28):
    """A spoked wheel in the body's x-z plane about `centre`: a tyre, a rim, spokes and a hub, each corner turned as
    the wheel rolls (motion WHEEL; its centre carries the radius as a fourth number). Drawn on both faces of the
    wheel, 6 cm apart."""
    cx, cy, cz = centre
    centre = (cx, cy, cz, radius)
    tyre, rim = MATERIALS["dark"], MATERIALS.get(material or "steel", MATERIALS["steel"])
    for y in (cy - 0.03, cy + 0.03):
        for k in range(segments):
            a0, a1 = 2 * math.pi * k / segments, 2 * math.pi * (k + 1) / segments
            for r0, r1, colour in ((radius * 0.86, radius, tyre), (radius * 0.80, radius * 0.86, rim)):
                p = [(cx + r * math.cos(a), cz + r * math.sin(a)) for r, a in ((r0, a0), (r1, a0), (r1, a1), (r0, a1))]
                out.quad(*[(u, y, w) for u, w in p], colour, 0.0, WHEEL, centre)
        for k in range(spokes):
            a = 2 * math.pi * k / spokes
            _slab(out, (cx, cz), (cx + 0.82 * radius * math.cos(a), cz + 0.82 * radius * math.sin(a)), 0.022 * radius / 0.35,
                  rim, 0.0, WHEEL, centre, y)
        _slab(out, (cx - 0.05, cz), (cx + 0.05, cz), 0.1, rim, 0.0, WHEEL, centre, y)


def dial(out, centre, radius, turn, material=None, segments=36):
    """A clock face toward -y about `centre`: a disc, a rim, twelve marks and a hand (motion HAND, its centre
    carrying `turn`, the seconds of one turn, as a fourth number) pointing up at zero, laid 2 cm, 4 cm and 6 cm in
    front of the face."""
    cx, cy, cz = centre
    centre = (cx, cy, cz, turn)
    face, ring = MATERIALS["cream"], MATERIALS.get(material or "brass", MATERIALS["brass"])
    y = cy - 0.02
    for k in range(segments):
        a0, a1 = 2 * math.pi * k / segments, 2 * math.pi * (k + 1) / segments
        out.quad((cx, y, cz), (cx, y, cz), (cx + radius * math.cos(a1), y, cz + radius * math.sin(a1)),
                 (cx + radius * math.cos(a0), y, cz + radius * math.sin(a0)), face, 0.9)
        r0, r1 = radius, radius * 1.1
        out.quad((cx + r0 * math.cos(a0), y - 0.01, cz + r0 * math.sin(a0)), (cx + r1 * math.cos(a0), y - 0.01, cz + r1 * math.sin(a0)),
                 (cx + r1 * math.cos(a1), y - 0.01, cz + r1 * math.sin(a1)), (cx + r0 * math.cos(a1), y - 0.01, cz + r0 * math.sin(a1)),
                 ring, 0.0)
    for k in range(12):
        a = 2 * math.pi * k / 12
        _slab(out, (cx + 0.78 * radius * math.cos(a), cz + 0.78 * radius * math.sin(a)),
              (cx + 0.94 * radius * math.cos(a), cz + 0.94 * radius * math.sin(a)), 0.05 * radius, MATERIALS["dark"], 0.0,
              y=cy - 0.04)
    _slab(out, (cx, cz - 0.12 * radius), (cx, cz + 0.88 * radius), 0.12 * radius, MATERIALS["red"], 0.0, HAND, centre,
          cy - 0.06)


def build(parts, cell=4.0, flat_cell=None):
    """The surfaces of a list of view parts (read_view's `parts` or `shapes`): {kind, at, sides | radius, material,
    windows, lamps}; each box's faces cut into cells near `cell` metres (at most 40 a side), so its picture in the
    light bends. With `flat_cell`, a flat box (under 0.5 m thick and at most 20 m wide: a pavement, a rail, a road)
    is cut into cells near flat_cell metres along its whole length, so the light of a lamp on it shows as a pool."""
    out = Surfaces()
    for part in parts:
        if part["kind"] == "box":
            sides = part["sides"]
            flat = flat_cell is not None and sides[2] < 0.5 and min(sides[0], sides[1]) <= 20.0
            box(out, part["at"], sides, part.get("material"), part.get("windows"), part.get("lamps"),
                cell=flat_cell if flat else cell, most=2000 if flat else 40)
        elif part["kind"] == "wheel":
            wheel(out, part["at"], part["radius"], part.get("material"))
        elif part["kind"] == "dial":
            dial(out, part["at"], part["radius"], part["turn"], part.get("material"))
    return out
