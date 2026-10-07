"""Szilard's engine in the Scene: one molecule, a demon who looks, and the memory it must wipe.

Each turn the demon slides a partition into the middle of the cylinder and looks which half
the molecule is in; it is one bit. The partition becomes a piston on the empty side, and the
molecule pushes it out to the full length while the end wall, a bath at T, keeps it warm:
work k T ln 2 on a slow stroke. To look again the demon must first wipe its memory: a second
cylinder holding one molecule, compressed from the full length to its left half against the
same bath, which costs k T ln 2 on a slow stroke (Landauer, 1961). Every stroke is the engine's
PistonGas, so work and heat are booked rebound by rebound (A12.73, A12.83, A12.84).
"""

import math
import random

from engine.tier0_kinematics_scalar.quantity import METRE, METRE_PER_SECOND, require
from engine.tier12_thermodynamics import piston
from engine.tier12_thermodynamics.units import BOLTZMANN, DALTON, KELVIN


class SzilardSystem:
    """One molecule worked by a demon, turn after turn, with or without wiping its memory."""

    kind = "szilard engine"

    def __init__(self, name, temperature, length, piston_speed, mass, erase, seed, price=True):
        self.name, self.temperature, self.length = name, temperature, length
        self.piston_speed, self.mass, self.erase, self.seed = piston_speed, mass, erase, seed
        self.stroke = 0.5 * length.value / piston_speed.value
        self.set_price(price)
        self.origin = 0.0
        self.reset()

    def set_price(self, price):
        """Whether erasing a bit costs a stroke against the bath (A12.83), or nothing."""
        self.price = price
        stroked = self.erase and price  # A12.83: an erasure is a stroke, unless it is free
        self.turn_time = (2.0 if stroked else 1.0) * self.stroke

    def begin(self, time):
        self.origin = time.value

    def reset(self):
        """The molecule and the memory drawn at T from the seed; no turns (A12.67)."""
        self.random = random.Random(self.seed)
        k, t, length = BOLTZMANN.value, self.temperature.value, self.length.value
        self.molecule = self._drawn(length)
        self.memory = self._drawn(length)
        self.turns = []  # {"side", "work", "heat", "erasure", "erasure heat"} per turn (A12.84)
        self.done = 0.0  # seconds of turns finished
        self.kt = k * t

    def _drawn(self, length):
        x, v, _ = piston.thermal_start(1, self.mass, self.temperature.value, length, 1,
                                       self.random.random, BOLTZMANN.value)  # fmt: skip
        return [self.random.random() * length, v[0]]

    def advance_to(self, time):
        """Every turn due by `time`, whole turns only (A12.66, A12.84)."""
        while self.done + self.turn_time <= time.value - self.origin + 1e-15:
            self._turn()
            self.done += self.turn_time

    def _turn(self):
        """Look, push the partition out, and wipe the memory (A12.83)."""
        length, half, k = self.length.value, 0.5 * self.length.value, BOLTZMANN.value
        x, v = self.molecule
        side = "left" if x < half else "right"
        if side == "right":  # A12.83: the demon pushes on whichever side is empty
            x, v = length - x, -v
        gas = piston.PistonGas(self.mass, [x], [v], half)
        gas.advance(self.stroke, self.piston_speed.value, self.temperature.value,
                    self.random.random, k)  # fmt: skip
        if side == "right":
            gas.x[0], gas.v[0] = length - gas.x[0], -gas.v[0]
        self.molecule = [gas.x[0], gas.v[0]]
        row = {"side": side, "work": gas.work, "heat": gas.heat, "erasure": None}
        if self.erase and not self.price:  # A12.83 bent: the record wiped for nothing
            row["erasure"], row["erasure heat"] = 0.0, 0.0
            self.memory = [self.random.random() * length, self.memory[1]]
        elif self.erase:  # A12.83: the memory, its partition lifted, squeezed into one half
            mx, mv = self.memory
            memory = piston.PistonGas(self.mass, [mx], [mv], length)
            memory.advance(self.stroke, -self.piston_speed.value, self.temperature.value,
                           self.random.random, k)  # fmt: skip
            row["erasure"], row["erasure heat"] = -memory.work, memory.heat
            self.memory = [self.random.random() * length, memory.v[0]]  # the partition lifted
        self.turns.append(row)


class DemonMixin:
    """The Scene's call for Szilard's engine."""

    def add_szilard_engine(self, name, temperature, length, piston_speed, erase=True, seed=1,
                           mass=None):  # fmt: skip
        """One molecule (argon unless `mass` is given) in a cylinder of `length`, worked by a
        demon against a bath at `temperature`, its partition moving at `piston_speed`; with
        `erase`, the demon's memory is wiped every turn (A12.83, A12.84)."""
        require(temperature, KELVIN, "a bath's temperature")
        require(length, METRE, "a cylinder's length")
        require(piston_speed, METRE_PER_SECOND, "a partition's speed")
        if temperature.lower <= 0.0 or length.lower <= 0.0 or piston_speed.lower <= 0.0:
            raise ValueError("a temperature, a length and a speed above zero")  # A12.84
        mass = (39.948 * DALTON).value if mass is None else mass.value
        price = self.rule("A12.83")  # A12.83: erasing a bit costs, as the universe has it
        system = SzilardSystem(name, temperature, length, piston_speed, mass, erase, seed, price)
        return self.add_system(system)


def szilard_reading(system):
    """The turns' mean work, erasure cost and net work with their standard errors, beside
    k T ln 2 (A12.84)."""
    turns = system.turns
    out = {"turns": len(turns), "kT ln 2": system.kt * math.log(2.0)}
    for key in ("work", "erasure"):
        values = [t[key] for t in turns if t[key] is not None]
        if len(values) >= 2:
            mean = math.fsum(values) / len(values)
            spread = math.sqrt(math.fsum((v - mean) ** 2 for v in values) / (len(values) - 1))
            out[key] = (mean, spread / math.sqrt(len(values)))
    if system.erase and len(turns) >= 2:
        net = [t["work"] - t["erasure"] for t in turns]
        mean = math.fsum(net) / len(net)
        spread = math.sqrt(math.fsum((v - mean) ** 2 for v in net) / (len(net) - 1))
        out["net"] = (mean, spread / math.sqrt(len(net)))
    return out
