"""A heat engine in the Scene: a cylinder of molecules taken round Carnot's, Stirling's or
Otto's cycle on the scene's clock, beside the quasi-static cycle the calculator gives.

The engine's molecules and piston are engine/tier12_thermodynamics/piston.py's. Here the
cycle is cut into legs, each a steady piston speed and an end wall that is a bath or
insulating; the legs repeat, turn after turn. Each step of the scene records the piston's
place, the force on it, the gas's temperature and the books of work and heat; each finished
turn records its work, the heat from each bath and its efficiency (A12.75, A12.76).
"""

import math
import random

from engine.tier0_kinematics_scalar.quantity import METRE, METRE_PER_SECOND, require
from engine.tier12_thermodynamics import cycles, piston
from engine.tier12_thermodynamics.units import BOLTZMANN, DALTON, KELVIN

CYCLES = ("carnot", "stirling", "otto")
DWELL = 40.0  # a leg at fixed volume lasts this many crossings of the cylinder at T_c's speed


class HeatEngineSystem:
    """A cylinder of molecules worked round a cycle, with its seed and its record."""

    kind = "heat engine"

    def __init__(self, name, cycle, count, mass, hot, cold, size_from, size_to, piston_speed,
                 axes, seed):  # fmt: skip
        self.name, self.cycle, self.count, self.mass = name, cycle, count, mass
        self.hot, self.cold, self.axes, self.seed = hot, cold, axes, seed
        self.size_from, self.size_to, self.piston_speed = size_from, size_to, piston_speed
        self.ideal = self._ideal()
        self.legs = self._legs()
        self.turn_time = math.fsum(leg[0] for leg in self.legs)
        self.origin = 0.0
        self.reset()

    def _ideal(self):
        """The quasi-static cycle of the same gas, its molecules holding `axes` quadratic
        terms each, as an equilibrated gas does (A12.71)."""
        nk = self.count * BOLTZMANN
        if self.cycle == "carnot":
            return cycles.carnot(nk, self.axes, self.hot, self.cold, self.size_from, self.size_to)
        if self.cycle == "stirling":
            return cycles.stirling(nk, self.axes, self.hot, self.cold, self.size_from,
                                   self.size_to, regenerator=False)  # fmt: skip
        ratio = self.size_to / self.size_from
        return cycles.otto(nk, self.axes, self.cold, self.size_to, ratio, self.hot)

    def _legs(self):
        """(duration, piston speed, bath or None, label) for each leg of a turn (A12.75)."""
        u, k = self.piston_speed.value, BOLTZMANN.value
        dwell = DWELL * self.size_to.value / math.sqrt(k * self.cold.value / self.mass)
        hot, cold = self.hot.value, self.cold.value
        legs = []
        for leg in self.ideal.legs:
            start, end = leg.start.size.value, leg.end.size.value
            bath = None
            if leg.kind in ("isothermal", "isochoric"):
                bath = hot if leg.end.temperature.value >= leg.start.temperature.value else cold
                if leg.kind == "isothermal":
                    bath = leg.start.temperature.value
            speed = math.copysign(u, end - start) if end != start else 0.0
            duration = abs(end - start) / u if end != start else dwell
            legs.append((duration, speed, bath, leg.kind))
        return legs

    def begin(self, time):
        self.origin = time.value

    def reset(self):
        """Back to the start: the seed's generator, the molecules drawn at the first leg's
        temperature, the books empty (A12.67)."""
        self.random = random.Random(self.seed)
        start = self.ideal.legs[0].start
        places, velocities, across = piston.thermal_start(
            self.count, self.mass, start.temperature.value, start.size.value, self.axes,
            self.random.random, BOLTZMANN.value,
        )  # fmt: skip
        self.gas = piston.PistonGas(self.mass, places, velocities, start.size.value, self.axes,
                                    across)  # fmt: skip
        self.start_energy = self.gas.energy()
        self.leg, self.leg_time, self.turns = 0, 0.0, 0
        self.turn = {"work": 0.0, "hot": 0.0, "cold": 0.0}
        self.record = {key: [] for key in ("time", "length", "force", "temperature", "leg")}
        self.finished = []  # one dict per finished turn: work, hot, cold, efficiency, time

    def advance_to(self, time):
        """Every leg's motion up to `time` on the scene's clock (A12.66); one sample a call."""
        target = time.value - self.origin
        impulse, span = 0.0, target - self.gas.time
        while self.gas.time < target - 1e-15 * max(target, 1e-300):
            duration, speed, bath, _ = self.legs[self.leg]
            stretch = min(duration - self.leg_time, target - self.gas.time)
            tally = self.gas.advance(stretch, speed, bath, self.random.random, BOLTZMANN.value)
            impulse += tally["impulse"]
            self.turn["work"] += tally["work"]
            if bath is not None:
                self.turn["hot" if bath >= self.hot.value else "cold"] += tally["heat"]
            self.leg_time += stretch
            if self.leg_time >= duration * (1.0 - 1e-12):
                self._next_leg()
        if span > 0.0:
            self.record["time"].append(self.gas.time)
            self.record["length"].append(self.gas.length)
            self.record["force"].append(impulse / span)
            self.record["temperature"].append(self.gas.temperature(BOLTZMANN.value))
            self.record["leg"].append(self.leg)

    def _next_leg(self):
        self.leg, self.leg_time = self.leg + 1, 0.0
        if self.leg < len(self.legs):
            return
        self.leg, self.turns = 0, self.turns + 1
        done = dict(self.turn, time=self.gas.time)
        done["efficiency"] = done["work"] / done["hot"] if done["hot"] > 0.0 else None
        self.finished.append(done)
        self.turn = {"work": 0.0, "hot": 0.0, "cold": 0.0}


class EnginesMixin:
    """The Scene's calls for heat engines made of molecules."""

    def add_heat_engine(self, name, cycle, hot, cold, size_from, size_to, piston_speed,
                        count=400, mass=None, axes=1, seed=1):  # fmt: skip
        """A cylinder of `count` molecules (argon unless `mass` is given) worked round Carnot's,
        Stirling's or Otto's cycle between baths at `hot` and `cold`, its piston moving at
        `piston_speed` between the lengths `size_from` and `size_to`; for Otto's, these are
        the smallest and largest. The cross-section is fixed, so a length stands for a volume,
        and the force on the piston for a pressure (A12.75)."""
        if cycle not in CYCLES:  # A12.75
            raise ValueError(f"a cycle is one of {', '.join(CYCLES)}, not {cycle!r}")
        for t in (hot, cold):
            require(t, KELVIN, "a bath's temperature")
        if not cold.upper < hot.lower:  # A12.75: heat runs from the hot bath to the cold
            raise ValueError(f"the hot bath lies above the cold: {hot!r} against {cold!r}")
        for size in (size_from, size_to):
            require(size, METRE, "a cylinder's length")
        if not 0.0 < size_from.lower and size_from.upper < size_to.lower:  # A12.75
            raise ValueError("a cylinder's first size is above zero and below its second")
        require(piston_speed, METRE_PER_SECOND, "a piston's speed")
        if piston_speed.lower <= 0.0:  # A12.75
            raise ValueError(f"a piston moves at a speed above zero, not {piston_speed!r}")
        if isinstance(count, bool) or not isinstance(count, int) or not 1 <= count <= 20_000:
            raise ValueError(f"a cylinder holds 1 to 20 000 molecules, not {count!r}")  # A12.75
        mass = (39.948 * DALTON).value if mass is None else mass.value
        system = HeatEngineSystem(name, cycle, count, mass, hot, cold, size_from, size_to,
                                  piston_speed, axes, seed)  # fmt: skip
        return self.add_system(system)
