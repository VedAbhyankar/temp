"""The grid: a Cartesian product of three stretched axes, x = F(xbar) with xbar the index, spacing h_in in the middle
and h_out outside, joined smoothly over a few points around |x| = r_fine.

F'(xbar) = h_in + (h_out - h_in) s(xbar),  s = 1 + (tanh((xbar - c)/w) - tanh((xbar + c)/w)) / 2,
so F is odd and F' even: a reflection of the index is a reflection of space, and the grid's symmetry planes are
exact. F = h_in xbar + (h_out - h_in) (xbar + (w/2)(lncosh((xbar - c)/w) - lncosh((xbar + c)/w))).

An axis is either full (xbar = i - (n-1)/2) or half with a reflection plane at x = 0 (xbar = i - ng + 1/2: the
plane falls between points, so no point sits on it). A derivative in x is J1 times the index derivative, and
d2/dx2 = J1^2 d2/dxbar2 + J2 d/dxbar, with J1 = 1/F' and J2 = -F''/F'^3.
"""

import math


def _lncosh(u):
    a = abs(u)
    return a + math.log1p(math.exp(-2.0 * a)) - math.log(2.0)


class Axis:
    """One smoothly stretched Cartesian grid axis x = F(xbar) with spacing h_in inside r_fine and h_out outside."""

    def __init__(self, h_in, r_fine, h_out, extent, ng=3, half=True, width=None, center=0.0):
        self.h_in, self.h_out, self.ng, self.half = h_in, h_out, ng, half
        self.center = 0.0 if half else float(center)   # a mesh-refinement box off the origin (full axes only)
        self.c = r_fine / h_in
        self.w = width if width is not None else max(4.0, 0.12 * self.c)
        n_side = 0
        while self.F(n_side + 0.5) < extent:
            n_side += 1
        if half:
            self.n = n_side + 2 * ng
            self.xbar = [i - ng + 0.5 for i in range(self.n)]
        else:
            self.n = 2 * n_side + 2 * ng
            self.xbar = [i - (self.n - 1) / 2.0 for i in range(self.n)]
        self.x = [self.center + self.F(b) for b in self.xbar]
        self.j1 = [1.0 / self.dF(b) for b in self.xbar]
        self.j2 = [-self.ddF(b) / self.dF(b) ** 3 for b in self.xbar]

    def s(self, b):
        return 1.0 + 0.5 * (math.tanh((b - self.c) / self.w) - math.tanh((b + self.c) / self.w))

    def F(self, b):
        return self.h_in * b + (self.h_out - self.h_in) * (
            b + 0.5 * self.w * (_lncosh((b - self.c) / self.w) - _lncosh((b + self.c) / self.w)))

    def dF(self, b):
        return self.h_in + (self.h_out - self.h_in) * self.s(b)

    def ddF(self, b):
        sech2 = lambda u: 1.0 / math.cosh(u) ** 2 if abs(u) < 300 else 0.0
        return (self.h_out - self.h_in) * 0.5 * (sech2((b - self.c) / self.w) - sech2((b + self.c) / self.w)) / self.w

    def index_of(self, x):
        """The fractional index whose coordinate is x (Newton on F)."""
        x = x - self.center
        b = x / self.h_in if abs(x) < self.h_in * self.c else x / self.h_out
        for _ in range(60):
            step = (self.F(b) - x) / self.dF(b)
            b -= step
            if abs(step) < 1e-13:
                break
        return b - self.xbar[0]

    def spacing(self, x):
        return self.dF(self.index_of(x) + self.xbar[0])

    def lo(self):
        return self.x[self.ng]

    def hi(self):
        return self.x[self.n - 1 - self.ng]
