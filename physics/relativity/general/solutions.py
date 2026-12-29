"""Exact solutions of Einstein's equations, as `Metric`s, and their choice from the sources (the tree's exact branch).

Every metric is in SI lengths: x^0 = c t, and each source enters as a length.

- m = G M / c^2, half the Schwarzschild radius;
- a = J / (M c), the spin length (|a| <= m, or the solution has no horizon: a naked singularity);
- q^2 = G Q^2 / (4 pi eps0 c^4), the charge length squared (q^2 + a^2 <= m^2 for a horizon);
- l = sqrt(3 / Lambda), de Sitter's radius.

The solutions (each a vacuum or electrovacuum solution of G_mu_nu + Lambda g_mu_nu = 8 pi G T_mu_nu / c^4):

1. Schwarzschild (1916): one spherical mass, no spin, no charge. Birkhoff's theorem makes it the only spherically
   symmetric vacuum solution, so it holds outside any spherical body, static or not.
2. Reissner-Nordstrom (1916, 1918): f = 1 - 2m/r + q^2/r^2 in place of 1 - 2m/r. Its Ricci tensor is the Maxwell
   stress of the charge's field; its Ricci scalar is 0 (the stress is traceless).
3. Kerr (1963), in Boyer-Lindquist coordinates: one spinning mass. Kerr-Newman (1965) adds charge by 2 m r -> 2 m r -
   q^2. The exterior of a spinning star is not Kerr beyond the order of J (its quadrupole differs, Hartle-Thorne
   1968): model error of order (a/R)^2 (m/R) for a body of radius R.
4. Kerr-Schild form (Kerr 1963; Debney, Kerr and Schild 1969), in Cartesian coordinates (x^0, x, y, z):
       g_mu_nu = eta_mu_nu + f l_mu l_nu,  l = (1, (r x + a y)/(r^2 + a^2), (r y - a x)/(r^2 + a^2), z/r),
       f = (2 m r - q^2) r^2 / (r^4 + a^2 z^2),  r^4 - (x^2 + y^2 + z^2 - a^2) r^2 - a^2 z^2 = 0.
   l is null for eta and for g. Then g^mu_nu = eta^mu_nu - f l^mu l^nu. Proof: (eta + f l l)(eta^-1 - f l^ l^) =
   I + f l l^ - f l l^ - f^2 l (l . l) l^ = I, since l . l = eta^ab l_a l_b = 0. The coordinates are regular at the
   horizon and on the axis; the ray tracer runs in them.
5. de Sitter (1917), static patch: f = 1 - r^2/l^2. Its Ricci scalar is 4 Lambda = 12/l^2 (a check).
6. Flat FLRW in conformal time eta (x^0 = c eta): g = a(eta)^2 eta_mu_nu. Dust gives a = (eta/eta_0)^2; radiation
   a = eta/eta_0. Friedmann's equations are its G_00 and G_ii.

Derivation: docs/notes/tier_notes/tier15b.md, "From the sources to the metric".
"""

TIER = (15, "b")  # the tier that introduced this module

from mathematics.analysis import symbolic as S
from physics.relativity.general.spacetime import Metric

SPHERICAL = ("x0", "r", "theta", "phi")
CARTESIAN = ("x0", "x", "y", "z")
_V = S.variable
_N = S.number


class SourceError(ValueError):
    """Sources that no exact solution holds, or that give no horizon where one is asked for."""


def _sin2():
    return S.power(S.sin(_V("theta")), 2)


def static_spherical(name, f, parameters):
    """-f c^2 dt^2 + dr^2 / f + r^2 dOmega^2 for an expression f(r)."""
    r = _V("r")
    return Metric(name, SPHERICAL, {(0, 0): S.negate(f), (1, 1): S.power(f, -1), (2, 2): S.power(r, 2),
                                    (3, 3): S.multiply(S.power(r, 2), _sin2())}, parameters=parameters)


def schwarzschild(m):
    """Rule 1: m = G M / c^2 in metres."""
    f = S.subtract(S.ONE, S.multiply(_N(2), _V("m"), S.power(_V("r"), -1)))
    return static_spherical("Schwarzschild", f, {"m": m})


def reissner_nordstrom(m, q):
    """Rule 2: q = sqrt(G Q^2 / (4 pi eps0 c^4)) in metres."""
    r = _V("r")
    f = S.add(S.ONE, S.multiply(_N(-2), _V("m"), S.power(r, -1)), S.multiply(S.power(_V("q"), 2), S.power(r, -2)))
    return static_spherical("Reissner-Nordstrom", f, {"m": m, "q": q})


def de_sitter(ell):
    """Rule 5: the static patch, l = sqrt(3 / Lambda) in metres."""
    f = S.subtract(S.ONE, S.multiply(S.power(_V("r"), 2), S.power(_V("l"), -2)))
    return static_spherical("de Sitter", f, {"l": ell})


def kerr(m, a, q=0.0):
    """Rule 3: Kerr (q = 0) or Kerr-Newman in Boyer-Lindquist coordinates."""
    r, th = _V("r"), _V("theta")
    s2, c2 = _sin2(), S.power(S.cos(th), 2)
    sigma = S.add(S.power(r, 2), S.multiply(S.power(_V("a"), 2), c2))
    two_mr = S.subtract(S.multiply(_N(2), _V("m"), r), S.power(_V("q"), 2))
    delta = S.add(S.power(r, 2), S.negate(two_mr), S.power(_V("a"), 2))
    isig = S.power(sigma, -1)
    g00 = S.negate(S.subtract(S.ONE, S.multiply(two_mr, isig)))
    g03 = S.negate(S.multiply(two_mr, _V("a"), s2, isig))
    g33 = S.multiply(S.add(S.power(r, 2), S.power(_V("a"), 2), S.multiply(two_mr, S.power(_V("a"), 2), s2, isig)), s2)
    comps = {(0, 0): g00, (0, 3): g03, (1, 1): S.multiply(sigma, S.power(delta, -1)), (2, 2): sigma, (3, 3): g33}
    return Metric("Kerr" if q == 0.0 else "Kerr-Newman", SPHERICAL, comps, parameters={"m": m, "a": a, "q": q})


def kerr_schild_parts():
    """(r, its partials, f, l_mu) of rule 4: f and l as expressions in x, y, z and the auxiliary r, which is given
    by its own expression and partial derivatives. From F = r^4 - (rho^2 - a^2) r^2 - a^2 z^2 = 0 and the implicit
    function theorem (dr/dx = -F_x / F_r, F_r = 2 r (2 r^2 - rho^2 + a^2) != 0 outside the ring r = 0):
        dr/dx = x r / D, dr/dy = y r / D, dr/dz = z (r^2 + a^2) / (r D),  D = 2 r^2 - rho^2 + a^2."""
    x, y, z, a, r = _V("x"), _V("y"), _V("z"), _V("a"), _V("r")
    rho2 = S.add(S.power(x, 2), S.power(y, 2), S.power(z, 2))
    w = S.subtract(rho2, S.power(a, 2))
    disc = S.add(S.power(w, 2), S.multiply(_N(4), S.power(a, 2), S.power(z, 2)))
    r_expr = S.sqrt(S.multiply(_N((1, 2)), S.add(w, S.sqrt(disc))))
    iD = S.power(S.add(S.multiply(_N(2), S.power(r, 2)), S.negate(rho2), S.power(a, 2)), -1)
    partials = {"x": S.multiply(x, r, iD), "y": S.multiply(y, r, iD),
                "z": S.multiply(z, S.add(S.power(r, 2), S.power(a, 2)), S.power(r, -1), iD)}
    r2a2 = S.power(S.add(S.power(r, 2), S.power(a, 2)), -1)
    f = S.multiply(S.subtract(S.multiply(_N(2), _V("m"), r), S.power(_V("q"), 2)), S.power(r, 2),
                   S.power(S.add(S.power(r, 4), S.multiply(S.power(a, 2), S.power(z, 2))), -1))
    l = [S.ONE, S.multiply(S.add(S.multiply(r, x), S.multiply(a, y)), r2a2),
         S.multiply(S.subtract(S.multiply(r, y), S.multiply(a, x)), r2a2), S.multiply(z, S.power(r, -1))]
    return r_expr, partials, f, l


def kerr_schild(m, a=0.0, q=0.0):
    """Rule 4: Kerr-Newman (Schwarzschild for a = q = 0) in Cartesian Kerr-Schild coordinates, with its inverse and
    the auxiliary r."""
    r_expr, partials, f, l = kerr_schild_parts()
    eta = (-1, 1, 1, 1)
    comps, inverse = {}, [[S.ZERO] * 4 for _ in range(4)]
    lup = [S.negate(l[0])] + l[1:]
    for i in range(4):
        for j in range(4):
            lower = S.multiply(f, l[i], l[j])
            upper = S.negate(S.multiply(f, lup[i], lup[j]))
            if i == j:
                lower, upper = S.add(_N(eta[i]), lower), S.add(_N(eta[i]), upper)
            if i <= j:
                comps[(i, j)] = lower
            inverse[i][j] = upper
    return Metric("Kerr-Schild" if a or q else "Schwarzschild (Kerr-Schild)", CARTESIAN, comps, inverse=inverse,
                  parameters={"m": m, "a": a, "q": q}, auxiliary={"r": (r_expr, partials)})


def flrw_conformal(scale_factor):
    """Rule 6: a(eta)^2 (-d(c eta)^2 + dx^2 + dy^2 + dz^2), scale_factor an expression in x0 = c eta."""
    a2 = S.power(scale_factor, 2)
    return Metric("FLRW (flat, conformal time)", CARTESIAN,
                  {(0, 0): S.negate(a2), (1, 1): a2, (2, 2): a2, (3, 3): a2})


def dust_scale_factor(eta0):
    """a = (x0 / (c eta0))^2, flat dust (rule 6); eta0 in metres (c times the conformal age)."""
    return S.multiply(S.power(_V("x0"), 2), _N(1.0 / (eta0 * eta0)))


# ---- the radii a metric is read by ------------------------------------------------------------------------------------


def horizon(m, a=0.0, q=0.0):
    """r_+ = m + sqrt(m^2 - a^2 - q^2), the outer horizon; refused where there is none (a naked singularity)."""
    d = m * m - a * a - q * q
    if d < 0.0:
        raise SourceError(f"a^2 + q^2 = {a * a + q * q:.6g} m^2 exceeds m^2 = {m * m:.6g} m^2: no horizon "
                          "(a naked singularity; cosmic censorship assumed, Penrose 1969)")
    return m + d ** 0.5


def isco(m, a=0.0):
    """The innermost stable circular orbit, prograde (Bardeen, Press and Teukolsky 1972, eq. 2.21): 6 m at a = 0."""
    chi = a / m
    z1 = 1 + (1 - chi * chi) ** (1 / 3) * ((1 + chi) ** (1 / 3) + (1 - chi) ** (1 / 3))
    z2 = (3 * chi * chi + z1 * z1) ** 0.5
    return m * (3 + z2 - ((3 - z1) * (3 + z1 + 2 * z2)) ** 0.5 * (1 if chi >= 0 else -1))


# ---- the tree's exact branch: which solution the sources give ------------------------------------------------------


def choose(sources):
    """(the solution's name, a function making its Metric, why) for a list of sources, each a dict with m, a, q,
    radius (0 for a point). The exact branch holds one source alone; any other set goes to the weak field or the
    post-Newtonian branch (physics.relativity.general.weak_field)."""
    if len(sources) != 1:
        return None
    s = sources[0]
    m, a, q = s.get("m", 0.0), s.get("a", 0.0), s.get("q", 0.0)
    if a == 0.0 and q == 0.0:
        return ("Schwarzschild", lambda: schwarzschild(m), "one spherical mass: Birkhoff's theorem")
    if a == 0.0:
        return ("Reissner-Nordstrom", lambda: reissner_nordstrom(m, q), "one spherical charged mass")
    return ("Kerr-Newman" if q else "Kerr", lambda: kerr(m, a, q), "one spinning mass (exterior to order J)")
