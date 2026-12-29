"""History's clocks and rules on a line: a clock register that chops, and bodies whose velocity
is given by their place.

A scene may hold its time the way an embedded computer did: a count of ticks, converted to
seconds by a tick held in a register cut after a set number of binary places, as the Patriot
battery at Dhahran held 1/10 s (A0.46). The scene's own clock stays exact; the register's time
is a reading beside it. A body on a rate law, v = k x, is Tier 0's re-opened particle
(A0.45): the scene steps it with the rest, and checks it each step against x0 e^(k t) (A0.47).

Derivation: docs/notes/tier_notes/tier0.md, "A clock that chops" and "A speed in proportion to the
distance".
"""

from mathematics.core.quantity import SECOND, require
from mathematics.geometry.vector import Vector
from physics.kinematics.rate_law import PER_SECOND, RateParticle1D
from physics.kinematics.vector_rate_law import RateParticle
from physics.kinematics.rate_law import position_at as rate_position_at
from mathematics.core.register import held
from physics.energy import heat
from mathematics.core.units_energy import JOULE_PER_KELVIN


class RatePhase:
    """The calculator's stretch for a body on a rate law: from t0 at x0, x(t) = x0 e^(k (t - t0))."""

    __slots__ = ("t0", "x0", "rate", "cause", "forces", "weight", "model")

    def __init__(self, t0, x0, rate, cause="start"):
        self.t0, self.x0, self.rate, self.cause = t0, x0, rate, cause
        self.forces, self.weight, self.model = None, None, None

    @property
    def v0(self):
        return self.rate * self.x0

    @property
    def a(self):
        return self.rate * self.rate * self.x0

    def position(self, t):
        if isinstance(self.x0, Vector):  # a plane's or space's body: each axis as the line's (A1.14)
            return Vector(*[rate_position_at(c, self.rate, t - self.t0) for c in self.x0.components])
        return rate_position_at(self.x0, self.rate, t - self.t0)

    def velocity(self, t):
        return self.rate * self.position(t)

    def state(self, t):
        x = self.position(t)
        return x, self.rate * x


class HistoryMixin:
    """The Scene's clock register and its bodies on a rate law."""

    # --- a bath the scene's heat warms (A3.13) -----------------------------------------------

    def set_heat_bath(self, capacity):
        """A closed bath of heat capacity `capacity`, J/K, that the heat of the scene's dashpots,
        drag and meetings warms (A3.13); None takes it away."""
        if capacity is not None:
            require(capacity, JOULE_PER_KELVIN, "a bath's heat capacity")
        self._bath = capacity

    def heat_bath(self):
        """The bath's heat capacity in J/K, or None."""
        return getattr(self, "_bath", None)

    def bath_warming(self):
        """The bath's rise so far: the heat made so far over its capacity (A3.12, A3.13)."""
        if self.heat_bath() is None:  # A3.13: no bath, no rise
            raise ValueError("the scene has no bath to warm: set_heat_bath first (A3.13)")
        return heat.warming(self.spring_heat(), self.heat_bath())  # A3.13: all the heat

    # --- a clock register (A0.46) -----------------------------------------------------------

    def set_clock_register(self, tick, fraction_bits):
        """Hold the time as a count of ticks times `tick` cut after `fraction_bits` binary
        places, beside the exact clock; None for tick clears it (A0.46)."""
        if tick is None:
            self._register = None
            return
        require(tick, SECOND, "a clock's tick")
        self._register = (tick, held(tick, fraction_bits, self.rule("A0.44")), fraction_bits)  # A0.44, as the universe has it

    def clock_register(self):
        """(tick, the tick as the register holds it, its binary places), or None."""
        return getattr(self, "_register", None)

    def register_ticks(self):
        """The count of ticks the register has made: the time over the tick, a whole number
        (A0.46)."""
        tick = self._register_or_refuse()[0]
        ratio = self.time / tick
        count = round(ratio.value)
        if not ratio.lower <= count <= ratio.upper:  # A0.46: the register counts whole ticks
            raise ValueError(
                f"t = {self.time} is no whole number of {tick} ticks: the register counts "
                "whole ticks (A0.46)"
            )
        return count

    def register_time(self):
        """The time the register gives: the count of ticks times the tick it holds (A0.46)."""
        return self.register_ticks() * self._register_or_refuse()[1]

    def register_lag(self):
        """How far the register's time stands behind the clock's: n (tick - held tick) (A0.46)."""
        tick, held, _ = self._register_or_refuse()
        return self.register_ticks() * (tick - held)

    def _register_or_refuse(self):
        if self.clock_register() is None:  # A0.46
            raise ValueError("the scene keeps no clock register: set one first (A0.46)")
        return self._register

    # --- bodies on a rate law (A0.47) -------------------------------------------------------

    def add_rate_object(self, name, x, rate, color=None):
        """A new body at position x whose velocity is rate times its place, v = k x (A0.45),
        on a line, or in a plane or in space as each axis's own (A0.47, re-opened at Stop 1)."""
        require(rate, PER_SECOND, "a rate k")
        particle = RateParticle1D(x=x, rate=rate) if self.axes == 1 else RateParticle(x=x, rate=rate)
        obj = self.add_object(name, x=particle.x, v=particle.v, a=particle.a, color=color)
        obj.particle = particle
        obj.phases = [RatePhase(self.time, particle.x, rate)]
        self._traces[obj.id].drop_last()
        self._record(obj)
        return obj

    @staticmethod
    def on_rate_law(obj):
        """Whether the body's velocity is given by its place (A0.47)."""
        return isinstance(obj.particle, (RateParticle1D, RateParticle))

    def _refuse_rate_body(self, object_ids, what):
        """A0.47: a body on a rate law takes no given velocity or acceleration, and no watch."""
        for object_id in object_ids:
            if self.on_rate_law(self._objects[object_id]):  # A0.47
                raise ValueError(
                    f"{self._objects[object_id].name} moves at k x: it takes no {what} (A0.47)"
                )
