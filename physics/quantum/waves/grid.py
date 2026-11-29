"""A uniform one-dimensional grid with walls, and the operators the wave equation uses on it.

The points are x_j = x0 + j dx, j = 0 .. n-1. The wave function is zero at the two walls, one
spacing beyond the first and the last point (A14a.3). The operators keep the theory's names:
laplacian is the second derivative d^2/dx^2 on the grid, and hamiltonian applies

    H = -(hbar^2 / 2m) d^2/dx^2 + V

to a wave function. hamiltonian_bands gives the same H as its tridiagonal bands.

Derivation: docs/notes/tier_notes/tier14a.md, "The grid and the Laplacian".
"""

TIER = (14, "a")  # the tier that introduced this module

from physics.quantum.waves.constants import HBAR


class Grid:
    """n points x_j = x0 + j dx, the wave function zero at the walls beside them (A14a.3).

    x0: the first point, m; dx: the spacing, m; n: the number of points, at least 3.
    """

    __slots__ = ("x0", "dx", "n")

    def __init__(self, x0, dx, n):
        if not dx > 0.0:
            raise ValueError(f"a grid spacing is positive, not {dx!r}")
        if not isinstance(n, int) or n < 3:
            raise ValueError(f"a grid has at least 3 points, not {n!r}")
        self.x0 = float(x0)
        self.dx = float(dx)
        self.n = n

    def position(self, j):
        """The place x_j of point j, m."""
        return self.x0 + j * self.dx

    def points(self):
        """Every place x_j, m, in order."""
        return [self.x0 + j * self.dx for j in range(self.n)]


def laplacian(grid, psi):
    """d^2 psi / dx^2 at every point: (psi_{j+1} - 2 psi_j + psi_{j-1}) / dx^2, with psi = 0 at
    the walls (A14a.3)."""
    n = grid.n
    dx2 = grid.dx * grid.dx
    out = []
    for j in range(n):
        left = psi[j - 1] if j > 0 else 0.0  # the wall on the left: psi = 0 (A14a.3)
        right = psi[j + 1] if j < n - 1 else 0.0  # the wall on the right: psi = 0 (A14a.3)
        out.append((right - 2.0 * psi[j] + left) / dx2)
    return out


def hamiltonian(grid, psi, potential, mass):
    """H psi at every point: -(hbar^2 / 2m) laplacian(psi) + V psi (A14a.2).

    potential: V_j at each point, J; mass: kg."""
    if len(potential) != grid.n or not mass > 0.0:
        raise ValueError("a potential holds one value per point, and a mass is positive")
    kinetic = HBAR.value * HBAR.value / (2.0 * mass)  # hbar^2 / 2m, J m^2, A14a.2
    d2 = laplacian(grid, psi)
    return [-kinetic * d2[j] + potential[j] * psi[j] for j in range(grid.n)]


def hamiltonian_bands(grid, potential, mass):
    """H as tridiagonal bands: the diagonal at each point, hbar^2/(m dx^2) + V_j, and the one
    off-diagonal, -hbar^2/(2 m dx^2), shared by every neighbour pair (A14a.2)."""
    if len(potential) != grid.n or not mass > 0.0:
        raise ValueError("a potential holds one value per point, and a mass is positive")
    spacing = HBAR.value * HBAR.value / (mass * grid.dx * grid.dx)  # hbar^2 / m dx^2, J
    diag = [spacing + v for v in potential]
    off = -0.5 * spacing  # -hbar^2 / (2 m dx^2), J; A14a.2
    return diag, off
