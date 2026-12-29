"""Air drag that grows with the square of the speed: Tier 9 re-opened (A9.27).

A body moving at velocity v through still air of density rho feels

    F = -(1/2) rho C_d A |v| v = -kappa |v| v,    kappa = (1/2) rho C_d A,

a scalar, -kappa |v|, times the velocity vector: along the velocity, against it, of size
kappa v^2. A is the cross-section the body shows the flow and C_d its drag coefficient, a
pure number that depends on the body's shape and on the Reynolds number Re = rho |v| L / mu,
L the body's length across the flow (a sphere's diameter) and mu the air's viscosity. For a
smooth sphere C_d stays near 0.4 to 0.5 between Re ~ 10^3 and ~ 2 x 10^5 (the Newton regime);
below it the viscous term 24/Re of Stokes's law grows, and above it the boundary layer turns
turbulent and C_d falls by a factor of about four (the drag crisis). Inside that span the law
is quadratic with C_d held fixed; outside it the run flags the span and keeps running.

Falling from rest under a constant downward pull W (its weight, less the air's lift where the
scene names it) with inertial mass m, Newton's second law along the fall is

    m dv/dt = W - kappa v^2.

The right side vanishes at the terminal speed v_t = sqrt(W / kappa); for a weight m g and no
lift, v_t = sqrt(2 m g / (rho C_d A)). With a_0 = W / m and s = a_0 t / v_t, separating
variables, dv / (v_t^2 - v^2) = (a_0 / v_t^2) dt, gives artanh(v / v_t) = s, and so

    v(t) = v_t tanh(s),    x(t) = (v_t^2 / a_0) ln cosh(s),

x the distance fallen (the integral of tanh is ln cosh). The time to fall a height h inverts
the second: t = (v_t / a_0) arccosh(exp(a_0 h / v_t^2)), and a_0 h / v_t^2 = kappa h / m. For s >> 1, ln cosh(s) = s - ln 2 +
O(e^(-2 s)), so x = v_t t - (v_t^2 / a_0) ln 2: Newton's "subduct 1,3863 F" (Principia II,
Prop. 40, Exp. 13), F = v_t^2 / (2 a_0) and 2 ln 2 = 1.3863.

Derivation: docs/notes/tier_notes/tier9.md, "Drag that grows as the square of the speed".
"""

TIER = (9, "")  # the tier that introduced this module

from mathematics.core.quantity import DIMENSIONLESS, METRE, Quantity, between, require, sqrt
from mathematics.core.units_dynamics import KILOGRAM, NEWTON
from mathematics.special import functions
from mathematics.core.units_oscillation import AREA, DENSITY, VISCOSITY

# A9.27: a smooth sphere's C_d is near constant between these Reynolds numbers. Below 10^3
# Stokes's 24/Re is above a tenth of C_d; at 2 x 10^5 the drag crisis is near (it begins
# near 3 x 10^5 for a smooth sphere). Morrison's correlation, which the scene's sphere presets
# read, varies from 0.39 to 0.48 over this span (simulation/presets/bounce_drag.py).
SPHERE_REGIME = (1.0e3, 2.0e5)


class AirDrag:
    """Quadratic drag on one body (A9.27): its drag coefficient C_d, cross-section A, length
    across the flow L, and the still air's density rho and viscosity mu. C_d and rho are at
    least zero; A, L and mu surely above zero. `regime` is the (lowest, highest) Reynolds
    number between which C_d is taken as constant; the sphere's by default."""

    __slots__ = ("drag_coefficient", "area", "length", "density", "viscosity", "regime")

    def __init__(self, drag_coefficient, area, length, density, viscosity, regime=SPHERE_REGIME):
        require(drag_coefficient, DIMENSIONLESS, "a drag coefficient")
        require(area, AREA, "a cross-section")
        require(length, METRE, "a length across the flow")
        require(density, DENSITY, "an air density")
        require(viscosity, VISCOSITY, "an air viscosity")
        if drag_coefficient.lower < 0.0:  # A9.27: drag takes energy away and gives none
            raise ValueError(f"a drag coefficient is at least zero, not {drag_coefficient} (A9.27)")
        if density.lower < 0.0:  # A9.27: a density is never negative
            raise ValueError(f"an air density is at least zero, not {density} (A9.27)")
        for value, role in ((area, "a cross-section"), (length, "a length"),
                            (viscosity, "a viscosity")):  # fmt: skip
            if value.lower <= 0.0:  # A9.27: Re = rho v L / mu needs L and mu above zero
                raise ValueError(f"{role} is surely above zero, not {value} (A9.27)")
        low, high = regime
        if not 0.0 <= low < high:  # A9.27: a regime is a span of Reynolds numbers
            raise ValueError(f"a regime is a span of Reynolds numbers, not {regime} (A9.27)")
        self.drag_coefficient, self.area, self.length = drag_coefficient, area, length
        self.density, self.viscosity, self.regime = density, viscosity, (low, high)

    def coefficient(self):
        """kappa = (1/2) rho C_d A, in kg/m: the force per square of speed (A9.27)."""
        return 0.5 * self.density * self.drag_coefficient * self.area

    def force(self, velocity):
        """F = -kappa |v| v: a scalar times the velocity, against it (A9.27)."""
        return velocity * (-(self.coefficient() * velocity.magnitude()))

    def power(self, velocity):
        """The rate at which the drag turns the motion's energy to heat, kappa |v|^3 (A9.27)."""
        speed = velocity.magnitude()
        return self.coefficient() * speed * speed * speed

    def reynolds(self, speed):
        """Re = rho |v| L / mu, a pure number (A9.27)."""
        return self.density * speed * self.length / self.viscosity

    def inside(self, speed):
        """Whether the Reynolds number at this speed lies surely inside the regime (A9.27)."""
        re = self.reynolds(speed)
        low, high = self.regime
        return low <= re.lower and re.upper <= high  # A9.27: C_d held constant only here

    def terminal_speed(self, weight):
        """v_t = sqrt(W / kappa) for a steady downward pull W; None without drag (A9.27)."""
        require(weight, NEWTON, "a weight")
        kappa = self.coefficient()
        if kappa.upper <= 0.0:  # A9.27: no drag, no terminal speed
            return None
        return sqrt(weight / kappa)

    def fall_from_rest(self, mass, weight, time):
        """(speed, distance) after falling from rest for `time` under the steady pull W with
        inertial mass m: v_t tanh(s) and (v_t^2 / a_0) ln cosh(s), s = a_0 t / v_t (A9.27)."""
        require(mass, KILOGRAM, "a mass")
        terminal = self.terminal_speed(weight)
        start = weight / mass
        if terminal is None:  # free fall: a_0 t and a_0 t^2 / 2
            return start * time, 0.5 * start * time * time
        s = start * time / terminal
        fade = functions.exp(-2.0 * s)  # e^(-2 s), at most 1
        speed = terminal * (1.0 - fade) / (1.0 + fade)  # tanh s
        log_cosh = s + functions.log(0.5 * (1.0 + fade))  # ln cosh s = s + ln((1 + e^-2s)/2)
        return speed, terminal * terminal / start * log_cosh

    def time_to_fall(self, mass, weight, height):
        """The time to fall `height` from rest: (v_t / a_0) arccosh(e^u), u = a_0 h / v_t^2 =
        kappa h / m, with arccosh(e^u) = u + ln(1 + sqrt(1 - e^(-2 u))) (A9.27).

        The range. The time grows with kappa, with m and with h, and shrinks with W: in
        m dv/dt = W - kappa v^2 a larger kappa or a smaller W lowers dv/dt at every speed, so
        the speed stays below the other's at every moment (a comparison of the two equations:
        where the speeds meet, the one with the lower rate cannot pass), and a larger m
        divides the same rate by more; a slower body takes longer over the same height, and
        any body longer over a greater one. So the time over every value the inputs allow
        lies between its values at the two corners, each worked from the corner's numbers
        with their rounding alone."""
        require(mass, KILOGRAM, "a mass")
        require(weight, NEWTON, "a weight")
        require(height, METRE, "a height")
        kappa = self.coefficient()
        if kappa.upper <= 0.0:  # A9.27: no drag, the free fall's sqrt(2 h m / W)
            return sqrt(2.0 * height * mass / weight)
        if kappa.lower <= 0.0:  # A9.27: a range from no drag up is wider than its corners say
            raise ValueError(f"kappa = {kappa} may be zero: the fall's time has no one law")
        fast = _time_at(_low(kappa), _high(weight), _low(mass), _low(height))
        slow = _time_at(_high(kappa), _low(weight), _high(mass), _high(height))
        return between(fast, slow)


def _low(q):
    return Quantity(q.lower, q.dimension)


def _high(q):
    return Quantity(q.upper, q.dimension)


def _time_at(kappa, weight, mass, height):
    """(m / sqrt(W kappa)) (u + ln(1 + sqrt(1 - e^(-2 u)))), u = kappa h / m, at one point."""
    u = kappa * height / mass
    rest = 1.0 - functions.exp(-2.0 * u)
    return mass / sqrt(weight * kappa) * (u + functions.log(1.0 + sqrt(rest)))


def regime_reason(drag, speed):
    """Why a speed lies outside the regime, with its Reynolds number (A9.27)."""
    re = drag.reynolds(speed)
    low, high = drag.regime
    side = "below" if re.value < low else "above"
    return (f"Re = {re.value:.3g} is {side} the span {low:.0e} to {high:.0e} in which C_d is "
            "held constant (A9.27)")  # fmt: skip
