"""Transport in a dilute gas: momentum (viscosity), energy (heat conduction) and the molecules
themselves (diffusion), each carried a free path by molecules that move at the mean speed.

The elementary argument (Maxwell 1860, Clausius). Molecules crossing a plane carry the
property they had at their last collision, about a free path λ away, where it differed by
λ times its gradient. The flux is then a third of n ⟨v⟩ λ times the gradient: for momentum
η ≈ ⅓ n m ⟨v⟩ λ, for energy κ ≈ ⅓ n c_v ⟨v⟩ λ, and for the molecules D ≈ ⅓ ⟨v⟩ λ. Since
λ = 1 / (√2 n s) falls as the density rises, n λ is fixed: η and κ do not depend on the
density, or on the pressure at a given temperature (A12.91), which Maxwell measured in 1865.
D falls as 1/n.

The first Chapman–Enskog approximation for hard bodies of diameter σ in d axes (d = 2, 3),
the elementary argument made exact to a few percent:

    η = (d + 2)/8 · Γ(d/2)/π^((d-1)/2) · √(m k T) / σ^(d-1),
    κ = d (d + 2)² / (16 (d - 1)) · Γ(d/2)/π^((d-1)/2) · k √(k T / m) / σ^(d-1),
    D = d Γ(d/2) / (4 π^((d-1)/2)) · √(k T / m) / (n σ^(d-1)).

In space these are Chapman and Cowling's η = 5/(16 σ²) √(m k T / π), κ = 75 k/(64 σ²)
√(k T / π m), D = 3/(8 n σ²) √(k T / π m); in a plane Gass's η = 1/(2σ) √(m k T / π) and
κ = (2k/σ) √(k T / π m). Their Prandtl number c_p η / (m κ) is (d - 1)/d: 2/3 in space.
Higher approximations raise η by 1.6 percent and κ by 2.5 percent in space; the first
approximation's model error is held at FIRST_APPROXIMATION, and a gas packed to a share φ
adds Enskog's correction, held below DENSE_SHARE φ (A12.91). Plain numbers in SI units.

Derivation: docs/notes/tier_notes/tier12.md, "Transport: what molecules carry".
"""

TIER = (12, "")  # the tier that introduced this module

import math

FIRST_APPROXIMATION = 0.03  # A12.91: the first approximation within 3 percent of the exact
DENSE_SHARE = 6.0  # A12.91: Enskog's correction at packing φ below 6 φ, relative
MOST_PACKING = 0.02  # A12.91: dilute: the packing at most this, Enskog's term below 12 percent


def _geometry(axes):
    if axes not in (2, 3):  # A12.91: a gas in a plane or in space
        raise ValueError(f"transport in two or three axes, not {axes!r}")
    return math.gamma(0.5 * axes) / math.pi ** (0.5 * (axes - 1))


def _checked(temperature, mass, diameter):
    if temperature <= 0.0 or mass <= 0.0 or diameter <= 0.0:  # A12.91: a hot gas of bodies
        raise ValueError(f"a temperature, mass and diameter above zero, not "
                         f"{temperature}, {mass}, {diameter}")  # fmt: skip


def viscosity(axes, mass, temperature, diameter, boltzmann):
    """η, Chapman and Enskog's first approximation for hard bodies (A12.91): N s/m in a
    plane, Pa s in space. The density enters nowhere."""
    _checked(temperature, mass, diameter)
    shape = (axes + 2) / 8.0 * _geometry(axes)
    return shape * math.sqrt(mass * boltzmann * temperature) / diameter ** (axes - 1)


def conductivity(axes, mass, temperature, diameter, boltzmann):
    """κ, Chapman and Enskog's first approximation for hard bodies (A12.91): W/K in a plane,
    W/(m K) in space. The density enters nowhere."""
    _checked(temperature, mass, diameter)
    shape = axes * (axes + 2) ** 2 / (16.0 * (axes - 1)) * _geometry(axes)
    return shape * boltzmann * math.sqrt(boltzmann * temperature / mass) / diameter ** (axes - 1)


def self_diffusion(axes, density, mass, temperature, diameter, boltzmann):
    """D, Chapman and Enskog's first approximation for a tracer among its own kind (A12.91):
    m²/s, falling as 1/n."""
    _checked(temperature, mass, diameter)
    if density <= 0.0:  # A12.91: a gas has molecules
        raise ValueError(f"a density above zero, not {density}")
    shape = axes * _geometry(axes) / 4.0
    return shape * math.sqrt(boltzmann * temperature / mass) / (density * diameter ** (axes - 1))


def model_error(packing):
    """The relative model error of the first approximation at packing φ: FIRST_APPROXIMATION
    plus Enskog's DENSE_SHARE φ; refused above MOST_PACKING (A12.91)."""
    if not 0.0 <= packing <= MOST_PACKING:  # A12.91: the dilute gas the theory is for
        raise ValueError(f"a packing within 0 and {MOST_PACKING}, not {packing}")
    return FIRST_APPROXIMATION + DENSE_SHARE * packing


def elementary_viscosity(axes, density, mass, temperature, diameter, boltzmann):
    """⅓ n m ⟨v⟩ λ in space (½ in a plane, one axis of two): the free-path estimate, whose
    n λ = 1/(√2 s) cancels the density."""
    if axes == 2:
        mean = math.sqrt(math.pi * boltzmann * temperature / (2.0 * mass))
        free = 1.0 / (math.sqrt(2.0) * density * 2.0 * diameter)
        return 0.5 * density * mass * mean * free
    mean = math.sqrt(8.0 * boltzmann * temperature / (math.pi * mass))
    free = 1.0 / (math.sqrt(2.0) * density * math.pi * diameter**2)
    return density * mass * mean * free / 3.0


def line_fit(xs, ys, errors):
    """The weighted least-squares line y = a + b x through points with standard errors:
    (a, b, the standard error of b). The slope's error is 1/√(Σ w (x - x̄)²), w = 1/σ²."""
    if len(xs) < 3:  # A12.92: a gradient needs three slabs at least, one degree of freedom
        raise ValueError(f"a gradient from three slabs or more, not {len(xs)}")
    weights = [1.0 / (e * e) for e in errors]
    total = math.fsum(weights)
    centre = math.fsum(w * x for w, x in zip(weights, xs)) / total
    mean = math.fsum(w * y for w, y in zip(weights, ys)) / total
    spread = math.fsum(w * (x - centre) ** 2 for w, x in zip(weights, xs))
    slope = math.fsum(w * (x - centre) * (y - mean) for w, x, y in zip(weights, xs, ys)) / spread
    return mean - slope * centre, slope, 1.0 / math.sqrt(spread)
