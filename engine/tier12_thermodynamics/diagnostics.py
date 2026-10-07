"""Temperature and pressure, read from bodies and from the kicks walls receive.

Both read what the engine already computes: the bodies' velocities (Tier 3's kinetic
energy) and the impulses walls receive (Tier 7's, or the gas's own walls). Nothing here
moves a body.

Derivation: docs/tier_notes/tier12.md, "Temperature is shared energy" and "Pressure is
momentum delivered".
"""

import math

from engine.tier0_kinematics_scalar.portable import compensated_sum
from engine.tier3_energy import energy
from engine.tier12_thermodynamics import statistics
from engine.tier12_thermodynamics.units import BOLTZMANN, KELVIN, pressure_unit


def temperature(masses, velocities):
    """The kinetic temperature of bodies at one instant, a quantity in kelvins (A12.1).

        T = Σ m v·v / (N d k)

    with N bodies and d axes: each axis of each body holds ½ k T. masses: quantities in
    kilograms; velocities: Tier 1 Vectors. The range is the velocities' and the rounding's.
    """
    pairs = list(zip(masses, velocities))
    if not pairs:
        raise ValueError("a temperature needs at least one body")
    axes = pairs[0][1].axes
    total = None
    for m, v in pairs:
        term = energy.kinetic(m, v)  # Tier 3's ½ m v·v
        total = term if total is None else total + term
    return total * 2.0 / (len(pairs) * axes * BOLTZMANN)  # A12.1


def temperature_of_energy(kinetic_energy, count, axes):
    """The temperature of a gas whose energy is all kinetic: T = 2 E / (N d k) (A12.1)."""
    return kinetic_energy * 2.0 / (count * axes * BOLTZMANN)


def mean_temperature(samples, axes, masses, blocks=True):
    """The time average of the kinetic temperature over snapshots of plain velocities,
    with its block-averaged standard error, in kelvins (A12.1, A12.6).

    samples: [[[v_x, v_y, ...] per body] per snapshot], numbers in m/s; masses: in kg."""
    k = BOLTZMANN.value
    values = []
    for velocities in samples:
        total = math.fsum(m * compensated_sum(c * c for c in v) for m, v in zip(masses, velocities))
        values.append(total / (len(velocities) * axes * k))  # A12.1: the bodies present
    if not blocks:
        return values[0]  # one snapshot: its kinetic temperature, a plain number of kelvins
    centre, error, _ = statistics.block_average(values)
    return statistics.Estimate(centre, error, KELVIN, len(values))


def pressure(times, impulses, start, end, size, axes, windows=32):
    """The pressure a wall felt from `start` to `end`: the impulses it received over the
    time and its size, with a block-averaged standard error (A12.2, A12.6).

        P = Σ |J| / (τ ℓ)

    times, impulses: each kick's moment (s) and size (N s), plain numbers; size: the wall's
    length in a plane, its area in space (m or m²). The run is cut into `windows` equal
    windows, each a pressure of its own, and their block average is the estimate.
    """
    span = end - start
    if span <= 0.0:  # A12.2: a pressure is read over a stated, positive window
        raise ValueError("a pressure is read over a window that lasts (A12.2)")
    sums = [0.0] * windows
    for t, j in zip(times, impulses):
        if start <= t < end:
            sums[min(int((t - start) / span * windows), windows - 1)] += j
    each = [s / (span / windows) / size for s in sums]
    centre, error, _ = statistics.block_average(each)
    return statistics.Estimate(centre, error, pressure_unit(axes), len(impulses))


def virial_pressure(count, temperature_kelvin, axes, size, virial_sum, duration):
    """The pressure of hard discs from the virial theorem, a plain number (A12.2).

        P V = N k T + (1 / (d τ)) Σ σ |J|

    size: the box's area in a plane, its volume in space; virial_sum: Σ σ |J| over the
    meetings in the window of length `duration`."""
    kinetic_part = count * BOLTZMANN.value * temperature_kelvin
    return (kinetic_part + virial_sum / (axes * duration)) / size


def middle_density(places, low, high, inset):
    """The number of centres per unit area (volume) in the box's middle: the box from `low` to
    `high` moved in by `inset` on every side, plain numbers in metres (A12.35). Away from the
    walls the layers of discs that crowd them have died out, and the count reads the bulk."""
    inner = [(lo + inset, hi - inset) for lo, hi in zip(low, high)]
    if any(hi <= lo for lo, hi in inner):  # A12.35: the middle holds room for a count
        raise ValueError("the box is too small to hold a middle past the walls' layers (A12.35)")
    count = sum(1 for x in places if all(lo <= c < hi for c, (lo, hi) in zip(x, inner)))
    return count / math.prod(hi - lo for lo, hi in inner)
