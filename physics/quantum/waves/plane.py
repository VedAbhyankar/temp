"""Schrodinger's equation on a plane grid: a particle in two axes, walls from rectangles, a Gaussian packet, and the
step that keeps the norm (A14a.17 to A14a.19).

The field is a wave function psi(x, y) with Schrodinger's Lagrangian density (decision A11.22, now in two axes):

    L = integral [i hbar / 2 (psi* psi_t - psi psi*_t) - hbar^2 / (2 m) |grad psi|^2 - V |psi|^2] dx dy.

Its Euler-Lagrange equation in psi* is i hbar psi_t = H psi with H = -hbar^2 / (2 m) (d_xx + d_yy) + V. The phase
symmetry psi -> exp(i a) psi keeps L, and its Noether charge is the norm; the time shift keeps <H>.

The grid: nx by ny points x_i = x0 + i h, y_j = y0 + j h, one spacing h on both axes, psi = 0 one spacing beyond each
edge (A14a.3 in two axes: the grid's frame is a hard wall). H splits as H = Hx + Hy, Hx = -hbar^2/(2m) d_xx + V/2 and
Hy = -hbar^2/(2m) d_yy + V/2. Each part is tridiagonal along its own axis. The step is Strang's product of three
Crank-Nicolson factors (Cayley transforms),

    psi(t + dt) = C_x(dt/2) C_y(dt) C_x(dt/2) psi(t),   C(tau) = (1 + i tau H / 2 hbar)^-1 (1 - i tau H / 2 hbar),

so each factor is unitary because its H is Hermitian, and the norm is kept to rounding (A14a.18). Hx and Hy do not
commute where V varies along both axes, so <H> is kept to O(dt^2) only: each run reads its drift, and the reading
refuses a drift above the stated tolerance (A14a.18). Each factor is solved by the Thomas algorithm; its LU factors
are made once a step size and kept.

The amplitudes are binary64 complex numbers: every reading is a labelled estimate, its norm guarded by the counted
rounding budget of each step (errors.norm_budget, A14a.2).

Derivation: docs/notes/tier_notes/tier14a.md, "The plane grid".
"""

TIER = (14, "a")  # the tier that introduced this module

import math

from mathematics.core.enforcement import PRECONDITION, enforce
from mathematics.analysis.grid_errors import norm_budget

ENERGY_TOLERANCE = 0.02  # A14a.18: |<H>(t) - <H>(0)| / <T>(0) above this refuses the run: the splitting error shows


class PlaneGrid:
    """nx by ny points, one spacing h, psi = 0 one spacing beyond each edge (A14a.3, A14a.17). Index k = j nx + i."""

    __slots__ = ("x0", "y0", "h", "nx", "ny")

    def __init__(self, x0, y0, h, nx, ny):
        enforce("A14a.17", h > 0.0 and nx >= 3 and ny >= 3,
                f"a plane grid has a spacing above zero and at least 3 points a side (got h = {h!r}, {nx} x {ny})",
                ValueError, lift=PRECONDITION)  # A14a.17
        self.x0, self.y0, self.h, self.nx, self.ny = float(x0), float(y0), float(h), int(nx), int(ny)

    @property
    def n(self):
        return self.nx * self.ny

    def place(self, k):
        return self.x0 + (k % self.nx) * self.h, self.y0 + (k // self.nx) * self.h


def walls_potential(grid, walls):
    """V at each point, J: the sum over the walls of each wall's height times the share of the point's cell (the square
    of side h about it) that the wall covers. A wall is (x_low, y_low, x_high, y_high, height). The cell average keeps
    each wall's integral of V over the plane exact, so a barrier thinner than a few spacings keeps its tunnelling
    strength (V times thickness); its edges are spread over one spacing, a shape error of at most half a spacing
    (A14a.15, the model error the reading carries)."""
    v = [0.0] * grid.n
    h = grid.h

    def share(centre, low, high):
        return max(0.0, min(centre + 0.5 * h, high) - max(centre - 0.5 * h, low)) / h

    for x_low, y_low, x_high, y_high, height in walls:
        enforce("A14a.15", x_low < x_high and y_low < y_high,
                f"a wall's low corner ({x_low!r}, {y_low!r}) lies below its high one ({x_high!r}, {y_high!r})",
                ValueError, lift=PRECONDITION)  # A14a.15
        across = [share(grid.x0 + i * h, x_low, x_high) for i in range(grid.nx)]
        for j in range(grid.ny):
            fy = share(grid.y0 + j * h, y_low, y_high)
            if fy > 0.0:
                row = j * grid.nx
                for i, fx in enumerate(across):
                    if fx > 0.0:
                        v[row + i] += height * fx * fy
    return v


def packet(grid, centre, width, momentum, hbar):
    """psi = (2 pi s^2)^(-1/2) exp(-|r - c|^2 / 4 s^2) exp(i p . r / hbar), normalised on the grid (A14a.1 in two
    axes). Refused where the Gaussian's tail beyond the grid's frame is above the counted budget (A14a.3)."""
    enforce("A14a.1", width > 0.0 and hbar > 0.0, f"a packet's width and hbar are above zero, not {width!r}, "
            f"{hbar!r}", ValueError, lift=PRECONDITION)  # A14a.1
    cx, cy = centre
    px, py = momentum
    edges = (cx - grid.x0 + grid.h, grid.x0 + grid.nx * grid.h - cx, cy - grid.y0 + grid.h,
             grid.y0 + grid.ny * grid.h - cy)
    tails = sum(0.5 * math.erfc(d / (width * math.sqrt(2.0))) for d in edges)
    enforce("A14a.3", tails <= norm_budget(grid.n), f"the packet's probability beyond the grid is {tails!r}, above "
            f"the counted budget {norm_budget(grid.n)!r}: widen the grid", ValueError, lift=PRECONDITION)  # A14a.3
    psi = []
    for k in range(grid.n):
        x, y = grid.place(k)
        envelope = math.exp(-((x - cx) ** 2 + (y - cy) ** 2) / (4.0 * width * width))
        phase = (px * x + py * y) / hbar
        psi.append(complex(envelope * math.cos(phase), envelope * math.sin(phase)))
    scale = 1.0 / math.sqrt(norm(grid, psi))
    return [z * scale for z in psi]


class _Factor:
    """The LU factors of (1 + r H) along one axis for every line, r = i tau / (2 hbar), H = -K d2 + V/2 there."""

    def __init__(self, grid, potential, mass, hbar, tau, axis):
        h = grid.h
        kinetic = hbar * hbar / (2.0 * mass * h * h)  # K, J
        r = 1j * tau / (2.0 * hbar)
        self.axis, self.off, self.rk = axis, -r * kinetic, r * kinetic
        count, length = (grid.ny, grid.nx) if axis == "x" else (grid.nx, grid.ny)
        self.lines = []
        for line in range(count):
            index = [line * grid.nx + i for i in range(length)] if axis == "x" else \
                [j * grid.nx + line for j in range(length)]
            diag = [1.0 + r * (2.0 * kinetic + 0.5 * potential[k]) for k in index]
            keep = [1.0 - r * (2.0 * kinetic + 0.5 * potential[k]) for k in index]
            inverse, upper = [], []
            previous = 0.0
            for d in diag:
                pivot = 1.0 / (d - self.off * previous)
                inverse.append(pivot)
                previous = self.off * pivot
                upper.append(previous)
            self.lines.append((index, keep, inverse, upper))

    def apply(self, psi):
        """psi <- (1 + r H)^-1 (1 - r H) psi along each line, in place."""
        off, rk = self.off, self.rk
        for index, keep, inverse, upper in self.lines:
            u = [psi[k] for k in index]
            n = len(u)
            g = [0j] * n
            last = 0j
            for i in range(n):
                b = keep[i] * u[i] + rk * ((u[i - 1] if i else 0j) + (u[i + 1] if i + 1 < n else 0j))
                last = (b - off * last) * inverse[i]
                g[i] = last
            nxt = 0j
            for i in range(n - 1, -1, -1):
                nxt = g[i] - upper[i] * nxt
                psi[index[i]] = nxt


class Stepper:
    """The split Crank-Nicolson evolution on a plane grid (A14a.18), kept in a staggered state so that its result does
    not depend on how often it is read.

    The scheme alternates whole factors, chi_(k+1) = C_x(dt) C_y(dt) chi_k: Strang's splitting with its half steps
    along x fused. Its state chi is the wave between two x factors; the wave at a step is psi = C_x(dt/2) C_x(-dt) chi,
    and the start chi_0 = C_x(dt) C_x(-dt/2) psi_0, so psi_0 is returned exactly (C(tau) C(-tau) = 1, and the factors
    along one axis commute). A reading between steps applies the two outer factors to a copy: the run is the same
    however often it is read (a per-step Strang product C_x(dt/2) C_y C_x(dt/2) is not, since C_x(dt/2)^2 differs from
    C_x(dt) in the stiff modes, and it lets <H> drift). Each advance checks the norm against its counted rounding
    budget (A14a.2)."""

    def __init__(self, grid, potential, mass, hbar, dt):
        enforce("A14a.18", dt > 0.0 and mass > 0.0 and hbar > 0.0, "a plane step, a mass and hbar are above zero",
                ValueError, lift=PRECONDITION)  # A14a.18
        self.grid, self.potential, self.mass, self.hbar, self.dt = grid, potential, mass, hbar, dt
        make = lambda tau, axis: _Factor(grid, potential, mass, hbar, tau, axis)  # noqa: E731
        self.x_full, self.y_full = make(dt, "x"), make(dt, "y")
        self.x_half, self.x_back, self.x_back_half = make(0.5 * dt, "x"), make(-dt, "x"), make(-0.5 * dt, "x")

    def inner(self, psi):
        """chi_0 = C_x(dt) C_x(-dt/2) psi_0, a new list."""
        chi = list(psi)
        self.x_back_half.apply(chi)
        self.x_full.apply(chi)
        return chi

    def outer(self, chi):
        """psi = C_x(dt/2) C_x(-dt) chi, a new list: the wave at the step chi stands at."""
        psi = list(chi)
        self.x_back.apply(psi)
        self.x_half.apply(psi)
        return psi

    def advance(self, chi, steps):
        """chi after `steps` steps (a new list); refuses a norm drift above the counted budget (A14a.2)."""
        chi = list(chi)
        if steps <= 0:
            return chi
        before = norm(self.grid, chi)
        for _ in range(steps):
            self.y_full.apply(chi)
            self.x_full.apply(chi)
        after = norm(self.grid, chi)
        budget = 2.0 * steps * norm_budget(max(self.grid.nx, self.grid.ny))
        enforce("A14a.2", abs(after - before) <= budget * before, f"{steps} plane steps changed the norm from "
                f"{before!r} to {after!r}, above the counted budget {budget!r}", ArithmeticError)  # A14a.2
        return chi


def norm(grid, psi):
    """sum h^2 |psi|^2, the probability on the grid (A14a.1): the Noether charge of the phase symmetry."""
    return math.fsum(z.real * z.real + z.imag * z.imag for z in psi) * grid.h * grid.h


def energy(grid, psi, potential, mass, hbar):
    """(<T>, <V>), J: the discrete H of the grid, <T> = hbar^2/(2 m h^2) sum |psi_k+1 - psi_k|^2 h^2 over both axes,
    the walls beyond the frame included (A14a.3), and <V> = sum V |psi|^2 h^2."""
    nx, ny, h = grid.nx, grid.ny, grid.h
    terms = []
    for j in range(ny):
        row = j * nx
        for i in range(nx + 1):
            a = psi[row + i] if i < nx else 0j
            b = psi[row + i - 1] if i else 0j
            terms.append(abs(a - b) ** 2)
    for i in range(nx):
        for j in range(ny + 1):
            a = psi[j * nx + i] if j < ny else 0j
            b = psi[(j - 1) * nx + i] if j else 0j
            terms.append(abs(a - b) ** 2)
    kinetic = hbar * hbar / (2.0 * mass) * math.fsum(terms)  # (1/h^2) * h^2 cancel
    potential_energy = math.fsum(v * (z.real * z.real + z.imag * z.imag) for v, z in zip(potential, psi)) * h * h
    return kinetic, potential_energy


def moments(grid, psi, hbar):
    """<x>, <y>, <p_x>, <p_y> and the spreads sigma_x, sigma_y: <p> = Re sum psi* (-i hbar) (psi_k+1 - psi_k-1)/(2h)
    h^2, the central difference; the place's moments over |psi|^2 h^2 (a labelled estimate)."""
    nx, ny, h = grid.nx, grid.ny, grid.h
    total = norm(grid, psi) / (h * h)
    sx = sy = sxx = syy = 0.0
    qx = qy = 0j
    for k, z in enumerate(psi):
        w = z.real * z.real + z.imag * z.imag
        if w == 0.0:
            continue
        i, j = k % nx, k // nx
        x, y = grid.x0 + i * h, grid.y0 + j * h
        sx += w * x
        sy += w * y
        sxx += w * x * x
        syy += w * y * y
        right = psi[k + 1] if i + 1 < nx else 0j
        left = psi[k - 1] if i else 0j
        up = psi[k + nx] if j + 1 < ny else 0j
        down = psi[k - nx] if j else 0j
        qx += z.conjugate() * (right - left)
        qy += z.conjugate() * (up - down)
    mx, my = sx / total, sy / total
    return {"x": mx, "y": my, "px": (-1j * hbar * qx / (2.0 * h)).real / total,
            "py": (-1j * hbar * qy / (2.0 * h)).real / total,
            "sigma_x": math.sqrt(max(sxx / total - mx * mx, 0.0)), "sigma_y": math.sqrt(max(syy / total - my * my, 0.0))}


def share_beyond(grid, psi, x_line):
    """The probability at points with x above x_line: the share a wall across the table at x_line has let past."""
    nx, h = grid.nx, grid.h
    first = max(0, min(nx, math.floor((x_line - grid.x0) / h) + 1))
    return math.fsum(abs(psi[j * nx + i]) ** 2 for j in range(grid.ny) for i in range(first, nx)) * h * h


def barrier_transmission(energy_j, height, thickness, mass, hbar):
    """A plane wave's transmission through a rectangular barrier of this height and thickness, E below the height
    (Gamow; Merzbacher, Quantum Mechanics, 3rd ed., section 6.3): T = [1 + V0^2 sinh^2(kappa d) / (4 E (V0 - E))]^-1,
    kappa = sqrt(2 m (V0 - E)) / hbar. A labelled estimate for a packet, which holds a spread of energies."""
    enforce("A14a.19", 0.0 < energy_j < height, "the closed form here is for E between 0 and the barrier's height",
            ValueError, lift=PRECONDITION)  # A14a.19
    kappa = math.sqrt(2.0 * mass * (height - energy_j)) / hbar
    return 1.0 / (1.0 + height * height * math.sinh(kappa * thickness) ** 2 / (4.0 * energy_j * (height - energy_j)))


def newton_flight(walls, frame, ball, mass, duration, dt):
    """The classical limit of the same V (A14a.21): the ball moves in a straight line and turns back, its momentum's
    component across the face reversed, at each wall taller than its kinetic energy and at the frame (x_low, y_low,
    x_high, y_high); a wall lower than its kinetic energy it crosses at its own speed. Returns the ball after
    `duration`, in sub-steps of dt (each crossing found within one sub-step, a labelled estimate)."""
    place, momentum = list(ball["place"]), list(ball["momentum"])
    kinetic = (momentum[0] ** 2 + momentum[1] ** 2) / (2.0 * mass)
    hard = [w for w in walls if w[4] > kinetic]
    left = duration
    while left > 1e-15:
        step = min(dt, left)
        moved = [place[0] + momentum[0] / mass * step, place[1] + momentum[1] / mass * step]
        for x_low, y_low, x_high, y_high, _ in hard:
            if x_low <= moved[0] <= x_high and y_low <= moved[1] <= y_high:
                if not x_low <= place[0] <= x_high:
                    momentum[0] = -momentum[0]
                if not y_low <= place[1] <= y_high:
                    momentum[1] = -momentum[1]
                moved = list(place)
        for axis in (0, 1):
            if not frame[axis] <= moved[axis] <= frame[axis + 2]:
                momentum[axis] = -momentum[axis]
                moved[axis] = place[axis]
        place = moved
        left -= step
    return {"place": place, "momentum": momentum, "time": ball["time"] + duration}
