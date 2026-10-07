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
(A11.39); an absorbing layer only takes energy away, so there the account's remainder is the
energy the layer drank, the field's energy radiated out of the region. Derivation:
docs/tier_notes/tier11c.md, "Energy and momentum in empty space".
"""

import math

from engine.tier0_kinematics_scalar.quantity import Quantity
from engine.tier11c_fields_that_move import units
from engine.tier11c_fields_that_move.grid_rounding import gamma
from engine.tier11c_fields_that_move.yee import MU0_SHARE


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


def interaction_momentum(fields_one, fields_two, places_and_volumes, eps0=units.EPSILON0):
    """The cross term of the field's momentum between two sources, eps0 sum of (E1 x B2 +
    E2 x B1) dV, in N s, over (place, volume) pairs: fields_one(x) and fields_two(x) give each
    source's (E, B) at x as float 3-tuples. Each source's own term moves with it unchanged
    when it moves uniformly, so this term alone changes as two such charges pass (A11.44)."""
    total = [0.0, 0.0, 0.0]
    for x, volume in places_and_volumes:
        E1, B1 = fields_one(x)
        E2, B2 = fields_two(x)
        a, b = _cross(E1, B2), _cross(E2, B1)
        for i in range(3):
            total[i] += (a[i] + b[i]) * volume
    return tuple(eps0 * t for t in total)


class EnergyAccount:
    """Poynting's theorem kept on a Yee grid, step by step (A11.44).

    W is the staggered energy sum (V/m)^2 and `work` the sum of k . (E^(n+1) + E^n) over the
    steps taken through the account; in exact arithmetic W - W0 + work = 0 on a periodic grid
    or between walls, and in an absorbing layer it is the energy drunk, at most zero. The
    floats differ from exact arithmetic by the grid's rounding radius r on the 2-norm of the
    state (A11.39), so each W and each k . E is in error by a bound worked from r; the account
    holds when its residual lies within their sum."""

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
        """One whole step of the grid with the current's kicks, counted (A11.44)."""
        grid, kicks = self.grid, kicks or {}
        before = {key: grid.E[key[0]][key[1]] for key in kicks}
        grid.step(kicks)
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
        remainder W - W0 + work and the proven bound on its size from rounding; `holds` when
        the remainder is within the bound, or, in an absorbing layer, at most the bound,
        the layer drinking what is left (A11.44)."""
        grid = self.grid
        W, W_bound = self._staggered()
        delta = self._delta()
        work_bound = _up(_up(2.0 * delta * self.kicks_norm) + self.work_rounding)
        bound = _up(W_bound + self.W0_bound + work_bound)
        bound = _up(bound + 4.0 * gamma(1) * (abs(W) + abs(self.W0) + abs(self.work)))
        residual = W - self.W0 + self.work
        scale = 0.5 * grid.eps0 * grid.cell**grid.axes  # J per (V/m)^2

        dimension = units.JOULE / units.METRE ** (3 - grid.axes)

        def joules(x, extra=0.0):  # eps0's measured share, generously twice it, and rounding
            return Quantity(scale * x, dimension, _up(abs(scale * x) * MU0_SHARE * 2.0 + extra))

        absorbing = "absorbing" in grid.boundary
        if self.bent:
            holds = None  # A11.44: Faraday's law or the displacement current switched off
        elif absorbing:
            holds = residual <= bound  # A11.44, A11.41: a layer only drinks energy
        else:
            holds = abs(residual) <= bound  # A11.44: Poynting's theorem on the grid
        return {
            "energy": joules(W, scale * W_bound),
            "energy_at_start": joules(self.W0, scale * self.W0_bound),
            "work_on_currents": joules(self.work, scale * work_bound),
            "absorbed": joules(-residual, scale * bound) if absorbing else None,
            "residual": scale * residual,
            "bound": _up(scale * bound),
            "holds": holds,
            "steps": self.steps,
        }


def _up(x):
    return math.nextafter(x * (1.0 + 2.0**-50), math.inf)
