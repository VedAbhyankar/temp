"""The demonstration page docs/lab/figures.html: one example of each composite of the figure library,
drawn from numbers the engine and the constants record give.

    python tools/figlib/demo.py          writes docs/lab/figures.html
"""

import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(ROOT / "tools")]

from figlib import fields, mechanics as M, page, plots as P  # noqa: E402
from mathematics.core.quantity import METRE, decimal  # noqa: E402
from physics.quantum.atom import balmer  # noqa: E402
from physics.quantum.waves.constants import HBAR, PLANCK  # noqa: E402
from physics.electromagnetism.charge.units import ELECTRON_MASS  # noqa: E402
from physics.thermodynamics import cycles  # noqa: E402
from physics.thermodynamics.units import AVOGADRO, BOLTZMANN, KELVIN  # noqa: E402
from simulation.mechanics.uniform_field import surface_pull  # noqa: E402

G = float(surface_pull("earth").value)
EV = 1.602176634e-19  # J, exact in the SI of 2019
C = 299792458.0  # m/s, exact


def fig(fn, caption, *a, **k):
    return page.figure(fn, caption, *a, **k)


def mechanics_section():
    out = ["<h2>Forces and apparatus</h2>"]
    m, deg = 2.0, 25.0
    th = math.radians(deg)
    w_, n_ = m * G, m * G * math.cos(th)
    out.append(page.figure(
        M.incline,
        f"A {m:g} kg block on Galileo's plane at {deg:g}°, the Earth's pull at its surface (g = {G:.4f} m/s²). "
        f"Pink arrow: the normal force N = m g cos θ = {n_:.2f} N, perpendicular to the plane. Amber arrow: the weight "
        f"m g = {w_:.2f} N, straight down, with its dashed parts m g sin θ = {w_ * math.sin(th):.2f} N along the plane and "
        "m g cos θ into it. Every arrow starts at the dot, the block's centre; the scale bar gives the length of a force.",
        deg,
        [dict(label=f"m g = {w_:.2f} N", value=(0, -w_), ink="refuse", parts=True, parts_labels=("m g sin θ", "m g cos θ")),
         dict(label=f"N = {n_:.2f} N", value=(-n_ * math.sin(th), n_ * math.cos(th)), ink="truth")],
        length_words="the plane", height_words="rise",
    ))
    pull, f_fr, mg = 20.0, 12.0, 5.0 * G
    ang = math.radians(30)
    normal = mg - pull * math.sin(ang)
    out.append(fig(
        M.free_body,
        f"A 5 kg block dragged along the floor: weight m g = {mg:.1f} N (amber), normal force N = m g − P sin 30° = {normal:.1f} N (pink), "
        f"the pull P = {pull:g} N at 30° above the floor (blue) and friction {f_fr:g} N (green), the arrows' lengths on one scale.",
        [dict(label=f"m g = {mg:.1f} N", value=(0, -mg), ink="refuse"), dict(label=f"N = {normal:.1f} N", value=(0, normal), ink="truth"),
         dict(label=f"P = {pull:g} N", value=(pull * math.cos(ang), pull * math.sin(ang)), ink="range", parts=True, parts_labels=("P cos 30°", "P sin 30°")),
         dict(label=f"friction {f_fr:g} N", value=(-f_fr, 0), ink="pass")],
    ))
    m1, m2 = 3.0, 2.0
    a = (m1 - m2) * G / (m1 + m2)
    t = 2 * m1 * m2 * G / (m1 + m2)
    out.append(fig(M.pulley_and_rope,
                   f"Atwood's machine, {m1:g} kg and {m2:g} kg: a = (m₁ − m₂) g / (m₁ + m₂) = {a:.3f} m/s² (green arrows, the heavier mass down), "
                   f"the rope's tension T = 2 m₁ m₂ g / (m₁ + m₂) = {t:.2f} N (pink) and each weight m g (amber), all forces on one scale.",
                   m1, m2, a, t, g=G))
    m1, m2 = 2.0, 3.0
    a = m2 * G / (m1 + m2)
    t = m1 * a
    out.append(fig(M.pulley_and_rope,
                   f"A {m1:g} kg block on a smooth table pulled by a {m2:g} kg weight over a pulley: a = m₂ g / (m₁ + m₂) = {a:.3f} m/s², T = m₁ a = {t:.2f} N.",
                   m1, m2, a, t, g=G, layout="table"))
    k, nat, ext = 20.0, 0.30, 0.12
    out.append(fig(M.spring,
                   f"A mass on a spring of stiffness k = {k:g} N/m, natural length {nat:g} m (dashed), stretched by x = {ext:g} m (blue dimension): "
                   f"the restoring force F = −k x = {-k * ext:g} N (pink) pulls the mass back toward the natural length.",
                   nat, nat + ext, -k * ext))
    mass, ell, amp, ang = 0.35, 1.0, 0.5, 0.35
    weight = mass * G
    tension = weight * (3 * math.cos(ang) - 2 * math.cos(amp))
    out.append(fig(M.pendulum,
                   f"A {mass:g} kg pendulum of length {ell:g} m released from {math.degrees(amp):.1f}°, drawn at {math.degrees(ang):.1f}°: weight m g (amber), "
                   f"tension T = m g (3 cos θ − 2 cos θ₀) = {tension:.2f} N (pink, along the string) and m g sin θ (green) along the arc. "
                   "The dotted arc is the swing.",
                   ell, amp, ang, mass, tension, g=G))
    out.append(fig(M.vector_sum,
                   "Three forces added tip to tail (blue F₁, green F₂, amber F₃) and their sum from the origin to the last tip (pink); its components dashed.",
                   [dict(label="F₁ 30 N", value=(30, 10)), dict(label="F₂ 20 N", value=(-5, 25), ink="pass"), dict(label="F₃ 15 N", value=(-20, -5), ink="refuse")],
                   resultant_label="sum", parallelogram=True))
    a_, e_ = 0.38710, 0.20563
    pts = [(a_ * (math.cos(t) - e_), a_ * math.sqrt(1 - e_ * e_) * math.sin(t)) for t in [2 * math.pi * i / 160 for i in range(160)]]
    out.append(fig(M.orbit,
                   "Mercury's orbit about the Sun (semi-major axis 0.38710 AU, eccentricity 0.20563, the mean elements): the Sun at one focus, the empty focus "
                   "(open circle), the centre (small dot), perihelion and aphelion (blue dots) and the radius vector (pink) to the planet at one moment.",
                   pts, semi_major=a_, eccentricity=e_, position=pts[24], unit="AU"))
    return "".join(out)


def energy_section():
    out = ["<h2>Graphs, energy and cycles</h2>"]
    dt, h0 = 0.1, 20.0
    y = lambda t: h0 - 0.5 * G * t * t  # noqa: E731
    exact = [(0.05 * k, y(0.05 * k)) for k in range(0, 41)]
    pts = []
    for k in range(1, 5):
        t = 0.5 * k
        r = 0.5 * G * t * dt
        pts.append((t, y(t) + r, y(t), y(t) + 2 * r))
    out.append(fig(P.graph,
                   f"A ball let go at 20 m: height against time. Blue line: the closed form y = 20 − ½ g t² with g = {G:.4f} m/s². Pink dots: forward Euler at "
                   f"dt = {dt:g} s, each with its declared range ± ½ g t dt, the range holding the closed form at every point.",
                   [dict(pts=exact, ink="range", label="closed form")], xlim=(0, 2.1), ylim=(-1, 21),
                   xticks=P.nice_ticks(0, 2, 4, " s"), yticks=P.nice_ticks(0, 20, 4, " m"), xlabel="time, s", ylabel="height, m",
                   points=[dict(pts=pts, ink="truth", label="Euler, dt = 0.1 s")]))
    states = []
    for h in (20, 15, 10, 5, 0):
        pe = 1.0 * G * h
        states.append((f"{h} m", {"kinetic": 1.0 * G * (20 - h), "potential": pe, "total": 1.0 * G * 20}))
    out.append(fig(P.energy_bars,
                   "A 1 kg ball falling 20 m: the kinetic energy (blue), the potential energy m g h (green) and their total (amber) at five heights, "
                   "in joules; the total stays at 196.4 J while one turns into the other (the uniform-field account, g = 9.8202 m/s²).",
                   states, [("kinetic", "range"), ("potential", "pass"), ("total", "refuse")], unit="J"))
    nk = 1.0 * AVOGADRO * BOLTZMANN  # one mole: N k = R
    cyc = cycles.carnot(nk, 3, decimal("500", KELVIN), decimal("300", KELVIN), decimal("1e-3", METRE**3), decimal("2e-3", METRE**3))
    hot = (cyc.legs[0].start, cyc.legs[0].end)  # states 1 and 2, at 500 K
    cold = (cyc.legs[2].start, cyc.legs[2].end)  # states 3 and 4, at 300 K
    for temp, pair in ((500.0, hot), (300.0, cold)):
        for s in pair:
            assert abs(s.pressure.value * s.size.value - nk.value * temp) <= 1e-9 * nk.value * temp, "a state off its isotherm"
    vs = [s.size.value for leg in cyc.legs for s in (leg.start, leg.end)]
    lo_v, hi_v = min(vs) * 0.85, max(vs) * 1.1

    def isotherm(temp):
        """p = n R T / V through the states' volumes and a grid across the cycle, in L and MPa."""
        grid = sorted([lo_v + (hi_v - lo_v) * k / 80 for k in range(81)] + vs)
        return dict(pts=[(v * 1e3, nk.value * temp / v * 1e-6) for v in grid], label=f"{temp:g} K")

    background = [isotherm(t) for t in (500.0, 400.0, 300.0)]
    arcs = []
    names = ["expansion at 500 K", "expansion, no heat", "compression at 300 K", "compression, no heat"]
    kinds = ["isotherm", "adiabat", "isotherm", "adiabat"]
    for leg, nm, kind in zip(cyc.legs, names, kinds):
        arcs.append(dict(pts=[(v * 1e3, p * 1e-6) for v, p in leg.path(nk, 3, 40)], label=nm, kind=kind))
    out.append(fig(P.pv_cycle,
                   f"Carnot's cycle for one mole of a gas with three quadratic terms, between 500 K and 300 K, from the engine's own legs. Pink: the isotherms "
                   f"(1 to 2 at 500 K, 3 to 4 at 300 K); blue: the adiabats; the numbers 1 to 4 the corner states, arrows the direction of each leg, expansion or compression. "
                   f"Dashed grey: the isotherms at 500, 400 and 300 K, each through the states at its temperature: pV = nRT = {nk.value * 500:.0f} J at states 1 and 2, "
                   f"{nk.value * 300:.0f} J at states 3 and 4. The shaded area is the net work W = {cyc.net_work().value:.0f} J; the efficiency is "
                   f"{cyc.efficiency().value:.2f} = 1 − 300/500.",
                   arcs, background=background, xlabel="volume V, L", ylabel="pressure p, MPa", area_label=f"W = {cyc.net_work().value:.0f} J"))
    return "".join(out)



def quantum_section():
    out = ["<h2>Levels, lines and wave functions</h2>"]
    rm = balmer.rydberg_reduced()  # m^-1
    hc = PLANCK.value * C
    e_n = lambda n: -hc * rm / n**2 / EV  # noqa: E731
    levels = [(f"n = {n}", e_n(n)) for n in range(1, 7)]
    trans = []
    for up in (3, 4, 5, 6):
        vac = 1 / (rm * (0.25 - 1 / up**2))
        air = 1 / balmer.air_wavenumber(1 / vac)
        trans.append((up - 1, 1, f"{air * 1e9:.1f} nm", air * 1e9))
    trans.append((1, 0, f"{1e9 / (rm * 0.75):.1f} nm", None))
    out.append(fig(P.energy_levels,
                   "Hydrogen's levels E_n = −h c R_M / n² (R_M the reduced-mass Rydberg, 1.0967758 × 10⁷ m⁻¹), in eV. The coloured arrows are the Balmer lines "
                   "down to n = 2 with their wavelengths in air; the pink arrow is the first Lyman line (121.6 nm, ultraviolet).",
                   levels, trans))
    lines = []
    for up, nm_ in ((3, "Hα"), (4, "Hβ"), (5, "Hγ"), (6, "Hδ"), (7, "Hε"), (8, "Hζ")):
        vac = 1 / (rm * (0.25 - 1 / up**2))
        air = 1 / balmer.air_wavenumber(1 / vac) * 1e9
        lines.append(dict(nm=air, label=f"{nm_} {air:.1f}"))
    out.append(fig(P.spectrum_lines,
                   "The Balmer lines in air, from the same levels, on the visible spectrum from 380 to 750 nm; each line in its own colour with its name and wavelength in nm.",
                   lines))
    length = 1e-9
    hbar, me = HBAR.value, ELECTRON_MASS.value
    states = []
    for n in (1, 2, 3):
        xs = [length * k / 160 for k in range(161)]
        psi = [math.sqrt(2) * math.sin(n * math.pi * x / length) for x in xs]
        e = n * n * math.pi**2 * hbar**2 / (2 * me * length**2) / EV
        states.append(dict(label=f"n = {n}", energy=f"E = {e:.3f} eV", xs=[x * 1e9 for x in xs], psi=psi, density=[p * p for p in psi]))
    out.append(fig(P.wave_function,
                   "An electron in an infinite well 1 nm wide, the three lowest states ψ_n = √(2/L) sin(n π x / L), E_n = n² π² ħ² / (2 m L²). In each panel: "
                   "the amplitude √L ψ (blue line) and the probability density L |ψ|² (pink, filled), against position; the thick rules are the walls, where ψ is zero.",
                   states, xlim=(0, 1), xticks=[(0, "0"), (0.25, "0.25"), (0.5, "0.5"), (0.75, "0.75"), (1, "1")], walls=(0, 1),
                   xlabel="position x, nm", ylabel="√L ψ and L |ψ|²"))
    return "".join(out)


def field_section():
    out = ["<h2>Fields</h2>"]
    k, q, d = 8.9875517923e9, 1e-9, 0.02

    def pot(x, y):
        return k * q * (1 / math.hypot(x - d / 2, y) - 1 / math.hypot(x + d / 2, y))

    def fld(x, y):
        r1, r2 = math.hypot(x - d / 2, y), math.hypot(x + d / 2, y)
        return (k * q * ((x - d / 2) / r1**3 - (x + d / 2) / r2**3), k * q * (y / r1**3 - y / r2**3))

    bounds = (-0.04, 0.04, -0.03, 0.03)
    seeds = [(d / 2 + 0.003 * math.cos(a), 0.003 * math.sin(a)) for a in [2 * math.pi * i / 16 for i in range(16)]]
    sources = [(d / 2, 0.0, "+ 1 nC"), (-d / 2, 0.0, "− 1 nC")]
    out.append(fig(fields.field_lines,
                   "The field of two charges of 1 nC and −1 nC, 2 cm apart: lines of E leaving the positive charge (pink) and ending on the negative (blue), "
                   "traced from the computed field, an arrow on each line at its middle.", fld, bounds, sources, seeds))
    levels = [-1000, -300, -100, 100, 300, 1000]
    out.append(fig(fields.equipotentials,
                   "The same two charges: the equipotentials V = ±100, ±300, ±1000 V (contours of the computed potential), the field lines over them cross each at right angles.",
                   pot, levels, bounds, sources, field=fld, seeds=seeds))
    return "".join(out)


def main():
    body = ("<h1>The figure library</h1><p>One example of each composite of <code>tools/figlib/</code>, drawn from computed numbers. "
            "Each figure is drawn twice, at desktop and at phone width; this page shows the one that fits. Every label is placed by "
            "the geometry and checked by the overlap test as the figure is made.</p>")
    body += mechanics_section() + energy_section() + quantum_section() + field_section()
    out = ROOT / "docs" / "lab" / "figures.html"
    out.write_text(page.shell("The figure library", body))
    print(out)


if __name__ == "__main__":
    main()
