"""Equations of state: the ideal gas, and hard discs and spheres that take room.

Z = P V / (N k T). The ideal gas has Z = 1. Hard discs have Z = 1 + 2η + O(η²), and
Henderson's (1 + η²/8) / (1 - η)² beyond; hard spheres Z = 1 + 4η + O(η²), and Carnahan and
Starling's (1 + η + η² - η³) / (1 - η)³. Each closed form past the second virial term is an
estimate with its own model error (A12.19). Plain numbers.

Derivation: docs/tier_notes/tier12.md, "The gas laws as limits".
"""

import math

from engine.tier0_kinematics_scalar.portable import compensated_sum


def packing_fraction(count, radius, size, axes):
    """η, the share of the box the discs (or spheres) cover: N π r² / A, N (4/3) π r³ / V."""
    one = math.pi * radius**2 if axes == 2 else 4.0 / 3.0 * math.pi * radius**3
    return count * one / size


def ideal_pressure(count, temperature, size, boltzmann):
    """P = N k T / V: in a plane a force per length, in space per area."""
    return count * boltzmann * temperature / size


def hard_disc_z(eta):
    """Henderson's compressibility factor for hard discs, (1 + η²/8) / (1 - η)² (A12.19)."""
    return (1.0 + eta * eta / 8.0) / (1.0 - eta) ** 2


def hard_sphere_z(eta):
    """Carnahan and Starling's for hard spheres, (1 + η + η² - η³) / (1 - η)³ (A12.19)."""
    return (1.0 + eta + eta * eta - eta**3) / (1.0 - eta) ** 3


def z_of(axes, eta):
    """The compressibility factor of hard discs (two axes) or hard spheres (three)."""
    if axes == 2:
        return hard_disc_z(eta)
    if axes == 3:
        return hard_sphere_z(eta)
    raise ValueError(f"Z is given for two or three axes, not {axes}")


def second_virial_z(axes, eta):
    """The first correction alone: 1 + 2η in a plane, 1 + 4η in space."""
    return 1.0 + (2.0 if axes == 2 else 4.0) * eta


def contact_value(axes, eta):
    """g(σ), how much more often discs meet than in a gas of points: (Z - 1) / (2η) in a
    plane, (Z - 1) / (4η) in space."""
    return (z_of(axes, eta) - 1.0) / ((2.0 if axes == 2 else 4.0) * eta)


def sound_speed(axes, eta, temperature, mass, boltzmann):
    """The adiabatic speed of sound in hard discs or spheres at packing fraction η.

        c² = (k T / m) [d(η Z)/dη + 2 Z² / d]

    with d the number of axes; for Z = 1 it is (1 + 2/d) k T / m: √(2kT/m) in a plane,
    √(5kT/3m) in space. The slope is a central difference of step 10⁻⁶, its error near
    10⁻¹²."""
    step = 1e-6
    z = z_of(axes, eta)
    slope = ((eta + step) * z_of(axes, eta + step) - (eta - step) * z_of(axes, eta - step)) / (
        2.0 * step
    )
    return math.sqrt(boltzmann * temperature / mass * (slope + 2.0 * z * z / axes))


# A hard wall holds extra discs against it (A12.35). At second order in the density a centre
# at height z above the plane its centres reach has, on the wall's side, a cap of its
# excluded disc (radius σ) where no other centre can stand; the density there rises to
# ρ (1 + ρ A_out(z)), and the excess per length of wall is
#     Γ = ρ² ∫₀^σ A_out(z) dz = c_d ρ² σ^(d+1),  c_2 = 2/3 (a plane), c_3 = π/4 (space),
# the first moment of a half-disc or a half-ball. Docs: tier12.md, "Discs crowd the walls".
EXCESS_MOMENT = {2: 2.0 / 3.0, 3: math.pi / 4.0}


def wall_excess_share(axes, eta, diameter, sides):
    """s, the share of a gas's discs held against its walls beyond the middle's density, to
    first order (A12.35): N = ρ_b V + Γ S, so with S / V = Σ_k 2 / L'_k

        s = 1 - ρ_b V / N = c_d ρ σ^(d+1) Σ_k 2 / L'_k,

    with ρ = N / V and η = N v₁ / V on the box the centres reach (sides L'_k), corners left out
    (order (σ/L')²). An estimate: the runs in tier12.md find the share 1.0 times it at η 0.05
    and 0.2, and 0.6 to 0.8 times it at η 0.43 to 0.55, where higher orders weigh."""
    if axes not in EXCESS_MOMENT:  # A12.35: the excess is derived in a plane and in space
        raise ValueError(f"the wall excess is given for two or three axes, not {axes}")
    one = math.pi * diameter**2 / 4.0 if axes == 2 else math.pi * diameter**3 / 6.0
    density = eta / one
    return (
        EXCESS_MOMENT[axes]
        * density
        * diameter ** (axes + 1)
        * compensated_sum(2.0 / s for s in sides)
    )


def reach_z(axes, eta, diameter, sides):
    """The Z a gas reads with N / V on the box its centres reach, its walls' excess allowed
    for to first order (A12.35): the middle holds ρ (1 - s), at the packing η (1 - s), so
    P V / (N k T) = (1 - s) Z(η (1 - s))."""
    share = wall_excess_share(axes, eta, diameter, sides)
    return (1.0 - share) * z_of(axes, eta * (1.0 - share))


# The adiabat of hard bodies (A12.95). Their energy is all kinetic, E = (d/2) N k T, and the
# partition function splits into a part from the momenta, ∝ T^(dN/2), and a configuration
# integral that does not hold T, as the bodies' potential is 0 or ∞. So the entropy is
#     S = (d/2) N k ln T + k ln Q(V) + constant,
# and a compression with no heat, dE = -P dV with P = N k T Z / V, keeps it when
#     (d/2) d ln T = -Z d ln V = Z d ln η.
# For Z = 1, T V^(2/d) is constant: the adiabat of γ = (d + 2)/d. Beyond, integrated,
#     ln(T₁/T₀) = (2/d) [ln(η₁/η₀) + F(η₁) - F(η₀)],   F(η) = ∫₀^η (Z - 1)/η' dη'.
# Henderson's (Z - 1)/η = (2 - 7η/8)/(1 - η)² = (9/8)/(1 - η)² + (7/8)/(1 - η) gives
# F = 9/(8(1 - η)) - (7/8) ln(1 - η) - 9/8; Carnahan and Starling's F = (4η - 3η²)/(1 - η)².
# Docs: tier12.md, "A piston in the gas of discs".


def excess_integral(axes, eta):
    """F(η) = ∫₀^η (Z - 1)/η' dη', in closed form for Henderson's discs and Carnahan and
    Starling's spheres (A12.19, A12.95)."""
    if axes == 2:
        return 9.0 / (8.0 * (1.0 - eta)) - 7.0 / 8.0 * math.log(1.0 - eta) - 9.0 / 8.0
    if axes == 3:
        return (4.0 * eta - 3.0 * eta * eta) / (1.0 - eta) ** 2
    raise ValueError(f"F is given for two or three axes, not {axes}")


def adiabat_temperature(axes, temperature, eta0, eta1, ideal=False):
    """The temperature after a compression with no heat from packing η₀ to η₁, the gas with no
    walls (A12.95): T₁ = T₀ (η₁/η₀)^(2/d) exp((2/d)(F(η₁) - F(η₀))); ideal: Z = 1, F = 0."""
    gain = 0.0 if ideal else excess_integral(axes, eta1) - excess_integral(axes, eta0)
    return temperature * math.exp(2.0 / axes * (math.log(eta1 / eta0) + gain))


def adiabat_in_box(axes, temperature, count, diameter, sides, axis, length, steps=2000):
    """The adiabat of a gas in a box whose side `axis` moves from sides[axis] to `length`,
    every side a reach of the centres (A12.33), the walls' excess allowed for to first order
    (A12.35, A12.95): ln(T₁/T₀) = -(2/d) ∫ (1 - s) Z(η (1 - s)) d ln V, by Simpson's rule in
    ln V over `steps` (even) intervals. Returns (T₁ with the walls' excess, T₁ without it):
    the walls' share is an estimate, and the gap between the two is the range it carries."""
    one = math.pi * diameter**2 / 4.0 if axes == 2 else math.pi * diameter**3 / 6.0
    start, total = math.log(sides[axis]), math.log(length)
    width = (total - start) / steps

    def integrand(log_length, walls):
        box = list(sides)
        box[axis] = math.exp(log_length)
        eta = count * one / math.prod(box)
        return reach_z(axes, eta, diameter, box) if walls else z_of(axes, eta)

    found = []
    for walls in (True, False):
        weights = [1 if j in (0, steps) else (4 if j % 2 else 2) for j in range(steps + 1)]
        integral = width / 3.0 * math.fsum(
            w * integrand(start + j * width, walls) for j, w in enumerate(weights)
        )  # fmt: skip
        found.append(temperature * math.exp(-2.0 / axes * integral))
    return found[0], found[1]


def hard_body_entropy_change(axes, count, t_found, t_adiabat):
    """ΔS/k produced by a compression that ends at t_found where the adiabat to the same volume
    ends at t_adiabat: (d/2) N ln(T/T_ad), as S = (d/2) N k ln T + k ln Q(V) (A12.95)."""
    return 0.5 * axes * count * math.log(t_found / t_adiabat)


def shock_speed(axes, eta, temperature, mass, boltzmann, piston_speed):
    """The speed of the front a piston drives at `piston_speed` into the gas at rest, to first
    order in it (A12.96): s = c + β u / 2, the mean of the characteristic speeds ahead, c, and
    behind, u + c + (β - 1) u, with β = 1 + (ρ/c)(∂c/∂ρ) along the adiabat, here a central
    difference of step 10⁻⁴ in ln ρ. For Z = 1, β = (γ + 1)/2: 3/2 in a plane, 4/3 in space."""
    step = 1e-4
    c = sound_speed(axes, eta, temperature, mass, boltzmann)
    speeds = []
    for sign in (1.0, -1.0):
        packed = eta * math.exp(sign * step)
        warmed = adiabat_temperature(axes, temperature, eta, packed)
        speeds.append(sound_speed(axes, packed, warmed, mass, boltzmann))
    beta = 1.0 + (speeds[0] - speeds[1]) / (2.0 * step * c)
    return c + 0.5 * beta * piston_speed, beta


def piston_front(axes, eta, temperature, mass, boltzmann, piston_speed, isothermal=False):
    """The speed s of the steady front a piston at speed u drives into hard bodies at rest, from
    the Rankine and Hugoniot conditions, exact for a steady front (A12.96). Across it, with
    ρ = n m and e = (d/2) k T / m the energy per mass (all kinetic, A12.95):

        mass:      ρ₀ s = ρ₁ (s - u), so η₁ = η₀ s / (s - u);
        momentum:  P₁ = P₀ + ρ₀ s u;
        energy:    e₁ - e₀ = ½ (P₀ + P₁)(1/ρ₀ - 1/ρ₁);
        state:     P₁ = n₁ k T₁ Z(η₁).

    isothermal: the energy condition replaced by T₁ = T₀, Newton's air, heat crossing at once.
    The root of the state's residual in s is bracketed by [c, c + 4u] (c the adiabatic or
    isothermal speed, the front's u → 0 limit) and bisected to a share 10⁻¹³ of s. Returns
    (s, η₁, T₁)."""
    k_t = boltzmann * temperature
    n0 = eta / (math.pi / 4.0 if axes == 2 else math.pi / 6.0)  # n σ^d; σ cancels below
    p0 = n0 * k_t * z_of(axes, eta)  # P σ^d

    def residual(s):
        eta1 = eta * s / (s - piston_speed)
        p1 = p0 + n0 * mass * s * piston_speed
        n1 = n0 * s / (s - piston_speed)
        if isothermal:
            t1 = temperature
        else:  # (d/2) k (T₁ - T₀) = ½ (P₀ + P₁)(1/n₀ - 1/n₁), per body
            t1 = temperature + (p0 + p1) * (1.0 / n0 - 1.0 / n1) / (axes * boltzmann)
        return p1 - n1 * boltzmann * t1 * z_of(axes, eta1), eta1, t1

    if isothermal:
        step = 1e-6
        slope = ((eta + step) * z_of(axes, eta + step) - (eta - step) * z_of(axes, eta - step))
        low = math.sqrt(k_t / mass * slope / (2.0 * step))
    else:
        low = sound_speed(axes, eta, temperature, mass, boltzmann)
    low = max(low, piston_speed) * (1.0 + 1e-12)
    high = low + 4.0 * piston_speed
    if residual(low)[0] >= 0.0 or residual(high)[0] <= 0.0:  # A12.96: a bracket, proven
        raise ValueError("the front's speed is not bracketed by [c, c + 4u] (A12.96)")
    while high - low > 1e-13 * high:
        middle = 0.5 * (low + high)
        if residual(middle)[0] < 0.0:
            low = middle
        else:
            high = middle
    s = 0.5 * (low + high)
    _, eta1, t1 = residual(s)
    return s, eta1, t1
