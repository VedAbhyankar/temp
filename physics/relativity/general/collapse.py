"""Spherical collapse of dust on a grid of shells, to the forming of a horizon (Oppenheimer and Snyder 1939).

For pressureless matter in spherical symmetry, Einstein's equations reduce exactly to one ordinary differential
equation a shell (Lemaitre 1933, Tolman 1934, Bondi 1947). Label each shell by its starting areal radius R0, with
the mass m(R0) = G M(R0) / c^2 inside it (a length). Its areal radius R(tau, R0), in the shell's own proper time,
obeys

    (dR / d(c tau))^2 = 2 m / R - 2 m / R0      (released from rest at R0: the energy E = sqrt(1 - 2 m / R0)),

which differentiated gives d^2 R / d(c tau)^2 = -m / R^2: Newton's form, exact here because tau is each shell's own
proper time and R the areal radius. Shells do not cross while the density falls outward (each shell's collapse time
grows with R0); the run checks this and refuses a crossing.

The grid: N shells of equal mass or equal starting radius; each shell stepped by RK4 in tau. A shell is trapped when
R <= 2 m(R0): the apparent horizon reaches it then. The surface's trapping is where the exterior's Schwarzschild
horizon forms. For uniform density (Oppenheimer-Snyder), the closed form is the cycloid

    R = (R0 / 2)(1 + cos eta),  c tau = sqrt(R0^3 / (8 m)) (eta + sin eta),

so every shell reaches R = 0 at the same c tau_c = (pi/2) sqrt(R0^3 / (2 m)): the run's check.

Not held here: pressure (a star's collapse with an equation of state needs the Misner-Sharp equations with shocks);
a scalar field's critical collapse (Choptuik 1993) needs a wave equation on the grid with adaptive refinement to
resolve its self-similar echoes; 3+1 numerical relativity without symmetry.

Derivation: docs/notes/tier_notes/tier15b.md, "Collapse to a black hole".
"""

TIER = (15, "b")  # the tier that introduced this module

import math


class ShellCrossing(ArithmeticError):
    """Two shells crossed: dust no longer holds a single-valued R(R0) (a caustic); the run stops there."""


def shells_uniform(radius, m_total, n):
    """[(R0, m(R0))] for a uniform ball of areal radius `radius` and mass length m_total, n shells of equal radius
    steps (the outermost at the surface)."""
    return [(radius * k / n, m_total * (k / n) ** 3) for k in range(1, n + 1)]


def shells_profile(radius, m_total, n, density):
    """[(R0, m(R0))] for a density profile density(x), x = R0 / radius in (0, 1], normalized to m_total (the mass is
    the integral of 4 pi R^2 rho dR by the trapezoid rule on a fine grid; its error is h^2/12 times the second
    derivative of R^2 rho)."""
    fine = 4000
    xs = [k / fine for k in range(fine + 1)]
    ws = [x * x * density(x) for x in xs]
    cum = [0.0]
    for k in range(1, fine + 1):
        cum.append(cum[-1] + 0.5 * (ws[k - 1] + ws[k]) / fine)
    total = cum[-1]
    out = []
    for k in range(1, n + 1):
        x = k / n
        out.append((radius * x, m_total * cum[round(x * fine)] / total))
    return out


def collapse(shells, steps=4000, stop_at=None):
    """Step every shell from rest by RK4 in c tau, up to the uniform ball's collapse time scale of the outermost
    shell (or stop_at). Returns {"tau": [...], "R": [[...] a step], "trapped": [c tau when each shell reached
    R = 2 m, or None]}. Units: lengths in metres (or in m_total when m_total = 1)."""
    r_out, m_out = shells[-1]
    t_end = stop_at if stop_at is not None else 0.5 * math.pi * math.sqrt(r_out ** 3 / (2 * m_out))
    h = t_end / steps
    state = [[r0, 0.0] for r0, _ in shells]  # (R, dR/d(c tau))
    taus, history = [0.0], [[r0 for r0, _ in shells]]
    trapped = [None] * len(shells)
    for k in range(steps):
        for i, (r0, m) in enumerate(shells):
            R, V = state[i]
            if R <= 1e-9 * r0:
                continue

            def acc(r, m=m):
                return -m / (r * r)

            k1r, k1v = V, acc(R)
            k2r, k2v = V + 0.5 * h * k1v, acc(max(R + 0.5 * h * k1r, 1e-12 * r0))
            k3r, k3v = V + 0.5 * h * k2v, acc(max(R + 0.5 * h * k2r, 1e-12 * r0))
            k4r, k4v = V + h * k3v, acc(max(R + h * k3r, 1e-12 * r0))
            Rn = R + h / 6 * (k1r + 2 * k2r + 2 * k3r + k4r)
            Vn = V + h / 6 * (k1v + 2 * k2v + 2 * k3v + k4v)
            if trapped[i] is None and Rn <= 2 * m < R:
                trapped[i] = (k + (R - 2 * m) / (R - Rn)) * h  # linear inside the step (error of order h^2)
            state[i] = [max(Rn, 0.0), Vn]
        rs = [s[0] for s in state]
        for i in range(1, len(rs)):
            if rs[i] < rs[i - 1] and rs[i - 1] > 1e-6 * shells[i - 1][0]:
                raise ShellCrossing(f"shell {i} crossed shell {i - 1} at c tau = {(k + 1) * h:.6g}")
        taus.append((k + 1) * h)
        history.append(rs)
    return {"tau": taus, "R": history, "trapped": trapped}


def cycloid_trapping(r0, m):
    """c tau at which a shell released from rest at r0 with mass length m reaches R = 2 m (the cycloid)."""
    cos_eta = 4 * m / r0 - 1
    eta = math.acos(cos_eta)
    return math.sqrt(r0 ** 3 / (8 * m)) * (eta + math.sin(eta))


def collapse_time(r0, m):
    """c tau_c = (pi/2) sqrt(r0^3 / (2 m)): the proper time to R = 0 from rest at r0 (Oppenheimer and Snyder 1939)."""
    return 0.5 * math.pi * math.sqrt(r0 ** 3 / (2 * m))
