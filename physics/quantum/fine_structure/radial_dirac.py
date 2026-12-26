"""The radial Dirac equation in a central potential, solved numerically: any potential V(r), any kappa (Tier 16b).

Units of the particle: hbar = m = c = 1, so a length is in Compton wavelengths hbar / (m c) and an energy in m c^2.
With the spinor's radial parts G = r g (large) and F = r f (small), the equation is (Rose, Relativistic Electron
Theory, 1961, section 5.1; Greiner, Relativistic Quantum Mechanics, 3rd ed., 2000, section 9.6)

    G' = -(kappa / r) G + (1 + eps - V) F,      F' = (kappa / r) F - (eps - V) G,

eps = E - m c^2 the energy above the rest energy, kappa = -(j + 1/2) for j = l + 1/2 and +(j + 1/2) for j = l - 1/2.

A scaled Pruefer angle psi, G = rho cos psi and F = rho sin psi / s, carries the solution without its amplitude:

    psi' = (kappa / r) sin 2 psi + s (V - eps) cos^2 psi - ((2 + eps - V) / s) sin^2 psi,

written in eps rather than E so that a binding of 1e-5 m c^2 keeps its digits. The constant s = sqrt((2 + eps) / -eps)
makes the angle turn at an even rate where the small component F is of order sqrt(-eps) G (the atom near its
non-relativistic limit) and puts the growing and decaying solutions far from the origin at psi = +pi / 4 and -pi / 4.
It is integrated by the classical fourth-order Runge-Kutta method on the grid x = ln r.

Start. Near the origin r V(r) -> -zeta, read as zeta = -r_start V(r_start). The regular solution goes as r^gamma,
gamma = sqrt(kappa^2 - zeta^2), with F / G = (gamma + kappa) / zeta; for zeta = 0 (a potential finite at the origin)
the limit is phi = 0 for kappa < 0 and pi / 2 for kappa > 0 (phi = atan2(F, G); psi = atan(s tan phi)). Where zeta >= |kappa| there is no regular solution: the
potential is too singular for this kappa ("fall to the centre"), its levels depend on a condition at the origin
the potential does not supply, and the solver refuses (A16b.5).

The level count. Past the outer turning point r_turn (the largest r with eps = V(r)) the outward angle settles on the
growing solution's, psi = pi / 4, at the rate 2 lambda, lambda = sqrt(-eps (2 + eps)); each level the energy passes
winds it back by pi. The decaying solution has psi = -pi / 4. The run stops at r_end = r_turn + DECAY_LENGTHS / lambda,
and

    count(eps) = floor((-pi / 4 - psi(r_end)) / pi) + 1

is the number of levels of this kappa below eps with the condition "decaying at r_end"; it rises by one exactly where
the outward solution meets that condition (Sturm's oscillation, carried to Dirac's equation by the Pruefer angle, whose
right-hand side falls with eps at fixed scale). A level is found by bisecting the count: no formula for any level
enters. Stopping at r_end moves a level by a share of order exp(-2 DECAY_LENGTHS) = 2e-35, far below the step's error.

The step in ln r is dx, cut where the local rate (wave number or decay rate) times r would take RK4 out of its region
of stability (STABLE dx) and where the angle would turn by more than TURN dx in one step (the sweep past a node of G).
Every limit scales with dx, so the method is of fourth order in dx; the labelled error of a level is the difference
between the runs at dx and dx / 2 (level_with_error).

The levels are those of the window -2 < eps < 0, -m c^2 < E < m c^2: the bound states. A level that has dived below
E = -m c^2 (a supercritical potential: a nucleus of finite size past its critical charge) is outside the solver and
refused.
"""

TIER = (16, "b")  # the tier that introduced this module

import math

DX = 0.02  # the step in ln r (A16b.5); the levels' change from DX to DX / 2 is their labelled error
R_START = 1e-9  # Compton wavelengths: the first point, where the power law r^gamma holds to O(r_start)
EPS_LOW = -2.0 + 1e-9  # the window's bottom, just above E = -m c^2
BISECT_RELATIVE = 2e-14  # the bisection stops at this width over |eps|
DECAY_LENGTHS = 40.0  # the outward run stops this many decay lengths past the outer turning point
TURN = 0.1  # times dx: the angle turns at most this many radians a step
STABLE = 25.0  # times dx: the step in ln r times r times the local rate at most this


def kappa_of(l, j):
    """kappa = -(j + 1/2) for j = l + 1/2, +(j + 1/2) for j = l - 1/2."""
    if abs(j - (l + 0.5)) < 1e-12:
        return -int(round(j + 0.5))
    if abs(j - (l - 0.5)) < 1e-12 and l >= 1:
        return int(round(j + 0.5))
    raise ValueError(f"no state with l = {l}, j = {j}: j is l + 1/2 or l - 1/2 (A16b.2)")


def start_angle(kappa, zeta):
    """The regular solution's angle at the origin for r V(r) -> -zeta; refused where zeta >= |kappa| (A16b.5)."""
    if not isinstance(kappa, int) or kappa == 0:
        raise ValueError(f"kappa is a non-zero integer, not {kappa!r} (A16b.2)")
    if zeta >= abs(kappa):  # A16b.5: no regular solution, the levels need a condition at the origin
        raise ArithmeticError(f"no regular solution at the origin for kappa = {kappa}: r V(r) -> -{zeta:.6g}, "
                              f"at or past |kappa| = {abs(kappa)}, so r^gamma has gamma^2 = kappa^2 - zeta^2 <= 0 (A16b.5)")
    if zeta == 0.0:
        return 0.0 if kappa < 0 else 0.5 * math.pi
    gamma = math.sqrt(kappa * kappa - zeta * zeta)
    return math.atan((gamma + kappa) / zeta)


def _slope(x, psi, kappa, eps, potential, scale):
    r = math.exp(x)
    v = potential(r)
    c, s = math.cos(psi), math.sin(psi)
    return kappa * math.sin(2.0 * psi) + r * (scale * (v - eps) * c * c - (2.0 + eps - v) / scale * s * s)


def turning_point(potential, eps, r_start=R_START):
    """The outer turning point: the largest r where eps >= V(r), found by doubling r until V(r) stays above eps and
    bisecting the last crossing in ln r; r_start if V lies above eps everywhere searched."""
    r, last, far = r_start, None, None
    while r < 1e30:
        if eps >= potential(r):
            last = r
        elif last is not None:
            far = r
            if r > 64.0 * last and potential(r) > eps:
                break
        r *= 2.0
    if last is None:
        return r_start
    if far is None or far < last:
        far = 2.0 * last
    a, b = last, far  # V(a) <= eps < V(b), the outer crossing between
    for _ in range(60):
        m = math.sqrt(a * b)
        if eps >= potential(m):
            a = m
        else:
            b = m
    return a


def outward(potential, kappa, eps, dx=DX, r_start=R_START):
    """The scaled angle psi at r_end = r_turn + DECAY_LENGTHS / lambda of the solution regular at the origin."""
    scale = math.sqrt((2.0 + eps) / -eps)
    zeta = -r_start * potential(r_start)
    phi = start_angle(kappa, max(0.0, zeta))
    psi = phi if abs(phi - 0.5 * math.pi) < 1e-15 else math.atan(scale * math.tan(phi))
    lam = math.sqrt(-eps * (2.0 + eps))
    end = turning_point(potential, eps, r_start) + DECAY_LENGTHS / lam
    x, x_end = math.log(r_start), math.log(end)
    while x < x_end:
        r = math.exp(x)
        v = potential(r)
        local = math.sqrt(abs((eps - v) * (2.0 + eps - v))) + abs(kappa) / r  # the local wave number or decay rate
        k1 = _slope(x, psi, kappa, eps, potential, scale)
        h = min(dx, dx * STABLE / (r * local), dx * TURN / max(abs(k1), 1e-300), x_end - x)
        k2 = _slope(x + 0.5 * h, psi + 0.5 * h * k1, kappa, eps, potential, scale)
        k3 = _slope(x + 0.5 * h, psi + 0.5 * h * k2, kappa, eps, potential, scale)
        k4 = _slope(x + h, psi + h * k3, kappa, eps, potential, scale)
        psi += h * (k1 + 2.0 * k2 + 2.0 * k3 + k4) / 6.0
        x += h
    return psi


def count(potential, kappa, eps, dx=DX, r_start=R_START):
    """The number of levels of this kappa below eps (-2 < eps < 0): the decaying solution's psi is -pi / 4."""
    return math.floor((-0.25 * math.pi - outward(potential, kappa, eps, dx, r_start)) / math.pi) + 1


def level(potential, kappa, index, dx=DX, r_start=R_START):
    """The energy eps = E - m c^2 of the level `index` (0 the lowest) of this kappa, by bisecting the count; refused
    where a level has dived below -m c^2 (A16b.5)."""
    if not isinstance(index, int) or index < 0:
        raise ValueError(f"a level's index is an integer of 0 or more, not {index!r}")
    if count(potential, kappa, EPS_LOW, dx, r_start) > 0:  # A16b.5: supercritical, outside the solver
        raise ArithmeticError(f"a level of kappa = {kappa} lies below E = -m c^2: the potential is supercritical (A16b.5)")
    lo, hi = EPS_LOW, -1.0
    while count(potential, kappa, hi, dx, r_start) <= index:  # widen the window toward eps = 0 until it holds the level
        lo, hi = hi, 0.25 * hi
        if hi > -1e-14:
            raise ArithmeticError(f"fewer than {index + 1} levels of kappa = {kappa} lie below eps = -1e-14 (A16b.5)")
    while hi - lo > BISECT_RELATIVE * max(abs(lo), abs(hi)):
        mid = 0.5 * (lo + hi)
        if mid <= lo or mid >= hi:
            break
        if count(potential, kappa, mid, dx, r_start) > index:
            hi = mid
        else:
            lo = mid
    return 0.5 * (lo + hi)


def level_with_error(potential, kappa, index, dx=DX, r_start=R_START):
    """(eps at dx / 2, |eps(dx) - eps(dx / 2)|): the level and its labelled error from the step."""
    coarse = level(potential, kappa, index, dx, r_start)
    fine = level(potential, kappa, index, 0.5 * dx, r_start)
    return fine, abs(coarse - fine)


def coulomb(zeta):
    """V(r) = -zeta / r, a point charge's potential in units of m c^2 with r in Compton wavelengths (zeta = Z alpha)."""
    return lambda r: -zeta / r


def uniform_sphere(zeta, radius):
    """A uniformly charged sphere of this radius: -zeta (3 - r^2 / R^2) / (2 R) inside, -zeta / r outside."""
    def v(r):
        if r >= radius:
            return -zeta / r
        return -zeta * (3.0 - (r / radius) ** 2) / (2.0 * radius)
    return v
