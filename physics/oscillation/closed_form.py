"""The oscillator in closed form: every motion Tier 9's calculator follows.

A body of mass m on a spring of stiffness k, damped by b, has omega_0 = sqrt(k / m) and
gamma = b / (2 m). Its displacement from the rest point, x, and its velocity v, obey
x'' + 2 gamma x' + omega_0^2 x = f(t). Each function takes the start (x0, v0), quantities
or vectors alike, and returns (x, v) at the time t since the start.

Derivation: docs/notes/tier_notes/tier9.md, "Damping in three regimes" and "Resonance".
"""

TIER = (9, "")  # the tier that introduced this module

from mathematics.core.quantity import DIMENSIONLESS, Quantity, require, sqrt
from mathematics.special.angles import PI, cos, reduced, sin
from mathematics.special import functions
from mathematics.special.elliptic_period import arithmetic_geometric_mean, complete_elliptic_k

SERIES_REACH = 4.0  # the near-critical series is summed for |mu^2 t^2| up to this
NEGLIGIBLE_TERM = 1e-20


def _cos_sin(angle):
    """cos and sin of an angle of any size, reduced by whole turns first (A1.9)."""
    turned = reduced(angle)
    return cos(turned), sin(turned)


def harmonic(x0, v0, omega, t):
    """(x, v) of an undamped oscillator at angular frequency omega, t after (x0, v0).

    x = x0 cos(omega t) + (v0 / omega) sin(omega t)
    v = v0 cos(omega t) - x0 omega sin(omega t)"""
    c, s = _cos_sin(omega * t)
    return x0 * c + v0 * (s / omega), v0 * c - x0 * (omega * s)


def regime(omega0, gamma):
    """ "under", "critical" or "over" damped, decided on the range of gamma - omega_0, or
    "undecided" where that range holds zero and is not exactly zero (A9.15)."""
    gap = gamma - omega0
    if gap.value == 0.0 and gap.radius == 0.0:
        return "critical"
    if gap.upper < 0.0:
        return "under"
    if gap.lower > 0.0:
        return "over"
    return "undecided"  # A9.15: the range of gamma - omega_0 holds zero


def damped(x0, v0, omega0, gamma, t):
    """(x, v) of a damped oscillator, t after (x0, v0), in whichever regime it is (A9.15).

        x = e^(-gamma t) (x0 C + (v0 + gamma x0) S),  v = -gamma x + e^(-gamma t) (x0 mu^2 S + (v0 + gamma x0) C)

    with mu^2 = gamma^2 - omega_0^2, C = cosh(mu t), S = sinh(mu t) / mu: cos and sin of
    omega_d = sqrt(-mu^2) below critical, and their common series in mu^2 t^2 near it."""
    mu2 = gamma * gamma - omega0 * omega0
    decided = regime(omega0, gamma)
    reach = abs(mu2 * t * t).upper
    if decided in ("critical", "undecided") or reach <= SERIES_REACH:  # A9.15
        c, s = _near_critical(mu2, t)
    elif decided == "under":
        omega_d = sqrt(-mu2)
        c, s = _cos_sin(omega_d * t)
        s = s / omega_d
    else:
        return _over(x0, v0, gamma, sqrt(mu2), t)
    fade = functions.exp(-(gamma * t))
    kick = v0 + x0 * gamma
    x = (x0 * c + kick * s) * fade
    return x, (x0 * (mu2 * s) + kick * c) * fade - x * gamma


def _near_critical(mu2, t):
    """C = sum (mu^2 t^2)^n / (2n)! and S = t sum (mu^2 t^2)^n / (2n + 1)!, either sign of mu^2,
    each widened by the first term left out over (1 - |mu^2 t^2| / 12) (A9.15)."""
    d = mu2 * t * t
    term_c, term_s = Quantity(1.0), Quantity(1.0)
    c, s, n = term_c, term_s, 0
    while True:
        n += 1
        term_c = term_c * d / float((2 * n - 1) * (2 * n))
        term_s = term_s * d / float((2 * n) * (2 * n + 1))
        if max(abs(term_c).upper, abs(term_s).upper) < NEGLIGIBLE_TERM:
            break
        c, s = c + term_c, s + term_s
    shrink = 1.0 - abs(d).upper / float((2 * n + 1) * (2 * n + 2))
    if shrink <= 0.0:
        raise ValueError(f"mu^2 t^2 = {d} is too large for the near-critical series (A9.15)")
    c = c.widened_by(Quantity(abs(term_c).upper / shrink))
    s = s.widened_by(Quantity(abs(term_s).upper / shrink))
    return c, s * t


def _over(x0, v0, gamma, mu, t):
    """The over-damped motion as two decaying exponentials, lambda = -gamma +- mu.

    x = ((v0 - l_minus x0) e^(l_plus t) - (v0 - l_plus x0) e^(l_minus t)) / (2 mu)"""
    plus, minus = mu - gamma, -mu - gamma
    slow, fast = functions.exp(plus * t), functions.exp(minus * t)
    first, second = v0 - x0 * minus, v0 - x0 * plus
    width = mu * 2.0
    x = (first * slow - second * fast) / width
    v = (first * (plus * slow) - second * (minus * fast)) / width
    return x, v


def driven_response(force_per_mass, drive, omega0, gamma):
    """(P, Q): the steady motion under f cos(Omega t + phi) is P cos(Omega t + phi) +
    Q sin(Omega t + phi), with D^2 = (omega_0^2 - Omega^2)^2 + (2 gamma Omega)^2:

        P = f (omega_0^2 - Omega^2) / D^2,   Q = f 2 gamma Omega / D^2"""
    detuning = omega0 * omega0 - drive * drive
    friction = gamma * drive * 2.0
    size = detuning * detuning + friction * friction
    return force_per_mass * (detuning / size), force_per_mass * (friction / size)


def driven(x0, v0, omega0, gamma, force_per_mass, drive, phase, t):
    """(x, v) under the drive f cos(Omega t + phi) from (x0, v0): the steady motion plus the
    free motion that matches the start. At resonance with no damping, exactly, the steady
    motion is resonant_growth's (f / (2 omega_0)) t sin(omega_0 t + phi)."""
    if at_resonance(omega0, gamma, drive):
        return _resonant(x0, v0, omega0, force_per_mass, phase, t)
    p, q = driven_response(force_per_mass, drive, omega0, gamma)
    c0, s0 = _cos_sin(phase)
    start_x, start_v = p * c0 + q * s0, (q * c0 - p * s0) * drive
    free_x, free_v = damped(x0 - start_x, v0 - start_v, omega0, gamma, t)
    c, s = _cos_sin(drive * t + phase)
    return free_x + (p * c + q * s), free_v + (q * c - p * s) * drive


def _resonant(x0, v0, omega0, force_per_mass, phase, t):
    """Undamped resonance: x_p = (f / (2 omega_0)) t sin(omega_0 t + phi), plus the free motion
    from (x0 - x_p(0), v0 - x_p'(0)) = (x0, v0 - (f / (2 omega_0)) sin phi)."""
    rate = force_per_mass / (omega0 * 2.0)
    c0, s0 = _cos_sin(phase)
    free_x, free_v = harmonic(x0, v0 - rate * s0, omega0, t)
    c, s = _cos_sin(omega0 * t + phase)
    return free_x + rate * t * s, free_v + rate * (s + omega0 * t * c)


def resonant_growth(force, mass, omega0):
    """How fast an undamped swing driven at its own frequency grows: F_0 / (2 m omega_0)."""
    return force / (mass * omega0 * 2.0)


def beat_bound(force, mass, omega0, drive):
    """The largest swing a drive off resonance gives from rest: 2 F_0 / (m |omega_0^2 - Omega^2|)."""
    return force * 2.0 / (mass * abs(omega0 * omega0 - drive * drive))


def coupled_pair(g_over_length, coupling):
    """The two modes of equal pendulums joined by a spring: sqrt(g / L) and sqrt(g / L + 2 k / m).

    coupling: k / m, the spring's stiffness over one pendulum's mass."""
    return sqrt(g_over_length), sqrt(g_over_length + coupling * 2.0)


def slinky_collapse_time(mass, stiffness):
    """How long an ideal slinky's bottom hangs still after its top is let go: sqrt(M / (3 k))."""
    return sqrt(mass / (stiffness * 3.0))


def spring_with_mass(load, spring_mass, stiffness, steps=60):
    """The lowest angular frequency of a load m on a spring of mass m_s and stiffness k:
    omega = beta sqrt(k / m_s), beta tan beta = m_s / m, beta by bisection on (0, pi / 2),
    the bracket kept where the sign of beta sin beta - mu cos beta is decided."""
    mu = spring_mass / load
    low, high = Quantity(0.0), PI * 0.5
    for _ in range(steps):
        middle = (low + high) * 0.5
        middle = Quantity(middle.value)
        side = middle * sin(middle) - mu * cos(middle)
        if side.upper < 0.0:
            low = middle
        elif side.lower > 0.0:
            high = middle
        else:
            break
    beta = Quantity(0.5 * low.lower + 0.5 * high.upper, DIMENSIONLESS)
    beta = beta.widened_by(Quantity(0.5 * (high.upper - low.lower)))
    return beta * sqrt(stiffness / spring_mass)


def rayleigh_frequency(load, spring_mass, stiffness):
    """Rayleigh's estimate, a third of the spring's mass added: sqrt(k / (m + m_s / 3))."""
    return sqrt(stiffness / (load + spring_mass / 3.0))


def pendulum_period_ratio(amplitude):
    """T / T_0 for a pendulum swinging to the angle theta_0: 1 / M(1, cos(theta_0 / 2)) (A9.23)."""
    require(amplitude, DIMENSIONLESS, "an amplitude in radians")
    return 1.0 / arithmetic_geometric_mean(Quantity(1.0), cos(reduced(amplitude * 0.5)))


def twist_period_ratio(twist):
    """T / T_0 for a deck turned to theta_0 against two edge springs that stay vertical: its
    potential is a pendulum's in 2 theta, so T / T_0 = 1 / M(1, cos theta_0) (A9.23)."""
    require(twist, DIMENSIONLESS, "a twist in radians")
    return 1.0 / arithmetic_geometric_mean(Quantity(1.0), cos(reduced(twist)))


def cubic_period(mass, stiffness, cubic, amplitude):
    """The period of m x'' = -k x - c x^3 swinging to A, exactly (A9.23):

    T = 4 K(kappa) / sqrt(omega_0^2 + (c / m) A^2),  kappa^2 = (c / m) A^2 / (2 (omega_0^2 + (c / m) A^2))
    """
    hard = cubic * amplitude * amplitude / mass
    whole = stiffness / mass + hard
    kappa = sqrt(hard / (whole * 2.0))
    return complete_elliptic_k(kappa) * 4.0 / sqrt(whole)


def at_resonance(omega0, gamma, drive):
    """Whether a drive is exactly at an undamped oscillator's own frequency."""
    return _exactly_zero(gamma) and _exactly_zero(omega0 - drive)


def _exactly_zero(quantity):
    return quantity.value == 0.0 and quantity.radius == 0.0
