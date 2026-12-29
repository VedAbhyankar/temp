"""Run the worlds of Chapter 14 and reduce their runs to the figures the text quotes.

Each world in `worlds/book/` writes a rigid body as point masses whose places are functions of three angles of the
body (Euler's angles about z, x and z; the columns of the turning are lets of the program), and states the forces on
them as potentials: none for a free body, the Earth's pull from its centre for the top, the Earth's pull on each lump
of the Moon. The general solver forms the Lagrangian from the lumps' speeds and steps it; no equation of a rigid body
is written anywhere. This script runs each world on the reference engine, reads the trajectory of its action system,
and writes the reductions, with the closed forms beside them as checks, to `tools/book_figures/part2_rigid_runs.json`,
which the figures of `part2_rigid.py` read.

    python3 tools/book_figures/part2_rigid_runs.py                    # every world
    python3 tools/book_figures/part2_rigid_runs.py SPIN_MIDDLE_AXIS   # one, merged into the file

The reading of a run is geometry and kinematics only: the lumps' places and velocities are the system's own (its
places and the velocities of its coordinates from the momenta); the angular momentum is the sum of m r x v over the
lumps, the energy the sum of m v.v/2, and the angular velocity the rates of the three angles combined along their
axes. The closed forms (Euler's equations solved in Jacobi's elliptic functions, the top's steady precession, the
libration's small-swing period) are computed here as checks and printed beside the run.
"""

import json
import math
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from simulation.language.analysis import run as language_run  # noqa: E402

OUT = Path(__file__).with_name("part2_rigid_runs.json")
WORLDS = ROOT / "worlds" / "book"


# --- running and reading ------------------------------------------------------------------------------------------


def run(name):
    """The world's run: its system, its trajectory, and the seconds it took."""
    path = WORLDS / f"{name}.scene"
    built = language_run.build(path.read_text(), file=str(path), folder=path.parent)
    scene = built.scene
    system_name = list(scene._lagrangian.records)[0]
    record = scene._lagrangian.records[system_name]
    start = time.time()
    scene.run()
    trajectory = scene._lagrangian.trajectory(system_name)
    trajectory["seconds"] = time.time() - start
    trajectory["method"] = record.method
    return record.system, trajectory


def lumps(system, trajectory):
    """Per row: the coordinates, their rates, the lumps' places and velocities (floats)."""
    pm = trajectory["parameters"]
    masses = [pm[k] for k in sorted((k for k in pm if k[0] == "m" and k[1:].isdigit()), key=lambda k: int(k[1:]))]
    rows = []
    for t, q, p in zip(trajectory["times"], trajectory["q"], trajectory["p"]):
        q_dot = [float(x) for x in system.velocities(q, p, t)]
        places = [list(map(float, r)) for r in system.places(q, t)]
        velocities, _ = system._motion(q, q_dot, t, False)
        velocities = [list(map(float, v)) for v in velocities]
        rows.append((t, q, q_dot, places, velocities))
    return masses, rows


def cross(a, b):
    return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def norm(a):
    return math.sqrt(dot(a, a))


def columns(phi, theta, psi):
    """The body's three axes in space: the columns of R = Rz(phi) Rx(theta) Rz(psi)."""
    cf, sf, ct, st, cp, sp = math.cos(phi), math.sin(phi), math.cos(theta), math.sin(theta), math.cos(psi), math.sin(psi)
    c1 = [cf * cp - sf * ct * sp, sf * cp + cf * ct * sp, st * sp]
    c2 = [-cf * sp - sf * ct * cp, -sf * sp + cf * ct * cp, st * cp]
    c3 = [sf * st, -cf * st, ct]
    return c1, c2, c3


def angular_velocity(phi, theta, psi, rates):
    """omega in space: phi' along z, theta' along the line of nodes, psi' along the body's third axis."""
    dphi, dtheta, dpsi = rates
    node = [math.cos(phi), math.sin(phi), 0.0]
    c3 = columns(phi, theta, psi)[2]
    return [dtheta * node[i] + dpsi * c3[i] + (dphi if i == 2 else 0.0) for i in range(3)]


def zero_crossings(t, y):
    """The times where y changes sign, each by the parabola through the three samples nearest it."""
    out = []
    for i in range(1, len(y) - 1):
        if (y[i - 1] > 0) != (y[i] > 0):
            j = i if abs(y[i]) < abs(y[i - 1]) else i - 1
            j = min(max(j, 1), len(y) - 2)
            x0, x1, x2 = t[j - 1], t[j], t[j + 1]
            a, b, c = y[j - 1], y[j], y[j + 1]
            lo, hi = t[i - 1], t[i]
            f = lambda s: (a * (s - x1) * (s - x2) / ((x0 - x1) * (x0 - x2)) + b * (s - x0) * (s - x2) / ((x1 - x0) * (x1 - x2))  # noqa: E731
                           + c * (s - x0) * (s - x1) / ((x2 - x0) * (x2 - x1)))
            flo = f(lo)
            for _ in range(80):
                mid = 0.5 * (lo + hi)
                if (f(mid) > 0) == (flo > 0):
                    lo = mid
                else:
                    hi = mid
            out.append(0.5 * (lo + hi))
    return out


# --- closed forms -------------------------------------------------------------------------------------------------


def complete_k(k):
    """K(k) = pi / (2 AGM(1, sqrt(1 - k^2))), Gauss's arithmetic-geometric mean."""
    a, b = 1.0, math.sqrt(1.0 - k * k)
    for _ in range(40):  # the means agree to the last bit within a few steps; forty is ample
        a, b = 0.5 * (a + b), math.sqrt(a * b)
    return math.pi / (2.0 * a)


def euler_free(I, energy, l2):
    """Euler's equations for I1 < I2 < I3 solved in Jacobi's functions (Landau and Lifshitz, Mechanics, sec. 37):
    the modulus k, the rate nu of the argument, and which axis the polhode circles."""
    i1, i2, i3 = I
    if l2 > 2 * energy * i2:  # round the axis of greatest moment: omega_1 ~ cn, omega_2 ~ sn, omega_3 ~ dn
        k2 = (i2 - i1) * (2 * energy * i3 - l2) / ((i3 - i2) * (l2 - 2 * energy * i1))
        nu = math.sqrt((i3 - i2) * (l2 - 2 * energy * i1) / (i1 * i2 * i3))
        about = "greatest"
    else:  # round the axis of least moment: omega_3 ~ cn, omega_2 ~ sn, omega_1 ~ dn
        k2 = (i3 - i2) * (l2 - 2 * energy * i1) / ((i2 - i1) * (2 * energy * i3 - l2))
        nu = math.sqrt((i2 - i1) * (2 * energy * i3 - l2) / (i1 * i2 * i3))
        about = "least"
    k = math.sqrt(k2)
    big_k = complete_k(k)
    return {"k": k, "nu": nu, "K": big_k, "about": about, "half_period": 2 * big_k / nu, "period": 4 * big_k / nu}


# --- the free bodies ------------------------------------------------------------------------------------------------

# The chart's moments (x, y, z) of each world, as its program places the lumps.
FREE = {
    "SPIN_LEAST_AXIS": (0.01, 0.03, 0.02),
    "SPIN_MIDDLE_AXIS": (0.02, 0.03, 0.01),
    "SPIN_GREATEST_AXIS": (0.03, 0.01, 0.02),
}


def free_body(name):
    system, tr = run(name)
    chart_I = FREE[name]
    order = sorted(range(3), key=lambda i: chart_I[i])  # chart axes of least, middle, greatest moment
    I = [chart_I[i] for i in order]
    masses, rows = lumps(system, tr)
    t, Lb, wb, ws, energies, lnorm, lspace, along, thetas = [], [], [], [], [], [], [], [], []
    for time_, q, q_dot, places, velocities in rows:
        L = [0.0, 0.0, 0.0]
        e = 0.0
        for m, r, v in zip(masses, places, velocities):
            c = cross(r, v)
            L = [L[i] + m * c[i] for i in range(3)]
            e += 0.5 * m * dot(v, v)
        cols = columns(*q)
        w = angular_velocity(q[0], q[1], q[2], q_dot)
        lb_chart = [dot(L, c) for c in cols]
        wb_chart = [dot(w, c) for c in cols]
        t.append(time_)
        Lb.append([lb_chart[i] for i in order])
        wb.append([wb_chart[i] for i in order])
        ws.append(w)
        energies.append(e)
        lnorm.append(norm(L))
        lspace.append(L)
        along.append(dot(w, L) / norm(L))
        thetas.append(q[1])
    e0, l0 = energies[0], lnorm[0]
    closed = euler_free(I, e0, l0 * l0)
    middle = [row[1] for row in Lb]
    crossings = zero_crossings(t, middle)
    gaps = [b - a for a, b in zip(crossings, crossings[1:])]
    spin = max(wb[0], key=abs)
    axis = {"SPIN_LEAST_AXIS": 0, "SPIN_MIDDLE_AXIS": 1, "SPIN_GREATEST_AXIS": 2}[name]
    i1, i2, i3 = I
    if axis == 0:
        linear = 2 * math.pi / (spin * math.sqrt((i2 - i1) * (i3 - i1) / (i2 * i3)))
    elif axis == 2:
        linear = 2 * math.pi / (spin * math.sqrt((i3 - i1) * (i3 - i2) / (i1 * i2)))
    else:
        linear = None
        growth = spin * math.sqrt((i2 - i1) * (i3 - i2) / (i1 * i3))
    out = {
        "method": tr["method"], "step": t[1] - t[0], "seconds": round(tr["seconds"], 1), "moments": I,
        "start_omega_body": wb[0], "energy_start": e0, "energy_spread": max(energies) - min(energies),
        "L_start": l0, "L_spread": max(lnorm) - min(lnorm),
        "L_space_drift": max(norm([a - b for a, b in zip(L, lspace[0])]) for L in lspace),
        "omega_along_L": {"closed": 2 * e0 / l0, "least": min(along), "greatest": max(along)},
        "theta_range": [min(thetas), max(thetas)],
        "crossings": crossings, "gaps": gaps, "closed": closed,
        "H_spread": max(tr["hamiltonian"]) - min(tr["hamiltonian"]),
    }
    if linear is not None:
        out["period_linear"] = linear
        out["period_run"] = [a + b for a, b in zip(gaps, gaps[1:])][::2]
    else:
        out["growth_rate"] = growth
    every = max(1, len(t) // 2400)
    out["series"] = {"t": t[::every], "L_body": Lb[::every], "omega_body": wb[::every],
                     "omega_space": ws[::every]}  # fmt: skip
    return out



# --- Lagrange's top -----------------------------------------------------------------------------------------------

GM_EARTH, R_EARTH = 3.986004418e14, 6371008.8  # the programs' Earth
TOP = {"lump": 0.03, "ring": 0.03, "up": 0.04, "spin": 150.0, "lean": math.radians(30)}


def top_constants():
    lump, ring, up = TOP["lump"], TOP["ring"], TOP["up"]
    mass = 3 * lump
    i3 = 3 * lump * ring**2
    i1 = 3 * lump * (ring**2 / 2 + up**2)
    g = GM_EARTH / (R_EARTH + up * math.cos(TOP["lean"])) ** 2  # the pull at the centre of mass at the start
    return mass, i1, i3, g, mass * g * up


def top_closed():
    """Lagrange's solution for the top let go with its axis at rest (u = cos theta): the turning points u0, u1,
    the period of the nodding 4K(k)/sqrt(beta (u2 - u1)), the mean precession, and the steady and gyroscopic rates."""
    mass, i1, i3, g, mgl = top_constants()
    w3 = TOP["spin"]
    u0 = math.cos(TOP["lean"])
    a = i3 * w3 / i1
    beta = 2 * mgl / i1
    disc = math.sqrt(a**4 - 4 * beta * (a * a * u0 - beta))
    u1, u2 = (a * a - disc) / (2 * beta), (a * a + disc) / (2 * beta)
    k = math.sqrt((u0 - u1) / (u2 - u1))
    nod = 4 * complete_k(k) / math.sqrt(beta * (u2 - u1))
    # mean of phi' = a (u0 - u) / (1 - u^2) over a nod, with u = u1 + (u0 - u1) sin^2 s, du / sqrt(f) = 2 ds / sqrt(beta (u2 - u))
    n = 20000
    num = den = 0.0
    for j in range(n):
        s = (j + 0.5) * (math.pi / 2) / n
        u = u1 + (u0 - u1) * math.sin(s) ** 2
        dt = 2.0 / math.sqrt(beta * (u2 - u))
        num += a * (u0 - u) / (1 - u * u) * dt
        den += dt
    A, B, C = i1 * u0, -i3 * w3, mgl
    slow = (-B - math.sqrt(B * B - 4 * A * C)) / (2 * A)
    return {"I1": i1, "I3": i3, "g": g, "mgl": mgl, "u0": u0, "u1": u1, "u2": u2, "k": k,
            "theta_low": math.degrees(math.acos(u0)), "theta_high": math.degrees(math.acos(u1)),
            "nod_period": nod, "mean_precession": num / den, "steady_slow": slow,
            "steady_fast": (-B + math.sqrt(B * B - 4 * A * C)) / (2 * A), "gyroscopic": mgl / (i3 * w3),
            "nod_rate_fast_top": i3 * w3 / i1}  # fmt: skip


def turning_points(t, y, kind):
    """The times and values of the samples' local extrema (kind 'max' or 'min'), each by the parabola through three."""
    out = []
    for i in range(1, len(y) - 1):
        if (kind == "max" and y[i - 1] < y[i] >= y[i + 1]) or (kind == "min" and y[i - 1] > y[i] <= y[i + 1]):
            a, b, c = y[i - 1], y[i], y[i + 1]
            h = t[i] - t[i - 1]
            den = a - 2 * b + c
            s = 0.5 * (a - c) / den if den else 0.0
            out.append((t[i] + s * h, b - 0.25 * (a - c) * s))
    return out


def top(name):
    system, tr = run(name)
    t = tr["times"]
    rows = [(time_, q, [float(x) for x in system.velocities(q, p, time_)]) for time_, q, p in zip(t, tr["q"], tr["p"])]
    theta = [math.degrees(q[1]) for _, q, _ in rows]
    phi = [q[0] for _, q, _ in rows]
    phi_rate = [qd[0] for _, _, qd in rows]
    spin = [qd[2] + qd[0] * math.cos(q[1]) for _, q, qd in rows]  # omega along the axis, psi' + phi' cos(theta)
    h = tr["hamiltonian"]
    out = {"method": tr["method"], "step": t[1] - t[0], "seconds": round(tr["seconds"], 1), "closed": top_closed(),
           "theta_range": [min(theta), max(theta)], "energy_spread": max(h) - min(h),
           "spin_range": [min(spin), max(spin)]}  # fmt: skip
    highs = turning_points(t, theta, "max")
    lows = turning_points(t, theta, "min")
    out["theta_highs"], out["theta_lows"] = highs, lows
    if "RELEASED" in name and len(lows) >= 2:
        # whole nods from the start (a low, theta = 30 degrees at t = 0) to the last low
        nods = len(lows)
        span = lows[-1][0]
        out["nod_period_run"] = span / nods
        i = next(j for j in range(len(t)) if t[j] >= span)
        s = (span - t[i - 1]) / (t[i] - t[i - 1])
        phi_end = phi[i - 1] + s * (phi[i] - phi[i - 1])  # phi' is near zero at a low: the line through two steps
        out["mean_precession_run"] = (phi_end - phi[0]) / span
        out["nods_counted"] = nods
    out["mean_precession_whole_run"] = (phi[-1] - phi[0]) / (t[-1] - t[0])
    every = max(1, len(t) // 1500)
    c1 = [columns(q[0], q[1], q[2])[2] for _, q, _ in rows[::every]]
    out["series"] = {"t": t[::every], "theta": theta[::every], "phi": phi[::every], "phi_rate": phi_rate[::every],
                     "axis": c1}  # fmt: skip
    return out



# --- the Moon's libration ------------------------------------------------------------------------------------------

MOON = {"gm": 3.986004355e14, "earth": 5.972168399682365e24, "moon": 7.345789248310685e22, "gamma": 227.7317e-6,
        "a": 3.844e8}  # fmt: skip


def libration_closed(amplitude, a_orbit):
    """The small swing of the long axis about the line to the Earth, phi'' = -(3/2) (GM/r^3) gamma sin 2 phi on a
    circle of radius r: 2 pi / sqrt(3 gamma GM / r^3), and the pendulum's period at the amplitude 2 phi0 in 2 phi."""
    omega = math.sqrt(3 * MOON["gamma"] * MOON["gm"] / a_orbit**3)
    small = 2 * math.pi / omega
    k = math.sin(amplitude)  # the pendulum in the angle 2 phi, amplitude 2 phi0: k = sin(phi0)
    return {"omega": omega, "small_swing_days": small / 86400, "at_amplitude_days": 4 * complete_k(k) / omega / 86400}


def fit_period(t, y, guess, monthly):
    """The angular frequency w that best fits y by a cos(w t) + b sin(w t) + c + the monthly terms
    (cos and sin of `monthly` t), by least squares at each w and a golden-section search over w."""

    def residual(w):
        cols = [[math.cos(w * x) for x in t], [math.sin(w * x) for x in t], [1.0] * len(t),
                [math.cos(monthly * x) for x in t], [math.sin(monthly * x) for x in t]]  # fmt: skip
        n = len(cols)
        a = [[sum(ci * cj for ci, cj in zip(cols[i], cols[j])) for j in range(n)] for i in range(n)]
        b = [sum(ci * yi for ci, yi in zip(cols[i], y)) for i in range(n)]
        for i in range(n):  # Gauss-Jordan
            piv = max(range(i, n), key=lambda r: abs(a[r][i]))
            a[i], a[piv], b[i], b[piv] = a[piv], a[i], b[piv], b[i]
            for r in range(n):
                if r != i:
                    f = a[r][i] / a[i][i]
                    a[r] = [x - f * z for x, z in zip(a[r], a[i])]
                    b[r] -= f * b[i]
        coef = [b[i] / a[i][i] for i in range(n)]
        fitted = [sum(coef[j] * cols[j][k] for j in range(n)) for k in range(len(t))]
        return sum((yi - fi) ** 2 for yi, fi in zip(y, fitted)), coef

    lo, hi = 0.8 * guess, 1.2 * guess
    g = (math.sqrt(5) - 1) / 2
    for _ in range(60):
        m1, m2 = hi - g * (hi - lo), lo + g * (hi - lo)
        if residual(m1)[0] < residual(m2)[0]:
            hi = m2
        else:
            lo = m1
    w = 0.5 * (lo + hi)
    res, coef = residual(w)
    return w, coef, math.sqrt(res / len(t))


def moon(name):
    system, tr = run(name)
    t = tr["times"]
    names = tr["names"]
    ix = {n: i for i, n in enumerate(names)}
    lib, dist, body_angle, line_angle = [], [], [], []
    prev_body = prev_line = None
    for q in tr["q"]:
        e = [q[ix["Earth.x"]], q[ix["Earth.y"]]]
        c = [q[ix["mx"]], q[ix["my"]]]
        c3 = columns(q[ix["phi"]], q[ix["theta"]], q[ix["psi"]])[2]
        toward = math.atan2(-c3[1], -c3[0])  # the long axis's end that faces the Earth at the start
        line = math.atan2(e[1] - c[1], e[0] - c[0])
        if prev_body is not None:  # unwrap
            toward += 2 * math.pi * round((prev_body - toward) / (2 * math.pi))
            line += 2 * math.pi * round((prev_line - line) / (2 * math.pi))
        prev_body, prev_line = toward, line
        body_angle.append(toward)
        line_angle.append(line)
        lib.append(toward - line)
        dist.append(math.hypot(e[0] - c[0], e[1] - c[1]))
    # the orbit's mean motion from its own start, by vis-viva: 1/a = 2/r - v^2/mu
    mu = MOON["gm"] * (1 + MOON["moon"] / MOON["earth"])
    p0, q0 = tr["p"][0], tr["q"][0]
    q_dot = [float(x) for x in system.velocities(q0, p0, t[0])]
    rel_v = math.hypot(q_dot[ix["mx"]] - q_dot[ix["Earth.x"]], q_dot[ix["my"]] - q_dot[ix["Earth.y"]])
    a_orbit = 1 / (2 / dist[0] - rel_v**2 / mu)
    n = math.sqrt(mu / a_orbit**3)
    # the free libration: the body's angle less uniform turning at the mean motion (on a circle, the angle from the line)
    free = [b - (body_angle[0] - lib[0]) - n * x for b, x in zip(body_angle, t)]
    closed = libration_closed(math.radians(1.0), a_orbit)
    w, coef, rms = fit_period(t, free, closed["omega"], n)
    out = {"method": tr["method"], "step": t[1] - t[0], "seconds": round(tr["seconds"], 1), "a_orbit": a_orbit,
           "month_days": 2 * math.pi / n / 86400, "distance_range": [min(dist), max(dist)], "closed": closed,
           "fit_period_days": 2 * math.pi / w / 86400, "fit_amplitude_deg": math.degrees(math.hypot(coef[0], coef[1])),
           "fit_monthly_deg": math.degrees(math.hypot(coef[3], coef[4])), "fit_rms_deg": math.degrees(rms),
           "H_spread": max(tr["hamiltonian"]) - min(tr["hamiltonian"]), "H_start": tr["hamiltonian"][0]}  # fmt: skip
    crossings = zero_crossings(t, free)
    out["free_crossings_days"] = [x / 86400 for x in crossings]
    highs = turning_points(t, free, "max")
    out["free_highs"] = [(x / 86400, math.degrees(v)) for x, v in highs if x > 86400 * 100]
    every = max(1, len(t) // 1200)
    out["series"] = {"days": [x / 86400 for x in t[::every]], "free_deg": [math.degrees(v) for v in free[::every]],
                     "line_deg": [math.degrees(v) for v in lib[::every]]}  # fmt: skip
    return out


# --- main ---------------------------------------------------------------------------------------------------------

REDUCTIONS = {name: free_body for name in FREE}
REDUCTIONS.update({"LAGRANGE_TOP_STEADY": top, "LAGRANGE_TOP_RELEASED": top, "MOON_LIBRATION": moon,
                   "MOON_LIBRATION_ELLIPSE": moon})


def main(names):
    data = json.loads(OUT.read_text()) if OUT.exists() else {}
    for name in names or list(REDUCTIONS):
        print(f"running {name} ...", flush=True)
        data[name] = REDUCTIONS[name](name)
        summary = {k: v for k, v in data[name].items() if k != "series"}
        print(json.dumps(summary, indent=1)[:3000], flush=True)
        data = {**(json.loads(OUT.read_text()) if OUT.exists() else {}), name: data[name]}
        OUT.write_text(json.dumps(data, indent=1) + "\n")


if __name__ == "__main__":
    main(sys.argv[1:])
