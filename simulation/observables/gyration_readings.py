"""The guiding centre's readings of a charge in a static magnetic field, read from its path (simulation/mechanics/charges.py).

Each sample of a charge's path holds t, x, v and B at x. From it:

    v_par = v . b,  v_perp = |v - v_par b|,  mu = m v_perp^2 / (2 |B|),  sin(alpha) = v_perp / |v|
    r_L = m v_perp / (|q| |B|),  x_gc = x + m (v x B) / (q |B|^2)

The guiding-centre picture holds while r_L is small beside the length over which |B| changes: then mu is an
adiabatic invariant, and a charge turns back where |B| reaches |B_0| / sin^2(alpha_0). A line of force with a
maximum B_m of |B| on each side is a mirror; a charge whose pitch angle at B_0 has sin^2(alpha_0) < B_0 / B_m (the
loss cone) passes the mirror and leaves. Every number here is a binary64 estimate from the run's middles, labelled
as one. Lines of force are traced by the midpoint rule, as a drawing is (A11.16).

Derivation: docs/notes/tier_notes/tier11a.md, "A bottle made of field"; Chen, Introduction to Plasma Physics and
Controlled Fusion, 3rd ed. (2016), section 2.3.3; Northrop, The Adiabatic Motion of Charged Particles (1963), ch. 1.
"""

import math

from mathematics.core.quantity import METRE, Quantity
from mathematics.geometry.vector import Vector

LINE_STEPS = 400  # at most this many steps of a traced line of force on each side
LINE_FALL = 0.8  # a side's mirror is found once |B| falls to this share of its largest value past the start


def _dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def _norm(a):
    return math.sqrt(_dot(a, a))


def _cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def path(scene, object_id):
    """The body's path, [(t, x, v, B)] in SI binary64, from its start to the scene's clock."""
    return scene._charges.paths.get(object_id, [])


def sample(t, x, v, b, m, q):
    """The guiding centre's readings of one sample, a dict: B, v_par, v_perp, mu, pitch (radians), r_L, centre."""
    size = _norm(b)
    unit = tuple(c / size for c in b)
    par = _dot(v, unit)
    across = tuple(c - par * u for c, u in zip(v, unit))
    perp = _norm(across)
    speed = _norm(v)
    turn = _cross(v, b)
    centre = tuple(xi + m * c / (q * size * size) for xi, c in zip(x, turn))
    return {"t": t, "x": x, "B": size, "b": unit, "v_par": par, "v_perp": perp, "speed": speed,
            "mu": m * perp * perp / (2.0 * size), "pitch": math.atan2(perp, par), "r_L": m * perp / (abs(q) * size),
            "centre": centre}  # fmt: skip


def readings(scene, object_id):
    """Each sample of the body's path as sample() reads it."""
    obj = scene.get_object(object_id)
    m, q = float(obj.mass.value), float(scene._charges.charges[object_id].value)
    return [sample(t, x, v, b, m, q) for t, x, v, b in path(scene, object_id) if len(x) == 3 and _norm(b) > 0.0]


def field(scene, point):
    """B at a place as a tuple of binary64 middles, or None where it is undefined (on a wire, at a pole)."""
    try:
        found = scene.magnetic_field_at(Vector(*(Quantity(float(c), METRE) for c in point)))
    except (ArithmeticError, ValueError):
        return None
    return tuple(float(c.value) for c in found)


def line_of_force(scene, start, step, sign=1.0, count=LINE_STEPS):
    """[(s, x, |B|)] along the line of B from `start`, by the midpoint rule with steps of `step` metres (s is the
    arc length, negative against B for sign -1). It ends where B is undefined, after `count` steps, or once |B| has
    fallen to LINE_FALL of the largest value it reached past a rise (the far side of a mirror)."""
    here, b = tuple(start), field(scene, start)
    if b is None:
        return []
    found, top, risen = [(0.0, here, _norm(b))], _norm(b), False
    for k in range(1, count + 1):
        size = _norm(b)
        middle = tuple(h + 0.5 * sign * step * c / size for h, c in zip(here, b))
        slope = field(scene, middle)
        if slope is None:
            break
        here = tuple(h + sign * step * c / _norm(slope) for h, c in zip(here, slope))
        b = field(scene, here)
        if b is None:
            break
        size = _norm(b)
        found.append((sign * k * step, here, size))
        if size > top:
            risen = risen or size > 1.0001 * found[0][2]
            top = size
        elif risen and size < LINE_FALL * top:
            break
    return found


def mirror(scene, centre, step):
    """The mirror on the line of force through `centre`: a dict with B_0 (|B| at the centre), the largest |B| on each
    side (None where |B| does not rise to a maximum within the trace), their places and arc lengths, the mirror ratio
    B_m / B_0 of the weaker side, the loss cone's half-angle asin(sqrt(B_0 / B_m)) in radians, and the least scale
    length L_B = |B| / |d|B|/ds| between the centre and the mirrors."""
    sides, scales = [], []
    for sign in (1.0, -1.0):
        line = line_of_force(scene, centre, step, sign)
        if not line:
            sides.append(None)
            continue
        k = max(range(len(line)), key=lambda i: line[i][2])
        sides.append(line[k] if 0 < k < len(line) - 1 else None)
        for (s0, _x0, b_0), (s1, _x1, b_1) in zip(line[: k + 1], line[1 : k + 1]):
            if b_1 != b_0:
                scales.append(0.5 * (b_0 + b_1) * abs(s1 - s0) / abs(b_1 - b_0))
    b0 = _norm(field(scene, centre) or (0.0, 0.0, 0.0))
    found = {"B_0": b0, "sides": sides, "ratio": None, "loss_cone": None, "scale": min(scales, default=None)}
    if b0 > 0.0 and all(side is not None for side in sides):
        weaker = min(side[2] for side in sides)
        found["ratio"] = weaker / b0
        found["loss_cone"] = math.asin(math.sqrt(b0 / weaker))
    return found


SCALE_SAMPLES = 200  # the guiding centres at which scale_along() reads L_B


def scale_along(scene, read, count=SCALE_SAMPLES, h=1e-3):
    """The least scale length L_B = |B| / |grad |B|| at up to `count` of the guiding centres in `read`, spread evenly
    over the path, with grad |B| by central differences of `h` metres; None where no centre has a defined field. It
    is read where the charge goes: a pole or a coil that the charge never nears does not shorten it."""
    stride = max(1, len(read) // count)
    least = None
    for r in read[::stride]:
        here = r["centre"]
        size = field(scene, here)
        if size is None:
            continue
        sides = []
        for axis in range(3):
            pair = []
            for sign in (1.0, -1.0):
                at = tuple(c + (sign * h if k == axis else 0.0) for k, c in enumerate(here))
                b = field(scene, at)
                pair.append(None if b is None else _norm(b))
            if None in pair:
                break
            sides.append((pair[0] - pair[1]) / (2.0 * h))
        if len(sides) < 3 or _norm(sides) == 0.0:
            continue
        scale = _norm(size) / _norm(sides)
        least = scale if least is None else min(least, scale)
    return least


def outcome(scene, object_id, step):
    """The body's fate in the mirror through its starting guiding centre, a dict: the predicted fate (trapped where
    sin^2(alpha_0) > B_0 / B_m, else lost), the run's fate (lost where the last place lies past a mirror's place
    along the line, else held), its turning points (sign changes of v_par) with mu at each, and mu's start, and its least, largest and mean while the guiding centre lies inside the mirror (mu_all: over
    the whole path), and scale: the least L_B where the guiding centre goes (scale_along)."""
    read = readings(scene, object_id)
    if len(read) < 2:
        return None
    first, last = read[0], read[-1]
    found = mirror(scene, first["centre"], step)
    pitch = first["pitch"]
    alpha = min(pitch, math.pi - pitch)  # the angle to the line, either way along it
    predicted = None
    if found["loss_cone"] is not None:
        predicted = "trapped" if alpha > found["loss_cone"] else "lost"
    turning = turning_points(read)
    turns = len(turning)
    axes = []
    for side in found["sides"]:
        if side is not None:
            axis = tuple(p - c for p, c in zip(side[1], first["centre"]))
            axes.append((axis, _dot(axis, axis)))

    def past(r):  # the guiding centre beyond a mirror's place along the line
        offset = tuple(x - c for x, c in zip(r["centre"], first["centre"]))
        return any(_dot(offset, axis) / size > 1.0 for axis, size in axes)

    gone = past(last)
    inside = [r["mu"] for r in read if not past(r)]
    mus = [r["mu"] for r in read]
    return {"pitch": alpha, "mirror": found, "predicted": predicted, "run": "lost" if gone else "held", "turns": turns,
            "mu": (mus[0], min(inside), max(inside), sum(inside) / len(inside)), "mu_all": (min(mus), max(mus)),
            "mu_turns": [mu for _t, _z, mu in turning], "r_L": first["r_L"], "B_0": first["B"],
            "samples": len(read), "last": last, "scale": scale_along(scene, read)}  # fmt: skip


def turning_points(read):
    """[(t, x, mu)] where v_par changes sign, each interpolated linearly between the two samples about it. There
    v_perp = |v|, so mu = m |v|^2 / (2 B): its spread from one turn to the next is the adiabatic invariant's own drift,
    free of the swing of mu within a gyration."""
    found = []
    for a, b in zip(read, read[1:]):
        if a["v_par"] * b["v_par"] < 0.0:
            f = abs(a["v_par"]) / (abs(a["v_par"]) + abs(b["v_par"]))
            x = tuple(p + f * (r - p) for p, r in zip(a["x"], b["x"]))
            found.append((a["t"] + f * (b["t"] - a["t"]), x, a["mu"] + f * (b["mu"] - a["mu"])))
    return found
