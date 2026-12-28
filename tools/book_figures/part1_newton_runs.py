"""Run the worlds of Chapter 9, "Newton's laws", and reduce their runs to the figures the chapter quotes.

Each world in `worlds/book/` is written from its laws; the general solver forms its Lagrangian and steps it by the
fourth-order Runge-Kutta rule. This script runs each world on the reference engine, reads the trajectory of its
action system, and writes the reductions, with the closed forms and the historical figures beside them as checks,
to `tools/book_figures/part1_newton_runs.json`, which the figures of `part1_newton.py` read.

    python3 tools/book_figures/part1_newton_runs.py                  # every world (about forty minutes)
    python3 tools/book_figures/part1_newton_runs.py TURNTABLE_FREE_PUCKS   # one world, merged into the file
    python3 tools/book_figures/part1_newton_runs.py --saved DIR      # reduce runs saved as DIR/NAME.json
"""

import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

from book_figures import part1_motion_runs as motion
from book_figures.emitted_runs import run_float
from book_figures.part1_motion_runs import crossings, energy_drift

OUT = Path(__file__).with_name("part1_newton_runs.json")
GM = motion.GM
R_EARTH = 6371008.8  # m, the radius the worlds write for the Earth's centre
FOOT = 0.3048  # m, the English foot


def run(name):
    return motion.run(name, "rk4")


def _extremes(times, values, kind):
    """Times and values of the turning points of a sampled series, refined by a parabola through three samples."""
    out = []
    for i in range(1, len(values) - 1):
        a, b, c = values[i - 1], values[i], values[i + 1]
        if (kind == "max" and b >= a and b > c) or (kind == "min" and b <= a and b < c):
            denom = a - 2 * b + c
            shift = 0.5 * (a - c) / denom if denom else 0.0
            h = times[i + 1] - times[i]
            out.append((times[i] + shift * h, b - 0.25 * (a - c) * shift))
    return out


# --- Book III, Proposition VI ------------------------------------------------------------------------------


def pendulums():
    tr = run("NEWTON_PENDULUMS_BOOK_III")
    times, names = tr["times"], tr["names"]
    length, top = 3.3528, 4.0
    g = GM / (R_EARTH + top - length) ** 2
    theta0 = tr["q"][0][names.index("wood")]
    rows = {}
    for name in names:
        series = [q[names.index(name)] for q in tr["q"]]
        down = [t for t in crossings(times, series)]
        # every second crossing is one going and returning; the first crossing is a quarter period in
        periods = [b - a for a, b in zip(down, down[2:])]
        peaks = _extremes(times, series, "max")
        rows[name] = {
            "crossings": down,
            "period_mean": (down[-1] - down[0]) / ((len(down) - 1) / 2),
            "periods": periods,
            "amplitude_rad": [v for _, v in peaks],
            "amplitude_times": [t for t, _ in peaks],
        }
    wood, gold, bent = rows["wood"]["crossings"], rows["gold"]["crossings"], rows["bent"]["crossings"]
    n = min(len(wood), len(bent))
    lead = [wood[i] - bent[i] for i in range(n)]
    oscillations = [0.25 + i / 2 for i in range(n)]  # the first passage is a quarter period in
    lead_gold = [wood[i] - gold[i] for i in range(n)]
    # least-squares slope of the lead per oscillation through the crossings after the first
    xs, ys = oscillations[1:], lead[1:]
    mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
    slope = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs)
    period = rows["wood"]["period_mean"]
    small = 2 * math.pi * math.sqrt(length / g)
    return {
        "length_m": length, "g_at_bob": g, "release_rad": theta0, "eta": 1e-3,
        "period_small_swing": small,
        "period_closed_form": small * (1 + theta0 ** 2 / 16),
        "rows": rows,
        "wood_less_gold_largest": max(abs(a - b) for a, b in zip(wood, gold)),
        "lead_times": oscillations, "lead_s": lead, "lead_gold_s": lead_gold,
        "lead_per_oscillation": slope,
        "lead_per_oscillation_closed_form": period * (1 - 1 / math.sqrt(1 + 1e-3)),
        "lead_per_oscillation_first_order": 1e-3 * period / 2,
        "wood_less_gold_period": rows["wood"]["period_mean"] - rows["gold"]["period_mean"],
        "plumb_tilt_rad": 1.0 / (R_EARTH + top - length),
        "oscillations_to_opposite": (period / 2) / slope,
        "minutes_to_opposite": (period / 2) / slope * period / 60,
        "energy": energy_drift(tr), "seconds": tr["seconds"], "method": tr["method"],
    }


# --- The Scholium to the laws: collisions of pendulums ----------------------------------------------------------


def float_run(name, mass=0.157, length=3.048):
    """The world's emitted fourth-order Runge-Kutta step run on doubles (emitted_runs.py), as rows q and p = m L^2
    theta-dot of its coordinates; the enclosed run stops in the stiff contact of the two balls."""
    import time
    from book_figures.emitted_runs import emitted
    path = motion.WORLDS / f"{name}.scene"
    names = emitted(path).listing[0].split()[1:][2::3]
    start = time.time()
    r = run_float(path)
    n = len(names)
    return {"times": r["t"], "names": names, "q": [s[:n] for s in r["state"]],
            "p": [[mass * length ** 2 * v for v in s[n:2 * n]] for s in r["state"]],
            "seconds": time.time() - start, "method": f"{r['method']}, emitted, binary64, h = {r['h']} s"}


def _collision_world(name, pivots, length=3.048, mass=0.157, touch=0.1):
    tr = float_run(name)
    times, names = tr["times"], tr["names"]
    a = [q[names.index("a")] for q in tr["q"]]
    b = [q[names.index("b")] for q in tr["q"]]
    pa = [p[names.index("a")] for p in tr["p"]]
    pb = [p[names.index("b")] for p in tr["p"]]

    def place(angle, pivot):
        return (pivot + length * math.sin(angle), -length * math.cos(angle))

    gaps = [math.dist(place(x, pivots[0]), place(y, pivots[1])) for x, y in zip(a, b)]
    first = next(i for i, d in enumerate(gaps) if d < touch + 0.002) - 1  # the first blow only: the balls
    last = next(i for i in range(first + 2, len(gaps)) if gaps[i] >= touch + 0.002)  # swing back and meet again
    k = min(range(first, last + 1), key=gaps.__getitem__)

    def speed(p):  # tangential velocity of a bob, L theta-dot, from p = m L^2 theta-dot
        return p / (mass * length)

    return {
        "tr": tr, "times": times, "a": a, "b": b,
        "contact": {"start": times[first], "end": times[last], "closest_time": times[k],
                    "closest_gap_m": gaps[k], "overlap_mm": (touch - gaps[k]) * 1000,
                    "angle_a_at_contact": a[k], "angle_b_at_contact": b[k]},
        "before": [speed(pa[first]), speed(pb[first])],
        "after": [speed(pa[last]), speed(pb[last])],
    }


def _chord(arc_angle, length=3.048):
    return 2 * length * math.sin(abs(arc_angle) / 2)


def collisions():
    g = GM / (R_EARTH + 4.0 - 3.048) ** 2
    root = math.sqrt(g / 3.048)
    out = {"g_at_bob": g, "length_ft": 10, "mass_kg": 0.157}

    # Case 1: nine parts against a ball at rest, with the lone ball for the air.
    w = _collision_world("NEWTON_COLLISION_PENDULUMS", (-0.05, 0.05))
    tr, times = w["tr"], w["times"]
    alone = [q[tr["names"].index("alone")] for q in tr["q"]]
    release = alone[0]
    back = _extremes(times, alone, "min")
    returned = next(v for t, v in back if t > 2.0)
    rv_arc = 3.048 * (abs(release) - abs(returned))
    quarter = rv_arc / 4 / 3.048  # Newton's fourth part of RV, as an angle
    t_end = w["contact"]["end"]
    rise_a = next(v for t, v in _extremes(times, w["a"], "max") if t > t_end)
    rise_b = next(v for t, v in _extremes(times, w["b"], "max") if t > t_end)
    raw = {"before": [_chord(release) * root, 0.0], "after": [_chord(rise_a) * root, _chord(rise_b) * root]}
    corrected = {
        "before": [_chord(abs(release) - quarter) * root, 0.0],
        "after": [_chord(rise_a + quarter) * root, _chord(rise_b + quarter) * root],
    }
    scale = 9 / w["before"][0]
    case1 = {
        "release_rad": release, "release_chord_ft": _chord(release) / FOOT,
        "lone_return_rad": returned, "rv_arc_m": rv_arc, "rv_arc_in": rv_arc / 0.0254,
        "rise_rad": [rise_a, rise_b],
        "contact": w["contact"],
        "true_before": w["before"], "true_after": w["after"],
        "chord_raw": raw, "chord_corrected": corrected,
        "parts_true_after": [v * scale for v in w["after"]],
        "parts_raw_after": [v * 9 / raw["before"][0] for v in raw["after"]],
        "parts_corrected_after": [v * 9 / corrected["before"][0] for v in corrected["after"]],
        "restitution_true": (w["after"][1] - w["after"][0]) / (w["before"][0] - w["before"][1]),
        "momentum_before": 0.157 * sum(w["before"]), "momentum_after": 0.157 * sum(w["after"]),
        "seconds": tr["seconds"], "method": tr["method"],
    }
    out["NINE_PARTS"] = case1

    # Case 2: twelve parts meeting six; the ratio of case 1 predicts the parts after.
    w = _collision_world("NEWTON_COLLISION_PENDULUMS_MEETING", (-0.05, 0.05))
    tr, times = w["tr"], w["times"]
    e = case1["restitution_true"]
    u1, u2 = w["before"]
    scale = 12 / u1
    predicted = [((u1 + u2) - e * (u1 - u2)) / 2, ((u1 + u2) + e * (u1 - u2)) / 2]
    out["TWELVE_SIX"] = {
        "release_rad": [w["a"][0], 0.6093853080307952], "contact": w["contact"],
        "true_before": w["before"], "true_after": w["after"],
        "parts_true_before": [v * scale for v in w["before"]],
        "parts_true_after": [v * scale for v in w["after"]],
        "parts_predicted_after": [v * scale for v in predicted],
        "restitution_true": (w["after"][1] - w["after"][0]) / (u1 - u2),
        "momentum_before": 0.157 * (u1 + u2), "momentum_after": 0.157 * sum(w["after"]),
        "seconds": tr["seconds"], "method": tr["method"],
    }
    return out


# --- A frame that turns ------------------------------------------------------------------------------------


def turntable():
    tr = run("TURNTABLE_FREE_PUCKS")
    times, names = tr["times"], tr["names"]
    spin = tr["parameters"]["spin"]
    out = {"spin": spin, "rows": {}}
    for body in ("OnTable", "AmongStars"):
        xs = [q[names.index(f"{body}.x")] for q in tr["q"]]
        ys = [q[names.index(f"{body}.y")] for q in tr["q"]]
        stars = [(x * math.cos(spin * t) - y * math.sin(spin * t), x * math.sin(spin * t) + y * math.cos(spin * t))
                 for t, x, y in zip(times, xs, ys)]
        r = [math.hypot(x, y) for x, y in zip(xs, ys)]
        out["rows"][body] = {
            "table": [(x, y) for x, y in zip(xs, ys)][::20],
            "stars": stars[::20],
            "t": times[::20],
            "radius_end": r[-1],
        }
        if body == "OnTable":
            r0, v0 = 0.1, spin * 0.1
            out["rows"][body]["radius_closed_form_end"] = r0 * math.sqrt(1 + (spin * times[-1]) ** 2)
            out["rows"][body]["largest_departure_from_line_m"] = max(abs(x - 0.1) for x, _ in stars)
            out["rows"][body]["largest_departure_from_even_m"] = max(abs(y - v0 * t) for t, (_, y) in zip(times, stars))
            out["rows"][body]["turn_at_end_deg"] = math.degrees(math.atan2(ys[-1], xs[-1]))
        else:
            out["rows"][body]["largest_departure_from_rest_m"] = max(math.hypot(x, y - 0.1) for x, y in stars)
            out["rows"][body]["radius_range"] = [min(r), max(r)]
    out["energy"] = energy_drift(tr)
    out["seconds"], out["method"] = tr["seconds"], tr["method"]
    return out


# --- The scholium to the definitions: two globes joined by a cord ------------------------------------------------


def globes():
    """TWO_GLOBES (inertial axes) and TWO_GLOBES_TURNING (axes turning with the slow pair): the cord's stretch."""
    k, rest, mass = 1e4, 1.0, 1.0
    out = {}
    tr = run_default("TWO_GLOBES")
    names = tr["names"]
    for pair, (one, two), spin in (("slow", ("First", "Second"), 1.0), ("fast", ("FastFirst", "FastSecond"), 2.0)):
        stretch = []
        for q in tr["q"]:
            a = (q[names.index(f"{one}.x")], q[names.index(f"{one}.y")])
            b = (q[names.index(f"{two}.x")], q[names.index(f"{two}.y")])
            stretch.append(math.dist(a, b) - rest)
        closed = mass * spin ** 2 * rest / (2 * k - mass * spin ** 2)
        out[pair] = {"spin": spin, "stretch_range_m": [min(stretch), max(stretch)], "stretch_closed_form_m": closed,
                     "tension_n": k * sum(stretch) / len(stretch),
                     "tension_closed_form_n": mass * spin ** 2 * (rest + closed) / 2}
    out["inertial"] = {"seconds": tr["seconds"], "method": tr["method"], "energy": energy_drift(tr),
                       "time_s": tr["times"][-1], "step_s": tr["times"][1] - tr["times"][0]}
    tr = run_default("TWO_GLOBES_TURNING")
    names = tr["names"]
    stretch, drift = [], []
    q0 = tr["q"][0]
    for q in tr["q"]:
        px, py, qx, qy = (q[names.index(n)] for n in ("px", "py", "qx", "qy"))
        stretch.append(math.hypot(qx - px, qy - py) - rest)
        drift.append(max(abs(x - y) for x, y in zip(q, q0)))
    out["turning"] = {"stretch_range_m": [min(stretch), max(stretch)], "largest_motion_m": max(drift),
                      "seconds": tr["seconds"], "method": tr["method"], "time_s": tr["times"][-1],
                      "step_s": tr["times"][1] - tr["times"][0]}
    return out


def run_default(name):
    return motion.run(name)


def main(argv):
    if "--saved" in argv:
        i = argv.index("--saved")
        motion.SAVED = Path(argv[i + 1])
        argv = argv[:i] + argv[i + 2:]
    selected = set(argv)
    data = json.loads(OUT.read_text()) if OUT.exists() else {}
    if not selected or "NEWTON_PENDULUMS_BOOK_III" in selected:
        data["NEWTON_PENDULUMS_BOOK_III"] = pendulums()
    if not selected or selected & {"NEWTON_COLLISION_PENDULUMS", "NEWTON_COLLISION_PENDULUMS_MEETING"}:
        data["NEWTON_COLLISIONS"] = collisions()
    if not selected or "TWO_GLOBES" in selected:
        data["TWO_GLOBES"] = globes()
    if not selected or "TURNTABLE_FREE_PUCKS" in selected:
        data["TURNTABLE_FREE_PUCKS"] = turntable()
    OUT.write_text(json.dumps(data, indent=1) + "\n")
    print("wrote", OUT.relative_to(ROOT))


if __name__ == "__main__":
    main(sys.argv[1:])
