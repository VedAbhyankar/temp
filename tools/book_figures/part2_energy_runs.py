"""Run the worlds of Chapter 13, "Vis viva and work", and reduce their runs to the figures the chapter quotes.

Each world in `worlds/book/` is written from its laws: bodies in the Earth's pull computed from the planet's mass, a
clay written as a Rayleigh function (a plastic medium that pushes back with its yield pressure over the area of
contact), air written as a Rayleigh function, an elastic floor written as a potential, beads on wires written as
places that are functions of one coordinate. The general solver forms each world's Lagrangian and steps it. This
script runs each world on the reference engine, reads the trajectory of its action system, and writes the
reductions, with the closed forms beside them as checks, to `tools/book_figures/part2_energy_runs.json`, which the
figures of `part2_energy.py` and the chapter's text read.

    python3 tools/book_figures/part2_energy_runs.py                    # every world (about fifteen minutes)
    python3 tools/book_figures/part2_energy_runs.py GRAVESANDE_CLAY    # one, merged into the file

The step of each world is its program's own; the rule is the solver's choice (A10.9): the fourth-order Runge-Kutta
rule for a world with a dissipation, a symplectic rule for one without.
"""

import json
import math
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from physics.gravitation import units  # noqa: E402
from simulation.language.analysis import run as language_run  # noqa: E402

OUT = Path(__file__).with_name("part2_energy_runs.json")
WORLDS = ROOT / "worlds" / "book"
GM = units.EARTH_GM.value
R_EARTH = units.EARTH_RADIUS.value

YIELD = 1.0e6  # Pa, the clay of GRAVESANDE_CLAY and EQUAL_MOMENTUM_CLAY
STOPPED = 0.002  # m/s: a ball counts as at rest in the clay once its speed (relative to the clay) falls below this


def run(name):
    path = WORLDS / f"{name}.scene"
    built = language_run.build(path.read_text(), file=str(path), folder=path.parent)
    if not built.ok:
        raise SystemExit(f"{name}: {built.errors}")
    scene = built.scene
    systems = list(scene._lagrangian.records)
    start = time.time()
    scene.run()
    tr = scene._lagrangian.trajectory(systems[0])
    tr["seconds"] = time.time() - start
    return tr


def potential(x, y, m):
    """The planet's potential energy of a mass m at (x, y), the centre straight below the origin."""
    return -GM * m / math.hypot(x, R_EARTH + y)


def g_at(height):
    return GM / (R_EARTH + height) ** 2


def crossing(t, f, df, level):
    """The first time f passes `level` (either way), by the cubic through the two bracketing states, and the
    interpolation weight; returns (time, i, s) with the crossing between rows i-1 and i at the fraction s."""
    for i in range(1, len(t)):
        if (f[i - 1] - level) * (f[i] - level) <= 0 and f[i - 1] != f[i]:
            h = t[i] - t[i - 1]
            lo, hi = 0.0, 1.0
            rising = f[i] > f[i - 1]
            for _ in range(80):
                s = (lo + hi) / 2
                v = cubic(s, h, f[i - 1], df[i - 1], f[i], df[i])
                if (v < level) == rising:
                    lo = s
                else:
                    hi = s
            s = (lo + hi) / 2
            return t[i - 1] + s * h, i, s
    return None


def cubic(s, h, p0, m0, p1, m1):
    h00, h10, h01, h11 = 2 * s**3 - 3 * s**2 + 1, s**3 - 2 * s**2 + s, -2 * s**3 + 3 * s**2, s**3 - s**2
    return h00 * p0 + h10 * h * m0 + h01 * p1 + h11 * h * m1


def at(t, f, df, hit):
    _, i, s = hit
    return cubic(s, t[i] - t[i - 1], f[i - 1], df[i - 1], f[i], df[i])


def lin(f, hit):
    """A velocity at a crossing, by the straight line between the two bracketing rows (its error is of the order
    of the step squared times the rate of the acceleration, below the figures quoted)."""
    _, i, s = hit
    return f[i - 1] + s * (f[i] - f[i - 1])


def cap(z, r):
    """The volume of a spherical cap of depth z cut from a ball of radius r."""
    return math.pi * z * z * (r - z / 3)


def bisect(f, lo, hi):
    for _ in range(200):
        mid = (lo + hi) / 2
        if f(lo) * f(mid) <= 0:
            hi = mid
        else:
            lo = mid
    return (lo + hi) / 2


def thin(values, every):
    return values[::every]


def columns(tr, body, masses):
    names = tr["names"]
    ix, iy = names.index(f"{body}.x"), names.index(f"{body}.y")
    m = masses[body]
    return ([r[ix] for r in tr["q"]], [r[iy] for r in tr["q"]],
            [r[ix] / m for r in tr["p"]], [r[iy] / m for r in tr["p"]])  # fmt: skip


# --- 's Gravesande's three heights ---------------------------------------------------------------------------

INCH = 0.0254
BALL_R = 0.01905  # an inch and a half across
SOLID = 8500 * 4 / 3 * math.pi * BALL_R**3  # the solid ball, brass of 8500 kg/m^3
# name: (weight in units of the lightest, height of the lowest point above the clay in inches, x of the centre)
BALLS = {"First9": (1, 9, 0.0), "Second9": (2, 9, 0.1), "Third9": (3, 9, 0.2), "Second18": (2, 18, 0.3),
         "Third18": (3, 18, 0.4), "First18": (1, 18, 0.5), "First27": (1, 27, 0.6), "First36": (1, 36, 0.7)}  # fmt: skip


def gravesande_clay():
    tr = run("GRAVESANDE_CLAY")
    t = tr["times"]
    out = {"step": t[1] - t[0], "seconds": round(tr["seconds"], 1), "method": "rk4 (the solver's choice)",
           "yield": YIELD, "radius": BALL_R, "solid_mass": SOLID, "hemisphere": 2 / 3 * math.pi * BALL_R**3,
           "balls": {}}  # fmt: skip
    masses = {b: SOLID * w / 3 for b, (w, _, _) in BALLS.items()}
    for body, (weight, inches, x0) in BALLS.items():
        m, h = masses[body], inches * INCH
        x, y, vx, vy = columns(tr, body, masses)
        hit = crossing(t, y, vy, BALL_R)  # the lowest point reaches the clay's surface
        v_in = -lin(vy, hit)  # the speed at entry
        i0 = hit[1]
        rest = next(i for i in range(i0, len(t)) if math.hypot(vx[i], vy[i]) < STOPPED)
        z = BALL_R - y[rest]
        volume = cap(z, BALL_R)
        # The closed form: the planet's work from the release to the depth z equals the clay's, p V(z).
        y0 = h + BALL_R
        z_closed = bisect(lambda d: potential(x0, y0, m) - potential(x0, BALL_R - d, m) - YIELD * cap(d, BALL_R),
                          1e-7, BALL_R)  # fmt: skip
        lo = max(0, i0 - 20)
        every = max(1, (rest + 40 - lo) // 200)
        out["balls"][body] = {
            "weight": weight, "mass": m, "inches": inches, "height": h, "entry_time": hit[0], "entry_speed": v_in,
            "closed_entry_speed": math.sqrt(2 * (potential(x0, y0, m) - potential(x0, BALL_R, m)) / m),
            "rest_time": t[rest], "rest_speed": math.hypot(vx[rest], vy[rest]), "depth": z, "depth_closed": z_closed,
            "mouth": 2 * math.sqrt(2 * BALL_R * z - z * z), "volume": volume, "volume_closed": cap(z_closed, BALL_R),
            "kinetic_at_entry": 0.5 * m * v_in**2, "planet_work_to_rest": potential(x0, y0, m) - potential(x0, y[rest], m),
            "clay_work": YIELD * volume, "final_depth": BALL_R - y[-1],
            "impact": {"t": thin([tt - hit[0] for tt in t[lo:rest + 40]], every),
                       "z": thin([BALL_R - yy for yy in y[lo:rest + 40]], every),
                       "v": thin([-vv for vv in vy[lo:rest + 40]], every)},
        }  # fmt: skip
    first = out["balls"]["First9"]
    for b in out["balls"].values():
        b["volume_ratio"] = b["volume"] / first["volume"]
        b["weight_height_ratio"] = b["weight"] * b["inches"] / 9
        b["weight_height_depth_ratio"] = b["mass"] * (b["height"] + b["depth"]) / (first["mass"] * (first["height"] + first["depth"]))
    return out


# --- Equal quantities of motion ------------------------------------------------------------------------------

M_HEAVY, M_LIGHT, M_CLAY = 0.6, 0.2, 0.94
R_HEAVY, R_LIGHT, R_CLAY = 0.0252, 0.0175, 0.05


def equal_momentum_clay():
    tr = run("EQUAL_MOMENTUM_CLAY")
    t = tr["times"]
    dt = t[1] - t[0]
    masses = {"Heavy": M_HEAVY, "Light": M_LIGHT, "Clay": M_CLAY, "HeavyPair": M_HEAVY, "LightPair": M_LIGHT}
    c = {b: columns(tr, b, masses) for b in masses}
    out = {"step": dt, "seconds": round(tr["seconds"], 1), "method": "rk4 (the solver's choice)", "balls": {}}
    for body, r in (("Heavy", R_HEAVY), ("Light", R_LIGHT)):
        x, _, vx, _ = c[body]
        depth = [r + xx for xx in x]  # the bed's surface is the line x = 0
        hit = crossing(t, depth, vx, 0.0)
        i0 = hit[1]
        rest = next(i for i in range(i0, len(t)) if abs(vx[i]) < STOPPED)
        m = masses[body]
        force = [-(m * vx[i + 1] - m * vx[i - 1]) / (2 * dt) for i in range(1, len(t) - 1)]  # the clay's push
        lo, hi = max(1, i0 - 30), min(len(t) - 2, rest + 60)
        every = max(1, (hi - lo) // 300)
        z = depth[-1]  # at the end of the run, where the ball has come to rest (no weight pulls it on)
        # The areas under the push read from the run, by the trapezoid rule over every step from the entry to the
        # end of the run: against the time (the impulse) and against the depth (the work).
        area_t = area_z = 0.0
        for i in range(i0 + 1, len(t) - 1):
            f0, f1 = force[i - 2], force[i - 1]
            area_t += 0.5 * (f0 + f1) * (t[i] - t[i - 1])
            area_z += 0.5 * (f0 + f1) * (depth[i] - depth[i - 1])
        out["balls"][body] = {
            "mass": m, "radius": r, "speed": vx[0], "momentum": m * vx[0], "kinetic": 0.5 * m * vx[0] ** 2,
            "entry_time": hit[0], "rest_time": t[rest], "contact_time": t[rest] - hit[0], "depth": z,
            "volume": cap(z, r), "volume_closed": 0.5 * m * vx[0] ** 2 / YIELD,
            "impulse": m * (vx[0] - vx[-1]), "work": 0.5 * m * (vx[0] ** 2 - vx[-1] ** 2), "final_speed": vx[-1],
            "area_time": area_t, "area_depth": area_z,
            "trace": {"t": thin([t[i] - hit[0] for i in range(lo, hi)], every),
                      "z": thin([max(0.0, depth[i]) for i in range(lo, hi)], every),
                      "force": thin([force[i - 1] for i in range(lo, hi)], every)},
        }  # fmt: skip
    # The pair against the free clay ball.
    xc, _, vc, _ = c["Clay"]
    xh, _, vh, _ = c["HeavyPair"]
    xl, _, vl, _ = c["LightPair"]
    zh = [R_HEAVY + R_CLAY - (b - a) for a, b in zip(xh, xc)]
    zl = [R_LIGHT + R_CLAY - (b - a) for a, b in zip(xc, xl)]
    k = [0.5 * M_HEAVY * a**2 + 0.5 * M_LIGHT * b**2 + 0.5 * M_CLAY * cc**2 for a, b, cc in zip(vh, vl, vc)]
    every = max(1, len(t) // 400)
    out["pair"] = {
        "final_velocities": {"heavy": vh[-1], "light": vl[-1], "clay": vc[-1]},
        "largest_clay_speed": max(abs(v) for v in vc), "clay_displacement": xc[-1] - xc[0],
        "depth_heavy": zh[-1], "depth_light": zl[-1], "volume_heavy": cap(zh[-1], R_HEAVY),
        "volume_light": cap(zl[-1], R_LIGHT), "kinetic_start": k[0], "kinetic_end": k[-1],
        "momentum_start": M_HEAVY * vh[0] + M_LIGHT * vl[0] + M_CLAY * vc[0],
        "momentum_end": M_HEAVY * vh[-1] + M_LIGHT * vl[-1] + M_CLAY * vc[-1],
        "trace": {"t": thin(t, every), "zh": thin([max(0.0, z) for z in zh], every),
                  "zl": thin([max(0.0, z) for z in zl], every), "vc": thin(vc, every),
                  "vh": thin(vh, every), "vl": thin(vl, every)},
    }  # fmt: skip
    return out


# --- Two wires ------------------------------------------------------------------------------------------------

BEAD_M, WIRE_R, TOP = 0.0027, 1.0, 2.0
K_AIR = 0.5 * 1.204 * 0.47 * math.pi * 0.02**2


def wire_place(kind, q):
    if kind == "line":
        return q / math.sqrt(2), TOP - q / math.sqrt(2)
    return WIRE_R - WIRE_R * math.cos(q), TOP - WIRE_R * math.sin(q)


def two_wires_work():
    tr = run("TWO_WIRES_WORK")
    t = tr["times"]
    names = tr["names"]
    out = {"step": t[1] - t[0], "seconds": round(tr["seconds"], 1), "method": "rk4 (the solver's choice)",
           "mass": BEAD_M, "k_air": K_AIR, "beads": {}}  # fmt: skip
    w_closed = potential(0.0, TOP, BEAD_M) - potential(WIRE_R, TOP - WIRE_R, BEAD_M)
    out["weight_work_closed"] = w_closed
    for coord, kind, air in (("along", "line", False), ("turn", "circle", False), ("along_air", "line", True),
                             ("turn_air", "circle", True)):  # fmt: skip
        i = names.index(coord)
        q = [r[i] for r in tr["q"]]
        scale = 1.0 if kind == "line" else WIRE_R**2  # p = m |dr/dq|^2 q-dot
        qd = [r[i] / (BEAD_M * scale) for r in tr["p"]]
        end = math.sqrt(2) * WIRE_R if kind == "line" else math.pi / 2
        hit = crossing(t, q, qd, end)
        n = hit[1]
        speed_factor = 1.0 if kind == "line" else WIRE_R
        v_b = lin(qd, hit) * speed_factor
        # The line integrals along the run's own path, by the trapezoid rule over the recorded states.
        # The last row is the state at B itself, the crossing, so that the sums stop there.
        qs = q[:n] + [end]
        ts = t[:n] + [hit[0]]
        xs, ys = zip(*(wire_place(kind, qq) for qq in qs))
        speeds = [abs(v) * speed_factor for v in qd[:n]] + [abs(v_b)]
        w_weight = 0.0
        w_air = 0.0
        for j in range(1, n + 1):
            fx0, fy0 = gravity(xs[j - 1], ys[j - 1])
            fx1, fy1 = gravity(xs[j], ys[j])
            w_weight += 0.5 * ((fx0 + fx1) * (xs[j] - xs[j - 1]) + (fy0 + fy1) * (ys[j] - ys[j - 1]))
            if air:
                w_air -= 0.5 * K_AIR * (speeds[j - 1] ** 3 + speeds[j] ** 3) * (ts[j] - ts[j - 1])
        every = max(1, n // 200)
        out["beads"][coord] = {
            "wire": kind, "air": air, "time": hit[0], "speed": v_b, "kinetic": 0.5 * BEAD_M * v_b**2,
            "weight_work_path": w_weight, "air_work_path": w_air, "path_length": end if kind == "line" else
            math.pi / 2 * WIRE_R, "trace": {"t": thin(ts, every), "x": thin(list(xs), every),
                                            "y": thin(list(ys), every), "speed": thin(speeds, every)},
        }  # fmt: skip
        out["beads"][coord]["air_work_from_energy"] = out["beads"][coord]["kinetic"] - w_closed
    return out


def gravity(x, y):
    r = math.hypot(x, R_EARTH + y)
    f = -GM * BEAD_M / r**3
    return f * x, f * (R_EARTH + y)


# --- Leibniz's pound and four pounds -------------------------------------------------------------------------

POUND, FOOT = 0.45359237, 0.3048


def leibniz_pound_and_foot():
    tr = run("LEIBNIZ_POUND_AND_FOOT")
    t = tr["times"]
    masses = {"Pound": POUND, "FourPounds": 4 * POUND}
    out = {"step": t[1] - t[0], "seconds": round(tr["seconds"], 1), "bodies": {}}
    for body, h, x0 in (("Pound", 4 * FOOT, 0.0), ("FourPounds", FOOT, 0.3)):
        m = masses[body]
        x, y, vx, vy = columns(tr, body, masses)
        hit = crossing(t, y, vy, 0.0)
        v = -lin(vy, hit)
        n = hit[1]
        top = max(range(n, len(t)), key=lambda i: y[i])
        closed = math.sqrt(2 * (potential(x0, h, m) - potential(x0, 0.0, m)) / m)
        every = max(1, len(t) // 300)
        out["bodies"][body] = {
            "mass": m, "height": h, "floor_time": hit[0], "speed": v, "closed_speed": closed, "momentum": m * v,
            "vis_viva": m * v * v, "kinetic": 0.5 * m * v * v, "height_regained": y[top], "time_of_top": t[top],
            "trace": {"t": thin(t, every), "y": thin(y, every)},
        }  # fmt: skip
    a, b = out["bodies"]["Pound"], out["bodies"]["FourPounds"]
    out["momentum_ratio"] = a["momentum"] / b["momentum"]
    out["speed_ratio"] = a["speed"] / b["speed"]
    out["vis_viva_ratio"] = a["vis_viva"] / b["vis_viva"]
    return out


WORLDS_RUN = {
    "GRAVESANDE_CLAY": gravesande_clay,
    "EQUAL_MOMENTUM_CLAY": equal_momentum_clay,
    "TWO_WIRES_WORK": two_wires_work,
    "LEIBNIZ_POUND_AND_FOOT": leibniz_pound_and_foot,
}


def main(names):
    for name in names or WORLDS_RUN:
        print(f"running {name} ...", flush=True)
        result = WORLDS_RUN[name]()
        result["run_on"] = time.strftime("%Y-%m-%d")
        data = json.loads(OUT.read_text()) if OUT.exists() else {}  # read late: another world may have been merged
        data[name] = result
        OUT.write_text(json.dumps(data, indent=1) + "\n")
        print(f"  done in {result['seconds']} s", flush=True)


if __name__ == "__main__":
    main(sys.argv[1:])
