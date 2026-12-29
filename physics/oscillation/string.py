"""A string on a grid, the first field with a state of its own (A9.8 to A9.11).

The string's sideways displacement u(s, t) obeys u_tt = c^2 u_ss. It is held at N + 1 nodes
ds apart, as floats with one rounding radius for them all (A9.8), and stepped by leapfrog,

    u_j^(n+1) = u_j^n + (u_j^n - u_j^(n-1)) + r^2 ((u_(j+1)^n - u_j^n) + (u_(j-1)^n - u_j^n)),

r = c dt / ds the Courant number, at most 1 (A9.9). At r = 1 the step is d'Alembert's solution
on the nodes, exactly: u_j^n = (F(j + n) + F(j - n)) / 2 for a string let go at rest from the
shape F, extended past the ends by their images (A9.10). Every operation's rounding is found
exactly (Knuth's two-sum, and Dekker's product); an error e_m made at step m reaches step n
at most (n - m) e_m in each mode, so the radius is sqrt(2 (N + 1)) sum (n - m) e_m. A pluck on
a grid of 2^-40 m makes no rounding at r = 1, and the radius stays zero.

Derivation: docs/notes/tier_notes/tier9.md, "The exact step".
"""

TIER = (9, "")  # the tier that introduced this module

import math

from mathematics.core.quantity import METRE, METRE_PER_SECOND, _two_product, require

ENDS = ("fixed", "free", "periodic")
GRID = 2.0**-40  # m: a pluck's displacements are whole multiples of it (A9.8)
SMALL_SLOPE = 0.1  # the linear wave equation's domain: |du/ds| at most this (A9.11)


def _two_sum(a, b):
    """fl(a + b) and its exact error."""
    s = a + b
    t = s - a
    return s, (a - (s - t)) + (b - t)


def _product_error(a, b):
    """The exact error of fl(a * b): fl(a * b) + error == a * b (Dekker's product, the Tier 0
    _two_product, which math.fma replaced here so the string runs on Python 3.11). Its error is
    None only for an operand outside 2**-450 to 2**450, where the rounding is not representable;
    the string then refuses the step, since its error is unknown."""
    error = _two_product(a, b)[1]
    if error is None:
        raise ValueError("a string's step: a product outside 2**-450 to 2**450 has no exact error")
    return error


class String:
    """A string of `cells` cells over `length`, its waves moving at `speed`, its two `ends`
    each "fixed" (u = 0), "free" (du/ds = 0, by a mirrored node) or both "periodic" (A9.10),
    stepped at the Courant number `courant`, a float in (0, 1] (A9.9)."""

    def __init__(self, cells, length, speed, ends=("fixed", "fixed"), courant=1.0):
        require(length, METRE, "a string's length")
        require(speed, METRE_PER_SECOND, "a wave speed")
        if not isinstance(cells, int) or cells < 2:
            raise ValueError("a string has at least two cells (A9.8)")
        left, right = ends
        if left not in ENDS or right not in ENDS:  # A9.10: three kinds of end
            raise ValueError(f"a string's ends are each one of {ENDS}, not {ends!r} (A9.10)")
        if (left == "periodic") != (right == "periodic"):  # A9.10: a ring joins both ends
            raise ValueError("a periodic string joins both its ends (A9.10)")
        if not 0.0 < courant <= 1.0:  # A9.9: beyond 1 the leapfrog grows without bound
            raise ValueError(f"the Courant number is at most 1, not {courant} (A9.9)")
        self.cells, self.length, self.speed, self.ends = cells, length, speed, (left, right)
        self.courant, self.spacing = courant, length * (1.0 / cells)
        self.dt = self.spacing * courant / speed  # the step the string takes (A9.9)
        self.u = [0.0] * (cells + 1)
        self.previous = list(self.u)
        self.start, self.steps, self.radius = list(self.u), 0, 0.0
        self._sum, self._weighted = 0.0, 0.0  # sum e_m and sum m e_m (A9.8)

    def pluck(self, at, width, height):
        """Draw the string into a triangle of `height` at the place `at`, falling to zero
        `width` either side, each node's displacement on the grid of 2^-40 m, and hold it
        there at rest: the clock of the string starts again (A9.8)."""
        for name, value in (("at", at), ("width", width), ("height", height)):
            require(value, METRE, f"a pluck's {name}")
        if width.lower <= 0.0:
            raise ValueError("a pluck's width is surely above zero")
        ds, place, half, top = self.spacing.value, at.value, width.value, height.value
        for j in range(self.cells + 1):
            share = max(0.0, 1.0 - abs(j * ds - place) / half)
            self.u[j] = round(top * share / GRID) * GRID  # A9.8: on the grid, chosen so
        if self.ends[0] == "fixed":
            self.u[0] = 0.0
        if self.ends[1] == "fixed":
            self.u[-1] = 0.0
        if self.ends[0] == "periodic":
            self.u[-1] = self.u[0]
        self.previous, self.start = list(self.u), list(self.u)
        self.steps, self.radius, self._sum, self._weighted = 0, 0.0, 0.0, 0.0

    def restart(self):
        """Back to the shape it was let go from, at rest, its clock and radius at zero."""
        self.u, self.previous = list(self.start), list(self.start)
        self.steps, self.radius, self._sum, self._weighted = 0, 0.0, 0.0, 0.0

    def step(self):
        """Advance the string by its step dt, leapfrog at its Courant number (A9.9); the
        first step from rest takes half the change, u^1 = u^0 + (r^2 / 2) L u^0."""
        r2 = self.courant * self.courant
        r2_error = abs(_product_error(self.courant, self.courant))
        first = self.steps == 0
        u, old, last = self.u, self.previous, self.cells
        new, worst = [0.0] * (last + 1), 0.0
        for j in range(last + 1):
            if self._held(j):
                continue
            left, right = self._neighbours(j)
            a, e1 = _two_sum(right, -u[j])
            b, e2 = _two_sum(left, -u[j])
            lap, e3 = _two_sum(a, b)
            coefficient = r2 * 0.5 if first else r2
            push = coefficient * lap
            e4 = _product_error(coefficient, lap)  # push = fl(coefficient * lap), exactly
            change, e0, e5 = push, 0.0, 0.0
            if not first:
                moved, e0 = _two_sum(u[j], -old[j])
                change, e5 = _two_sum(moved, push)
            new[j], e6 = _two_sum(u[j], change)
            error = coefficient * (abs(e1) + abs(e2) + abs(e3)) + abs(e4)
            error += abs(e0) + abs(e5) + abs(e6)
            worst = max(worst, error + r2_error * abs(lap))  # A9.8: this step's rounding
        if self.ends[0] == "periodic":
            new[last] = new[0]
        self.previous, self.u = u, new
        self._sum, self._weighted = self._sum + worst, self._weighted + self.steps * worst
        self.steps += 1
        n = self.steps  # A9.8: an error made at step m reaches step n at most (n - m) times it
        self.radius = math.sqrt(2.0 * (last + 1)) * (n * self._sum - self._weighted) * (1 + 1e-12)

    def calculator(self, steps=None):
        """d'Alembert's solution on the nodes after `steps` steps (now if None), for a string
        let go at rest at r = 1: (F(j + n) + F(j - n)) / 2, F the start extended by the ends'
        images (A9.10). None where the Courant number is below 1."""
        if self.courant != 1.0:
            return None
        n = self.steps if steps is None else steps
        return [
            0.5 * (self._extended(j + n) + self._extended(j - n)) for j in range(self.cells + 1)
        ]

    def largest_slope(self):
        """The largest |du/ds| between two nodes; past 0.1 the tension is no longer constant
        and the linear wave equation is flagged (A9.11)."""
        ds = self.spacing.value
        return max(abs(b - a) for a, b in zip(self.u, self.u[1:])) / ds

    def small_slopes(self):
        """Whether every slope lies within the linear wave equation's domain (A9.11)."""
        return self.largest_slope() <= SMALL_SLOPE  # A9.11

    def energy(self, mass_per_length):
        """The leapfrog's own energy between the last two steps, in joules, kept exactly by the
        scheme: 1/2 mu ds sum (du/dt)^2 + 1/2 T sum (du_now/ds)(du_before/ds) ds, T = mu c^2."""
        mu, ds, c = mass_per_length.value, self.spacing.value, self.speed.value
        dt = self.dt.value
        moving = sum(((a - b) / dt) ** 2 for a, b in zip(self.u, self.previous))
        stretched = sum(
            (self.u[j + 1] - self.u[j]) * (self.previous[j + 1] - self.previous[j])
            for j in range(self.cells)
        )
        return 0.5 * mu * ds * moving + 0.5 * mu * c * c * stretched / ds

    def modes(self, count):
        """The first `count` sine modes' amplitudes of a string fixed at both ends, in metres:
        b_n = (2/N) sum u_j sin(n pi j / N)."""
        n_cells = self.cells
        return [
            2.0 / n_cells * sum(self.u[j] * math.sin(n * math.pi * j / n_cells)
                                for j in range(1, n_cells))
            for n in range(1, count + 1)
        ]  # fmt: skip

    def _held(self, j):
        return (j == 0 and self.ends[0] == "fixed") or (j == self.cells and self.ends[1] == "fixed")

    def _neighbours(self, j):
        """The two neighbours of node j, past an end its image (A9.10)."""
        u, last = self.u, self.cells
        left = u[j - 1] if j > 0 else (u[1] if self.ends[0] == "free" else u[last - 1])
        right = u[j + 1] if j < last else (u[last - 1] if self.ends[1] == "free" else u[1])
        return left, right

    def _extended(self, j):
        """The start's displacement at node j, past the ends by their images (A9.10)."""
        last = self.cells
        if self.ends[0] == "periodic":
            return self.start[j % last]
        sign_left = -1.0 if self.ends[0] == "fixed" else 1.0
        sign_right = -1.0 if self.ends[1] == "fixed" else 1.0
        period = 2 * last if sign_left == sign_right else 4 * last
        j, sign = j % period, 1.0
        while not 0 <= j <= last:
            if j > last:
                j, sign = 2 * last - j, sign * sign_right
            else:
                j, sign = -j, sign * sign_left
        return sign * self.start[j]
