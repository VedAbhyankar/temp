"""Brownian motion: a grain in a liquid at rest, kicked by its molecules, and the count of
atoms that its wandering gives.

The general law is Newton's second law for the grain, m dv/dt = -ζ v + F(t): the liquid's
pull on a moving sphere, -ζ v with ζ = 6π η a (A12.85), and the rest of the molecules'
kicks, a force F(t) whose mean is zero and whose memory lasts a molecular time. Equipartition
gives the grain ½ k T of kinetic energy an axis; balance of the drift and the spreading in a
field gives Einstein's relation D = k T / ζ (A12.86). Solved (Ornstein, 1917), the mean square
of the displacement along an axis is

    ⟨x²⟩ = 2 D [t - τ (1 - e^(-t/τ))],  τ = m / ζ,

which tends to 2 D t once t is many times τ, its relative departure at most τ / t. For
Perrin's grains τ is near 10⁻⁷ s and t is 30 s: the walk of independent Gaussian steps of
spread √(2 D t) an axis is the law's limit, within a part in 10⁸ (A12.87). The liquid's own
memory, its slow backflow, departs by at most 2 √(τ_f / (π t)), τ_f = ρ_f a² / η, a part in
10⁴ at Perrin's scale (A12.87).

The engine draws nothing at random: each step takes uniform numbers in (0, 1] from the
simulation's seeded generator and turns them into Gaussian ones by Box and Muller's
transformation (A12.18). Plain numbers in SI units, except the walk's places, Vectors.

Derivation: docs/notes/tier_notes/tier12.md, "The random walk that counted molecules".
"""

TIER = (12, "")  # the tier that introduced this module

import math

from mathematics.core.quantity import DIMENSIONLESS, Quantity
from mathematics.geometry.vector import Vector
from physics.thermodynamics import distributions

MOST_REYNOLDS = 0.01  # A12.85: the grain's Reynolds number at most this, the drag linear in v


def drag_coefficient(viscosity, radius):
    """ζ = 6π η a: the drag of a liquid of viscosity η on a sphere of radius a moving slowly
    through it, far from every wall (A12.85)."""
    if viscosity <= 0.0 or radius <= 0.0:  # A12.85
        raise ValueError(f"a viscosity and a radius above zero, not {viscosity}, {radius}")
    return 6.0 * math.pi * viscosity * radius


def reynolds_number(liquid_density, speed, radius, viscosity):
    """ρ_f v a / η, which A12.85 holds below MOST_REYNOLDS for the drag to be ζ v."""
    return liquid_density * speed * radius / viscosity


def diffusion_constant(temperature, drag, boltzmann):
    """D = k T / ζ: Einstein's relation (A12.86)."""
    if temperature <= 0.0 or drag <= 0.0:  # A12.86
        raise ValueError(f"a temperature and a drag above zero, not {temperature}, {drag}")
    return boltzmann * temperature / drag


def velocity_memory(mass, drag):
    """τ = m / ζ: the time over which the grain forgets its velocity (A12.87)."""
    if mass <= 0.0 or drag <= 0.0:  # A12.87: a grain of mass, dragged
        raise ValueError(f"a mass and a drag above zero, not {mass}, {drag}")
    return mass / drag


def liquid_memory(liquid_density, radius, viscosity):
    """τ_f = ρ_f a² / η: the time the liquid's backflow round the grain takes to spread
    (A12.87)."""
    return liquid_density * radius * radius / viscosity


def mean_square(axes, diffusion, time, memory=0.0):
    """⟨r²⟩ = 2 d D [t - τ (1 - e^(-t/τ))] in d axes, Ornstein's solution; τ = 0 gives the
    walk's 2 d D t."""
    if memory == 0.0:
        return 2.0 * axes * diffusion * time
    return 2.0 * axes * diffusion * (time - memory * -math.expm1(-time / memory))


def walk_departure(time, memory, backflow=0.0):
    """The walk's model error over an interval `time`, relative to 2 d D t: τ / t from the
    grain's inertia, and 2 √(τ_f / (π t)) from the liquid's memory (A12.87)."""
    return memory / time + 2.0 * math.sqrt(backflow / (math.pi * time))


def check_walk(time, memory, backflow=0.0, most=1e-3):
    """Refuse an interval too short for the walk: its departure from 2 d D t above `most`
    (A12.87)."""
    departure = walk_departure(time, memory, backflow)
    if departure > most:  # A12.87: the walk is the law's limit only for t many times τ
        raise ValueError(
            f"an interval of {time:g} s departs from the walk by {departure:.2g}, above "
            f"{most:g}: the grain's or the liquid's memory is too long for it (A12.87)"
        )
    return departure


def normal_pair(first, second):
    """Two independent standard Gaussian numbers from two uniform ones in (0, 1], by Box and
    Muller's transformation (A12.18): √(-2 ln u₁) (cos 2π u₂, sin 2π u₂)."""
    if not (0.0 < first <= 1.0 and 0.0 <= second <= 1.0):  # A12.18
        raise ValueError(f"uniform numbers in (0, 1], not {first}, {second}")
    size = math.sqrt(-2.0 * math.log(first))
    turn = 2.0 * math.pi * second
    return size * math.cos(turn), size * math.sin(turn)


def standard_normals(axes, uniforms):
    """`axes` standard Gaussian numbers from the stream `uniforms` (A12.18)."""
    out = []
    while len(out) < axes:
        out.extend(normal_pair(1.0 - next(uniforms), next(uniforms)))
    return out[:axes]


def step(axes, spread, uniforms):
    """One interval's displacement: `spread` times a vector of standard Gaussian numbers,
    spread = √(2 D t) a Quantity of length (A12.87)."""
    unit = Vector(*(Quantity(z, DIMENSIONLESS) for z in standard_normals(axes, uniforms)))
    return spread * unit


def share_within(axes, radius, spread):
    """The share of displacements shorter than `radius` in `axes` axes, each axis Gaussian
    of standard deviation `spread`: P(d/2, R² / 2σ²); 1 - e^(-R²/ρ²) in a plane, ρ² = ⟨r²⟩."""
    if radius == math.inf:
        return 1.0
    return distributions.lower_gamma(0.5 * axes, radius * radius / (2.0 * spread * spread))


def ring_shares(axes, edges, spread):
    """The share of displacements whose length lies in each ring [edges[i], edges[i + 1]);
    the last edge may be infinite."""
    values = [share_within(axes, e, spread) for e in edges]
    return [high - low for low, high in zip(values, values[1:])]


def merged(observed, expected, least=5.0):
    """Neighbouring bins joined from the top until each expects at least `least`, as the
    chi-squared test asks (A12.8). Returns the two lists, joined alike."""
    observed, expected = list(observed), list(expected)
    while len(expected) > 1 and expected[-1] < least:
        last_expected, last_observed = expected.pop(), observed.pop()
        expected[-1] += last_expected
        observed[-1] += last_observed
    k = 0
    while k < len(expected) - 1:
        if expected[k] < least:
            expected[k + 1] += expected[k]
            observed[k + 1] += observed[k]
            del expected[k], observed[k]
        else:
            k += 1
    return observed, expected


def shape_test(observed, expected, fitted=0):
    """Pearson's chi-squared of counts against a law, after joining sparse bins (A12.8).

    Returns (chi-squared, degrees, tail): degrees = bins - 1 - fitted, the tail
    1 - P(degrees/2, χ²/2), for any whole number of degrees."""
    observed, expected = merged(observed, expected)
    degrees = len(observed) - 1 - fitted
    if degrees < 1:  # A12.8: a test needs a degree of freedom left
        raise ValueError(f"{len(observed)} bins leave no degree of freedom after {fitted}")
    found = math.fsum((o - e) ** 2 / e for o, e in zip(observed, expected))
    return found, degrees, 1.0 - distributions.lower_gamma(0.5 * degrees, 0.5 * found)


def moment(axes, power):
    """⟨r^k⟩ / (2σ²)^(k/2) for a d-axis Gaussian: Γ((d + k)/2) / Γ(d/2)."""
    return math.exp(math.lgamma(0.5 * (axes + power)) - math.lgamma(0.5 * axes))


def mean_to_root_mean_square(axes):
    """⟨r⟩ / √⟨r²⟩ for a d-axis Gaussian: √(π)/2 = 0.8862 in a plane, √(2/π) = 0.7979 on a
    line, √(8/3π) = 0.9213 in space."""
    return moment(axes, 1) / math.sqrt(moment(axes, 2))


def ratio_error(axes, count):
    """The standard error of ⟨r⟩ / √⟨r²⟩ read from `count` independent displacements, to
    first order in 1/n (the delta method):

        var ln R = [var r / ⟨r⟩² + ¼ var r² / ⟨r²⟩² - cov(r, r²) / (⟨r⟩ ⟨r²⟩)] / n
    """
    m1, m2, m3, m4 = (moment(axes, k) for k in (1, 2, 3, 4))
    spread = (m2 - m1 * m1) / (m1 * m1) + 0.25 * (m4 - m2 * m2) / (m2 * m2)
    spread -= (m3 - m1 * m2) / (m1 * m2)
    return mean_to_root_mean_square(axes) * math.sqrt(spread / count)


def avogadro(gas_constant, temperature, viscosity, radius, time, axis_mean_square):
    """N_A = R T t / (3π η a ⟨x²⟩): Einstein's relation solved for the count of atoms, ⟨x²⟩
    the mean square of the displacement along one axis in the time t (A12.86)."""
    if axis_mean_square <= 0.0:  # A12.86: a grain that moved
        raise ValueError(f"a mean square above zero, not {axis_mean_square}")
    return (
        gas_constant * temperature * time / (3.0 * math.pi * viscosity * radius * axis_mean_square)
    )


def scale_height(temperature, buoyant_mass, gravity, boltzmann):
    """k T / (m' g): the height over which the grains' count falls by e at equilibrium, m' the
    grain's mass less the liquid it displaces (A12.88)."""
    if temperature <= 0.0 or buoyant_mass <= 0.0 or gravity <= 0.0:  # A12.88: grains that sink
        raise ValueError(f"a temperature, a buoyant mass and a pull above zero, not "
                         f"{temperature}, {buoyant_mass}, {gravity}")  # fmt: skip
    return boltzmann * temperature / (buoyant_mass * gravity)
