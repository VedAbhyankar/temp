"""Motional EMF: a conductor moving through B pushes its charges along it with q v x B.

    EMF = integral of (v x B) . dl over the conductor's moving material

The flux rule, EMF = -dPhi/dt, gives the same for a ring of fixed shape; for a sliding bar or a
spinning disc the circuit is ill defined and the material's integral is the law (A11.20). The
machines here have closed forms:

- a bar on rails: EMF = B l v, its current's push -B^2 l^2 v / R, so v relaxes to F tau / m
  with tau = m R / (B^2 l^2);
- Faraday's disc: EMF = (1/2) B omega a^2 between axle and rim;
- a ring spinning in B: EMF = B A omega sin(omega t), its current lagging by atan(omega L / R);
- the disc as a motor: its back EMF k omega, k = (1/2) B a^2, holds its spin at V / k;
- the Hall effect: carriers pushed across a strip until q E balances q v x B.

Derivation: docs/notes/tier_notes/tier11b.md, "Machines".
"""

TIER = (11, "b")  # the tier that introduced this module

from mathematics.core.quantity import METRE, METRE_PER_SECOND, Quantity, require, sqrt
from mathematics.core.units_dynamics import KILOGRAM, NEWTON
from physics.rotation.body import perpendicular
from mathematics.core.units_rotation import RADIAN_PER_SECOND
from mathematics.special.elementary import atan, exp
from physics.electromagnetism.charge.units import AMPERE, COULOMB, HENRY, OHM, TESLA, VOLT

KILOGRAM_METRE_SQUARED = KILOGRAM * METRE * METRE


def push_per_charge(velocity, field):
    """v x B, the magnetic push on each unit of charge carried at v (in a plane B is B_z)."""
    if velocity.axes == 2:  # v x (B_z z) = -B_z perp(v)
        return -field * perpendicular(velocity)
    return velocity.cross(field)


def motional_emf(start, end, velocity_at, field_at, pieces=16):
    """The EMF along a straight conductor from start to end, its material moving (A11.20).

        EMF = integral of (v x B) . dl,  by the midpoint rule on `pieces` pieces
    velocity_at, field_at: functions of the place. The range is widened by the gap between
    `pieces` and half as many: an estimate; for uniform v and B both sums are exact."""
    if pieces < 2 or pieces % 2:  # A11.20: the check at half the pieces needs an even count
        raise ValueError(f"the rule takes an even number of pieces, at least 2, not {pieces}")

    def total(n):
        piece = (end - start) * (1.0 / n)
        acc = None
        for k in range(n):
            middle = start + (k + 0.5) * piece
            term = push_per_charge(velocity_at(middle), field_at(middle)).dot(piece)
            acc = term if acc is None else acc + term
        return acc

    fine, coarse = total(pieces), total(pieces // 2)
    gap = fine - coarse
    return fine.widened_by(Quantity(abs(gap.value) + gap.radius, gap.dimension))


class BarOnRails:
    """A bar of mass m and length l sliding on rails across a uniform B, the circuit closed
    through a resistance R; a steady pull F along the rails, or none (A11.20, A11.27).

        m dv/dt = F - (B^2 l^2 / R) v:   v(t) = v_inf + (v0 - v_inf) e^(-t/tau)
        tau = m R / (B^2 l^2),  v_inf = F tau / m"""

    def __init__(self, mass, length, field, resistance, speed, pull=None):
        require(mass, KILOGRAM, "a mass")
        require(length, METRE, "a bar's length")
        require(field, TESLA, "a field")
        require(resistance, OHM, "a resistance")
        require(speed, METRE_PER_SECOND, "a speed")
        if resistance.lower <= 0.0:  # A11.22: a bar with no resistance has no time constant
            raise ValueError(f"the circuit's resistance is above zero, not {resistance!r}")
        self.mass, self.length, self.field, self.resistance = mass, length, field, resistance
        self.speed = speed
        self.pull = Quantity(0.0, NEWTON) if pull is None else pull

    @property
    def time_constant(self):
        bl = self.field * self.length
        return self.mass * self.resistance / (bl * bl)

    @property
    def terminal_speed(self):
        return self.pull * self.time_constant / self.mass

    def speed_at(self, t):
        fade = exp(-(t / self.time_constant))
        return self.terminal_speed + (self.speed - self.terminal_speed) * fade

    def distance_at(self, t):
        """x(t) = v_inf t + (v0 - v_inf) tau (1 - e^(-t/tau))."""
        tau = self.time_constant
        fade = exp(-(t / tau))
        return self.terminal_speed * t + (self.speed - self.terminal_speed) * tau * (1.0 - fade)

    def emf_at(self, t):
        """B l v, the bar's EMF (A11.20)."""
        return self.field * self.length * self.speed_at(t)

    def current_at(self, t):
        return self.emf_at(t) / self.resistance

    def heat_at(self, t):
        """The Joule heat made by t, the integral of R I^2 (A11.27); with no pull,
        (1/2) m v0^2 (1 - e^(-2t/tau))."""
        tau, gap, settled = (
            self.time_constant,
            self.speed - self.terminal_speed,
            self.terminal_speed,
        )
        fade = exp(-(t / tau))
        drag = self.mass / tau  # B^2 l^2 / R
        return drag * (
            settled * settled * t
            + 2.0 * settled * gap * tau * (1.0 - fade)
            + gap * gap * (0.5 * tau) * (1.0 - fade * fade)
        )

    def work_by_pull_at(self, t):
        return self.pull * self.distance_at(t)

    def kinetic_energy_at(self, t):
        v = self.speed_at(t)
        return 0.5 * self.mass * v * v


def faraday_disc_emf(field, angular_speed, radius):
    """(1/2) B omega a^2 between the axle and the rim of a disc spinning in an axial B."""
    require(field, TESLA, "a field")
    require(angular_speed, RADIAN_PER_SECOND, "an angular speed")
    return 0.5 * field * angular_speed * radius * radius


class SpinningRing:
    """A ring of area A, resistance R and self-inductance L spinning at omega about a diameter
    across a uniform B: Faraday's generator, in its steady state (A11.20, A11.22).

        EMF = B A omega sin(omega t),  I = (EMF_0 / |Z|) sin(omega t - phi)
        |Z| = sqrt(R^2 + (omega L)^2),  tan phi = omega L / R"""

    def __init__(self, area, resistance, inductance, field, angular_speed):
        require(resistance, OHM, "a resistance")
        require(inductance, HENRY, "an inductance")
        require(field, TESLA, "a field")
        self.area, self.resistance, self.inductance = area, resistance, inductance
        self.field, self.angular_speed = field, angular_speed

    @property
    def omega(self):
        """omega in rad/s, a radian being a plain number (A6.1)."""
        return self.angular_speed

    @property
    def emf_amplitude(self):
        return self.field * self.area * self.omega

    @property
    def reactance(self):
        return self.omega * self.inductance

    @property
    def impedance(self):
        return sqrt(self.resistance * self.resistance + self.reactance * self.reactance)

    @property
    def lag(self):
        """phi = atan(omega L / R), the current's lag behind the EMF, in radians as a number."""
        return atan(self.reactance / self.resistance)

    @property
    def current_amplitude(self):
        return self.emf_amplitude / self.impedance

    @property
    def mean_heat_rate(self):
        """(1/2) R I_0^2: the Joule heat per second, over whole turns (A11.27)."""
        return 0.5 * self.resistance * self.current_amplitude * self.current_amplitude

    @property
    def mean_torque(self):
        """The mean torque the field puts against the spin: (1/2) EMF_0 I_0 cos(phi) / omega.

        Its work per second equals the mean heat: the generator's energy account."""
        power = (
            0.5 * self.emf_amplitude * self.current_amplitude * (self.resistance / self.impedance)
        )
        return power / self.omega


class DiscMotor:
    """Faraday's disc fed by a source V through a resistance R: a motor whose back EMF
    k omega, k = (1/2) B a^2, opposes the source (A11.20, A11.21).

        J d(omega)/dt = k I,  I = (V - k omega) / R:
        omega(t) = (V / k)(1 - e^(-t/tau)),  tau = J R / k^2"""

    def __init__(self, field, radius, resistance, inertia, source):
        require(field, TESLA, "a field")
        require(resistance, OHM, "a resistance")
        require(inertia, KILOGRAM_METRE_SQUARED, "a moment of inertia")
        require(source, VOLT, "a source's EMF")
        self.k = 0.5 * field * radius * radius  # V s, the back EMF per unit of omega
        self.resistance, self.inertia, self.source = resistance, inertia, source

    @property
    def time_constant(self):
        return self.inertia * self.resistance / (self.k * self.k)

    @property
    def top_speed(self):
        """V / k in s^-1: the spin at which the back EMF matches the source."""
        return self.source / self.k

    def omega_at(self, t):
        return self.top_speed * (1.0 - exp(-(t / self.time_constant)))

    def back_emf_at(self, t):
        return self.k * self.omega_at(t)

    def current_at(self, t):
        return (self.source - self.back_emf_at(t)) / self.resistance

    def supplied_at(self, t):
        """The source's work by t, V times the charge it has driven: (V^2/R) tau (1 - e^(-t/tau))."""
        tau = self.time_constant
        return self.source * self.source / self.resistance * tau * (1.0 - exp(-(t / tau)))

    def kinetic_energy_at(self, t):
        omega = self.omega_at(t)
        return 0.5 * self.inertia * omega * omega

    def heat_at(self, t):
        """The Joule heat by t: what the source supplied less the spin's kinetic energy."""
        return self.supplied_at(t) - self.kinetic_energy_at(t)


def hall_voltage(current, field, carrier_density, carrier_charge, thickness):
    """The Hall voltage across a strip: V_H = I B / (n q t).

    Its sign follows the carriers' charge q: negative carriers give the opposite sign
    (A11.20, the carriers' v x B)."""
    require(current, AMPERE, "a current")
    require(field, TESLA, "a field")
    require(carrier_charge, COULOMB, "a carrier's charge")
    require(thickness, METRE, "a strip's thickness")
    return current * field / (carrier_density * carrier_charge * thickness)


def hall_drift_speed(current, carrier_density, carrier_charge, width, thickness):
    """v = I / (n q w t): the carriers' drift, whose v x B the Hall field balances."""
    return current / (carrier_density * carrier_charge * width * thickness)
