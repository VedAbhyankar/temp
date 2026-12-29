"""Run the worlds of Chapter 15 and reduce their runs to the numbers and curves the text and figures quote.

Each world in `worlds/book/` is written from its laws: bodies and coordinates, the Earth's pull from its centre, a
contact as a potential that acts only while two shapes overlap (a spring, a dashpot, Hertz's elastic energy), a floor
or a wall as a unilateral constraint held by a Lagrange multiplier, Coulomb's friction as a Rayleigh function of
degree one. The general solver forms the Lagrangian and steps it. The closed forms are computed here beside each run,
as checks; nothing below feeds a closed form back into a run.

    python3 tools/book_figures/part2_contact_runs.py                       # every world
    python3 tools/book_figures/part2_contact_runs.py COULOMB_TILTING_PLANE  # one, merged into the file

The worlds with a stiff contact (the bouncing ball, Hertz's steel balls) are run by their emitted step on doubles
(`emitted_runs.run_float`), as Chapter 9's pendulums are: the enclosed run widens through the contact. The others run
on the reference engine.
"""

import json
import math
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

from physics.gravitation import units  # noqa: E402
from simulation.language.analysis import run as language_run  # noqa: E402

OUT = Path(__file__).with_name("part2_contact_runs.json")
WORLDS = ROOT / "worlds" / "book"
GM = units.EARTH_GM.value
R_EARTH = 6371008.8  # the anchor Centre of every world, 6371008.8 m below the origin
G0 = GM / R_EARTH**2
LIVRE = 0.4895  # kg, the livre poids de marc, as the worlds take it
PIED = 0.3248394  # m, the pied du roi


def run(name):
    """The trajectory of the world's one action system on the reference engine."""
    path = WORLDS / f"{name}.scene"
    built = language_run.build(path.read_text(), file=str(path), folder=path.parent)
    scene = built.scene
    systems = list(scene._lagrangian.records)
    start = time.time()
    scene.run()
    tr = scene._lagrangian.trajectory(systems[0])
    tr["seconds"] = time.time() - start
    return tr


def run_emitted(name, every=1):
    from book_figures.emitted_runs import run_float

    start = time.time()
    rows = run_float(WORLDS / f"{name}.scene", every=every)
    rows["seconds"] = time.time() - start
    return rows


def crossing(t, y, level, rising=None, after=0.0):
    """The times where y crosses level (linear between samples), optionally only rising or falling ones."""
    out = []
    for i in range(1, len(t)):
        if t[i] <= after:
            continue
        a, b = y[i - 1] - level, y[i] - level
        if a == 0.0 and b == 0.0:
            continue
        if (a < 0.0 <= b and rising in (None, True)) or (a > 0.0 >= b and rising in (None, False)):
            s = a / (a - b)
            out.append(t[i - 1] + s * (t[i] - t[i - 1]))
    return out


def vertex(t, y, i):
    """The extremum of the parabola through the samples i - 1, i, i + 1: (time, value)."""
    t0, t1, t2 = t[i - 1], t[i], t[i + 1]
    y0, y1, y2 = y[i - 1], y[i], y[i + 1]
    d = (t0 - t1) * (t0 - t2) * (t1 - t2)
    a = (t2 * (y1 - y0) + t1 * (y0 - y2) + t0 * (y2 - y1)) / d
    b = (t2 * t2 * (y0 - y1) + t1 * t1 * (y2 - y0) + t0 * t0 * (y1 - y2)) / d
    c = y1 - a * t1 * t1 - b * t1
    tv = -b / (2 * a)
    return tv, a * tv * tv + b * tv + c


def thin(values, n=400):
    every = max(1, len(values) // n)
    return values[::every]


# --- 15.1 Coulomb's friction ---------------------------------------------------------------------------------


def coulomb_tilting_plane():
    tr = run("COULOMB_TILTING_PLANE")
    t = tr["times"]
    up = [row[0] for row in tr["q"]]
    start, turn = math.radians(20.0), math.radians(0.1)
    held = max(i for i in range(len(t)) if up[i] == up[0])
    slip_time = t[held]  # the last state at rest; the next step slides
    mu = 1 / 2.34
    closed = math.atan(mu)
    # The bed turns: a block held at the distance l from the hinge moves on a circle and needs m l (d theta/dt)^2
    # toward the hinge, which the weight supplies; the friction it needs is m g sin(theta) - m l w^2, so the
    # slip comes later by l w^2 / (g cos(theta)) in tan(theta), about 3e-7 of mu here.
    shift = 1.0 * turn**2 / (G0 * math.cos(closed)) / (1 + mu**2)  # in radians of tilt
    after = [i for i in range(held, len(t))]
    return {
        "seconds": round(tr["seconds"], 1), "step": 0.01, "mu": mu,
        "slip_time_run": slip_time, "slip_tilt_run_deg": math.degrees(start + turn * slip_time),
        "slip_tilt_next_deg": math.degrees(start + turn * t[held + 1]),
        "slip_tilt_closed_deg": math.degrees(closed), "slip_time_closed": (closed - start) / turn,
        "turning_shift_deg": math.degrees(shift),
        "t": thin(t), "up": thin(up),
        "tilt_deg": thin([math.degrees(start + turn * x) for x in t]),
        "slid_by_end": up[0] - up[-1], "end_time": t[-1],
        "after_t": [t[i] for i in after][::5], "after_up": [up[i] for i in after][::5],
    }  # fmt: skip


def coulomb_sled():
    tr = run("COULOMB_SLED")
    t = tr["times"]
    x = [row[0] for row in tr["q"]]
    two, four = crossing(t, x, 2 * PIED, rising=True)[0], crossing(t, x, 4 * PIED, rising=True)[0]
    sled, hanging, mu = 874 * LIVRE, 120 * LIVRE, 1 / 9.5
    # Closed form, the pull taken at sea level (the sled at 0.1 m, the weight 0.5 m below and falling 1.3 m):
    a = G0 * (hanging - mu * sled) / (sled + hanging)
    return {
        "seconds": round(tr["seconds"], 1), "step": 0.005, "mu": mu, "sled_kg": sled, "hanging_kg": hanging,
        "t_two_feet": two, "t_four_feet": four, "ratio_run": two / (four - two),
        "ratio_closed": 1 / (math.sqrt(2) - 1), "acceleration_closed": a,
        "t_two_closed": math.sqrt(2 * 2 * PIED / a), "t_four_closed": math.sqrt(2 * 4 * PIED / a),
        "t": thin(t), "x": thin(x), "foot": PIED,
    }  # fmt: skip


# --- 15.2 Restitution ----------------------------------------------------------------------------------------


def glass_ball_bounces():
    rows = run_emitted("GLASS_BALL_BOUNCES", every=1)
    t = rows["t"]
    h = [s[0] for s in rows["state"]]
    m = 0.021450616615127403
    v = [s[1] for s in rows["state"]]  # the emitted RK4 carries the rate of the coordinate
    # The contacts: h below zero. Each rise: the top of h between two contacts.
    downs = crossing(t, h, 0.0, rising=False)
    ups = crossing(t, h, 0.0, rising=True)
    tops = []
    for i in range(1, len(t) - 1):
        if h[i] > 0.0 and v[i - 1] > 0.0 >= v[i]:
            tops.append(vertex(t, h, i))
    # Speeds at the floor, in and out (interpolated in v at the crossings).
    def v_at(tc):
        i = next(k for k in range(1, len(t)) if t[k] >= tc)
        s = (tc - t[i - 1]) / (t[i] - t[i - 1])
        return v[i - 1] + s * (v[i] - v[i - 1])
    meets = [v_at(x) for x in downs]
    parts = [v_at(x) for x in ups]
    contacts = [b - a for a, b in zip(downs, ups)]
    deepest = []
    for a, b in zip(downs, ups):
        deepest.append(-min(h[i] for i in range(len(t)) if a <= t[i] <= b))
    e = 15 / 16
    k, c = 2.0e5, 2.6905582480393186
    omega = math.sqrt(k / m)
    zeta = c / (2 * math.sqrt(k * m))
    # A thinned curve of the run for the figure.
    every = max(1, len(t) // 1500)
    return {
        "seconds": round(rows["seconds"], 1), "step": rows["h"], "method": rows["method"],
        "tops": [{"t": a, "h": b} for a, b in tops], "downs": downs, "ups": ups,
        "meet_speeds": meets, "part_speeds": parts,
        "ratios": [-p / q for p, q in zip(parts, meets)],
        "rise_ratios": [tops[i + 1][1] / tops[i][1] for i in range(len(tops) - 1)],
        "flight_ratios": [(downs[i + 2] - ups[i + 1]) / (downs[i + 1] - ups[i]) for i in range(len(ups) - 2)],
        "contacts": contacts, "deepest": deepest,
        "e": e, "e_squared": e * e, "omega": omega, "zeta": zeta,
        "contact_closed": math.pi / (omega * math.sqrt(1 - zeta * zeta)),
        "first_meet_closed": -math.sqrt(2 * G0 * 0.5),
        "t": t[::every], "h": h[::every],
    }  # fmt: skip


# --- 15.4 Hertz ----------------------------------------------------------------------------------------------


HERTZ = {"E": 2.0e11, "nu": 0.3, "rho": 7850.0, "R": 0.025}
# the time to the deepest point in units of the deepest approach over the speed, (2/5) B(2/5, 1/2) = 1.471 637 6
HERTZ_HALF = 0.4 * math.gamma(0.4) * math.gamma(0.5) / math.gamma(0.9)


def hertz_closed(v):
    E, nu, rho, R = HERTZ["E"], HERTZ["nu"], HERTZ["rho"], HERTZ["R"]
    m = rho * 4 / 3 * math.pi * R**3
    ms, rs, es = m / 2, R / 2, E / (2 * (1 - nu * nu))
    a = (15 * ms * v * v / (16 * es * math.sqrt(rs))) ** 0.4
    return {"mass": m, "reduced_mass": ms, "reduced_radius": rs, "reduced_modulus": es, "approach": a,
            "time": 2 * HERTZ_HALF * a / v, "force": 4 / 3 * es * math.sqrt(rs) * a**1.5,
            "time_hertz_rule": 0.000024 * (R * 1000) * (v * 1000) ** -0.2}  # fmt: skip


def hertz_steel_balls():
    rows = run_emitted("HERTZ_STEEL_BALLS", every=1)
    t = rows["t"]
    names = rows["names"]
    out = {"seconds": round(rows["seconds"], 2), "step": rows["h"], "method": rows["method"], "pairs": {}}
    ms = hertz_closed(1.0)["reduced_mass"]
    for k, (name, v) in enumerate((("slow", 0.01), ("mid", 0.1), ("fast", 1.0))):
        gap = [s[2 * k + 1] for s in rows["state"]]
        rate = [s[6 + 2 * k + 1] / ms for s in rows["state"]]
        inn = crossing(t, gap, 0.0, rising=False)[0]
        out_ = crossing(t, gap, 0.0, rising=True)[0]
        deepest = min(range(len(t)), key=lambda i: gap[i])
        closed = hertz_closed(v)
        es, rs = closed["reduced_modulus"], closed["reduced_radius"]
        window = [i for i in range(len(t)) if inn - 2e-6 <= t[i] <= out_ + 2e-6]
        every = max(1, len(window) // 300)
        force = [4 / 3 * es * math.sqrt(rs) * max(-gap[i], 0.0) ** 1.5 for i in window][::every]
        out["pairs"][name] = {
            "speed": v, "contact_run": out_ - inn, "approach_run": -vertex(t, gap, deepest)[1],
            "parting_speed": rate[-1], "meeting_speed": rate[0],
            "closed": closed,
            "curve_t": [t[i] - inn for i in window][::every], "curve_force": force,
        }  # fmt: skip
    return out


# --- 15.3 Constraints ----------------------------------------------------------------------------------------


def ladder_leaves_the_wall():
    tr = run("LADDER_LEAVES_THE_WALL")
    t = tr["times"]
    x = [row[0] for row in tr["q"]]
    y = [row[1] for row in tr["q"]]
    tilt = [row[2] for row in tr["q"]]
    half = 1.5
    top_x = [a - half * math.cos(b) for a, b in zip(x, tilt)]
    top_y = [a + half * math.sin(b) for a, b in zip(y, tilt)]
    foot_y = [a - half * math.sin(b) for a, b in zip(y, tilt)]
    leave = next(i for i in range(len(t)) if top_x[i] > 1e-9)
    s = (0.0 - top_x[leave - 1]) / (top_x[leave] - top_x[leave - 1]) if top_x[leave - 1] < 0 else 0.0
    t_leave = t[leave - 1]  # the last state on the wall
    start_height = top_y[0]
    energy = tr.get("hamiltonian")
    # The wall's push is M times the middle's horizontal acceleration (p_x = M x_dot: the foot's and the top's turning
    # parts cancel). It falls through zero where the wall lets go: read it as dp_x/dt between states, and carry the
    # last four values on the wall to zero by a straight line.
    px = [row[0] for row in tr["p"]]
    mass = 15.0
    push = [((px[i + 1] - px[i]) / (t[i + 1] - t[i]), 0.5 * (t[i] + t[i + 1])) for i in range(len(t) - 1)]
    # The last state on the wall is found by the top's distance from it, which grows as the cube of the time after
    # the wall lets go, so it is found a step or two late; the push is read up to two steps before it and carried to
    # zero by the parabola through its last three values.
    on = [(f, tm) for f, tm in push if tm < t_leave - 2 * (t[1] - t[0])]
    (fa, ta), (fb, tb), (fc, tc) = on[-3], on[-2], on[-1]
    hh = tb - ta
    c2 = (fa - 2 * fb + fc) / (2 * hh * hh)
    c1 = (fc - fa) / (2 * hh)
    disc = c1 * c1 - 4 * c2 * fb
    roots = [tb + (-c1 + sg * math.sqrt(disc)) / (2 * c2) for sg in (1, -1)] if c2 != 0 else [tb - fb / c1]
    t_zero = min((r for r in roots if r > tb), key=lambda r: r - tb)
    j = next(i for i in range(len(t)) if t[i] >= t_zero)
    w = (t_zero - t[j - 1]) / (t[j] - t[j - 1])
    tilt_zero = tilt[j - 1] + w * (tilt[j] - tilt[j - 1])
    height_zero = top_y[j - 1] + w * (top_y[j] - top_y[j - 1])
    # After the wall lets go nothing pushes the ladder sideways: x_dot keeps the value it had there, the greatest it
    # reaches. Closed form with the pull at the ground: x_dot = l sin(theta) theta_dot, theta_dot^2 = 2 g l (s0 - s)
    # / (l^2 + k^2), k^2 = I/M = 1.5 m^2 for three equal masses at -l, 0, l, at s = 2/3 s0.
    s0 = math.sin(math.radians(60))
    s = 2 / 3 * s0
    theta_dot = math.sqrt(2 * G0 * half * (s0 - s) / (half**2 + 1.5))
    final_speed_closed = half * s * theta_dot
    return {
        "seconds": round(tr["seconds"], 1), "step": 0.0005,
        "leave_time": t_leave, "leave_height": top_y[leave - 1], "leave_tilt_deg": math.degrees(tilt[leave - 1]),
        "next_height": top_y[leave], "start_height": start_height,
        "closed_height": 2 / 3 * start_height,
        "closed_tilt_deg": math.degrees(math.asin(2 / 3 * math.sin(math.radians(60)))),
        "foot_y_max_gap": max(abs(f) for f in foot_y), "top_x_on_wall_max": max(abs(v) for v in top_x[:leave]),
        "push_zero_time": t_zero, "push_zero_height": height_zero, "push_zero_tilt_deg": math.degrees(tilt_zero),
        "final_speed_run": px[-1] / mass, "final_speed_closed": final_speed_closed,
        "push_start": push[0][0], "push_on": [f for f, _ in push][::8], "push_t": [tm for _, tm in push][::8],
        "energy_first": energy[0] if energy else None, "energy_last": energy[-1] if energy else None,
        "energy_spread": (max(energy) - min(energy)) if energy else None,
        "t": thin(t, 300), "top_x": thin(top_x, 300), "top_y": thin(top_y, 300),
        "x": thin(x, 300), "y": thin(y, 300), "tilt": thin(tilt, 300),
        "speed_x": [(x[i + 1] - x[i - 1]) / (t[i + 1] - t[i - 1]) for i in range(1, len(t) - 1)][::8],
        "speed_t": [t[i] for i in range(1, len(t) - 1)][::8],
    }  # fmt: skip


def pendulum_on_a_joint():
    tr = run("PENDULUM_ON_A_JOINT")
    t = tr["times"]
    names = tr["names"]
    print(names)
    cols = list(zip(*tr["q"]))
    energy = tr.get("hamiltonian")
    out = {"seconds": round(tr["seconds"], 1), "step": 0.002, "names": names}
    if "Bob.x" in names:
        bx, by = cols[names.index("Bob.x")], cols[names.index("Bob.y")]
        angle = [math.atan2(a, 2.0 - b) for a, b in zip(bx, by)]
        out["rod_length_spread"] = max(abs(math.hypot(a, 2.0 - b) - 1.0) for a, b in zip(bx, by))
    else:
        angle = cols[names.index("Bob.theta")]
    twin = cols[names.index("swing")]
    for label, series in (("joint", angle), ("angle", twin)):
        down = crossing(t, series, 0.0, rising=False)
        upc = crossing(t, series, 0.0, rising=True)
        out[label] = {"down": down, "up": upc, "period": 2 * (upc[0] - down[0]) if upc and down else None}
        if len(down) >= 2:
            out[label]["period"] = down[1] - down[0]
    out["largest_difference_rad"] = max(abs(a - b) for a, b in zip(angle, twin))
    g = G0 * (R_EARTH / (R_EARTH + 1.5)) ** 2
    k = complete_k(math.sin(math.radians(30)))
    out["period_closed"] = 4 * k * math.sqrt(1.0 / g)
    out["g_at_bob"] = g
    if energy:
        out["energy_spread"] = max(energy) - min(energy)
    return out


def complete_k(k):
    """K(k) by the arithmetic-geometric mean: pi / (2 agm(1, sqrt(1 - k^2)))."""
    a, b = 1.0, math.sqrt(1 - k * k)
    for _ in range(40):
        a, b = (a + b) / 2, math.sqrt(a * b)
    return math.pi / (2 * a)


WORKS = {
    "COULOMB_TILTING_PLANE": coulomb_tilting_plane,
    "COULOMB_SLED": coulomb_sled,
    "GLASS_BALL_BOUNCES": glass_ball_bounces,
    "HERTZ_STEEL_BALLS": hertz_steel_balls,
    "LADDER_LEAVES_THE_WALL": ladder_leaves_the_wall,
    "PENDULUM_ON_A_JOINT": pendulum_on_a_joint,
}


def main(names):
    data = json.loads(OUT.read_text()) if OUT.exists() else {}
    for name in names or list(WORKS):
        start = time.time()
        data[name] = WORKS[name]()
        print(f"{name}: {time.time() - start:.0f} s", flush=True)
        OUT.write_text(json.dumps(data, indent=1, sort_keys=True) + "\n")


if __name__ == "__main__":
    main(sys.argv[1:])
