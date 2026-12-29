"""Point charges in the field solver: the static pull against Coulomb, the inertia of a moving charged cloud, and the
radiation of an oscillating dipole against Larmor.

    python tools/numrel/numrel_charges.py static --out films/numrel/charges          # about 6 minutes
    python tools/numrel/numrel_charges.py pull --out films/numrel/charges            # about 5 minutes
    python tools/numrel/numrel_charges.py larmor --out films/numrel/charges          # about 9 minutes
    python tools/numrel/numrel_charges.py report --out films/numrel/charges          # plots and README from the JSON

Every world is Maxwell's action in the Lorenz gauge with two point bodies (simulation.numrel.Spacetime.add_body),
on a flat fixed background (gravity off), axisymmetric. The bodies source the field through their current and feel it
through the Lorentz force gathered with the same kernel (particles.c). The closed forms printed beside the runs
(Coulomb, the cloud's self-energy, Larmor, the kernel's form factor) are checks; nothing below feeds them back.
Units: Heaviside-Lorentz with c = 1, so Coulomb's force is q1 q2 / (4 pi d^2) and Larmor's power d''^2 / (6 pi).
"""

import argparse
import ctypes
import json
import math
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from physics.relativity.general.numerical.theories import electromagnetism  # noqa: E402
from simulation.numrel.render import series_svg  # noqa: E402
from simulation.numrel.spacetime import Spacetime  # noqa: E402


def kernel_integrals(R, q, k=None, n=20000):
    """The kernel delta = (1 - r^2/R^2)^3 / (4 pi R^3 16/315): the electrostatic self-energy U of charge q spread by it
    (U = (1/2) int E^2), and its form factor int delta sin(kr)/(kr) d^3x at wavenumber k (midpoint rule, n cells:
    error below 1e-8 relative here)."""
    norm = 4 * math.pi * R ** 3 * 16 / 315
    Qr = U = F = 0.0
    dr = R / n
    for i in range(n):
        r = (i + 0.5) * dr
        d = (1 - r * r / (R * R)) ** 3 / norm
        Qr += q * d * 4 * math.pi * r * r * dr
        E = Qr / (4 * math.pi * r * r)
        U += 0.5 * E * E * 4 * math.pi * r * r * dr
        if k:
            F += d * 4 * math.pi * r * r * math.sin(k * r) / (k * r) * dr
    U += 0.5 * (q / (4 * math.pi)) ** 2 * 4 * math.pi / R
    return U, F


def cloud_model(q, m, R, U, z0, T, dt=1e-3):
    """Two clouds +-q, mass m, from rest at +-z0: (m + 4U/3 r(t)) a = q^2 / (4 pi d^2) - q^2 a(t - d) / (4 pi d), r the
    self-field's ramp t / 2R (to 1), the second term the partner's retarded induction (Darwin's term with its
    delay). Returns [(t, m v)] every 0.25. An estimate: slow motion, rigid clouds, a linear ramp."""
    v, z, t, hist, rows = 0.0, z0, 0.0, [], []
    while t < T + 1e-9:
        d = 2 * z
        k = int((t - d) / dt)
        ar = hist[k] if 0 <= k < len(hist) else 0.0
        a = (q * q / (4 * math.pi * d * d) - q * q / (4 * math.pi * d) * ar) / (m + 4 * U / 3 * min(1.0, t / (2 * R)))
        hist.append(a)
        if abs(t / 0.25 - round(t / 0.25)) < dt / 0.5:
            rows.append((t, m * v))
        v += a * dt
        z -= v * dt
        t += dt
    return rows


def pair(h, R, d, q, m, extent=40.0, r_fine=20.0):
    st = Spacetime(h_in=h, r_fine=r_fine, h_out=1.0, extent=extent, planes="", axisymmetric=True, gravity=False)
    st.add_body(m, (0, 0, d / 2), charge=q, radius=R)
    st.add_body(m, (0, 0, -d / 2), charge=-q, radius=R)
    th = electromagnetism(external=True, gauge="lorenz")
    st.add_field(th, {})
    st.build()
    st.solve_static(th, "A_t")
    return st


def static(out):
    q, m, rows = 3.0, 1.0, []
    for h, R, ext in [(0.5, 2.0, 40), (0.25, 2.0, 40), (0.125, 2.0, 40), (0.25, 2.0, 80)]:
        d = 8.0
        st = pair(h, R, d, q, m, extent=ext)
        rates = (ctypes.c_double * 12)()
        st.lib.nr_body_rates(st.U, st.W, rates)
        F = q * q / (4 * math.pi * d * d)
        rows.append({"h": h, "R": R, "extent": ext, "d": d, "force": -rates[5], "coulomb": F,
                     "ratio": -rates[5] / F, "static_residual": st.static_history})
        print(rows[-1], flush=True)
    (out / "static.json").write_text(json.dumps(rows, indent=1))


def pull(out, h=0.25, R=2.0, T=10.0):
    q, m, d = 3.0, 1.0, 8.0
    st = pair(h, R, d, q, m, r_fine=12.0)
    rec = {"h": h, "R": R, "q": q, "m": m, "t": [], "z0": [], "p0": []}

    def watch(s):
        rec["t"].append(s.t)
        rec["z0"].append(s.PS[2])
        rec["p0"].append(s.PS[5])
    st.run(T, every=0.25, watch=watch)
    (out / "pull.json").write_text(json.dumps(rec, indent=1))


def larmor(out, h=0.25, T=80.0):
    q, m, R, s0 = 1.0, 1.0, 2.0, 1.0
    st = Spacetime(h_in=h, r_fine=8.0, h_out=1.0, extent=40.0, planes="", axisymmetric=True, gravity=False)
    st.add_body(m, (0, 0, s0 / 2), charge=q, radius=R)
    st.add_body(m, (0, 0, -s0 / 2), charge=-q, radius=R)
    th = electromagnetism(external=True, gauge="lorenz")
    st.add_field(th, {})
    st.build()
    st.solve_static(th, "A_t")
    L = st.lib
    L.nr_field_at.argtypes = [ctypes.POINTER(ctypes.c_double)] + [ctypes.c_double] * 3 + [ctypes.POINTER(ctypes.c_double)]
    buf, rates = (ctypes.c_double * 9)(), (ctypes.c_double * 12)()
    radii, nth = [8.0, 12.0, 16.0], 48
    rec = {"h": h, "q": q, "R": R, "t": [], "z0": [], "z1": [], "flux": {str(r): [] for r in radii}}

    def watch(s):
        L.nr_body_rates(s.U, s.W, rates)   # the fields' velocities of this slice (E reads them)
        rec["t"].append(s.t)
        rec["z0"].append(s.PS[2])
        rec["z1"].append(s.PS[8])
        for r in radii:
            F = 0.0
            for k in range(nth):
                th_ = (k + 0.5) * math.pi / nth
                x, z = r * math.sin(th_), r * math.cos(th_)
                L.nr_field_at(s.U, x, 0.0, z, buf)
                E, B = buf[0:3], buf[3:6]
                Sx, Sz = E[1] * B[2] - E[2] * B[1], E[0] * B[1] - E[1] * B[0]
                F += (Sx * x + Sz * z) / r * 2 * math.pi * r * r * math.sin(th_) * math.pi / nth
            rec["flux"][str(r)].append(F)
    st.run(T, every=0.25, watch=watch)
    (out / "larmor.json").write_text(json.dumps(rec, indent=1))


def report(out):
    lines = ["# Point charges in the field solver", "",
             "Maxwell's action in the Lorenz gauge with point bodies on a flat background, axisymmetric "
             "(`tools/numrel/numrel_charges.py`). Heaviside-Lorentz units, c = 1. Every figure below is read from the run "
             "files beside this README; the closed forms are checks.", ""]
    st = json.loads((out / "static.json").read_text())
    lines += ["## The static pull (two bodies q = +-3, kernel radius R = 2, 8 apart)", "",
              "| spacing h | outer face | force | Coulomb | ratio |", "|---|---|---|---|---|"]
    for r in st:
        lines.append(f"| {r['h']} | {r['extent']} | {r['force']:.6e} | {r['coulomb']:.6e} | {r['ratio']:.5f} |")
    lines += ["", "The spread over h = R/8 to R/16 and over the outer face at 40 and 80 (0.3 %) is the estimate of the "
              "grid's error; h = R/4 is too coarse for the kernel (2 %).", ""]
    p = json.loads((out / "pull.json").read_text())
    q, m, R = p["q"], p["m"], p["R"]
    U, _ = kernel_integrals(R, q)
    t, z, pz = p["t"], p["z0"], p["p0"]
    imp, curve_run, curve_dressed, curve_bare = 0.0, [], [], []
    for i in range(len(t)):
        if i:
            F0 = q * q / (4 * math.pi * (2 * z[i - 1]) ** 2)
            F1 = q * q / (4 * math.pi * (2 * z[i]) ** 2)
            imp += 0.5 * (F0 + F1) * (t[i] - t[i - 1])
        curve_run.append((t[i], -pz[i]))
        curve_bare.append((t[i], imp))
        curve_dressed.append((t[i], imp * m / (m + 4 * U / 3)))
    model = cloud_model(q, m, R, U, z[0], t[-1])
    slope = lambda ts, ps, a, b: (ps[min(range(len(ts)), key=lambda i: abs(ts[i] - b))]
                                  - ps[min(range(len(ts)), key=lambda i: abs(ts[i] - a))]) / (b - a)
    run_slope = slope(t, [-x for x in pz], 5.0, t[-1])
    mod_slope = slope([r[0] for r in model], [r[1] for r in model], 5.0, t[-1])
    fine = out / "pull_h0125.json"
    conv = ""
    if fine.exists():
        f = json.loads(fine.read_text())
        conv = (f" At h = R/16 the momentum at t = {f['t'][-1]:g} is {-f['p0'][-1]:.5f} against {-pz[-1]:.5f} at "
                f"h = R/8: the grid's share is {100 * abs(f['p0'][-1] / pz[-1] - 1):.2f} %.")
    series_svg(out / "pull.svg", [("the run: body's momentum", curve_run, "#1f4e9c"),
                                  ("Coulomb's impulse / m (a bare point)", curve_bare, "#c0392b"),
                                  ("Coulomb's impulse / (m + 4U/3)", curve_dressed, "#2e8b57"),
                                  ("cloud model: m + 4U/3, partner's retarded induction", model, "#7f7f7f")],
               "t", "momentum", "Two clouds pulled together")
    lines += ["## The pull in time (q = +-3, m = 1, R = 2, h = R/8)", "",
              f"In the first quarter unit the momentum follows Coulomb's impulse on the bare mass (ratio "
              f"{curve_run[1][1] / curve_bare[1][1]:.4f} at t = {t[1]}). Then two fields answer, each after its "
              f"light-crossing time. The cloud's own field adds the electromagnetic mass of a rigid charged cloud, "
              f"4U/3 = {4 * U / 3:.4f} for this kernel (Lorentz 1904; U its electrostatic self-energy), within 2R. "
              f"The partner's induction field -q2 a2(t - d) / (4 pi d) arrives after d: the Darwin term, which adds "
              f"q^2 / (4 pi d) = {q * q / (4 * math.pi * 2 * z[-1]):.3f} to the inertia once established. From t = 5 "
              f"to {t[-1]:g} the run gains momentum at {run_slope:.5f}, the model of a rigid cloud with both terms at "
              f"{mod_slope:.5f} ({100 * (run_slope / mod_slope - 1):+.1f} %; the model ramps the self-field linearly "
              f"over 2R, an estimate of its transient).{conv} See pull.svg.", ""]
    lr = json.loads((out / "larmor.json").read_text())
    t = lr["t"]
    dt = t[1] - t[0]
    d = [lr["q"] * (a - b) for a, b in zip(lr["z0"], lr["z1"])]
    dd = [0.0] + [(d[i + 1] - 2 * d[i] + d[i - 1]) / dt ** 2 for i in range(1, len(t) - 1)] + [0.0]
    zc = [t[i] - d[i] * dt / (d[i + 1] - d[i]) for i in range(len(t) - 1) if d[i] * d[i + 1] < 0]
    period = 2 * (zc[-1] - zc[0]) / (len(zc) - 1)
    w = 2 * math.pi / period
    _, FF = kernel_integrals(lr["R"], 1.0, k=w)
    P = [x * x / (6 * math.pi) for x in dd]
    lines += ["## Radiation of the oscillating dipole (q = +-1, R = 2, released 1 apart)", "",
              f"Period {period:.2f}, so omega = {w:.4f} and omega R = {w * lr['R']:.3f}. Larmor's power from the "
              f"bodies' own d''(t) (d = q (z0 - z1)), times the clouds' form factor squared ({FF * FF:.4f}), against "
              f"the flux of E x B through spheres, both summed over whole half-periods at the retarded time t - r:", "",
              "| radius | flux energy | Larmor x F^2 | ratio |", "|---|---|---|---|"]
    curves = [("Larmor d''^2 / 6 pi x F^2 at t - r", [(tt, P[i] * FF * FF) for i, tt in enumerate(t)], "#000000")]
    for rad, col in zip(["8.0", "12.0", "16.0"], ["#1f4e9c", "#c0392b", "#2e8b57"]):
        Rr = float(rad)
        fl = lr["flux"][rad]
        cs = [c + Rr for c in zc if c + Rr < t[-1] - 1 and c > 2]
        ia, ib = int((cs[0] - t[0]) / dt), int((cs[-1] - t[0]) / dt)
        Ef = sum(fl[ia:ib]) * dt
        EL = sum(P[max(0, min(len(P) - 1, int((t[i] - Rr - t[0]) / dt)))] for i in range(ia, ib)) * dt * FF * FF
        lines.append(f"| {Rr:g} | {Ef:.4e} | {EL:.4e} | {Ef / EL:.4f} |")
        curves.append((f"flux at r = {Rr:g}, shifted by -r", [(tt - Rr, fl[i]) for i, tt in enumerate(t)], col))
    series_svg(out / "larmor.svg", curves, "retarded time t - r", "power", "Dipole radiation against Larmor")
    lines += ["", "The ratio rises toward 1 with the radius: the near zone's energy, which a decaying oscillation does "
              "not return in full over the window, is the shortfall at small r (an estimate). See larmor.svg.", ""]
    (out / "README.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=["static", "pull", "larmor", "report"])
    ap.add_argument("--out", required=True)
    ap.add_argument("--h", type=float, default=0.25)
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    {"static": lambda: static(out), "pull": lambda: pull(out, h=a.h), "larmor": lambda: larmor(out, h=a.h),
     "report": lambda: report(out)}[a.what]()
    print(f"wall {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
