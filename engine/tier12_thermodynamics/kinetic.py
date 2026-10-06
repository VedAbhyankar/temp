"""Kinetic theory's estimates: the free path, the collision rate, and the horizon of proof.

Each is a closed form with its own model error, an estimate (A12.19). Plain numbers in
SI units.

Derivation: docs/tier_notes/tier12.md, "Where proof ends".
"""

import math


def number_density(count, size):
    """n = N / V: discs a square metre in a plane, spheres a cubic metre in space."""
    return count / size


def mean_free_path(axes, density, diameter):
    """λ = 1 / (√2 n s), s = 2σ in a plane and π σ² in space (Maxwell's √2 for moving targets)."""
    reach = 2.0 * diameter if axes == 2 else math.pi * diameter**2
    return 1.0 / (math.sqrt(2.0) * density * reach)


def mean_speed(axes, mass, temperature, boltzmann):
    """⟨v⟩ = √(π k T / 2m) in a plane, √(8 k T / π m) in space."""
    if axes == 2:
        return math.sqrt(math.pi * boltzmann * temperature / (2.0 * mass))
    return math.sqrt(8.0 * boltzmann * temperature / (math.pi * mass))


def collision_rate(axes, density, diameter, mass, temperature, boltzmann, contact=1.0):
    """ν = g(σ) ⟨v⟩ / λ: meetings a disc a second; contact: the contact value g(σ) of a gas
    that takes room (Enskog's correction), 1 for a dilute one."""
    free = mean_free_path(axes, density, diameter)
    return contact * mean_speed(axes, mass, temperature, boltzmann) / free


def error_growth(axes, density, diameter):
    """2 λ / σ: the factor a small error grows by at each collision (Krylov's estimate)."""
    return 2.0 * mean_free_path(axes, density, diameter) / diameter


def horizon(axes, density, diameter, start_error):
    """ln(σ / δ₀) / ln(2λ/σ): collisions per disc until an error δ₀ reaches a diameter."""
    return math.log(diameter / start_error) / math.log(error_growth(axes, density, diameter))


def wall_rate(axes, density, size, mass, temperature, boltzmann):
    """Kicks a second on a wall of length (area) `size`: n ⟨v_n⁺⟩ size, with ⟨v_n⁺⟩ =
    √(kT / 2πm) the flux of a Maxwellian across a line or a plane."""
    return density * size * math.sqrt(boltzmann * temperature / (2.0 * math.pi * mass))


def pressure_scatter(rate, window):
    """The relative standard deviation of a pressure read over `window` seconds from
    independent kicks arriving at `rate`: √(4 / (π R τ)), in any number of axes, since a
    kick is 2 m v_n and the flux-weighted v_n has ⟨v_n²⟩ / ⟨v_n⟩² = 4/π."""
    return math.sqrt(4.0 / (math.pi * rate * window))
