"""The weak field of any mass distribution: g = eta + h, from Poisson's equation and the mass currents.

Einstein's equations linearized about flat spacetime, in harmonic gauge, are wave equations for the trace-reversed
h-bar_mu_nu with the stress-energy as source. For sources slow against c (v/c << 1) and weak (|Phi|/c^2 << 1):

    h_00 = -2 Phi / c^2,  h_ij = -2 Phi / c^2 delta_ij,  h_0i = -4 V_i / c^3,
    lap Phi = 4 pi G rho,  lap V_i = -4 pi G rho v_i      (x^0 = c t).

1. Point masses (and the exterior of any spherical body, by Newton's shell theorem): Phi = -sum G M_k / |x - x_k|.
   The potentials of separate sources add (Poisson's equation is linear), so the weak field of two masses is the sum
   of their fields: the check of this module against Newton.
2. A spinning body (angular momentum J, at rest): V = G (J x d) / (2 |d|^3) outside it, d = x - x_k (the exterior of a
   rigidly rotating sphere; any body to the order of its dipole). Then h_0i = -2 G (J x d)_i / (c^3 |d|^3), the far
   field of Kerr (g_0phi = -2 G J sin^2 theta / (c^3 r)).
3. A moving mass: V = G M v / |d| (the retardation and the v^2/c^2 terms are the next post-Newtonian order).
4. Extended bodies: rho on a grid, Poisson's equation by red-black successive over-relaxation, the boundary from the
   multipole expansion (monopole and quadrupole about the centre of mass) of the grid's own mass (`poisson_grid`).

The gyroscope's precession in this metric: the frame dragging Omega_LT = -(c/2) curl h, h = (h_01, h_02, h_03)
(the gravitomagnetic field; Schiff 1960), and the geodetic precession Omega_geo = (gamma + 1/2) v x grad Phi / c^2,
with gamma the coefficient of -2 Phi/c^2 in h_ij (1 in general relativity).

The edge (the tree's parameter) is |Phi|/c^2; the model error of the linear metric is the first omitted term,
of order (Phi/c^2)^2 in g_00 (the PPN beta term) and (v/c)^2 Phi/c^2.

Derivation: docs/notes/tier_notes/tier15b.md, "The weak field of any sources".
"""

TIER = (15, "b")  # the tier that introduced this module

import math

from mathematics.analysis import symbolic as S
from physics.relativity.general import solutions
from physics.relativity.general.spacetime import Metric

G_NEWTON = 6.67430e-11  # m^3 kg^-1 s^-2, CODATA 2018, standard uncertainty 1.5e-15
C_LIGHT = 299792458.0  # m/s, exact
WEAK_EDGE = 1e-2  # |Phi|/c^2 below which the linear metric's model error (Phi/c^2)^2 is 1e-4 of h or less
STRONG_EDGE = 0.1  # above it no expansion holds: an exact solution, or numerical relativity, or a refusal

_V, _N = S.variable, S.number
CART = ("x0", "x", "y", "z")


def _distance(c):
    x, y, z = _V("x"), _V("y"), _V("z")
    return S.sqrt(S.add(S.power(S.subtract(x, _N(float(c[0]))), 2), S.power(S.subtract(y, _N(float(c[1]))), 2),
                        S.power(S.subtract(z, _N(float(c[2]))), 2)))


def potential(sources):
    """Phi / c^2 = -sum m_k / |x - x_k| (rule 1), m_k = G M_k / c^2 in metres, an expression in x, y, z."""
    return S.add(*[S.multiply(_N(-float(s["m"])), S.power(_distance(s["place"]), -1)) for s in sources])


def vector_potential(sources):
    """h_0i = -4 V_i / c^3 as three expressions (rules 2 and 3): spin S_k = G J_k / c^3 = m_k a_k (a vector, m^2) and
    velocity beta_k = v_k / c of each source."""
    x = [_V("x"), _V("y"), _V("z")]
    out = [S.ZERO, S.ZERO, S.ZERO]
    for s in sources:
        c = s["place"]
        d = [S.subtract(x[i], _N(float(c[i]))) for i in range(3)]
        inv_r = S.power(_distance(c), -1)
        spin = s.get("spin_vector", (0.0, 0.0, 0.0))
        beta = s.get("beta", (0.0, 0.0, 0.0))
        cross = [S.subtract(S.multiply(_N(float(spin[1])), d[2]), S.multiply(_N(float(spin[2])), d[1])),
                 S.subtract(S.multiply(_N(float(spin[2])), d[0]), S.multiply(_N(float(spin[0])), d[2])),
                 S.subtract(S.multiply(_N(float(spin[0])), d[1]), S.multiply(_N(float(spin[1])), d[0]))]
        for i in range(3):
            if any(spin):
                out[i] = S.add(out[i], S.multiply(_N(-2.0), cross[i], S.power(inv_r, 3)))
            if beta[i]:
                out[i] = S.add(out[i], S.multiply(_N(-4.0 * float(s["m"]) * float(beta[i])), inv_r))
    return out


def metric(sources, gamma=1.0):
    """g = eta + h for the sources (rules 1 to 3), gamma the PPN coefficient of the space part (1 in general
    relativity; an alternate world may bend it)."""
    phi = potential(sources)
    two_phi = S.multiply(_N(2.0), phi)
    comps = {(0, 0): S.negate(S.add(S.ONE, two_phi))}
    space = S.subtract(S.ONE, S.multiply(_N(float(gamma)), two_phi))
    for i in (1, 2, 3):
        comps[(i, i)] = space
    for i, h in enumerate(vector_potential(sources), start=1):
        if h != S.ZERO:
            comps[(0, i)] = h
    return Metric("weak field", CART, comps)


def edge(sources, points):
    """The largest |Phi|/c^2 over the points (the bodies' surfaces, a path): the tree's parameter."""
    phi = potential(sources)
    return max(abs(S.evaluate(phi, {"x": p[0], "y": p[1], "z": p[2]})) for p in points)


def frame_dragging(sources, point):
    """Omega_LT = -(c/2) curl h at a point, in rad per metre of x^0 (times c gives rad/s): symbolic curl of the
    metric's h_0i."""
    h = vector_potential(sources)
    names = ("x", "y", "z")
    env = dict(zip(names, point))

    def d(i, j):  # d h_i / d x_j
        return S.evaluate(S.derivative(h[i], names[j]), env) if h[i] != S.ZERO else 0.0

    curl = (d(2, 1) - d(1, 2), d(0, 2) - d(2, 0), d(1, 0) - d(0, 1))
    return tuple(-0.5 * c for c in curl)


def geodetic(sources, point, beta, gamma=1.0):
    """Omega_geo = (gamma + 1/2) beta x grad(Phi/c^2), rad per metre of x^0, at a point moving at beta = v/c."""
    phi = potential(sources)
    names = ("x", "y", "z")
    env = dict(zip(names, point))
    grad = [S.evaluate(S.derivative(phi, n), env) for n in names]
    k = gamma + 0.5
    return (k * (beta[1] * grad[2] - beta[2] * grad[1]), k * (beta[2] * grad[0] - beta[0] * grad[2]),
            k * (beta[0] * grad[1] - beta[1] * grad[0]))


# ---- extended bodies: Poisson's equation on a grid (rule 4) ---------------------------------------------------------


def poisson_grid(density, half, n, tolerance=1e-10, max_sweeps=4000):
    """Phi/c^2 on an n^3 grid over the cube [-half, half]^3 for the density function density(x, y, z) in kg/m^3.

    lap u = 4 pi G rho / c^2 by the 7-point Laplacian (truncation error h^2/12 times the fourth derivatives), solved
    by red-black SOR with omega = 2 / (1 + sin(pi / (n - 1))) (Young's optimum for the model problem); the boundary
    holds the monopole and quadrupole of the grid's own mass about its centre (error of order the octupole,
    (size/half)^3 of the monopole). Returns (grid as a flat list, spacing, sweeps, the last sweep's largest change)."""
    h = 2 * half / (n - 1)
    coords = [-half + h * i for i in range(n)]
    k = 4 * math.pi * G_NEWTON / C_LIGHT ** 2
    rho = [density(coords[i], coords[j], coords[l]) for i in range(n) for j in range(n) for l in range(n)]
    mass, dip = 0.0, [0.0, 0.0, 0.0]
    for i in range(n):
        for j in range(n):
            for l in range(n):
                m = rho[(i * n + j) * n + l] * h ** 3
                mass += m
                dip[0] += m * coords[i]
                dip[1] += m * coords[j]
                dip[2] += m * coords[l]
    gm = G_NEWTON / C_LIGHT ** 2
    centre = [d / mass for d in dip] if mass else [0.0, 0.0, 0.0]
    quad = [[0.0] * 3 for _ in range(3)]  # Q_ab = sum m (3 x_a x_b - r^2 delta_ab) about the centre of mass
    for i in range(n):
        for j in range(n):
            for l in range(n):
                m = rho[(i * n + j) * n + l] * h ** 3
                if m:
                    d = (coords[i] - centre[0], coords[j] - centre[1], coords[l] - centre[2])
                    r2 = d[0] ** 2 + d[1] ** 2 + d[2] ** 2
                    for a in range(3):
                        for b in range(3):
                            quad[a][b] += m * (3 * d[a] * d[b] - (r2 if a == b else 0.0))
    u = [0.0] * (n ** 3)
    for i in range(n):
        for j in range(n):
            for l in range(n):
                d = (coords[i] - centre[0], coords[j] - centre[1], coords[l] - centre[2])
                r = max(math.sqrt(d[0] ** 2 + d[1] ** 2 + d[2] ** 2), h)
                q = sum(quad[a][b] * d[a] * d[b] for a in range(3) for b in range(3))
                u[(i * n + j) * n + l] = -gm * (mass / r + 0.5 * q / r ** 5)  # monopole + quadrupole; no dipole
    omega = 2 / (1 + math.sin(math.pi / (n - 1)))
    src = [k * rho[q] * h * h for q in range(n ** 3)]
    n2 = n * n
    change = 0.0
    for sweep in range(max_sweeps):
        change = 0.0
        for colour in (0, 1):
            for i in range(1, n - 1):
                for j in range(1, n - 1):
                    start = 1 + ((i + j + 1 + colour) % 2)
                    base = (i * n + j) * n
                    for l in range(start, n - 1, 2):
                        q = base + l
                        new = (u[q - n2] + u[q + n2] + u[q - n] + u[q + n] + u[q - 1] + u[q + 1] - src[q]) / 6.0
                        delta = omega * (new - u[q])
                        u[q] += delta
                        if abs(delta) > change:
                            change = abs(delta)
        if change < tolerance * gm * mass / half:
            return u, h, sweep + 1, change
    return u, h, max_sweeps, change


def ball(centre, radius, mass):
    """The density of a uniform ball (a shape of the language): mass / (4/3 pi R^3) inside, 0 outside."""
    rho = mass / (4.0 / 3.0 * math.pi * radius ** 3)
    return lambda x, y, z: rho if (x - centre[0]) ** 2 + (y - centre[1]) ** 2 + (z - centre[2]) ** 2 <= radius ** 2 \
        else 0.0


# ---- the tree: which metric the sources give --------------------------------------------------------------------------


def infer(sources, probe_points=(), collapsing=False):
    """(branch, why, edge value) for a set of sources, each {m, a, q, radius, place, beta}: the tree of theories'
    choice of the geometry.

    - one source at rest in its own field: the exact solution (solutions.choose), whatever its field strength;
    - a spherical body collapsing (pressureless): numerical relativity of spherical dust (collapse.py);
    - several sources with |Phi|/c^2 <= WEAK_EDGE at the probe points and every |beta| <= 0.1: the weak field;
    - several sources up to STRONG_EDGE: the post-Newtonian expansion (Einstein-Infeld-Hoffmann, Tier 10's
      `theory post_newtonian`), model error (|Phi|/c^2)^2;
    - beyond: refused. Two compact bodies close together need 3+1 numerical relativity (a constrained hyperbolic
      system of 10 fields in three dimensions with excision or punctures; out of this engine's scope)."""
    if collapsing:
        return "numerical", "a pressureless spherical body collapsing: Einstein's equations reduce to one ODE a shell", 0.0
    if len(sources) == 1:
        found = solutions.choose(sources)
        return "exact", f"{found[0]}: {found[2]}", 0.0
    surfaces = list(probe_points)
    for s in sources:
        r = float(s.get("radius", 0.0))
        if r > 0.0:  # a point source's own field has no largest value: its probes or its surface say where to read
            surfaces.append(tuple(float(s["place"][i]) + (r if i == 0 else 0.0) for i in range(3)))
    if not surfaces:
        raise ValueError("point sources with no radius and no probe point: the edge |Phi|/c^2 has no place to be read")
    value = edge(sources, surfaces)
    speed = max((math.sqrt(sum(b * b for b in s.get("beta", (0, 0, 0)))) for s in sources), default=0.0)
    if value <= WEAK_EDGE and speed <= 0.1:
        return "weak", f"|Phi|/c^2 = {value:.3g} <= {WEAK_EDGE}: g = eta + h, model error (Phi/c^2)^2", value
    if value <= STRONG_EDGE:
        return "post_newtonian", f"|Phi|/c^2 = {value:.3g}: the 1PN expansion, model error (Phi/c^2)^2", value
    raise ValueError(f"|Phi|/c^2 = {value:.3g} > {STRONG_EDGE} with {len(sources)} sources: the strong field of "
                     "several bodies needs 3+1 numerical relativity, which this engine does not hold (E807)")
