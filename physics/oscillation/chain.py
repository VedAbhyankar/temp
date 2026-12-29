"""A chain of masses joined by springs: its normal modes, its dispersion, its impedance (A9.16).

N equal masses m in a line, joined by springs of stiffness k, a the spacing at rest. Newton's
second law on mass j, for displacements u along the line,

    m u_j'' = k (u_(j+1) - u_j) - k (u_j - u_(j-1)),

with u_0 = 0 at a fixed end (a spring to a wall one spacing beyond) and no spring at a free
end. Each solution is a sum of normal modes, u_j = s_(n j) (A cos w_n t + B sin w_n t), whose
frequencies and shapes are closed forms in Tier 1's sines (A9.16):

    both fixed      w_n = 2 sqrt(k/m) sin(n pi / (2 (N + 1))),   s_(n j) = sin(n j pi / (N + 1))
    both free       w_n = 2 sqrt(k/m) sin(n pi / (2 N)),         s_(n j) = cos(n pi (2 j - 1) / (2 N))
    fixed, free     w_n = 2 sqrt(k/m) sin((2n - 1) pi / (2 (2N + 1))),
                                                  s_(n j) = sin((2 n - 1) j pi / (2 N + 1))

The shapes are orthogonal, so a state's mode amplitudes are its projections, and the chain's
calculator is the sum of the modes, each a harmonic closed form. A wave of wavenumber q has
w = 2 sqrt(k/m) |sin(q a / 2)| and travels at the group speed a sqrt(k/m) cos(q a / 2): the
continuum's speed a sqrt(k/m) within (q a)^2 / 8 of itself.

Derivation: docs/notes/tier_notes/tier9.md, "Waves, from Newton's second law".
"""

TIER = (9, "")  # the tier that introduced this module

from mathematics.core.quantity import DIMENSIONLESS, Quantity, sqrt
from mathematics.special.angles import PI, cos, reduced, sin
from physics.oscillation.closed_form import harmonic

ENDS = ("fixed", "free", "fixed-free")


def _turn(numerator, denominator):
    """The angle numerator pi / denominator, reduced by whole turns (A1.9)."""
    return reduced(PI * Quantity(float(numerator), DIMENSIONLESS) / float(denominator))


def highest_frequency(mass, stiffness):
    """2 sqrt(k/m): above it no wave travels, and Verlet's step needs w dt < 2 (A9.7)."""
    return sqrt(stiffness / mass) * 2.0


_MODES = {}  # (count, ends, mass, stiffness as their ends and dimension) -> the modes computed


def normal_modes(count, mass, stiffness, ends):
    """[(w_n, [s_(n 1), ..., s_(n N)])]: each normal mode's angular frequency and shape, from
    the lowest, for a chain of `count` masses with `ends` "fixed", "free" or "fixed-free"
    (fixed at the first mass's side, free at the last's) (A9.16).

    A memo, a fast path with the identical answer: the modes are a pure function of the four
    arguments (no state, no clock enters `_normal_modes`), a Quantity is immutable and is keyed by
    every number that defines it (value, both ends, dimension), so the same key gives the same
    function of the same inputs, and the stored Quantities are the ones that were computed. The
    caller gets a fresh list and fresh shape lists. Errors are not stored: they recur."""
    key = None
    try:
        key = (count, ends, mass.dimension, stiffness.dimension,  # the floats by their bits: -0.0 apart
               *(x.hex() for x in (mass.value, mass.lower, mass.upper,
                                   stiffness.value, stiffness.lower, stiffness.upper)))  # fmt: skip
        hash(key)
    except (AttributeError, TypeError):
        key = None
    if key is None:
        return _normal_modes(count, mass, stiffness, ends)
    stored = _MODES.get(key)
    if stored is None:
        stored = _MODES[key] = _normal_modes(count, mass, stiffness, ends)
        if len(_MODES) > 64:
            _MODES.pop(next(iter(_MODES)))
    return [(omega, list(shape)) for omega, shape in stored]


def _normal_modes(count, mass, stiffness, ends):
    if ends not in ENDS:
        raise ValueError(f"a chain's ends are one of {', '.join(ENDS)}, not {ends!r} (A9.16)")
    if count < 1:
        raise ValueError("a chain has at least one mass")
    top, n_count = highest_frequency(mass, stiffness), count
    modes = []
    for n in range(n_count):
        if ends == "fixed":  # A9.16: u_0 = u_(N+1) = 0
            k = n + 1
            omega = top * sin(_turn(k, 2 * (count + 1)))
            shape = [sin(_turn(k * j, count + 1)) for j in range(1, count + 1)]
        elif ends == "free":  # A9.16: no spring beyond either end; n = 0 is the whole chain
            omega = top * sin(_turn(n, 2 * count))
            shape = [cos(_turn(n * (2 * j - 1), 2 * count)) for j in range(1, count + 1)]
        else:  # A9.16: u_0 = 0, and the last mass has no spring beyond it
            k = 2 * n + 1
            omega = top * sin(_turn(k, 2 * (2 * count + 1)))
            shape = [sin(_turn(k * j, 2 * count + 1)) for j in range(1, count + 1)]
        modes.append((omega, shape))
    return modes


def mode_amplitudes(modes, displacements):
    """Each mode's share of a state: the projection sum_j u_j s_(n j) / sum_j s_(n j)^2, the
    shapes being orthogonal (A9.16). `displacements` are quantities, one a mass."""
    found = []
    for _, shape in modes:
        weight = sum((s * s for s in shape[1:]), shape[0] * shape[0])
        total = sum(
            (u * s for u, s in zip(displacements[1:], shape[1:])), displacements[0] * shape[0]
        )
        found.append(total / weight)
    return found


def chain_state(modes, displacements, velocities, t):
    """The chain's calculator: each mass's (u_j, v_j) a time t after the state given, as the sum
    of its modes, each a harmonic closed form; a mode of zero frequency moves the whole chain
    at its velocity (A9.16)."""
    places = mode_amplitudes(modes, displacements)
    speeds = mode_amplitudes(modes, velocities)
    u = [None] * len(displacements)
    v = [None] * len(displacements)
    for (omega, shape), x0, v0 in zip(modes, places, speeds):
        if omega.value == 0.0 and omega.radius == 0.0:  # A9.16: the free chain's translation
            x, w = x0 + v0 * t, v0
        else:
            x, w = harmonic(x0, v0, omega, t)
        for j, s in enumerate(shape):
            u[j] = x * s if u[j] is None else u[j] + x * s
            v[j] = w * s if v[j] is None else v[j] + w * s
    return u, v


def long_wave_speed(spacing, mass, stiffness):
    """a sqrt(k/m): the speed of a long wave, and the speed of sound of the continuum the
    chain approaches, sqrt(stiffness per length / mass per length)."""
    return sqrt(stiffness / mass) * spacing


def dispersion(wavenumber, spacing, mass, stiffness):
    """w(q) = 2 sqrt(k/m) |sin(q a / 2)|: the chain's angular frequency at a wavenumber q."""
    return abs(highest_frequency(mass, stiffness) * sin(reduced(wavenumber * spacing * 0.5)))


def group_speed(wavenumber, spacing, mass, stiffness):
    """dw/dq = a sqrt(k/m) cos(q a / 2): how fast a pulse of wavenumber near q travels."""
    return long_wave_speed(spacing, mass, stiffness) * cos(reduced(wavenumber * spacing * 0.5))


def long_wave_error(wavenumber, spacing):
    """(q a)^2 / 8: the group speed's relative shortfall from the continuum's is at most this,
    since 1 - cos x <= x^2 / 2 with x = q a / 2."""
    qa = wavenumber * spacing
    return qa * qa * 0.125


def string_error(wavenumber, spacing):
    """A9.32: (predicted, first_omitted), the relative gap 1 - sin(x)/x, x = k a / 2, between the
    chain's frequency and the string's w = c k (c = a sqrt(K/m)), as its leading term (k a)^2/24,
    and the first omitted term's size (k a)^4/1920 (sin x / x = 1 - x^2/6 + x^4/120 - ...).

    Refused at k a at or past pi, the zone edge: the chain's wavenumber is defined only modulo
    2 pi / a, so a wave past the edge is one of a shorter k, and no long wave is left to set beside
    the string. (The series of sin x / x itself converges for every x; its terms still decrease
    at the edge, x = pi/2, so the refusal comes from the chain, and the series has no part in it.) Both results carry their ranges.
    """
    qa = wavenumber * spacing
    if qa.lower <= 0.0 or qa.upper >= PI.lower:  # A9.32: the expansion breaks down at the zone edge
        raise ValueError(f"the string's error needs 0 < k a < pi, the zone edge, not {qa} (A9.32)")
    squared = qa * qa
    return squared * (1.0 / 24.0), squared * squared * (1.0 / 1920.0)  # A9.32: the expansion


def impedance(mass, stiffness):
    """Z = sqrt(k m), in kg/s: the force a travelling wave needs per unit of velocity, which
    decides what a joint between two chains reflects."""
    return sqrt(stiffness * mass)


def reflected_share(first, second):
    """(Z_1 - Z_2) / (Z_1 + Z_2): the displacement a long wave sends back from a joint, from
    the chain of impedance Z_1 into Z_2; the rest, 2 Z_1 / (Z_1 + Z_2), goes on."""
    return (first - second) / (first + second)
