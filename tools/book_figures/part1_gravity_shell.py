"""Write the shell worlds of Chapter 10 (Principia, Book I, Props. 70, 71 and 74).

A spherical shell of radius 1 m and mass 1e10 kg is built of point masses at the vertices of a geodesic sphere: the
icosahedron's 12 vertices, subdivided once (42 points) or twice (162 points), each vertex pushed out to the sphere and
given an equal share of the mass. Three bodies of 1 kg are let go from rest: one outside the shell at 2 m from its
centre, one inside at 0.5 m, and a twin of the outside body beside a single point of the shell's whole mass. Each
body's potential energy is the sum of -G M_i m / r_i over the points that pull it, written out term by term, so the
world states nothing but Newton's law between pairs of points.

    python3 tools/book_figures/part1_gravity_shell.py      # writes worlds/book/SHELL_ATTRACTS_AS_POINT_{42,162}.scene
"""

import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
WORLDS = ROOT / "worlds" / "book"
MASS = 1e10  # kg, the shell's whole mass
G = 6.6743e-11  # m^3/(kg s^2), CODATA 2018, the value the world's action carries as its G


def icosahedron():
    p = (1 + math.sqrt(5)) / 2
    vertices = []
    for a in (-1, 1):
        for b in (-p, p):
            vertices += [(0, a, b), (a, b, 0), (b, 0, a)]
    faces = []
    n = len(vertices)
    edge = min(math.dist(vertices[i], vertices[j]) for i in range(n) for j in range(i + 1, n))
    for i in range(n):
        for j in range(i + 1, n):
            for k in range(j + 1, n):
                if all(abs(math.dist(vertices[x], vertices[y]) - edge) < 1e-9 for x, y in ((i, j), (j, k), (i, k))):
                    faces.append((i, j, k))
    return [unit(v) for v in vertices], faces


def unit(v):
    n = math.sqrt(sum(c * c for c in v))
    return tuple(c / n for c in v)


def subdivide(vertices, faces):
    vertices = list(vertices)
    index = {}

    def middle(i, j):
        key = (min(i, j), max(i, j))
        if key not in index:
            vertices.append(unit(tuple((a + b) / 2 for a, b in zip(vertices[i], vertices[j]))))
            index[key] = len(vertices) - 1
        return index[key]

    out = []
    for i, j, k in faces:
        a, b, c = middle(i, j), middle(j, k), middle(i, k)
        out += [(i, a, c), (a, j, b), (c, b, k), (a, b, c)]
    return vertices, out


def points(levels):
    vertices, faces = icosahedron()
    for _ in range(levels):
        vertices, faces = subdivide(vertices, faces)
    return vertices


# Starting places in a direction that passes through no vertex and no symmetry axis of the icosahedron.
DIRECTION = unit((0.3, 0.5, 0.81))
OUTSIDE = 2.0  # m from the centre
INSIDE = 0.5  # m from the centre
TWIN_CENTRE = (10.0, 0.0, 0.0)  # m: the single point, far from the shell


def world(levels):
    pts = points(levels)
    n = len(pts)
    share = MASS / n
    out = [tuple(OUTSIDE * c for c in DIRECTION)]
    inside = [tuple(INSIDE * c for c in DIRECTION)]
    twin = [tuple(TWIN_CENTRE[i] + OUTSIDE * DIRECTION[i] for i in range(3))]
    lines = [
        f'scene "A shell of {n} points pulls as a point outside it, and not at all inside"',
        f'  description "Newton\'s Propositions 70, 71 and 74 of Book I, on a shell built of points: {n} equal masses '
        f'at the vertices of a geodesic sphere of radius 1 m, {MASS:g} kg in all, held fixed. A body outside at 2 m '
        f'from the centre, a body inside at 0.5 m, and a twin of the outside body 2 m from a single point of the '
        f'whole mass, each 1 kg and let go from rest. Every pull is Newton\'s law between two points, written term '
        f'by term."',
        '  no_evidence "a check beside the run: the outside body against its twin (Prop. 71), the inside body against '
        'rest (Prop. 70); a shell of points differs from the smooth shell by its first multipole that does not vanish, '
        'the sixth for the icosahedron\'s symmetry"',
        "",
        f"# Written by tools/book_figures/part1_gravity_shell.py. Each point carries {share:.12g} kg; G M_i = "
        f"{G * share:.12g} m^3/s^2.",
        "tier 10",
        "axes 3",
        "step 0.01 s",
        "theory newtonian",
        "",
        f"let gmi = {G * share!r} m^3/s^2",
        f"let gmall = {G * MASS!r} m^3/s^2",
        "",
    ]
    for i, p in enumerate(pts):
        lines += [f"anchor S{i}", f"  place ({p[0]!r} m, {p[1]!r} m, {p[2]!r} m)"]
    lines += ["anchor Point", f"  place ({TWIN_CENTRE[0]!r} m, {TWIN_CENTRE[1]!r} m, {TWIN_CENTRE[2]!r} m)", ""]
    for name, place in (("Outside", out[0]), ("Inside", inside[0]), ("Twin", twin[0])):
        lines += [f"body {name}", "  mass 1 kg", f"  place ({place[0]!r} m, {place[1]!r} m, {place[2]!r} m)",
                  "  velocity (0 m/s, 0 m/s, 0 m/s)"]
    lines.append("")
    for name in ("Outside", "Inside"):
        terms = " + ".join(f"1 / distance({name}, S{i})" for i in range(n))
        lines.append(f"potential shell_on_{name.lower()} = -1 * gmi * 1 kg * ({terms})")
    lines.append("potential point_on_twin = -1 * gmall * 1 kg / distance(Twin, Point)")
    lines += ["", "stop at 1 s", ""]
    return n, "\n".join(lines)


def main():
    for levels in (1, 2):
        n, text = world(levels)
        (WORLDS / f"SHELL_ATTRACTS_AS_POINT_{n}.scene").write_text(text)
        print(f"SHELL_ATTRACTS_AS_POINT_{n}.scene", n)


if __name__ == "__main__":
    main()
