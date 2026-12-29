"""Run the worlds of Chapter 10 and reduce their runs to the figures the chapter quotes.

Each world in `worlds/book/` is written from its laws; the general solver forms its Lagrangian and steps it by the
fourth-order Runge-Kutta rule. This script reads the trajectory of each world's action system and writes the
reductions, with the closed forms and the historical figures beside them as checks, to
`tools/book_figures/part1_gravity_runs.json`, which `part1_gravity.py` reads.

    python3 tools/book_figures/part1_gravity_runs.py              # every world (about five minutes)
    python3 tools/book_figures/part1_gravity_runs.py MOON_TEST    # one world, merged into the file
"""

import json
import math
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from simulation.language.analysis import run as language_run  # noqa: E402

OUT = Path(__file__).with_name("part1_gravity_runs.json")
WORLDS = ROOT / "worlds" / "book"
PARIS_FOOT = 0.32484  # m; the pied du roi, 1 toise = 6 ft = 1.949036 m
PARIS_LINE = PARIS_FOOT / 144
R_EARTH = 6371008.8  # m, the Earth's mean radius (IUGG), the apple's distance in MOON_TEST
DAY = 86400.0


def run(name):
    path = WORLDS / f"{name}.scene"
    built = language_run.build(path.read_text(), file=str(path), folder=path.parent)
    scene = built.scene
    systems = list(scene._lagrangian.records)
    for system in systems:
        scene.set_system_integrator(system, "rk4", None)
    start = time.time()
    scene.run()
    trajectory = scene._lagrangian.trajectory(systems[0])
    trajectory["seconds"] = time.time() - start
    return trajectory


def place(tr, row, body):
    i = tr["names"].index(f"{body}.x")
    n = 3 if f"{body}.z" in tr["names"] else 2
    return tr["q"][row][i:i + n]


def masses(tr):
    return [tr["parameters"][f"m{i}"] for i in range(len(tr["names"]) // (3 if tr["names"][2].endswith(".z") else 2))]


def velocity(tr, row, body):
    axes = 3 if tr["names"][2].endswith(".z") else 2
    bodies = [tr["names"][i].split(".")[0] for i in range(0, len(tr["names"]), axes)]
    k = bodies.index(body)
    m = masses(tr)[k]
    return [tr["p"][row][axes * k + j] / m for j in range(axes)]


def sub(a, b):
    return [x - y for x, y in zip(a, b)]


def norm(a):
    return math.sqrt(sum(x * x for x in a))


def row_at(tr, t):
    times = tr["times"]
    return min(range(len(times)), key=lambda i: abs(times[i] - t))


def fall_from_tangent(tr, body, centre, t):
    """How far the body has left the straight line of its motion at the start, after the time t, relative to centre."""
    i = row_at(tr, t)
    r0 = sub(place(tr, 0, body), place(tr, 0, centre))
    v0 = sub(velocity(tr, 0, body), velocity(tr, 0, centre))
    r = sub(place(tr, i, body), place(tr, i, centre))
    straight = [a + b * tr["times"][i] for a, b in zip(r0, v0)]
    return norm(sub(straight, r)), tr["times"][i]


def energy(tr):
    h = tr["hamiltonian"]
    return {"start": h[0], "largest_departure": max(abs(x - h[0]) for x in h)}


# --- the Moon -------------------------------------------------------------------------------------------------


def moon_test():
    tr = run("MOON_TEST")
    apple, t1 = fall_from_tangent(tr, "Apple", "Earth", 1.0)
    moon1, _ = fall_from_tangent(tr, "Moon", "Earth", 1.0)
    moon60, t60 = fall_from_tangent(tr, "Moon", "Earth", 60.0)
    r_moon = norm(sub(place(tr, 0, "Moon"), place(tr, 0, "Earth")))
    r_apple = norm(sub(place(tr, 0, "Apple"), place(tr, 0, "Earth")))
    return {
        "apple_fall_1s_m": apple, "moon_fall_1s_m": moon1, "moon_fall_60s_m": moon60,
        "apple_fall_1s_paris_feet": apple / PARIS_FOOT, "moon_fall_60s_paris_feet": moon60 / PARIS_FOOT,
        "moon_distance_m": r_moon, "apple_distance_m": r_apple, "moon_distance_radii": r_moon / r_apple,
        "ratio_apple_to_moon_1s": apple / moon1, "distance_ratio_squared": (r_moon / r_apple) ** 2,
        "ratio_apple_1s_to_moon_60s": apple / moon60,
        "huygens_fall_1s_lines": 15 * 144 + 12 + 1 + 7 / 9, "huygens_fall_1s_m": (15 * 144 + 12 + 1 + 7 / 9) * PARIS_LINE,
        "step_s": tr["times"][1] - tr["times"][0], "seconds": tr["seconds"], "energy": energy(tr),
    }


def moon_month():
    tr = run("MOON_MONTH")
    times = tr["times"]
    dt = times[1] - times[0]
    rel = [sub(place(tr, i, "Moon"), place(tr, i, "Earth")) for i in range(len(times))]
    gm_pair = tr["parameters"]["G"] * (masses(tr)[1] + masses(tr)[2])
    dist = [norm(r) for r in rel]
    falls, pulls, rows = [], [], []
    for i in range(1, len(times) - 1):
        acc = [(rel[i + 1][j] - 2 * rel[i][j] + rel[i - 1][j]) / dt ** 2 for j in range(3)]
        inward = -sum(a * x for a, x in zip(acc, rel[i])) / dist[i]  # the part of the acceleration toward the Earth
        falls.append(0.5 * inward * 60.0 ** 2)
        pulls.append(0.5 * gm_pair / dist[i] ** 2 * 60.0 ** 2)
        rows.append(i)
    # the sidereal period: the first return of the direction of the Moon's radius, in the plane of its orbit
    h = [rel[0][1] * velocity(tr, 0, "Moon")[2] - 0, 0, 0]
    angle, total, period = None, 0.0, None
    u0 = [x / dist[0] for x in rel[0]]
    n = cross(rel[0], sub(velocity(tr, 0, "Moon"), velocity(tr, 0, "Earth")))
    n = [x / norm(n) for x in n]
    w0 = cross(n, u0)
    prev = 0.0
    for i in range(1, len(times)):
        a = math.atan2(dot(rel[i], w0), dot(rel[i], u0))
        step = a - prev
        if step < -math.pi:
            step += 2 * math.pi
        total += step
        prev = a
        if total >= 2 * math.pi and period is None:
            # interpolate the crossing of 2 pi within the step
            frac = (2 * math.pi - (total - step)) / step
            period = times[i - 1] + frac * dt
    del h, angle
    span = [i for i in rows if times[i] <= period]
    mean_fall = sum(falls[k] for k, i in enumerate(rows) if times[i] <= period) / len(span)
    mean_pull = sum(pulls[k] for k, i in enumerate(rows) if times[i] <= period) / len(span)
    mean_dist = sum(dist[i] for i in span) / len(span)
    rmin, rmax = min(dist[i] for i in span), max(dist[i] for i in span)
    every = max(1, len(rows) // 400)
    return {
        "period_s": period, "period_days": period / DAY,
        "mean_distance_m": mean_dist, "mean_distance_radii": mean_dist / R_EARTH,
        "nearest_m": rmin, "farthest_m": rmax, "half_sum_radii": (rmin + rmax) / 2 / R_EARTH,
        "mean_fall_60s_m": mean_fall, "mean_fall_60s_paris_feet": mean_fall / PARIS_FOOT,
        "mean_earth_pull_fall_60s_m": mean_pull, "mean_earth_pull_fall_60s_paris_feet": mean_pull / PARIS_FOOT,
        "earth_pull_over_fall": mean_pull / mean_fall, "newton_ratio": (178 + 29 / 40) / (177 + 29 / 40),
        "series": {"t_days": [times[i] / DAY for i in rows[::every]],
                   "distance_radii": [dist[i] / R_EARTH for i in rows[::every]],
                   "fall_60s_paris_feet": [falls[k] / PARIS_FOOT for k in range(0, len(rows), every)]},
        "step_s": dt, "seconds": tr["seconds"], "energy": energy(tr),
    }


def cross(a, b):
    return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


# --- central forces ---------------------------------------------------------------------------------------------


def central_forces():
    tr = run("CENTRAL_FORCES")
    times = tr["times"]
    out = {"step_s": times[1] - times[0], "seconds": tr["seconds"], "energy": energy(tr), "bodies": {}}
    every = max(1, len(times) // 1200)
    for body in ("Kepler", "Hooke", "Apse", "Apse2"):
        q = [place(tr, i, body) for i in range(len(times))]
        r = [norm(p) for p in q]
        # area swept in each step: half the cross product of successive radii (a triangle with the centre)
        areas = [0.5 * (q[i - 1][0] * q[i][1] - q[i - 1][1] * q[i][0]) for i in range(1, len(times))]
        rates = [a / (times[i + 1] - times[i]) for i, a in enumerate(areas)]
        # nearest points: local minima of r, refined by a parabola through three samples
        nearest = []
        for i in range(1, len(times) - 1):
            if r[i] < r[i - 1] and r[i] <= r[i + 1]:
                a, b, c = r[i - 1], r[i], r[i + 1]
                shift = 0.5 * (a - c) / (a - 2 * b + c)
                ang = [math.atan2(q[k][1], q[k][0]) for k in (i - 1, i, i + 1)]
                ang = [ang[0], ang[0] + wrap(ang[1] - ang[0]), ang[0] + wrap(ang[1] - ang[0]) + wrap(ang[2] - ang[1])]
                theta = ang[1] + shift * (ang[2] - ang[0]) / 2 + shift * shift * (ang[2] - 2 * ang[1] + ang[0]) / 2
                nearest.append({"t": times[i] + shift * (times[1] - times[0]), "r": b - 0.25 * (a - c) * shift,
                                "angle_deg": math.degrees(theta) % 360})
        advances = []
        for k in range(1, len(nearest)):
            d = (nearest[k]["angle_deg"] - nearest[k - 1]["angle_deg"]) % 360
            advances.append(d if d < 180 else d - 360)
        out["bodies"][body] = {
            "areal_rate": {"first": rates[0], "least": min(rates), "most": max(rates)},
            "nearest": nearest, "farthest_m": max(r), "nearest_m": min(r),
            "advance_per_turn_deg": advances,
            "path": {"x": [p[0] for p in q[::every]], "y": [p[1] for p in q[::every]], "t": times[::every]},
        }
    return out


def wrap(a):
    while a > math.pi:
        a -= 2 * math.pi
    while a < -math.pi:
        a += 2 * math.pi
    return a


# --- the shell --------------------------------------------------------------------------------------------------


def shell(n):
    tr = run(f"SHELL_ATTRACTS_AS_POINT_{n}")
    out = {}
    for body in ("Outside", "Inside", "Twin"):
        p0, p1 = place(tr, 0, body), place(tr, -1, body)
        out[body] = {"moved_m": norm(sub(p1, p0)), "start_m": p0}
    gm = 0.66743  # G M of the shell, 6.6743e-11 x 1e10, as the world writes it
    t = tr["times"][-1]
    out["point_fall_at_inside_start_m"] = 0.5 * gm / 0.5 ** 2 * t ** 2  # a point at the centre, for scale only
    out["outside_over_twin"] = out["Outside"]["moved_m"] / out["Twin"]["moved_m"]
    out["inside_over_point_scale"] = out["Inside"]["moved_m"] / out["point_fall_at_inside_start_m"]
    out.update({"points": n, "step_s": tr["times"][1] - tr["times"][0], "time_s": t, "seconds": tr["seconds"],
                "energy": energy(tr)})
    return out


# --- the question of 1679 ------------------------------------------------------------------------------------------


def hooke_newton_fall():
    """HOOKE_NEWTON_FALL_1679: each ball's path, its nearest passages and greatest distances, against Prop. 10's
    ellipse about the centre (semi-axes R + h and v/w0, period 2 pi/w0) and, for the resisted ball, the same swing
    dying as exp(-k t/(2 m))."""
    tr = run("HOOKE_NEWTON_FALL_1679")
    times = tr["times"]
    gm, radius, k, m = 3.986004418e14, 6371008.8, 2e-4, 1.0
    w0 = math.sqrt(gm / radius ** 3)
    start = place(tr, 0, "Free")
    v0 = norm(velocity(tr, 0, "Free"))
    out = {"step_s": times[1] - times[0], "seconds": tr["seconds"], "bodies": {},
           "closed_form": {"w0": w0, "period_s": 2 * math.pi / w0, "semi_major_m": norm(start),
                           "semi_minor_m": v0 / w0, "decay_per_s": k / (2 * m),
                           "tower_speed_m_s": v0}}
    spin = 7.292115e-5  # rad/s, the Earth's turning, as the world writes the tower's speed
    out["closed_form"]["tower_turn_in_period_deg"] = math.degrees(spin * 2 * math.pi / w0)
    every = max(1, len(times) // 600)
    for body in ("Free", "Resisted"):
        q = [place(tr, i, body) for i in range(len(times))]
        r = [norm(p) for p in q]
        lows = [i for i in range(1, len(r) - 1) if r[i] <= r[i - 1] and r[i] < r[i + 1]]
        highs = [i for i in range(1, len(r) - 1) if r[i] >= r[i - 1] and r[i] > r[i + 1]]
        out["bodies"][body] = {
            "nearest": [(times[i], r[i]) for i in lows],
            "farthest": [(times[i], r[i], math.degrees(math.atan2(q[i][1], q[i][0]))) for i in highs],
            "end_r": r[-1],
            "path": {"x": [p[0] for p in q[::every]], "y": [p[1] for p in q[::every]], "t": times[::every]},
        }
    a, b = norm(start), v0 / w0
    q = [place(tr, i, "Free") for i in range(len(times))]
    gaps = [math.dist(p, (a * math.cos(w0 * s), b * math.sin(w0 * s))) for p, s in zip(q, times)]
    turn = [i for i, s in enumerate(times) if s <= 2 * math.pi / w0]
    out["bodies"]["Free"]["from_ellipse_first_turn_m"] = max(gaps[i] for i in turn)
    out["bodies"]["Free"]["from_ellipse_m"] = max(gaps)
    h = tr["hamiltonian"]
    out["energy"] = {"start": h[0], "end": h[-1]}
    return out


JOBS = {
    "MOON_TEST": moon_test,
    "MOON_MONTH": moon_month,
    "CENTRAL_FORCES": central_forces,
    "SHELL_ATTRACTS_AS_POINT_42": lambda: shell(42),
    "SHELL_ATTRACTS_AS_POINT_162": lambda: shell(162),
    "HOOKE_NEWTON_FALL_1679": hooke_newton_fall,
}


def main(argv):
    data = json.loads(OUT.read_text()) if OUT.exists() else {}
    for name in argv or JOBS:
        print("running", name, flush=True)
        data[name] = JOBS[name]()
        OUT.write_text(json.dumps(data, indent=1, sort_keys=True) + "\n")
        print("  done in", round(data[name]["seconds"], 1), "s", flush=True)


if __name__ == "__main__":
    main(sys.argv[1:])
