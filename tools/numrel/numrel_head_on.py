"""The head-on merger on nested boxes, read from its runs: waves at three radii, convergence, energy, ringdown.

Runs of `worlds/numrel/head_on_refined.py` at three coarse spacings h0 are recorded as JSON (psi4 l = 2 and l = 4,
m = 0 at the extraction radii, the puncture tracks, the apparent horizon). `report` reads them and writes, in
artifacts/films/numrel/head_on_refined/: README.md, waves.svg (r psi4 at the three radii against retarded time), convergence.svg
(the three resolutions at r = 40) and ringdown.svg (the fit against the Schwarzschild mode).

Energy: E = r^2/(16 pi) sum_l int |N_l|^2 dt with the news N_l = int psi4_l dt, by the trapezoid rule on the record's
own times, and a check by fixed-frequency integration (Reisswig and Pollney 2011). Ringdown: a damped sinusoid fitted
by least squares (linear in amplitude and phase, a search in frequency and decay).

    python tools/numrel/numrel_head_on.py run --h0 2.0 --until 135 --out h0_2.0.json     (hours: detach it)
    python tools/numrel/numrel_head_on.py report --runs a.json b.json c.json
"""
import argparse
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from simulation.numrel.render import series_svg  # noqa: E402

M = 1.0                                  # the ADM mass of the Brill-Lindquist data: the sum of the bare masses
OUT = ROOT / "artifacts" / "films" / "numrel" / "head_on_refined"
QNM = (0.3737, 0.0890)                   # Schwarzschild l = 2, n = 0: M omega (Leaver 1985, Proc. R. Soc. A 402 285)
PUBLISHED = (5.32e-4, 0.04)              # E/M and its relative uncertainty (1 to 4 percent), equal-mass Brill-Lindquist
                                         # head-on from rest at coordinate separation d/M = 10.24 (Sperhake, Cardoso, Ott,
                                         # Schnetter & Witek 2011, PRD 84 084038, arXiv:1105.5391, table I; 5.39e-4 at
                                         # d/M = 12.74, 5.56e-4 at 17.51)


def rstar(r):
    return r + 2 * M * math.log(r / (2 * M) - 1)


def series(rec, r, l=2):
    k = 1 if l == 2 else 3
    return [(p[0], complex(p[k], p[k + 1])) for p in rec["psi4"][str(float(r))]]


def energy(rec, r, u0=-1e9, u1=1e9, step=1):
    """Energy radiated through r for retarded time u in [u0, u1]; the news integrated from t = 0."""
    rs = rstar(r)
    pts = {l: series(rec, r, l)[::step] for l in (2, 4)}
    news, prev, E = {2: 0j, 4: 0j}, None, 0.0
    for i in range(1, len(pts[2])):
        dt = pts[2][i][0] - pts[2][i - 1][0]
        pw = 0.0
        for l in (2, 4):
            news[l] += 0.5 * dt * (pts[l][i][1] + pts[l][i - 1][1])
            pw += abs(news[l]) ** 2
        pw *= r * r / (16 * math.pi)
        if prev is not None and u0 <= pts[2][i][0] - rs <= u1:
            E += 0.5 * dt * (pw + prev)
        prev = pw
    return E


def resample(s, dt, taper):
    T = s[-1][0]
    ts, ys, j = [], [], 0
    for i in range(int(T / dt) + 1):
        t = i * dt
        while j + 2 < len(s) and s[j + 1][0] < t:
            j += 1
        a, b = s[j], s[j + 1]
        y = a[1] + (t - a[0]) / (b[0] - a[0]) * (b[1] - a[1])
        w = (0.5 - 0.5 * math.cos(math.pi * min(1, (T - t) / taper))) * (0.5 - 0.5 * math.cos(math.pi * min(1, t / taper)))
        ts.append(t)
        ys.append(y * w)
    return ts, ys


def energy_ffi(rec, r, w0=0.1, u0=-15.0, umax=None, taper=10.0):
    """The same energy by fixed-frequency integration: N(w) = psi4(w) / (-i max(|w|, w0) sign w), on a uniform
    resampling with cosine tapers at both ends (plain DFT)."""
    rs, out = rstar(r), 0.0
    for l in (2, 4):
        s = [p for p in series(rec, r, l) if umax is None or p[0] <= rs + umax]
        ts, ys = resample(s, 0.4, taper)
        n, dt = len(ys), ts[1] - ts[0]
        Y = [sum(ys[j] * complex(math.cos(2 * math.pi * k * j / n), -math.sin(2 * math.pi * k * j / n)) for j in range(n))
             for k in range(n)]
        N = []
        for k in range(n):
            w = 2 * math.pi * (k if k <= n // 2 else k - n) / (n * dt)
            ws = max(abs(w), w0) * (1 if w >= 0 else -1)
            N.append(Y[k] / (-1j * ws))
        for j in range(n):
            if ts[j] - rs >= u0:
                v = sum(N[k] * complex(math.cos(2 * math.pi * k * j / n), math.sin(2 * math.pi * k * j / n)) for k in range(n)) / n
                out += abs(v) ** 2 * dt
    return r * r / (16 * math.pi) * out


def fit_ringdown(us, ys):
    """Least-squares fit y = e^(-g u) (a cos w u + b sin w u); a search in (w, g), refined twice."""
    def resid(w, g):
        c = [math.exp(-g * u) * math.cos(w * u) for u in us]
        s = [math.exp(-g * u) * math.sin(w * u) for u in us]
        cc, ss, cs = sum(x * x for x in c), sum(x * x for x in s), sum(x * y for x, y in zip(c, s))
        cy, sy = sum(x * y for x, y in zip(c, ys)), sum(x * y for x, y in zip(s, ys))
        det = cc * ss - cs * cs
        a, b = (cy * ss - sy * cs) / det, (sy * cc - cy * cs) / det
        return sum((y - a * x - b * z) ** 2 for x, z, y in zip(c, s, ys)), a, b
    best, (w0, g0, dw, dg) = None, (0.37, 0.09, 0.1, 0.06)
    for _ in range(4):
        for i in range(-10, 11):
            for k in range(-10, 11):
                w, g = w0 + i * dw / 10, g0 + k * dg / 10
                if g <= 0:
                    continue
                r, a, b = resid(w, g)
                if best is None or r < best[0]:
                    best = (r, w, g, a, b)
        w0, g0, dw, dg = best[1], best[2], dw / 5, dg / 5
    norm = sum(y * y for y in ys)
    return best[1], best[2], best[3], best[4], math.sqrt(best[0] / norm)


def ringdown(rec, r=40.0, start=10.0, span=30.0):
    """Fit after the peak of |psi4_20| at radius r: from `start` to `start + span` after it, in retarded time."""
    rs = rstar(r)
    s = [(t - rs, z.real) for t, z in series(rec, r)]
    upk = max(s, key=lambda p: abs(p[1]) if p[0] < 100 else 0)[0]
    pts = [(u, y) for u, y in s if upk + start <= u <= upk + start + span]
    if len(pts) < 8:
        return None
    us = [u - pts[0][0] for u, _ in pts]
    w, g, a, b, rel = fit_ringdown(us, [y for _, y in pts])
    return {"u_peak": upk, "from": upk + start, "omega": w, "decay": g, "residual": rel,
            "curve": [(pts[0][0] + u, math.exp(-g * u) * (a * math.cos(w * u) + b * math.sin(w * u))) for u in us],
            "data": pts}


def report(runs, umax, u0=20.0):
    OUT.mkdir(parents=True, exist_ok=True)
    recs = sorted((json.load(open(f)) for f in runs), key=lambda r: -r["h0"])
    for rec in recs:
        json.dump(rec, open(OUT / f"h0_{rec['h0']}.json", "w"))
    radii = (20.0, 30.0, 40.0)
    rows, ffi, fits = [], [], []
    for rec in recs:
        rows.append([energy(rec, r, u0=u0, u1=umax) for r in radii])
        ffi.append([energy_ffi(rec, r, u0=u0, umax=umax) for r in radii])
        fits.append(ringdown(rec))
    fine = recs[-1]
    colours = ["#1f77b4", "#d62728", "#2ca02c"]
    curves = [(f"r = {r:g}", [(t - rstar(r), r * z.real) for t, z in series(fine, r) if -20 < t - rstar(r) < umax], c)
              for r, c in zip(radii, colours)]
    series_svg(OUT / "waves.svg", curves, "retarded time u = t - r* (M)", "r psi4 (l=2, m=0)",
               f"Head-on merger, finest run h0 = {fine['h0']}: the wave at three radii")
    curves = [(f"h0 = {rec['h0']}", [(t - rstar(40), 40 * z.real) for t, z in series(rec, 40) if -20 < t - rstar(40) < umax], c)
              for rec, c in zip(recs, colours)]
    series_svg(OUT / "convergence.svg", curves, "retarded time u (M)", "r psi4 at r = 40", "Three resolutions at r = 40")
    f = fits[-1]
    if f:
        series_svg(OUT / "ringdown.svg", [("run", f["data"], "#1f77b4"), ("fit", f["curve"], "#d62728")],
                   "retarded time u (M)", "psi4 (l=2, m=0) at r = 40", "Ringdown and the fitted damped sinusoid")
    # convergence order from the three energies at r = 40 (spacings h0 in ratio)
    hs = [rec["h0"] for rec in recs]
    E = [row[2] for row in rows]
    lines = ["# head_on_refined", "",
             "Runs of `worlds/numrel/head_on_refined.py` (two holes of bare mass 1/2 from rest at z = +-5, Brill-Lindquist "
             "data, BSSN with moving punctures, seven nested boxes, finest spacing h0/64) by `tools/numrel/numrel_head_on.py`.", "",
             "## Radiated energy (l = 2 and l = 4, m = 0), E/M, retarded time %g to %g" % (u0, umax), "",
             "The spurious pulse of the conformally flat data passes before u = 10 (about 5 percent of the total if "
             "counted); the window starts after it, as the published runs do.", "",
             "| h0 | finest | r = 20 | r = 30 | r = 40 | r = 40, fixed-frequency |", "|---|---|---|---|---|---|"]
    for rec, row, fr in zip(recs, rows, ffi):
        lines.append(f"| {rec['h0']} | {rec['h0'] / 64:.4f} | " + " | ".join(f"{e:.3e}" for e in row) + f" | {fr[2]:.3e} |")
    if len(recs) >= 3:
        (ha, Ea), (hb, Eb), (hc, Ec) = [(rec["h0"], row[2]) for rec, row in zip(recs[-3:], rows[-3:])]
        R = (Ea - Eb) / (Eb - Ec) if Eb != Ec else float("inf")
        lo, hi = 0.1, 20.0
        f = lambda q: (ha ** q - hb ** q) / (hb ** q - hc ** q) - R
        for _ in range(200):
            mid = 0.5 * (lo + hi)
            lo, hi = (lo, mid) if f(lo) * f(mid) <= 0 else (mid, hi)
        p_meas = 0.5 * (lo + hi)
        E4 = Ec + (Ec - Eb) * hc ** 4 / (hb ** 4 - hc ** 4)
        lines += ["", f"Convergence at r = 40 from the three finest runs: apparent order {p_meas:.1f} (differences "
                  f"{Ea - Eb:.2e}, {Eb - Ec:.2e}); Richardson with the scheme's order 4 from the two finest: "
                  f"E = {E4:.3e}, correction {E4 - Ec:+.2e} (the error estimate, a labelled estimate).",
                  ""]
        summary_extra = {"apparent_order": p_meas, "richardson4": E4}
    else:
        summary_extra = {}
    lines += ["", f"Published for the same data at d/M = 10.24 (this run: 10): {PUBLISHED[0]:.2e}, uncertain by 1 to 4 "
              "percent (Sperhake et al. 2011, PRD 84 084038, arXiv:1105.5391, table I).", ""]
    lines += ["## Ringdown at r = 40", "", "| h0 | M omega | M / tau | relative residual |", "|---|---|---|---|"]
    for rec, f in zip(recs, fits):
        if f:
            lines.append(f"| {rec['h0']} | {f['omega']:.4f} | {f['decay']:.4f} | {f['residual']:.3f} |")
    lines += ["", f"Schwarzschild l = 2, n = 0 (Leaver 1985): M omega = {QNM[0]}, M / tau = {QNM[1]}; final mass M_f = M - E.", ""]
    lines += ["## Horizon", ""]
    for rec in recs:
        hz = rec["horizon"][-1] if rec["horizon"] else None
        lines.append(f"- h0 = {rec['h0']}: " + (f"last apparent horizon at t = {hz[0]:.1f}, M_irr = {hz[2]:.4f}" if hz else "none found"))
    summary = {"h0": hs, "energy": rows, "energy_ffi": ffi,
               "ringdown": [f and {k: v for k, v in f.items() if k not in ("curve", "data")} for f in fits], **summary_extra}
    json.dump(summary, open(OUT / "summary.json", "w"), indent=1)
    (OUT / "README.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))
    return summary, E


def run(h0, until, out, world="head_on_refined"):
    """Evolve the world at coarse spacing h0 and record psi4 (l = 2, 4) at the radii, the tracks and the horizon."""
    import importlib.util
    import time
    from simulation.numrel.horizon import HorizonFinder
    from simulation.numrel.waves import Extractor
    spec = importlib.util.spec_from_file_location("w", ROOT / "worlds" / "numrel" / f"{world}.py")
    w = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(w)
    t0 = time.time()
    hy = w.build(h0)
    hy.build()
    print("levels", [(st.nx, st.dt) for st in hy.levels], "build", round(time.time() - t0), flush=True)
    ex = Extractor(hy.levels[w.RUN["wave_level"]], w.RUN["radii"], n_theta=32, n_phi=1, lmax=4)
    hf = HorizonFinder(hy.levels[w.RUN["horizon_level"]], lmax=6)
    rec = {"h0": h0, "t": [], "psi4": {str(float(r)): [] for r in w.RUN["radii"]}, "horizon": [], "z": []}
    state = {"last": None, "next_ah": 10.0, "next_print": 0.0}

    def watch(h):
        ex()
        for r in w.RUN["radii"]:
            t_, md = ex.record[r][-1]
            rec["psi4"][str(float(r))].append((t_, md[(2, 0)].real, md[(2, 0)].imag, md[(4, 0)].real, md[(4, 0)].imag))
        rec["t"].append(h.t)
        rec["z"].append([hh.track[-1][1][2] for hh in hy.levels[-1].holes])
        if h.t >= state["next_ah"]:
            state["next_ah"] += 2.0
            best = None
            for r0 in ([state["last"]] if state["last"] else []) + [0.9, 1.3]:
                try:
                    f = hf.find((0.0, 0.0, 0.0), r0, tol=1e-3, iters=1500)
                except Exception:
                    f = None
                if f and (best is None or f.radius > best.radius):
                    best = f
            if best:
                state["last"] = best.radius
                rec["horizon"].append((h.t, best.radius, best.mass_irr, best.theta_max))
        if h.t >= state["next_print"]:
            state["next_print"] += 5.0
            hz = rec["horizon"][-1] if rec["horizon"] else None
            print(f"t {h.t:7.2f} z {rec['z'][-1]} AH {hz} wall {time.time() - t0:.0f}", flush=True)
            json.dump(rec, open(out, "w"))
    hy.run(until, every=w.RUN["every"], watch=watch)
    json.dump(rec, open(out, "w"))
    print("done wall", round(time.time() - t0), flush=True)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("cmd", choices=["run", "report"])
    p.add_argument("--runs", nargs="+")
    p.add_argument("--umax", type=float, default=90.0)
    p.add_argument("--h0", type=float)
    p.add_argument("--until", type=float, default=135.0)
    p.add_argument("--out")
    p.add_argument("--world", default="head_on_refined", help="a world of worlds/numrel built on nested boxes")
    a = p.parse_args()
    if a.cmd == "run":
        run(a.h0, a.until, a.out, a.world)
    else:
        report(a.runs, a.umax)


if __name__ == "__main__":
    main()
