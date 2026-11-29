"""A gas of point molecules in a cylinder closed by a moving piston: an engine made of molecules.

The molecules move along the cylinder's axis between an end wall at x = 0 and a piston at
x = L(t), which moves at a steady speed u through each stretch. At the piston a molecule
rebounds as from a moving mirror, v' = 2u - v. At the end wall it rebounds, if the wall is
insulating, or leaves with a velocity drawn at the wall's temperature, if the wall is a heat
bath. Each rebound's change of energy is booked as work on the piston or heat from the bath,
so the first law holds rebound by rebound (A12.73).

Along the axis two equal point molecules that meet exchange velocities, so the gas is the
same with collisions as without, labels aside: in one axis this is the ideal gas (A12.74). A
molecule may also carry motion across the axis, in a cylinder of 2 or 3 axes; only the bath
changes it, so such a gas is a gas whose molecules never meet. Plain numbers in SI units.
Derivation: docs/notes/tier_notes/tier12.md, "An engine made of molecules".
"""

TIER = (12, "")  # the tier that introduced this module

import math

from physics.thermodynamics.walls import thermal_velocity

EPSILON = 2.0**-52


class PistonGas:
    """Molecules of one mass between the end wall and the piston.

    places, velocities: along the axis; across: each molecule's squared speed across the
    axis (zero in one axis); length: the piston's place. axes: 1, 2 or 3 (A12.74)."""

    def __init__(self, mass, places, velocities, length, axes=1, across=None):
        if axes not in (1, 2, 3):  # A12.74
            raise ValueError(f"a cylinder has 1, 2 or 3 axes, not {axes!r}")
        if not 0.0 < length or any(not 0.0 <= x <= length for x in places):  # A12.73
            raise ValueError("every molecule starts between the end wall and the piston")
        self.mass, self.axes, self.length = mass, axes, length
        self.x, self.v = list(places), list(velocities)
        self.across = [0.0] * len(self.x) if across is None else list(across)
        if axes == 1 and any(self.across):  # A12.74: one axis carries no motion across it
            raise ValueError("a gas in one axis has no motion across the axis")
        self.time = 0.0
        self.work = 0.0  # done by the gas on the piston, J
        self.heat = 0.0  # taken in from the bath, J
        self.rounding = 0.0  # the bound on the books' rounding, J (A12.73)
        self.rebounds = 0

    def energy(self):
        """The molecules' kinetic energy, along and across the axis."""
        return 0.5 * self.mass * math.fsum(v * v + a for v, a in zip(self.v, self.across))

    def energy_along(self):
        """The kinetic energy of the motion along the axis alone."""
        return 0.5 * self.mass * math.fsum(v * v for v in self.v)

    def advance(self, duration, piston_speed, bath=None, uniform=None, boltzmann=None):
        """Move every molecule through `duration`, the piston at `piston_speed`; the end wall
        a bath at temperature `bath`, or insulating if None. Returns the stretch's tally:
        {"impulse", "work", "heat", "rebounds"}, the impulse given to the piston (A12.73)."""
        end_length = self.length + piston_speed * duration
        if end_length <= 0.0:  # A12.73: the piston never reaches the end wall
            raise ValueError(f"the piston would reach the end wall: L = {end_length!r} m")
        if bath is not None and (bath <= 0.0 or uniform is None):  # A12.73
            raise ValueError("a bath has a temperature above 0 K and a stream of numbers")
        tally = {"impulse": 0.0, "work": [], "heat": [], "rebounds": 0}
        for i in range(len(self.x)):
            self._molecule(i, duration, piston_speed, bath, uniform, boltzmann, tally)
        work, heat = math.fsum(tally.pop("work")), math.fsum(tally.pop("heat"))
        self.work += work
        self.heat += heat
        self.length = end_length
        self.time += duration
        self.rebounds += tally["rebounds"]
        tally["work"], tally["heat"] = work, heat
        return tally

    def _molecule(self, i, duration, u, bath, uniform, boltzmann, tally):
        """One molecule from rebound to rebound through the stretch (A12.73)."""
        m, length = self.mass, self.length
        x, v, t = self.x[i], self.v[i], 0.0
        while True:
            if v > u:  # catching the piston: x + v s = L + u s
                hit = t + (length + u * t - x) / (v - u)
            elif v < 0.0:
                hit = t + x / -v
            else:
                hit = math.inf
            if hit >= duration:
                break
            tally["rebounds"] += 1
            if v > u:
                after = 2.0 * u - v
                tally["impulse"] += m * (v - after)
                tally["work"].append(0.5 * m * (v * v - after * after))
                self.rounding += 4.0 * EPSILON * 0.5 * m * (v * v + after * after)
                x, v, t = length + u * hit, after, hit
            elif bath is None:
                x, v, t = 0.0, -v, hit
            else:
                drawn = thermal_velocity(m, bath, 0, 1, self.axes, uniform, boltzmann)
                across = math.fsum(c * c for c in drawn[1:])
                gained = 0.5 * m * (drawn[0] ** 2 + across - v * v - self.across[i])
                tally["heat"].append(gained)
                self.rounding += 4.0 * EPSILON * 0.5 * m * (drawn[0] ** 2 + v * v + across
                                                           + self.across[i])  # fmt: skip
                x, v, t = 0.0, drawn[0], hit
                self.across[i] = across
        self.x[i] = min(max(x + v * (duration - t), 0.0), length + u * duration)
        self.v[i] = v

    def books(self, start_energy):
        """The first law's books since `start_energy`: (dU, Q - W, the rounding bound); dU
        and Q - W agree within the bound (A12.73)."""
        change = self.energy() - start_energy
        bound = self.rounding + 4.0 * EPSILON * (self.energy() + start_energy)
        return change, self.heat - self.work, bound

    def temperature(self, boltzmann):
        """The kinetic temperature along the axis, m <v_x^2> / k."""
        return 2.0 * self.energy_along() / (len(self.v) * boltzmann)

    def temperature_across(self, boltzmann):
        """The kinetic temperature of the motion across the axis, per axis; None in one axis."""
        if self.axes == 1:
            return None
        return self.mass * math.fsum(self.across) / ((self.axes - 1) * len(self.v) * boltzmann)


def thermal_start(count, mass, temperature, length, axes, uniform, boltzmann):
    """Places spread evenly over the cylinder and velocities drawn from Maxwell and
    Boltzmann's distribution at `temperature`, from the stream of numbers (A12.18)."""
    places, velocities, across = [], [], []
    spread = math.sqrt(boltzmann * temperature / mass)
    for k in range(count):
        places.append(length * (k + 0.5) / count)
        parts = []
        for _ in range(axes):
            radius = math.sqrt(-2.0 * math.log(1.0 - uniform()))
            parts.append(spread * radius * math.cos(2.0 * math.pi * uniform()))
        velocities.append(parts[0])
        across.append(math.fsum(p * p for p in parts[1:]))
    return places, velocities, across
