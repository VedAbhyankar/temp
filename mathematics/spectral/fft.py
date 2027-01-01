"""The discrete Fourier transform of discs: one radix-2 FFT (decimation in time) with its enclosure
proved, the direct sum for comparison, and the error of the floating-point FFT with its gamma-type
bound (M3, audit 14a decision 4, audit 16a's private dft).

The transform of n = 2^t values x_0 .. x_{n-1} is y_k = sum_j w^{jk} x_j with w = exp(-2 pi i / n).
Every operation is a named function of complex_disc: multiply for the twiddle products, add and
subtract for the butterflies, and expi for the twiddle factors, so each enclosure below is that of
complex_disc, proved there.

Derivation: docs/notes/tier_notes/tier14a.md, "The Fourier transform (M3)".
"""

TIER = (14, "a")  # the tier that introduced this module

import math

from mathematics.core.enforcement import HELD, enforce
from mathematics.core.quantity import UNIT_ROUNDOFF, Quantity
from mathematics.special.angles import PI
from mathematics.geometry.complex_disc import ComplexDisc, add, expi, multiply, subtract

GAMMA_TWIDDLE = 4.3  # the modulus error of a complex product in binary64, first order: sqrt(5) gamma_2 / u, rounded
GAMMA_SUM = 2.0  # the modulus error of a complex sum in binary64, first order (sqrt 2 times the component's u)


_TWIDDLE_CACHE = {}
_TWIDDLE_FLOAT_CACHE = {}


def twiddle(k, n):
    """exp(-2 pi i k / n) as a disc, with PI's range and the angle's (Tier 1's sin and cos, A1.8).

    Proof: expi(theta) holds e^(i x) for every x in the range theta, and the angle -2 pi k / n
    lies in the range PI * (-2k/n), whose ends are PI's ends times -2k/n (Quantity's product, A0.8)."""
    key = (k, n)
    found = _TWIDDLE_CACHE.get(key)
    if found is None:
        if len(_TWIDDLE_CACHE) > 8192:
            _TWIDDLE_CACHE.clear()
        found = expi(PI * Quantity(-2.0 * k / n))
        _TWIDDLE_CACHE[key] = found
    return found


def _power_of_two(n):
    """Whether n is a power of two (n >= 1)."""
    return n >= 1 and n & (n - 1) == 0


def _check_length(n):
    """A transform's length is a power of two (A14a.12)."""
    enforce(
        "A14a.12",
        _power_of_two(n),
        f"the transform's length {n} is a power of two",
        ValueError,
        lift=HELD,
    )


def _bit_reverse_index(j, bits):
    """Return the `bits`-wide bitwise reversal of integer `j`."""
    r = 0
    for _ in range(bits):
        r = (r << 1) | (j & 1)
        j >>= 1
    return r


def _bit_reversed(x):
    """The values in bit-reversed order of their indices: a permutation, exact on the discs."""
    n = len(x)
    bits = n.bit_length() - 1
    if not bits:
        return list(x)
    out = [None] * n
    for j in range(n):
        out[_bit_reverse_index(j, bits)] = x[j]
    return out


def fft(x):
    """The discrete Fourier transform y_k = sum_j w^(jk) x_j of the discs x, by radix-2 butterflies
    (A14a.12 for the length).

    Proof (induction over the stages). Let the stage of block size m hold, in each block, the
    transform of length m of the block's exact inputs, the inputs being those of the block's
    indices in bit-reversed order (for the exact permutation, _bit_reversed moves discs and
    their enclosures together). The base, m = 1, is the identity. For a stage of size m = 2h with
    the twiddle w_k = exp(-2 pi i k / m) (twiddle, its enclosure by expi's proof), the butterfly
    takes the exact pair (u, v) of the two halves' transforms at k and forms t = w_k v, then
    (u + t, u - t). The disc t holds w_k v for every exact v by multiply's proof, and the disc
    sums hold u + t and u - t by add's and subtract's proofs. So each output disc holds the exact
    value of the block's transform of size m, and after log2 n stages the discs hold the exact
    transform of the exact inputs. The radii are those of circular arithmetic: each is at most the
    sum of the radii of the terms (Gargantini and Henrici 1972); a float FFT has its own rounding.
    """
    n = len(x)
    _check_length(n)
    a = _bit_reversed(list(x))
    size = 2
    while size <= n:
        half = size // 2
        w = [twiddle(k, size) for k in range(half)]
        for start in range(0, n, size):
            for k in range(half):
                t = multiply(w[k], a[start + half + k])
                u = a[start + k]
                a[start + k] = add(u, t)
                a[start + half + k] = subtract(u, t)
        size *= 2
    return a


def dft_direct(x):
    """The direct sum y_k = sum_j w^(jk) x_j of the discs x, n^2 products (A14a.12 for the length).

    Proof: each term holds w^(jk) x_j by multiply's proof with the twiddle of twiddle(jk mod n, n),
    and each sum holds the sum of its exact terms by add's proof."""
    n = len(x)
    _check_length(n)
    table = [twiddle(j, n) for j in range(n)]
    out = []
    for k in range(n):
        total = None
        for j in range(n):
            term = multiply(table[(j * k) % n], x[j])
            total = term if total is None else add(total, term)
        out.append(total)
    return out


def fft_float(values):
    """The same transform in binary64 numbers, with the math module's twiddles cos and sin: the floating-point FFT whose
    error fft_error_bound bounds (for comparison only)."""
    n = len(values)
    _check_length(n)
    a = [complex(values[j]) for j in range(n)]
    bits = n.bit_length() - 1
    a = [a[_bit_reverse_index(j, bits)] for j in range(n)] if bits else a
    size = 2
    while size <= n:
        half = size // 2
        w = _TWIDDLE_FLOAT_CACHE.get(size)
        if w is None:
            if len(_TWIDDLE_FLOAT_CACHE) > 64:
                _TWIDDLE_FLOAT_CACHE.clear()
            w = [
                complex(math.cos(-2.0 * math.pi * k / size), math.sin(-2.0 * math.pi * k / size))
                for k in range(half)
            ]
            _TWIDDLE_FLOAT_CACHE[size] = w
        for start in range(0, n, size):
            for k in range(half):
                t = w[k] * a[start + half + k]
                u = a[start + k]
                a[start + k] = u + t
                a[start + half + k] = u - t
        size *= 2
    return a


def fft_error_bound(n, norm_of_transform):
    """The first-order bound on the error of the floating-point FFT in the 2-norm (an estimate):
    ||y_hat - y||_2 <= (c u log2 n) ||y||_2, c = GAMMA_TWIDDLE + GAMMA_SUM, u the binary64 unit.

    Derivation (first order in u; the O(u^2) terms are dropped, so this is a labelled estimate;
    Higham 2002, ch. 24, gives the rigorous bound with eta = mu + gamma_4 (sqrt 2 + mu)). Each stage multiplies a component by a twiddle, with modulus error at most
    GAMMA_TWIDDLE u |w||v|, and forms two sums, each with modulus error at most GAMMA_SUM u |u +- t|.
    The unitary-up-to-sqrt(2) butterfly carries the error of earlier stages through, so the
    stage errors add in the 2-norm up to a factor per stage that is absorbed in the constant. The
    bound is compared with the measured error in tests/test_tier14a_fft.py; the constant is the
    estimate's and is stated here, with no claim of tightness."""
    return (GAMMA_TWIDDLE + GAMMA_SUM) * UNIT_ROUNDOFF * math.log2(n) * norm_of_transform


def dft_norm(values):
    """The 2-norm of a list of complex numbers, as a float (for the bound's right side)."""
    return math.sqrt(sum(abs(v) ** 2 for v in values))
