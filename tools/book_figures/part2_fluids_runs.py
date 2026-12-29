"""Run the worlds of Chapter 16 (Fluids) and reduce their runs to the figures the text quotes.

Each world in `worlds/book/` is written from its laws: a pair of rate equations (Euler's equation integrated along a
streamline, with continuity), or field equations on a grid stepped by the method of lines (Euler's equations averaged
over a shallow layer, the Navier-Stokes equation of a flow along a tube, Laplace's equation for a stream function
reached by relaxation, the advection of a dye). This script builds each world with the language, steps it on the
reference engine, reads its state, and writes the reductions, with the closed forms and the historical figures beside
them as checks, to `tools/book_figures/part2_fluids_runs.json`, which `part2_fluids.py` draws.

    python3 tools/book_figures/part2_fluids_runs.py                   # every world
    python3 tools/book_figures/part2_fluids_runs.py SILL_IN_A_STREAM  # one, merged into the file

A step that the language states once for a world (UPWIND_PULSE at three Courant numbers, the fine start of
TORRICELLI_TANK) is rewritten here in the program's own `step` line before the build; each entry records what was set.
"""

import json
import math
import re
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from simulation.language.analysis import run as language_run  # noqa: E402

OUT = Path(__file__).with_name("part2_fluids_runs.json")
WORLDS = ROOT / "worlds" / "book"
LINE = 0.0254 / 12  # the English line, a twelfth of the inch of 25.4 mm


def program(name, step=None, stop=None, cells=None, extra=None):
    path = WORLDS / f"{name}.scene"
    text = path.read_text()
    if step is not None:
        text = re.sub(r"^step .*$", f"step {step!r} s", text, count=1, flags=re.M)
    if stop is not None:
        text = re.sub(r"^stop at .*$", f"stop at {stop!r} s", text, count=1, flags=re.M)
    if cells is not None:
        text = re.sub(r"^  cells .*$", f"  cells {cells}", text, count=1, flags=re.M)
    for old, new in (extra or {}).items():
        text = text.replace(old, new)
    return path, text


def build(name, **kw):
    path, text = program(name, **kw)
    built = language_run.build(text, file=str(path), folder=path.parent)
    if not built.ok:  # a refusal: its messages, as the language gives them
        raise RuntimeError("; ".join(getattr(e, "message", str(e)) for e in built.errors) or built.reason)
    return built.scene


def equations(name, **kw):
    """Run a world of variables to its stop; return (names, trace) with trace rows (t, values...)."""
    scene = build(name, **kw)
    scene.run()
    world = list(scene.equation_worlds().values())[0]
    names = list(world.diff)
    rows = [[s] + list(y) for s, y, _z in world.trace]
    return names, rows


def field(name, **kw):
    scene = build(name, **kw)
    return list(scene.field_worlds().values())[0], scene._step_size.value


def step_to(fe, dt, t):
    n = int(round((t - fe.t) / dt))
    if n > 0:
        fe.run_steps(dt, n)


# --- the opening: a tank drains (Torricelli) ------------------------------------------------------------------


def torricelli_tank():
    g, h0 = 9.80665, 0.5
    jet = 0.7056 * math.pi * 0.0079375**2
    tank = math.pi * 0.15**2
    r = jet / tank
    names, rows = equations("TORRICELLI_TANK")
    il, iv = names.index("level") + 1, names.index("speed") + 1
    T = (1 / r) * math.sqrt(2 * h0 * (1 - r * r) / g)

    def quasi(t):
        return h0 * (1 - t / T) ** 2

    out = {"g": g, "h0": h0, "jet_area": jet, "tank_area": tank, "ratio": r, "empties": T,
           "t": [row[0] for row in rows], "level": [row[il] for row in rows], "speed": [row[iv] for row in rows]}
    out["quasi_level"] = [quasi(t) for t in out["t"]]
    out["level_150"] = out["level"][-1]
    out["quasi_150"] = quasi(150.0)
    out["largest_gap"] = max(abs(a - b) for a, b in zip(out["level"], out["quasi_level"]))
    # the speed against Torricelli's sqrt(2 g h) and against the law with the ratio of sections
    mid = min(range(len(rows)), key=lambda i: abs(rows[i][0] - 50.0))
    h, v = rows[mid][il], rows[mid][iv]
    out["at_50"] = {"t": rows[mid][0], "level": h, "speed": v, "torricelli": math.sqrt(2 * g * h),
                    "with_ratio": math.sqrt(2 * g * h / (1 - r * r))}
    # the start, stepped finely
    fn, fine = equations("TORRICELLI_TANK", step=0.0001, stop=0.03)
    il2, iv2 = fn.index("level") + 1, fn.index("speed") + 1
    vt = math.sqrt(2 * g * h0 / (1 - r * r))
    out["start"] = {"t": [row[0] for row in fine], "speed": [row[iv2] for row in fine], "v_torricelli": vt}
    for share in (0.9, 0.99):
        t_share = next(row[0] for row in fine if row[iv2] >= share * vt)
        out["start"][f"t_{int(share * 100)}"] = t_share
    # the closed form of the start with the level held: v = v_T tanh(v_T t (1 - r^2) / (2 L)), L = neck + r h0
    L = 0.0159 + r * h0
    out["start"]["inertia_length"] = L
    out["start"]["tanh"] = [vt * math.tanh(vt * t * (1 - r * r) / (2 * L)) for t in out["start"]["t"]]
    out["start"]["largest_gap_tanh"] = max(abs(a - b) for a, b in zip(out["start"]["speed"], out["start"]["tanh"]))
    return out


# --- 16.1: Bernoulli's tube --------------------------------------------------------------------------------------


def bernoulli_tube():
    g = 9.81
    head = 9 * 0.0254 + 7 * LINE
    bore = 7 * LINE
    holes = [11 / 5 * LINE, 17 / 5 * LINE, 5 * LINE]
    observed = [{"text": "a little more than one line", "lines": None},
                {"text": "six and two third lines", "lines": 20 / 3},
                {"text": "28 lines; by the theory about 29", "lines": 28.0}]
    names, rows = equations("BERNOULLI_TUBE_1738")
    out = {"head": head, "head_lines": head / LINE, "bore": bore, "tube": 4 * 0.0254 + 2 * LINE, "experiments": []}
    for k, d in enumerate(holes):
        n = (bore / d) ** 2
        iv = names.index(f"speed{k + 1}") + 1
        il = names.index(f"level{k + 1}") + 1
        w_end = next(row for row in rows if row[0] >= 0.2 - 1e-9)
        descent = w_end[iv] ** 2 / (2 * g)
        steady = math.sqrt(2 * g * head) / n
        t99 = next(row[0] for row in rows if row[iv] >= 0.99 * steady)
        out["experiments"].append({
            "hole_lines": d / LINE, "ratio_n": n, "law_lines": head / n**2 / LINE,
            "run_lines_at_0_2s": descent / LINE, "head_at_0_2s_lines": w_end[il] / LINE, "t_99": t99,
            "observed": observed[k], "t": [row[0] for row in rows][::5], "speed": [row[iv] for row in rows][::5],
            "head_fall_per_s_lines": (rows[0][il] - rows[-1][il]) / (rows[-1][0] - rows[0][0]) / LINE})
    return out


# --- 16.3: the sill ----------------------------------------------------------------------------------------------


def steady_depth(q, E, b, g, guess):
    """The subcritical root h of q^2/(2 h^2) + g (h + b) = E, by Newton's method from the guess."""
    h = guess
    for _ in range(60):
        f = q * q / (2 * h * h) + g * (h + b) - E
        df = -q * q / h**3 + g
        h -= f / df
    return h


def sill_run(cells, step):
    fe, _dt = field("SILL_IN_A_STREAM", cells=cells, step=step)
    step_to(fe, step, 200.0)
    g, b0, w, tau = 9.81, 0.02, 0.1, 20.0
    ramp = 1 - math.exp(-fe.t / tau)
    xs = [fe.grid.place(i)[0] for i in range(fe.N)]
    h, u = list(fe.values("level")), list(fe.values("flow"))
    b = [b0 * ramp * math.exp(-(x / w) ** 2) for x in xs]
    q = [a * c for a, c in zip(h, u)]
    E = [0.5 * c * c + g * (a + bb) for a, c, bb in zip(h, u, b)]
    q0, E0 = 0.1 * 0.3, 0.5 * 0.3**2 + g * 0.1
    hc = [steady_depth(q0, E0, bb, g, a) for bb, a in zip(b, h)]
    crest = min(range(len(xs)), key=lambda i: abs(xs[i]))
    return {"t": fe.t, "x": xs, "h": h, "u": u, "b": b, "q": q, "E": E, "h_closed": hc, "q0": q0, "E0": E0,
            "crest": {"x": xs[crest], "h": h[crest], "u": u[crest], "b": b[crest], "h_closed": hc[crest],
                      "E": E[crest], "q": q[crest]},
            "largest_E_gap": max(abs(e - E0) for e in E), "largest_q_gap": max(abs(v - q0) for v in q),
            "largest_h_gap": max(abs(a - c) for a, c in zip(h, hc)), "ramp_at_stop": ramp}


def sill_in_a_stream():
    fine = sill_run(600, 0.004)
    finer = sill_run(1200, 0.002)
    # on 300 cells, five to the sill's half-width, the solver's stability check (A10.38) refuses 0.004 s once the flow
    # over the sill has formed; the run at 0.002 s is recorded as it comes
    coarse = sill_run(300, 0.002)
    return sill_reduce(fine, finer, coarse)


def sill_reduce(fine, finer, coarse):
    keys = ("crest", "largest_E_gap", "largest_q_gap", "largest_h_gap", "t")
    out = {"fine": fine, "finer": {k: v for k, v in finer.items() if k in keys},
           "coarse": {k: v for k, v in coarse.items() if k in keys}}
    out["order_E"] = math.log2(fine["largest_E_gap"] / finer["largest_E_gap"])
    out["order_h"] = math.log2(fine["largest_h_gap"] / finer["largest_h_gap"])
    out["order_q"] = math.log2(fine["largest_q_gap"] / finer["largest_q_gap"])
    # thin the profile for the figure to |x| <= 0.6 m
    keep = [i for i, x in enumerate(fine["x"]) if abs(x) <= 0.6 + 1e-9]
    for key in ("x", "h", "u", "b", "q", "E", "h_closed"):
        fine[key] = [fine[key][i] for i in keep]
    return out


# --- 16.2: d'Alembert --------------------------------------------------------------------------------------------


def potential_flow(name, circle, cells=None):
    fe, dt = field(name) if cells is None else field(name, cells=cells)
    U, a = 1.0, 0.1
    history = []
    prev = list(fe.values("psi"))
    while fe.t < 160.0 - 1e-9:
        fe.run_steps(dt, 1000)
        now = list(fe.values("psi"))
        history.append([fe.t, max(abs(p - q) for p, q in zip(now, prev))])
        prev = now
    g = fe.grid
    n = g.shape[0]
    hx = g.h[0]
    psi = prev

    def at(i, j):
        return psi[i * g.strides[0] + j * g.strides[1]]

    def interp(x, y):
        fi, fj = (x - g.lo[0]) / hx, (y - g.lo[1]) / g.h[1]
        i, j = int(math.floor(fi)), int(math.floor(fj))
        s, r = fi - i, fj - j
        return ((1 - s) * (1 - r) * at(i, j) + s * (1 - r) * at(i + 1, j) + (1 - s) * r * at(i, j + 1)
                + s * r * at(i + 1, j + 1))

    def velocity(x, y, d=1e-3):
        return ((interp(x, y + d) - interp(x, y - d)) / (2 * d), -(interp(x + d, y) - interp(x - d, y)) / (2 * d))

    def contour_force(L, N=800):
        Fx = Fy = 0.0
        for side in range(4):
            for k in range(N):
                s, ds = -L + 2 * L * (k + 0.5) / N, 2 * L / N
                x, y, nx, ny = [(L, s, 1, 0), (-L, s, -1, 0), (s, L, 0, 1), (s, -L, 0, -1)][side]
                u, v = velocity(x, y)
                p = -0.5 * (u * u + v * v)  # Bernoulli, rho = 1, p measured from the stream's own pressure
                un = u * nx + v * ny
                Fx += -(p * nx + u * un) * ds
                Fy += -(p * ny + v * un) * ds
        return Fx, Fy

    out = {"cells": n - 1, "h": hx, "U": U, "a": a, "history": history}
    out["forces"] = [{"L": L, "Fx": f[0], "Fy": f[1]} for L in (0.2, 0.3, 0.4) for f in [contour_force(L)]]
    out["force_scale"] = 0.5 * U * U * 2 * a  # 1/2 rho U^2 times the width, rho = 1
    ring = 1.5
    rows = []
    for k in range(73):
        th = math.radians(5 * k)
        x, y = ring * a * math.cos(th), ring * a * math.sin(th)
        u, v = velocity(x, y)
        row = {"theta_deg": 5 * k, "cp": 1 - (u * u + v * v) / U**2}
        if circle:
            ur = U * (1 - 1 / ring**2) * math.cos(th)
            ut = -U * (1 + 1 / ring**2) * math.sin(th)
            row["cp_closed"] = 1 - (ur * ur + ut * ut) / U**2
            row["psi"] = interp(x, y)
            row["psi_closed"] = U * y * (1 - 1 / ring**2)
        rows.append(row)
    out["ring"] = {"r_over_a": ring, "rows": rows}
    if circle:
        out["ring"]["largest_cp_gap"] = max(abs(r["cp"] - r["cp_closed"]) for r in rows)
        out["ring"]["largest_psi_gap"] = max(abs(r["psi"] - r["psi_closed"]) for r in rows)
    else:
        # the pressure on the upstream half of the ring against the downstream half, at mirrored angles
        fore = {r["theta_deg"]: r["cp"] for r in rows}
        out["ring"]["fore_aft"] = [{"theta_deg": t, "upstream": fore[180 - t], "downstream": fore[t]}
                                   for t in range(0, 91, 15)]
    if cells is not None:  # a check of the grid: the reductions without the stream function itself
        return out
    # the stream function on the grid, for the streamlines, rounded to a micrometre-square per second
    out["psi_grid"] = {"lo": g.lo, "h": g.h, "n": n, "values": [round(v, 6) for v in psi]}
    return out


# --- 16.4: Poiseuille's tube --------------------------------------------------------------------------------------


def bessel(n, x, points=400):
    """J_n(x) by Bessel's integral (1/pi) int_0^pi cos(n t - x sin t) dt, the trapezoid rule on a periodic integrand
    (exact to rounding for these points at |x| < 60)."""
    total = 0.0
    for k in range(points):
        t = math.pi * (k + 0.5) / points
        total += math.cos(n * t - x * math.sin(t))
    return total / points


def bessel_zeros(count):
    zeros, x = [], 1.0
    while len(zeros) < count:
        if bessel(0, x) * bessel(0, x + 0.01) < 0:
            lo, hi = x, x + 0.01
            for _ in range(60):
                mid = (lo + hi) / 2
                if bessel(0, lo) * bessel(0, mid) <= 0:
                    hi = mid
                else:
                    lo = mid
            zeros.append((lo + hi) / 2)
        x += 0.01
    return zeros


def poiseuille_tube():
    mu, rho, R, L = 1.3059e-3, 999.70, 7.055e-5, 0.1005
    dp = 775 * 133.322
    nu = mu / rho
    umax = dp * R * R / (4 * mu * L)
    fe, dt = field("POISEUILLE_TUBE_1846")
    xs = [fe.grid.place(i)[0] for i in range(fe.N)]
    centre = min(range(fe.N), key=lambda i: abs(xs[i]))
    tau = R * R / nu
    zeros = bessel_zeros(12)

    def series(r, t):
        s = 1 - (r / R) ** 2
        for lam in zeros:
            s -= 8 * bessel(0, lam * r / R) / (lam**3 * bessel(1, lam)) * math.exp(-lam * lam * nu * t / (R * R))
        return umax * s

    profiles, centre_t = [], []
    for t in (0.0002, 0.0005, 0.001, 0.002, 0.004, 0.02):
        step_to(fe, dt, t)
        u = list(fe.values("speed"))
        profiles.append({"t": fe.t, "u": u, "closed": [series(abs(x), fe.t) for x in xs]})
    # the centre against time, from a second run
    fe2, _ = field("POISEUILLE_TUBE_1846")
    for k in range(1, 41):
        step_to(fe2, dt, k * 0.0002)
        centre_t.append([fe2.t, fe2.values("speed")[centre], series(abs(xs[centre]), fe2.t)])
    u = profiles[-1]["u"]
    # the flow: the integral of 2 pi r u over the section, read on the diameter as pi |x| u, by the trapezoid rule (the diameter covers each
    # ring twice, at x and at -x, which the factor pi in place of 2 pi takes into account)
    Q = 0.0
    for i in range(1, len(xs)):
        Q += 0.5 * (xs[i] - xs[i - 1]) * (math.pi * abs(xs[i]) * u[i] + math.pi * abs(xs[i - 1]) * u[i - 1])
    Qc = math.pi * dp * R**4 / (8 * mu * L)
    D_mm, L_mm = 2 * R * 1000, L * 1000
    K_run = Q * rho * 1e6 / (775 * D_mm**4 / L_mm)  # mg/s per (mm Hg mm^4 / mm)
    mean = Qc / (math.pi * R * R)
    return {"x": xs, "profiles": profiles, "centre": centre_t, "u_max_closed": umax, "tau": tau,
            "Q_run": Q, "Q_closed": Qc, "K_run": K_run, "K_poiseuille": 2495.224,
            "K_closed": Qc * rho * 1e6 / (775 * D_mm**4 / L_mm),
            "mu_from_K": mu * (Qc * rho * 1e6 / (775 * D_mm**4 / L_mm)) / 2495.224,
            "mean_speed": mean, "reynolds": rho * mean * 2 * R / mu,
            "entry_length_mm": 0.06 * rho * mean * 2 * R / mu * 2 * R * 1000,
            "largest_profile_gap": max(abs(a - b) for a, b in zip(u, profiles[-1]["closed"]))}


# --- 16.5: advection on a grid ------------------------------------------------------------------------------------


def advection():
    out = {"upwind": [], "refused": {}}
    for C in (0.25, 0.5, 0.8):
        dt = C * 0.01
        try:
            fe, _ = field("UPWIND_PULSE", step=dt)
        except Exception as error:  # record the refusal explicitly
            out["upwind"].append({"C": C, "refused": str(error)[:300]})
            continue
        step_to(fe, dt, 1.0)
        f = list(fe.values("dye"))
        D = 0.5 * 1.0 * 0.01 * (1 - C)
        out["upwind"].append({"C": C, "dt": dt, "steps": fe.steps, "dye": f, "width": fe.width("dye"),
                              "width_closed": math.sqrt(0.05**2 / 2 + 2 * D * fe.t), "t": fe.t, "peak": fe.peak("dye"),
                              "total": fe.total("dye"), "centre": fe.centre("dye")[0]})
    for label, name, dt, extra in (("upwind_C1.05", "UPWIND_PULSE", 0.0105, None),
                                   ("centred_euler_C0.5", "CENTRED_PULSE", 0.005,
                                    {"step 0.005 s\n": "step 0.005 s\ntheory newtonian\n  integrator forward_euler\n"}),
                                   ("centred_euler_C0.05", "CENTRED_PULSE", 0.0005,
                                    {"step 0.005 s\n": "step 0.0005 s\ntheory newtonian\n  integrator forward_euler\n"})):
        try:
            field(name, step=dt if extra is None else None, extra=extra)
            out["refused"][label] = None
        except Exception as error:
            out["refused"][label] = str(error)[:400]
    fe, dt = field("CENTRED_PULSE")
    step_to(fe, dt, 1.0)
    out["centred_rk4"] = {"C": 0.5, "dye": list(fe.values("dye")), "width": fe.width("dye"), "peak": fe.peak("dye"),
                          "total": fe.total("dye")}
    out["x"] = [fe.grid.place(i)[0] for i in range(fe.N)]
    out["start"] = [math.exp(-((x - 0.5) / 0.05) ** 2) for x in out["x"]]
    out["exact"] = [math.exp(-((x - 1.5) / 0.05) ** 2) for x in out["x"]]
    return out


WORKS = {
    "TORRICELLI_TANK": torricelli_tank,
    "BERNOULLI_TUBE_1738": bernoulli_tube,
    "SILL_IN_A_STREAM": sill_in_a_stream,
    "DALEMBERT_CYLINDER": lambda: potential_flow("DALEMBERT_CYLINDER", True),
    "DALEMBERT_EGG": lambda: potential_flow("DALEMBERT_EGG", False),
    "DALEMBERT_CYLINDER_48": lambda: potential_flow("DALEMBERT_CYLINDER", True, cells=48),
    "DALEMBERT_EGG_48": lambda: potential_flow("DALEMBERT_EGG", False, cells=48),
    "POISEUILLE_TUBE_1846": poiseuille_tube,
    "ADVECTION": advection,
}


def main(names):
    data = json.loads(OUT.read_text()) if OUT.exists() else {}
    for name in names or list(WORKS):
        start = time.time()
        data[name] = WORKS[name]()
        data[name]["seconds"] = round(time.time() - start, 1)
        data[name]["run_on"] = time.strftime("%Y-%m-%d")
        print(f"{name}: {time.time() - start:.0f} s", flush=True)
        OUT.write_text(json.dumps(data, indent=0, sort_keys=True) + "\n")


if __name__ == "__main__":
    main(sys.argv[1:])
