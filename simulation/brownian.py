"""Brownian grains in the Scene: Perrin's emulsion under the microscope, a grain's place
marked every interval, as he and Chaudesaigues marked them every 30 seconds.

Each grain walks in steps of spread √(2 D t) an axis, D = k T / ζ and ζ = 6π η a, the limit
of Newton's law for a grain kicked by the liquid's molecules once the interval is many times
the grain's and the liquid's memory (A12.85 to A12.87). The places are Vectors of one, two
or three axes. In a universe that bends A12.90 the liquid's molecules pass through the
grain, which then keeps the velocity it was drawn with at T and flies straight.
"""

import math
import random

from engine.tier0_kinematics_scalar.quantity import (
    METRE,
    METRE_PER_SECOND,
    Quantity,
    decimal,
    require,
    sqrt,
)
from engine.tier1_vectors.vector import Vector
from engine.tier2_dynamics.units import KILOGRAM
from engine.tier12_thermodynamics import brownian
from engine.tier12_thermodynamics.units import (
    BOLTZMANN,
    GAS_CONSTANT,
    KELVIN,
    KILOGRAM_PER_CUBIC_METRE,
    PASCAL_SECOND,
)

MOST_GRAINS = 10_000  # A12.89: a reading of every grain fits a frame
MOST_DEPARTURE = 1e-3  # A12.87: the walk's model error, relative, at most this


class BrownianSystem:
    """`count` grains of one radius in a liquid at rest, their places marked every interval."""

    kind = "brownian grains"

    def __init__(self, name, count, radius, density, temperature, viscosity, liquid_density,
                 interval, axes, seed, kicks, drift=None):  # fmt: skip
        self.name, self.count, self.radius, self.density = name, count, radius, density
        self.temperature, self.viscosity = temperature, viscosity
        self.liquid_density, self.interval = liquid_density, interval
        self.axes, self.seed, self.kicks = axes, seed, kicks
        # A13a.1.1: a current's velocity along the first axis, carrying every grain; None in still water
        self.drift = None if drift is None else Vector(
            drift, *([Quantity(0.0, METRE_PER_SECOND)] * (axes - 1)))  # fmt: skip
        a, eta = radius.value, viscosity.value
        self.mass = 4.0 / 3.0 * math.pi * a**3 * density.value
        self.drag = brownian.drag_coefficient(eta, a)  # A12.85
        self.diffusion = brownian.diffusion_constant(
            temperature.value, self.drag, BOLTZMANN.value
        )  # fmt: skip  A12.86
        self.memory = brownian.velocity_memory(self.mass, self.drag)
        self.backflow = brownian.liquid_memory(liquid_density.value, a, eta)
        self.departure = self.check() if kicks else 0.0
        # √(2 D t) an axis, with the range its inputs carry (A12.86, A12.87)
        drag = 6.0 * math.pi * viscosity * radius
        self.spread = sqrt(2.0 * BOLTZMANN * temperature * interval / drag)
        self.origin = 0.0
        self.reset()

    def check(self):
        """The walk's departure from the law, refused above MOST_DEPARTURE (A12.87)."""
        return brownian.check_walk(
            self.interval.value, self.memory, self.backflow, MOST_DEPARTURE
        )  # fmt: skip  A12.87: the walk is the limit

    def begin(self, time):
        self.origin = time.value

    def reset(self):
        """Every grain at the origin, the stream of uniform numbers from the seed (A12.18)."""
        self.random = random.Random(self.seed)
        uniforms = iter(self._uniforms())
        zero = Vector(*([Quantity(0.0, METRE)] * self.axes))
        self.places = [zero] * self.count
        self.velocities = []
        if not self.kicks:  # A12.90 bent: each grain keeps a velocity drawn at T
            speed = sqrt(BOLTZMANN * self.temperature / Quantity(self.mass, KILOGRAM))
            self.velocities = [brownian.step(self.axes, speed, uniforms)
                               for _ in range(self.count)]  # fmt: skip
        self.ticks = 0
        self.steps = []  # per tick, each grain's displacement as plain numbers per axis
        self.axis_total = 0.0  # the sum of every projection's square so far
        self.record = {"tick": [0], "mean square": [0.0], "avogadro": [None]}

    def _uniforms(self):
        while True:
            yield self.random.random()

    def advance_to(self, time):
        """Every interval due by `time` (A12.66)."""
        due = math.floor((time.value - self.origin) / self.interval.value + 1e-9)
        while self.ticks < due:
            self._tick()

    def _tick(self):
        uniforms = self._uniforms()
        if self.kicks:  # A12.90: the liquid kicks the grain, each interval one Gaussian step
            diffusive = [brownian.step(self.axes, self.spread, uniforms) for _ in self.places]
        else:  # A12.90 bent: no kicks, a straight flight
            diffusive = [velocity * self.interval for velocity in self.velocities]
        # A13a.1.1: the current carries each grain by its drift times the interval, the walk added
        moves = diffusive if self.drift is None else [
            move + self.drift * self.interval for move in diffusive]  # fmt: skip
        self.places = [place + move for place, move in zip(self.places, moves)]
        self.steps.append([[c.value for c in move.components] for move in diffusive])
        self.ticks += 1
        centre = self._centre()
        squares = [sum((c.value - k) ** 2 for c, k in zip(p.components, centre))
                   for p in self.places]  # fmt: skip
        self.axis_total += math.fsum(c * c for step in self.steps[-1] for c in step)
        self.record["tick"].append(self.ticks)
        self.record["mean square"].append(math.fsum(squares) / self.count)
        self.record["avogadro"].append(self._avogadro())

    def _centre(self):
        """The current's carry of the dye's centre so far, per axis, as plain numbers (A13a.1.1)."""
        if self.drift is None:
            return [0.0] * self.axes
        return [c.value * self.ticks * self.interval.value for c in self.drift.components]

    def displacements(self):
        """Every grain's displacement in each interval so far: lists of plain numbers."""
        return [step for tick in self.steps for step in tick]

    def axis_squares(self):
        """The square of each displacement's projection on each axis, one sample each."""
        return [c * c for step in self.displacements() for c in step]

    def _avogadro(self):
        mean = self.axis_total / (self.ticks * self.count * self.axes)
        if mean <= 0.0:  # A12.86: grains that never moved count no atoms
            return None
        return brownian.avogadro(GAS_CONSTANT.value, self.temperature.value,
                                 self.viscosity.value, self.radius.value, self.interval.value,
                                 mean)  # fmt: skip


class BrownianMixin:
    """The Scene's call for Brownian grains."""

    def add_brownian_grains(self, name, count, radius, temperature, viscosity, interval,
                            density=None, liquid_density=None, axes=2, seed=1, drift=None):  # fmt: skip
        """`count` grains of `radius` in a liquid of `viscosity` at `temperature`, each place
        marked every `interval`, in `axes` axes; `density` the grains' (gamboge's 1200 kg/m^3
        unless given), `liquid_density` the liquid's (water's 1000 unless given). Kicked by
        the liquid as the universe has it: in one that bends A12.90 the grains fly straight
        (A12.85 to A12.90)."""
        require(radius, METRE, "a grain's radius")
        require(temperature, KELVIN, "a liquid's temperature")
        require(viscosity, PASCAL_SECOND, "a viscosity")
        interval = self._checked_tick(interval, "an interval")
        density = _density(density, "1200")
        liquid_density = _density(liquid_density, "1000")
        if isinstance(count, bool) or not isinstance(count, int) or not 1 <= count <= MOST_GRAINS:
            raise ValueError(f"1 to {MOST_GRAINS} grains, not {count!r}")  # A12.89
        if axes not in (1, 2, 3):  # A12.89: a line, a plane or space
            raise ValueError(f"one, two or three axes, not {axes!r}")
        for value, role in ((radius, "radius"), (temperature, "temperature"),
                            (viscosity, "viscosity")):  # fmt: skip
            if value.lower <= 0.0:  # A12.85, A12.86
                raise ValueError(f"a {role} above zero, not {value!r}")
        if drift is not None:  # A13a.1.1: a current's speed along the first axis, as a velocity
            require(drift, METRE_PER_SECOND, "a current's speed")
        kicks = self.rule("A12.90")  # A12.90: the liquid kicks its grains, as the universe has it
        system = BrownianSystem(name, count, radius, density, temperature, viscosity,
                                liquid_density, interval, axes, seed, kicks, drift)  # fmt: skip
        return self.add_system(system)


def kicks_changed(scene):
    """Each grain system kicked or not as the universe now has it, back at its start (A12.90)."""
    for system in scene.systems():
        if system.kind == BrownianSystem.kind:
            system.kicks = scene.rule("A12.90")  # A12.90, as the universe has it
            system.departure = system.check() if system.kicks else 0.0
            system.reset()


def _density(value, default):
    if value is None:
        return decimal(default, KILOGRAM_PER_CUBIC_METRE)
    require(value, KILOGRAM_PER_CUBIC_METRE, "a density")
    if value.lower <= 0.0:  # A12.85
        raise ValueError(f"a density above zero, not {value!r}")
    return value
