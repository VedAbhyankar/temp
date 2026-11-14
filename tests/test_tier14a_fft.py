"""Tier 14a, M3: the radix-2 transform of discs against the direct sum, known answers with their
ranges, and the floating-point FFT against its first-order bound (engine/tier14a_waves_of_matter/fft.py).
"""

import math
import random

import pytest

from engine.tier14a_waves_of_matter.complex_disc import ComplexDisc
from engine.tier14a_waves_of_matter.fft import dft_direct, dft_norm, fft, fft_error_bound, fft_float


def _disc(v):
    return ComplexDisc(v.real, v.imag) if isinstance(v, complex) else ComplexDisc(v)


def _contains(disc, value):
    return abs(complex(disc.re, disc.im) - value) <= disc.radius


def test_the_impulse_and_the_constant_transform_to_their_known_answers_inside_their_ranges():
    impulse = fft([_disc(v) for v in [1, 0, 0, 0, 0, 0, 0, 0]])
    assert all(_contains(z, 1.0) for z in impulse)
    constant = fft([_disc(1.0)] * 8)
    assert _contains(constant[0], 8.0)
    assert all(_contains(z, 0.0) for z in constant[1:])


def test_the_radix_two_transform_agrees_with_the_direct_sum_on_random_discs():
    rng = random.Random(14)
    values = [ComplexDisc(rng.uniform(-1, 1), rng.uniform(-1, 1), 1e-3) for _ in range(16)]
    radix = fft(values)
    direct = dft_direct(values)
    for a, b in zip(radix, direct):
        gap = abs(complex(a.re, a.im) - complex(b.re, b.im))
        assert gap <= a.radius + b.radius


def test_a_transform_of_a_length_that_is_not_a_power_of_two_is_refused_naming_a_14a_12():
    with pytest.raises(ValueError, match="A14a.12"):
        fft([_disc(1.0)] * 6)
    with pytest.raises(ValueError, match="A14a.12"):
        dft_direct([_disc(1.0)] * 3)


@pytest.mark.parametrize("n", [64, 1024])
def test_the_floating_point_fft_error_is_inside_the_first_order_bound(n):
    rng = random.Random(n)
    values = [complex(rng.uniform(-1, 1), rng.uniform(-1, 1)) for _ in range(n)]
    reference = fft([_disc(v) for v in values])
    computed = fft_float(values)
    error = math.sqrt(sum(abs(complex(reference[k].re, reference[k].im) - computed[k]) ** 2 for k in range(n)))
    bound = fft_error_bound(n, dft_norm([complex(z.re, z.im) for z in reference]))
    assert error <= bound
