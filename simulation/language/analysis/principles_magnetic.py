"""Two sections of the principles report for charges in static magnetic fields, read from the charges' paths
(simulation/mechanics/charges.py, simulation/observables/gyration_readings.py):

- "The guiding centre (adiabatic invariants)": a level of theory below the Lorentz force. Each charge's pitch angle,
  gyroradius r_L and the least scale length L_B = |B| / |grad |B|| at the guiding centres it visits; mu = m v_perp^2 / (2 |B|) over the
  run; the mirror on its line (B_m / B_0) and the loss cone asin(sqrt(B_0 / B_m)); the fate the guiding centre
  predicts beside the fate the run shows.
- "Magnetic charge (Poincare)": where A11.9 is bent and a pole of strength g sits in the scene, the mechanical angular
  momentum m r x v about the pole is not kept; d/dt (m r x v) = (q mu0 g / 4 pi) d r_hat / dt, so
  J = m r x v - (q mu0 g / 4 pi) r_hat (Poincare 1896; Thomson 1904: the field's own angular momentum) is. With
  other sources symmetric about an axis n through the pole, n . J + n . (q r x A_other) is kept.

Every figure is a binary64 estimate from the run's middles, labelled as one.
"""

from __future__ import annotations

import math

from simulation.observables import gyration_readings as gyration
from simulation.language.frontend import table

MU0_OVER_4PI = 1e-7  # T m / A to the rounding of mu0 (CODATA 2022: mu0 / 4 pi = 1.00000000055(15)e-7)
ADIABATIC = 0.3  # a charge with r_L / L_B above this is outside the guiding centre's regime (Northrop 1963, ch. 1)


def _num(x, digits=4):
    return table.num(x, digits)


def _charged(scene):
    return [o for o in scene.objects() if o.id in scene._charges.charges and len(gyration.path(scene, o.id)) > 1]


def _step(scene):
    """The step of a traced line of force: a fiftieth of the smallest size of a source (a loop's radius), else a
    hundredth of the distance from the first charge to the nearest source."""
    sizes = [float(s.radius.value) for s in scene._charges.magnetic.values() if hasattr(s, "radius")]
    if sizes:
        return min(sizes) / 50.0
    places = [tuple(float(c.value) for c in s.at) for s in scene._charges.magnetic.values() if hasattr(s, "at")]
    first = _charged(scene)[0]
    x = gyration.path(scene, first.id)[0][1]
    return max(min((math.dist(x, p) for p in places), default=1.0) / 100.0, 1e-9)


def applies(scene):
    """Whether the scene holds charges with paths in a static magnetic field of 3 axes."""
    if scene is None or not hasattr(scene, "_charges") or not scene._charges.magnetic:
        return False
    found = _charged(scene)
    return bool(found) and len(gyration.path(scene, found[0].id)[0][1]) == 3


def guiding_centre(scene):
    """The lines of the section "The guiding centre (adiabatic invariants)"."""
    step = _step(scene)
    pairs = [("level", "the guiding centre: the helix about a line of B read as the motion of its centre along the "
              "line; below it the Lorentz force, which the engine steps"),
             ("invariant", "mu = m v_perp^2 / (2 |B|), kept to order r_L / L_B while r_L << L_B = |B| / |grad B|; it "
              "fails where r_L nears L_B (Northrop 1963, ch. 1)"),
             ("mirror", "|B| rises along the line to B_m on each side; a charge turns back where |B| = B_0 / "
              "sin^2(alpha_0), and passes the weaker side where sin^2(alpha_0) < B_0 / B_m, the loss cone "
              "(Chen 2016, section 2.3.3)"),
             ("figures", f"binary64 estimates from the run's samples; lines of force traced by the midpoint rule in "
              f"steps of {_num(step, 3)} m")]  # fmt: skip
    rows = []
    for obj in _charged(scene):
        out = gyration.outcome(scene, obj.id, step)
        if out is None:
            continue
        found = out["mirror"]
        mu0, low, high, mean = out["mu"]
        spread = (high - low) / mean
        ratio = "-" if found["ratio"] is None else _num(found["ratio"], 4)
        cone = "-" if found["loss_cone"] is None else _num(math.degrees(found["loss_cone"]), 4) + " deg"
        scale = out.get("scale")
        eps = out["r_L"] / scale if scale else None
        turns = out["mu_turns"]
        at_turns = (max(turns) - min(turns)) / (sum(turns) / len(turns)) if len(turns) > 1 else None
        drift = (f"; from turn to turn {_num(at_turns, 2)}" if at_turns is not None else "")
        if eps is not None and eps > ADIABATIC:
            verdict = f"outside: r_L / L_B = {_num(eps, 2)}; mu swings by {_num(spread, 2)} of its mean{drift}"
        else:
            verdict = (f"kept: swings by {_num(spread, 2)} within a gyration{drift} (r_L / L_B = "
                       f"{_num(eps, 2) if eps else '-'})")
        fate = out["run"] if out["predicted"] is None else (
            f"{out['run']} ({'as' if (out['run'] == 'held') == (out['predicted'] == 'trapped') else 'NOT as'} "
            "predicted)")
        rows.append((obj.name, _num(math.degrees(out["pitch"]), 4) + " deg", _num(out["r_L"], 3),
                     _num(out["B_0"], 4), ratio, cone, out["predicted"] or "-", fate, str(out["turns"]),
                     _num(mu0, 4), verdict))  # fmt: skip
    header = ("body", "pitch", "r_L m", "B_0 T", "B_m/B_0", "loss cone", "predicted", "run", "turns", "mu J/T",
              "mu (adiabatic invariant)")
    _table = table.labelled_columns

    return table.keys(pairs) + _table(header, rows)


# ---- magnetic charge (A11.9 bent) ------------------------------------------------------------------------------------


def _axis_of(source):
    """(a point on the source's axis of symmetry, its unit direction), or None for a source with no such axis."""
    if hasattr(source, "radius") and hasattr(source, "axis"):  # a loop
        point, n = source.centre, source.axis
    elif hasattr(source, "moment") and hasattr(source, "at") and hasattr(source.moment, "components"):  # a magnet
        point, n = source.at, source.moment
    else:
        return None
    p, d = tuple(float(c.value) for c in point), tuple(float(c.value) for c in n)
    size = math.sqrt(sum(c * c for c in d))
    return p, tuple(c / size for c in d)


def _symmetry_axis(pole, others):
    """The unit axis through the pole about which every other source is symmetric, (None, why) where there is none,
    or ("all", ...) where the pole is alone (every turn about it keeps J)."""
    if not others:
        return "all", "the pole alone: every turn about it is a symmetry, so all three components of J are kept"
    n = None
    for source in others:
        found = _axis_of(source)
        if found is None:
            return None, f"{type(source).__name__} has no axis of symmetry"
        point, d = found
        if n is None:
            n = d
        if abs(abs(sum(a * b for a, b in zip(n, d))) - 1.0) > 1e-9:
            return None, "the sources' axes are not parallel"
        off = tuple(a - b for a, b in zip(point, pole))
        along = sum(a * b for a, b in zip(off, n))
        if math.sqrt(max(sum(c * c for c in off) - along * along, 0.0)) > 1e-9 * max(1.0, math.sqrt(sum(c * c for c in off))):
            return None, "a source's axis misses the pole"
    return n, "the other sources are symmetric about the axis through the pole: n . J is kept"


def _cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def _elliptic(m):
    """The complete elliptic integrals K(m) and E(m) in binary64, by Gauss's arithmetic-geometric mean."""
    a, g, c2, power = 1.0, math.sqrt(1.0 - m), m, 0.5
    total = 0.5 * c2
    for _ in range(40):
        a, g, c = 0.5 * (a + g), math.sqrt(a * g), 0.5 * (a - g)
        power *= 2.0
        total += power * c * c
        if abs(c) < 1e-17:
            break
    k = math.pi / (2.0 * a)
    return k, k * (1.0 - total)


def _loop_a(loop, x):
    """A loop's A at x in binary64 (decision A10.2): 2 (mu0 / 4 pi) I beta [(1 - m/2) K(m) - E(m)] / rho^2 (n x d)."""
    centre, a, current = _floats3(loop.centre), float(loop.radius.value), float(loop.current.value)
    n = _floats3(loop.axis)
    d = tuple(p - c for p, c in zip(x, centre))
    turned = _cross(n, d)
    rho2 = sum(c * c for c in turned)
    if rho2 == 0.0:
        return (0.0, 0.0, 0.0)
    rho = math.sqrt(rho2)
    beta2 = a * a + sum(c * c for c in d) + 2.0 * a * rho
    m = 4.0 * a * rho / beta2
    k, e = _elliptic(m)
    size = 2.0 * MU0_OVER_4PI * current * math.sqrt(beta2) * ((1.0 - 0.5 * m) * k - e) / rho2
    return tuple(size * c for c in turned)


def _floats3(vector):
    return tuple(float(c.value) for c in vector)


def _a_other(others, x):
    """A of the sources other than the poles at x, in binary64: a loop's by its closed form, a magnet's dipole A."""
    from mathematics.core.quantity import METRE, Quantity
    from mathematics.geometry.vector import Vector

    total = [0.0, 0.0, 0.0]
    for source in others:
        if hasattr(source, "radius") and hasattr(source, "centre"):
            a = _loop_a(source, x)
        else:
            a = _floats3(source.vector_potential_at(Vector(*(Quantity(c, METRE) for c in x))))
        total = [t + c for t, c in zip(total, a)]
    return tuple(total)


def poincare(scene):
    """{body name: {"L_swing", "J_drift"}}: along the symmetry axis through the first pole (the z component where the
    pole is alone), the largest change of m r x v and of J over the run; {} where the scene holds no pole."""
    found = {}
    lines = monopole(scene, rows_only=True) or []
    for name, label, *_rest, reach, drift in lines:
        if name not in found or label in ("n", "z"):
            found[name] = {"L_swing": reach, "J_drift": drift}
    return found


def monopole(scene, rows_only=False):
    """The lines of the section "Magnetic charge (Poincare)", or None where the scene holds no pole."""
    sources = scene._charges.magnetic
    poles = [(name, s) for name, s in sources.items() if getattr(s, "kind", "") == "monopole"]
    if not poles:
        return None
    others = [s for s in sources.values() if getattr(s, "kind", "") != "monopole"]
    pairs = [("law", "div B = (mu0) rho_m: B = (mu0 g / 4 pi) r_hat / r^2 about a pole of strength g, A m (A11.9 bent, "
              "A11.18)"),
             ("torque", "r x (q v x B) = (q mu0 g / 4 pi) d r_hat / dt, so m r x v alone is not kept"),
             ("kept", "J = m r x v - (q mu0 g / 4 pi) r_hat: the field's own angular momentum (Poincare, C. R. Acad. "
              "Sci. 123, 530, 1896; J. J. Thomson, Elements of the Mathematical Theory of Electricity and Magnetism, "
              "3rd ed., 1904, section 284), |q mu0 g / 4 pi| whatever the distance"),
             ("energy", "kept: q v x B is normal to v, so the pole does no work (A11.17)")]  # fmt: skip
    if len(poles) > 1:
        pairs.append(("poles", f"{len(poles)} poles: J is read about the first, {poles[0][0]}; the rest's torque is "
                      "not a total derivative about it"))
    name, pole = poles[0]
    at = tuple(float(c.value) for c in pole.at)
    g = float(pole.strength.value)
    n, why = _symmetry_axis(at, others + [s for _, s in poles[1:]])
    pairs.append(("symmetry", why))
    rows, raw = [], []
    for obj in _charged(scene):
        q, m = float(scene._charges.charges[obj.id].value), float(obj.mass.value)
        k = q * MU0_OVER_4PI * g
        series = []
        for t, x, v, _b in gyration.path(scene, obj.id):
            r = tuple(a - b for a, b in zip(x, at))
            size = math.sqrt(sum(c * c for c in r))
            mech = tuple(m * c for c in _cross(r, v))
            field = tuple(-k * c / size for c in r)
            series.append((t, x, r, mech, field))
        components = range(3) if n == "all" else ([None] if n is not None else [])
        for c in components:
            def parts(item):
                _t, x, r, mech, field = item
                if c is not None:
                    return mech[c], field[c], 0.0
                flux = q * sum(a * b for a, b in zip(n, _cross(r, _a_other(others, x)))) if others else 0.0
                return (sum(a * b for a, b in zip(n, mech)), sum(a * b for a, b in zip(n, field)), flux)

            picks = series if c is not None else series[:: max(1, len(series) // 400)] + [series[-1]]
            values = [parts(item) for item in picks]
            mech0, field0, flux0 = values[0]
            mech1, field1, flux1 = values[-1]
            sums = [a + b + f for a, b, f in values]
            reach = max(abs(a - values[0][0]) for a, _b, _f in values)
            drift = max(abs(s - sums[0]) for s in sums)
            label = "xyz"[c] if c is not None else "n"
            verdict = f"kept to {_num(drift / reach, 2)} of the swing of m r x v" if reach > 0.0 else "no swing"
            raw.append((obj.name, "xyz"[c] if c is not None else "n", reach, drift))
            rows.append((obj.name, label, _num(mech0), _num(mech1), _num(reach, 3),
                         _num(field0 + flux0), _num(field1 + flux1), _num(sums[0]), _num(drift, 2), verdict))
    if rows_only:
        return raw
    header = ("body", "axis", "m r x v start", "stop", "largest change", "field's part start", "stop", "J start",
              "J drift", "verdict")
    _table = table.labelled_columns

    note = ("the field's part is -(q mu0 g / 4 pi) r_hat . n" + (" + q n . (r x A) of the other sources (their flux "
            "through the charge's circle about the axis, over 2 pi)" if others else ""))
    return table.keys(pairs) + table.keys([("columns", note + "; kg m^2/s, about the pole " + name)]) + \
        _table(header, rows)
