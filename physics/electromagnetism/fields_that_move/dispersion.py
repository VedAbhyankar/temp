"""What the grid's dispersion proves: each plane wave's phase error exactly, and the error of
a Gaussian pulse released from rest on a periodic grid in vacuum, bounded (A11.38).

A plane wave e^(i(k . x - omega t)) on the grid obeys

    sin(omega dt / 2) = S sigma,   sigma = sqrt(sum_i sin^2(k_i ds / 2)),

the scheme's exact relation, mode by mode (Taflove and Hagness, ch. 4). Its phase speed is
omega / |k|, below c for every k off the line's magic step S = 1. For a field that is a
sum of such waves with a known spectrum, released from rest, each wave reads
cos(omega n dt) of its first value at step n, where nature's reads cos(c |k| n dt), so the
field's error is at most the sum over its spectrum of the waves' sizes times
min(2, n dt (c |k| - omega)), with the spectrum's tail beyond the grid counted twice. With
sources, walls, absorbing layers or matter the waves couple and no such bound is practical:
the truncation is then estimated by refinement (refinement.py). Derivation:
docs/notes/tier_notes/tier11c.md, "What the dispersion relation proves".
"""

TIER = (11, "c")  # the tier that introduced this module

import math

from mathematics.core.quantity import Quantity, between
from mathematics.special.angles import PI
from mathematics.analysis import calculus

_UP = 1.0 + 2.0**-50
_DOWN = 1.0 - 2.0**-50


def _up(x):
    return math.nextafter(x * _UP if x > 0.0 else x * _DOWN, math.inf)


def _down(x):
    if x == 0.0:
        return 0.0
    return math.nextafter(x * _DOWN if x > 0.0 else x * _UP, -math.inf)


def asin(x):
    """The arcsine of a dimensionless quantity within [0, 1), as a proven range: the float
    guess is moved out until the sine's own proven range brackets x's (A11.38).

    On [0, pi/2] the sine rises, so sin(low) <= x.lower proves low <= asin(x.lower) and
    sin(high) >= x.upper proves high >= asin(x.upper). Each end moves by 4, 16, 64, ... units
    in the last place. The ends 0 and (pi/2).upper hold asin on [0, 1] for every x, so an end
    that reaches one, or is not proven in 30 moves, is set there: the range is always proven.
    """
    if x.lower < 0.0 or x.upper >= 1.0:  # A11.38: asin is taken on [0, 1) only
        raise ValueError(f"asin is taken here on [0, 1); {x!r} lies outside it (A11.38)")
    cap = (PI / 2.0).upper  # an upper bound of pi/2, so of asin on [0, 1] (A11.38)
    low = high = math.asin(x.value)
    step = 4.0 * math.ulp(low + 1e-300)
    for _ in range(30):
        if low <= 0.0 or calculus.sin(Quantity(low)).upper <= x.lower:
            break
        low, step = math.nextafter(low - step, -math.inf), 4.0 * step
    else:
        low = 0.0  # not proven in 30 moves: asin(x.lower) >= 0 (A11.38)
    step = 4.0 * math.ulp(high + 1e-300)
    for _ in range(30):
        if high >= cap or calculus.sin(Quantity(high)).lower >= x.upper:
            break
        high, step = math.nextafter(high + step, math.inf), 4.0 * step
    else:
        high = cap  # not proven in 30 moves: asin(x.upper) <= pi/2 <= cap (A11.38)
    return between(Quantity(max(low, 0.0)), Quantity(min(high, cap)))


def phase_error(cells_per_wavelength, courant, direction=(1.0,)):
    """The relative error of the grid's phase speed, omega / (c |k|) - 1, for a plane wave
    of `cells_per_wavelength` cells a wavelength along the unit `direction` (one entry per
    axis), at Courant number S: exact, as a proven range (A11.38).

        omega dt / 2 = asin(S sigma),  c |k| dt / 2 = S pi / N,  sigma^2 = sum sin^2(pi n_i / N)
    """
    S, N = Quantity(float(courant)), float(cells_per_wavelength)
    sigma2 = Quantity(0.0)
    for n_i in direction:
        theta = PI * Quantity(float(abs(n_i))) / N
        sigma2 = sigma2 + calculus.sin(theta) * calculus.sin(theta)
    norm = math.fsum(n * n for n in direction)
    if abs(norm - 1.0) > 1e-12:
        raise ValueError(f"a direction is a unit vector, not {direction!r}")
    sigma = calculus.sqrt(sigma2) if sigma2.value > 0.0 else Quantity(0.0)
    return asin(S * sigma) / (S * PI / N) - 1.0


def diagonal(axes):
    """The unit direction along a cell's diagonal on `axes` axes, as floats."""
    return (1.0 / math.sqrt(axes),) * axes


def exp_negative_upper(y):
    """A float at or above e^(-y) for y >= 0: one over a lower bound of e^y, the partial sum
    of its series of positive terms, each rounded down (A11.38)."""
    if y < 0.0:
        raise ValueError(f"exp_negative_upper takes y >= 0, not {y!r}")
    if y > 700.0:
        return 1e-300  # e^-700 is about 1e-304: this float lies above it
    total, term, n = 1.0, 1.0, 0
    while True:
        n += 1
        term = _down(_down(term * y) / n)
        if term < total * 2.0**-60 and n > y:
            break
        total = _down(total + term)
    return _up(1.0 / total)


def _gaussian_axis(n_cells, width_cells):
    """Per axis of n_cells cells, a Gaussian of width w cells, with a = (2 pi w / n)^2 / 2:
    the upper bounds of e^(-a j^2) for each wavenumber index j the grid holds; of the sum
    over the j it does not hold, e^(-a J^2) / (1 - e^(-2 a J)) on each side, J the first
    left out; of the sum over every j, 1 + sqrt(pi / a); and of the images' share
    sum over r >= 0 of e^(-((r + 1/2) n)^2 / (2 w^2)) <= e^(-n^2 / (8 w^2)) / (1 - e^(-n^2 / (2 w^2))).
    """
    two_pi_low = 2.0 * math.pi * _DOWN  # below 2 pi: math.pi lies below pi
    a_low = _down(_down(_down(two_pi_low * width_cells) / n_cells) ** 2 / 2.0)
    lowest, highest = -((n_cells - 1) // 2), n_cells // 2  # the band's wavenumber indices
    held = {j: exp_negative_upper(_down(a_low * j * j)) for j in range(lowest, highest + 1)}
    first = highest + 1  # the smallest |j| outside the band, on either side
    ratio = exp_negative_upper(_down(2.0 * a_low * first))
    outside = _up(2.0 * exp_negative_upper(_down(a_low * first * first)) / _down(1.0 - ratio))
    every = _up(1.0 + _up(math.sqrt(_up(math.pi * _UP / a_low))))
    ratio = exp_negative_upper(_down(_down(n_cells / width_cells) ** 2 / 2.0))
    images = _up(exp_negative_upper(_down(_down(n_cells / width_cells) ** 2 / 8.0))
                 / _down(1.0 - ratio))  # fmt: skip
    return held, outside, every, images


def pulse_error_bound(cells, courant, amplitude, width_cells, steps):
    """A proven bound, in the amplitude's units, on the error at every node of a Gaussian
    A e^(-|x - x0|^2 / (2 w^2)) painted on a periodic grid of `cells` (one entry per axis)
    and released from rest (YeeGrid.start_at_rest), after `steps` whole steps, against
    nature's field from the same pulse repeated with the grid's period (A11.38).

    The pulse is a scalar field: E_y on a line, E_z across a plane. Its periodic repetition's
    waves have sizes c_j = A (w sqrt(2 pi))^d / prod(N) e^(-|k_j|^2 w^2 / 2); the grid holds
    those in its band, the rest arriving folded onto them. The terms:
    the band's phase errors, sum c_j min(2, 2 n (S |theta| - asin(S sigma))), with
    asin(x) >= x + x^3 / 6; the tail outside the band, counted twice; and the painted
    nearest image against the repetition, carried at most prod(N) times its largest value."""
    d = len(cells)
    S = float(courant)
    axes = [_gaussian_axis(n, width_cells) for n in cells]
    scale = _up(abs(amplitude) * _up(width_cells * math.sqrt(2.0 * math.pi) * _UP) ** d)
    scale = _up(scale / math.prod(cells) * _UP**d)
    thetas = []
    for n in cells:  # per axis: theta = pi j / n with its range, and sin(theta)'s range
        row = {}
        for j in axes[len(thetas)][0]:
            theta = PI * Quantity(float(abs(j))) / float(n)
            s = calculus.sin(theta)
            row[j] = (theta.upper**2 * _UP, max(s.lower, 0.0) ** 2 * _DOWN)
        thetas.append(row)
    terms = []
    for index in _product([sorted(axis[0]) for axis in axes]):
        size = scale
        theta2, sigma2 = 0.0, 0.0
        for a, j in enumerate(index):
            size = _up(size * axes[a][0][j])
            theta2 = _up(theta2 + thetas[a][j][0])
            sigma2 = _down(sigma2 + thetas[a][j][1])
        x = _down(S * _down(math.sqrt(sigma2)))
        lag = _up(_up(S * _up(math.sqrt(theta2))) - _down(x + _down(x * x * x / 6.0)))
        terms.append(_up(size * min(2.0, _up(2.0 * steps * max(lag, 0.0)))))
    band = _up(math.fsum(terms) * (1.0 + len(terms) * 2.0**-52))
    tail = 0.0
    for a in range(d):
        others = math.prod(axes[b][2] for b in range(d) if b != a)
        tail = _up(tail + _up(axes[a][1] * others * _UP**d))
    tail = _up(2.0 * scale * tail)
    images = 1.0
    for _, _, _, share in axes:
        images = _up(images * _up(1.0 + 2.0 * share))
    images = _up(abs(amplitude) * (images - 1.0) * math.prod(cells))
    painted = _up(abs(amplitude) * 8.0 * 2.0**-53 * math.prod(cells))  # A11.38: the floats
    return _up(band + tail + images + painted)


def _product(lists):
    found = [()]
    for values in lists:
        found = [prefix + (v,) for prefix in found for v in values]
    return found
