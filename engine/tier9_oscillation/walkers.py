"""Walkers as phase oscillators on a deck (Tier 9, the stretch Q10; A9.29).

The deck is one lateral mode, M y'' + 2 M eps y' + M Omega^2 y = sum_i F cos(theta_i), and walker i has phase

    theta_i' = omega_i - beta y'' cos(theta_i),

with omega_i drawn from a Lorentzian of centre omega_bar and half-width Delta. This is the model of Eckhardt et
al. (2007) as Abdulrehem and Ott (arXiv:0809.0358, secs. II and III) write it; the Strogatz et al. (2005) letter
was not read beyond its abstract.

The closed forms here are the ones that paper prints, with the normalisations beta~ = beta N F / (M Omega),
Delta~ = Delta / Omega, eps~ = eps / Omega, mu~ = omega_bar / Omega - 1:

    beta~_c = 8 Delta~ eps~ (1 + (mu~ / (Delta~ + eps~))^2)          (eqs. 21, 23)
    N_c = M Omega beta~_c / (F beta)                                  (eq. 20)

Below N_c the sway dies, above it grows, and at saturation the order parameter is r = 1 - N_c / N (eq. 26).
"""

import math


def lorentzian_frequencies(count, centre, half_width, seed, cutoff=20.0):
    """`count` frequencies from a Lorentzian of the given centre and half-width, by the inverse of
    its distribution function, from a generator with the given seed (A9.29: the draw is seeded, and
    truncated to |omega - centre| <= cutoff * half_width, which leaves out 2/(pi cutoff) of the mass)."""
    if count < 1:
        raise ValueError("a crowd has at least one walker")
    if half_width <= 0.0:
        raise ValueError("the spread of walkers' frequencies is positive")
    lower = 0.5 - math.atan(cutoff) / math.pi
    upper = 0.5 + math.atan(cutoff) / math.pi
    draws = _uniform_stream(seed)
    frequencies = []
    for _ in range(count):
        u = lower + (upper - lower) * next(draws)
        frequencies.append(centre + half_width * math.tan(math.pi * (u - 0.5)))
    return frequencies


def uniform_phases(count, seed):
    """`count` starting phases, uniform on the circle, from the same seeded stream."""
    draws = _uniform_stream(seed)
    return [2.0 * math.pi * next(draws) for _ in range(count)]


def _uniform_stream(seed):
    """Uniform draws in (0, 1) from a 64-bit linear congruential generator (Knuth's MMIX constants), its top
    53 bits taken, so that the engine needs the math module alone, and the draws repeat for a seed."""
    modulus = 2 ** 64
    state = (seed * 2654435761 + 1) % modulus or 1
    while True:
        state = (6364136223846793005 * state + 1442695040888963407) % modulus
        yield ((state >> 11) + 0.5) / 2 ** 53


def critical_coupling(delta_rel, eps_rel, mu_rel=0.0):
    """beta~_c, eqs. (21) and (23): the threshold in the normalised coupling. Equation (23) is derived for
    mu~, Delta~ and eps~ small; outside that the value is an extrapolation of the paper's formula."""
    return 8.0 * delta_rel * eps_rel * (1.0 + (mu_rel / (delta_rel + eps_rel)) ** 2)


def critical_walkers(mass, omega, eps_rel, delta_rel, force, coupling, mu_rel=0.0):
    """N_c, eq. (20), for a deck of modal mass `mass` (kg) at angular frequency `omega` (rad/s), walkers' peak
    force `force` (N) and phase coupling `coupling` (s/m); eps_rel = eps / Omega is the damping ratio."""
    return mass * omega * critical_coupling(delta_rel, eps_rel, mu_rel) / (force * coupling)


def dashpot_limiting_number(frequency_hz, mass, damping_ratio, walker_damping=300.0):
    """Dallard et al.'s N_L = 8 pi f M zeta / c_w (2001, pp. 27-28): the dashpot model's check beside N_c."""
    return 8.0 * math.pi * frequency_hz * mass * damping_ratio / walker_damping


def phase_rate(omega, coupling, deck_acceleration, theta):
    """theta', eq. (3): the walker's own frequency, pulled by the deck's acceleration (m/s^2) (A9.29)."""
    return omega - coupling * deck_acceleration * math.cos(theta)


def order_parameter(thetas):
    """r = |mean of e^(i theta)|: 0 for phases spread evenly, 1 for phases in step."""
    count = len(thetas)
    real = sum(math.cos(t) for t in thetas) / count
    imag = sum(math.sin(t) for t in thetas) / count
    return math.hypot(real, imag)


def reduction_ratio(coupling, deck_acceleration, omega_bar):
    """beta |y''| / omega_bar: the phase reduction's small parameter (A9.29), which must stay below one."""
    return abs(coupling * deck_acceleration) / omega_bar
