"""The field's energy and momentum: the energy density, Poynting's vector, the momentum
density, and Poynting's theorem kept as an account on the Yee grid (A11.44).

From Maxwell's equations, E . (Ampere-Maxwell) - B . (Faraday) / mu0 and the identity
div (E x B) = B . curl E - E . curl B give Poynting's theorem,

    d/dt (eps0 E^2 / 2 + B^2 / (2 mu0)) + div (E x B / mu0) = -J . E,

so the field holds the energy density u = (eps0 / 2)(E^2 + c^2 B^2), carries it at the rate
S = E x B / mu0 through each square metre, and gives J . E to the currents each second. The
same steps with the force density rho E + J x B give the momentum density g = eps0 E x B =
S / c^2 (Jackson, Classical Electrodynamics, 3rd ed., section 6.7).

On the grid the theorem holds exactly, in exact arithmetic, for the staggered energy
W^n = |E^n|^2 + c B^(n-1/2) . c B^(n+1/2): Ampere-Maxwell's half-step moves E by S C (c B)
less the kick k = (dt / eps0) J, Faraday's moves c B by -S C^T E, the two discrete curls each
other's transposes on a periodic grid and between walls, so

    W^(n+1) - W^n = (E^(n+1) - E^n) . (E^(n+1) + E^n) + c B^(n+1/2) . (c B^(n+3/2) - c B^(n-1/2))
                  = (S C cB - k) . (E^(n+1) + E^n) - S cB . C^T (E^(n+1) + E^n)
                  = -k . (E^(n+1) + E^n),

the discrete form of dU/dt = -integral of J . E, with U = (eps0 / 2) ds^d W. The grid holds
floats, so the account is kept with a proven tolerance from the grid's rounding radius
(A11.39); an absorbing layer's electric and magnetic losses only take energy away (the same
sum with the losses' terms, YeeGrid._absorbing_layer), so there the account's remainder is the
energy the layer drank, the field's energy radiated out of the region. Derivation:
docs/tier_notes/tier11c.md, "Energy and momentum in empty space".
"""

import math

from engine.tier0_kinematics_scalar.quantity import Quantity
from engine.tier11c_fields_that_move import units
from engine.tier11c_fields_that_move.grid_rounding import gamma
from engine.tier11c_fields_that_move.yee import LIGHT, MU0, MU0_SHARE


def _cross(a, b):
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def _dot(a, b):
    total = a[0] * b[0]
    for x, y in zip(a[1:], b[1:]):
        total = total + x * y
    return total


def energy_density(E, B, eps0=units.EPSILON0, c=units.C):
    """u = (eps0 / 2)(E^2 + c^2 B^2), in J/m^3, from E (V/m) and B (T) as 3-tuples (A11.44)."""
    return 0.5 * eps0 * (_dot(E, E) + c * c * _dot(B, B))


def poynting_vector(E, B, mu0=units.MU0):
    """S = E x B / mu0, the energy crossing each square metre each second, W/m^2 (A11.44)."""
    return tuple(s / mu0 for s in _cross(E, B))


def momentum_density(E, B, eps0=units.EPSILON0):
    """g = eps0 E x B = S / c^2, the field's momentum in each cubic metre, N s/m^3 (A11.44)."""
    return tuple(eps0 * s for s in _cross(E, B))


def interaction_momentum(fields_one, fields_two, nodes, eps0):
    """The cross term of the field's momentum between two sources, eps0 sum of (E1 x B2 +
    E2 x B1) w over quadrature nodes (place, weight w in m^3), in N s: fields_one(x) and
    fields_two(x) give each source's (E, B) at x as float 3-tuples. Each source's own term
    moves with it unchanged when it moves uniformly, so this term alone changes as two such
    charges pass (A11.44)."""
    total = [0.0, 0.0, 0.0]
    for x, w in nodes:
        E1, B1 = fields_one(x)
        E2, B2 = fields_two(x)
        a, b = _cross(E1, B2), _cross(E2, B1)
        for i in range(3):
            total[i] += (a[i] + b[i]) * w
    return tuple(eps0 * t for t in total)


def gauss_legendre(n):
    """Gauss and Legendre's n nodes and weights on [-1, 1], each node by Newton's method on
    the Legendre polynomial P_n, its first guess cos(pi (i - 1/4) / (n + 1/2))."""
    nodes, weights = [], []
    for i in range(1, n + 1):
        x = math.cos(math.pi * (i - 0.25) / (n + 0.5))
        for _ in range(100):
            p0, p1 = 1.0, x
            for k in range(2, n + 1):
                p0, p1 = p1, ((2 * k - 1) * x * p1 - (k - 1) * p0) / k
            slope = n * (x * p1 - p0) / (x * x - 1.0)
            step = p1 / slope
            x -= step
            if abs(step) < 1e-16:
                break
        nodes.append(x)
        weights.append(2.0 / ((1.0 - x * x) * slope * slope))
    return nodes, weights


def two_centre_nodes(one, two, order=(16, 24, 24)):
    """Quadrature nodes (place, weight in m^3) over all space for a field product singular as
    1/r^2 at two places, one and two (m), d apart.

    A partition of unity w_1 = r_2^2 / (r_1^2 + r_2^2), w_2 = 1 - w_1, gives each centre the
    part of space near it: about each, spherical coordinates with the pole toward the other
    centre, so the product times r^2 is bounded and its kink at the other centre falls on the
    pole and on a panel's edge. Radially r = d s / (1 - s), s in [0, 1/2] and [1/2, 1], so a
    product falling as 1/r^4 gives a bounded integrand to s = 1; Gauss-Legendre in s and in
    cos(theta), the midpoint rule in phi. order = (radial nodes a panel, theta, phi)."""
    radial, polar, turns = order
    s_nodes, s_weights = gauss_legendre(radial)
    t_nodes, t_weights = gauss_legendre(polar)
    found = []
    for centre, other in ((one, two), (two, one)):
        axis = tuple(o - c for o, c in zip(other, centre))
        d = math.sqrt(math.fsum(a * a for a in axis))
        e3 = tuple(a / d for a in axis)
        guess = (0.0, 0.0, 1.0) if abs(e3[2]) < 0.9 else (1.0, 0.0, 0.0)
        e1 = _cross(guess, e3)
        size = math.sqrt(math.fsum(a * a for a in e1))
        e1 = tuple(a / size for a in e1)
        e2 = _cross(e3, e1)
        for low, high in ((0.0, 0.5), (0.5, 1.0)):
            for s0, ws in zip(s_nodes, s_weights):
                s = low + (high - low) * 0.5 * (s0 + 1.0)
                r = d * s / (1.0 - s)
                radial_weight = ws * 0.5 * (high - low) * d / (1.0 - s) ** 2 * r * r
                for ct, wt in zip(t_nodes, t_weights):
                    st = math.sqrt(1.0 - ct * ct)
                    for j in range(turns):
                        phi = 2.0 * math.pi * (j + 0.5) / turns
                        a, b = st * math.cos(phi), st * math.sin(phi)
                        x = tuple(centre[i] + r * (a * e1[i] + b * e2[i] + ct * e3[i])
                                  for i in range(3))  # fmt: skip
                        near = math.fsum((x[i] - centre[i]) ** 2 for i in range(3))
                        far = math.fsum((x[i] - other[i]) ** 2 for i in range(3))
                        share = far / (near + far)
                        found.append((x, radial_weight * wt * (2.0 * math.pi / turns) * share))
    return found


def heaviside_floats(q, place, velocity, x, c, k):
    """(E, B) of a charge q (C) moving uniformly at `velocity` (m/s), now at `place` (m), at
    x (m), in floats: Heaviside's field (retarded.heaviside_field, A11.48) and B = v x E / c^2,
    for the quadrature's thousands of places."""
    d = tuple(a - b for a, b in zip(x, place))
    beta = tuple(u / c for u in velocity)
    R2 = d[0] * d[0] + d[1] * d[1] + d[2] * d[2]
    across = _cross(d, beta)
    squash = 1.0 - (across[0] ** 2 + across[1] ** 2 + across[2] ** 2) / R2
    b2 = beta[0] ** 2 + beta[1] ** 2 + beta[2] ** 2
    f = k * q * (1.0 - b2) / (R2 * math.sqrt(R2) * squash * math.sqrt(squash))
    E = (f * d[0], f * d[1], f * d[2])
    B = tuple(a / (c * c) for a in _cross(velocity, E))
    return E, B


def interaction_momentum_rate(one, two, c=LIGHT, order=(16, 24, 24), coarse=(12, 16, 16)):
    """d/dt of the field's interaction momentum between two charges in uniform motion, N:
    one, two = (q in C, place now in m, velocity in m/s). Both fields move rigidly, so the
    term depends on their separation alone and its rate is a centred difference over a
    step h in which each moves a ten-thousandth of their distance; the nodes ride with the
    charges, so the quadrature's error nearly cancels in the difference.

    Returns (rate, estimate): the rate on `order`, and the size of its change from `coarse`,
    the quadrature's error estimated by refinement, an estimate without a proof (A11.38,
    A11.44). Momentum's
    conservation asks rate = -(F1 + F2): the field takes what the third law's failure leaves."""
    eps0 = 1.0 / (MU0 * c * c)
    k = 1.0 / (4.0 * math.pi * eps0)
    (q1, r1, v1), (q2, r2, v2) = one, two
    gap = math.sqrt(math.fsum((a - b) ** 2 for a, b in zip(r1, r2)))
    fastest = max(math.sqrt(math.fsum(u * u for u in v)) for v in (v1, v2))
    h = 1e-4 * gap / fastest if fastest > 0.0 else 0.0
    if h == 0.0:
        return (0.0, 0.0, 0.0), 0.0

    def at(t, n):
        p1 = tuple(a + t * u for a, u in zip(r1, v1))
        p2 = tuple(a + t * u for a, u in zip(r2, v2))
        return interaction_momentum(
            lambda x: heaviside_floats(q1, p1, v1, x, c, k),
            lambda x: heaviside_floats(q2, p2, v2, x, c, k),
            two_centre_nodes(p1, p2, n),
            eps0,
        )

    def rate(n):
        before, after = at(-h, n), at(h, n)
        return tuple((b - a) / (2.0 * h) for a, b in zip(before, after))

    found, rough = rate(order), rate(coarse)
    estimate = math.sqrt(math.fsum((a - b) ** 2 for a, b in zip(found, rough)))
    return found, estimate


class EnergyAccount:
    """Poynting's theorem kept on a Yee grid, step by step (A11.44).

    W is the staggered energy sum (V/m)^2 and `work` the sum of k . (E^(n+1) + E^n) over the
    steps taken through the account; in exact arithmetic W - W0 + work + drunk = 0, where
    `drunk` is what an absorbing layer's losses took, the sum of alpha (F' + F)^2 over its
    places and half-steps (YeeGrid.absorbed), zero on a periodic grid or between walls. The
    floats differ from exact arithmetic by the grid's rounding radius r on the 2-norm of the
    state (A11.39), so each W, each k . E and the drunk sum is in error by a bound worked from
    r; the account holds when its remainder lies within their sum, on either side."""

    def __init__(self, grid):
        if grid.last == "faraday":  # A11.44: W is defined after a whole step
            raise ValueError("an energy account starts after a whole step of the grid (A11.44)")
        self.grid = grid
        self.W0, self.W0_bound = self._staggered()
        self.work = 0.0  # sum of k . (E^(n+1) + E^n), (V/m)^2
        self.kicks_norm = 0.0  # sum of each step's |k|, its 2-norm, for the work's bound
        self.work_rounding = 0.0  # each product's own rounding, summed
        self.steps = 0
        self.bent = False  # a what if switched a law off: the theorem no longer applies
        self.drunk0 = grid.absorbed.value  # what the layer took before the account began

    def _delta(self):
        """The rounding radius as a bound on the 2-norm of the state's error (A11.39): the
        radius itself below S sqrt(d) = 1, and sqrt(N) times it at the limit, where it bounds
        each value instead."""
        grid = self.grid
        r = grid.rounding.radius()
        if grid.rounding.at_limit:
            e_axes, b_axes = grid.held()
            r = _up(math.sqrt(grid.size * (len(e_axes) + len(b_axes))) * r)
        return r

    def _staggered(self):
        """(W, its error bound) from the grid as it stands."""
        grid = self.grid
        e_axes, b_axes = grid.held()
        coming = grid.pending_curl("faraday")
        E = [x for a in e_axes for x in grid.E[a][: grid.size]]
        minus = [x for a in b_axes for x in grid.cB[a][: grid.size]]
        plus = [x + dx for a in b_axes for x, dx in zip(grid.cB[a], coming.get(a, ()))]
        terms = [x * x for x in E] + [x * y for x, y in zip(minus, plus)]
        W = math.fsum(terms)
        norm_E = _up(math.sqrt(math.fsum(x * x for x in E)))
        norm_minus = _up(math.sqrt(math.fsum(x * x for x in minus)))
        norm_plus = _up(math.sqrt(math.fsum(x * x for x in plus)))
        delta = self._delta()
        # c B^(n+1/2) is c B^(n-1/2) moved by one Faraday half-step, computed in floats:
        # its error carries delta by the half-step's norm, plus that step's own rounding
        largest = grid.largest()
        own = _up(math.sqrt(len(plus)) * gamma(7) * _up((1.0 + 4.0 * grid.courant) * largest))
        delta_plus = _up(grid.rounding.half * delta + own)
        exact_gap = _up(
            delta * _up(2.0 * norm_E + delta)
            + delta_plus * norm_minus
            + _up(norm_plus + delta_plus) * delta
        )
        evaluation = _up(gamma(3) * math.fsum(abs(t) for t in terms))
        return W, _up(exact_gap + evaluation)

    def step(self, kicks=None):
        """One whole step of the grid with the current's kicks, counted (A11.44). `kicks` is a
        dict, or a function of the grid after Faraday's half-step that returns one: a current
        that depends on the field it drives, as a charge's does (cavity, A11.88)."""
        grid = self.grid
        grid.half_step("faraday")
        kicks = kicks(grid) if callable(kicks) else (kicks or {})
        before = {key: grid.E[key[0]][key[1]] for key in kicks}
        grid.half_step("ampere", kicks)
        if not (grid.faraday_on and grid.ampere_on):  # A11.44: a what if bends the theorem
            self.bent = True
        products = [kick * (before[key] + grid.E[key[0]][key[1]]) for key, kick in kicks.items()]
        self.work += math.fsum(products)
        self.work_rounding = _up(self.work_rounding + gamma(3) * math.fsum(map(abs, products)))
        self.kicks_norm = _up(self.kicks_norm + math.sqrt(math.fsum(k * k for k in kicks.values())))
        self.steps += 1

    def reading(self):
        """The account in joules (per metre across a plane, per square metre across a line):
        the field's energy now and at the start, the work the field did on the currents, the
        energy an absorbing layer drank, counted by the layer itself, the remainder W - W0 +
        work + drunk and the proven bound on its size from rounding; `holds` when the
        remainder's size is within the bound (A11.44, A11.41)."""
        grid = self.grid
        W, W_bound = self._staggered()
        delta = self._delta()
        work_bound = _up(_up(2.0 * delta * self.kicks_norm) + self.work_rounding)
        bound = _up(W_bound + self.W0_bound + work_bound)
        drunk = grid.absorbed.value - self.drunk0
        drunk_bound = _up(2.0 * grid.absorbed.bound(grid.rounding.radius()))
        bound = _up(bound + drunk_bound)
        sizes = abs(W) + abs(self.W0) + abs(self.work) + abs(drunk)
        bound = _up(bound + 5.0 * gamma(1) * sizes)
        residual = W - self.W0 + self.work + drunk
        scale = 0.5 * grid.eps0 * grid.cell**grid.axes  # J per (V/m)^2

        dimension = units.JOULE / units.METRE ** (3 - grid.axes)

        def joules(x, extra=0.0):  # eps0's measured share, generously twice it, and rounding
            return Quantity(scale * x, dimension, _up(abs(scale * x) * MU0_SHARE * 2.0 + extra))

        absorbing = "absorbing" in grid.boundary
        if self.bent:
            holds = None  # A11.44: Faraday's law or the displacement current switched off
        else:
            holds = (
                abs(residual) <= bound
            )  # A11.44, A11.41: Poynting's theorem, the layer's drink in
        return {
            "energy": joules(W, scale * W_bound),
            "energy_at_start": joules(self.W0, scale * self.W0_bound),
            "work_on_currents": joules(self.work, scale * work_bound),
            "absorbed": joules(drunk, scale * drunk_bound) if absorbing else None,
            "residual": scale * residual,
            "bound": _up(scale * bound),
            "holds": holds,
            "steps": self.steps,
        }


def _up(x):
    return math.nextafter(x * (1.0 + 2.0**-50), math.inf)
