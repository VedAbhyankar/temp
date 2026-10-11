"""History's clocks and rules on a line: a clock register that chops, and bodies whose velocity
is given by their place.

A scene may hold its time the way an embedded computer did: a count of ticks, converted to
seconds by a tick held in a register cut after a set number of binary places, as the Patriot
battery at Dhahran held 1/10 s (A0.48). The scene's own clock stays exact; the register's time
is a reading beside it. A body on a rate law, v = k x, is Tier 0's re-opened particle
(A0.47): the scene steps it with the rest, and checks it each step against x0 e^(k t) (A0.49).

Derivation: docs/tier_notes/tier0.md, "A clock that chops" and "A speed in proportion to the
distance".
"""

from engine.tier0_kinematics_scalar.quantity import SECOND, require
from engine.tier0_kinematics_scalar.rate_law import PER_SECOND, RateParticle1D
from engine.tier0_kinematics_scalar.rate_law import position_at as rate_position_at
from engine.tier0_kinematics_scalar.register import chopped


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
        return rate_position_at(self.x0, self.rate, t - self.t0)

    def velocity(self, t):
        return self.rate * self.position(t)

    def state(self, t):
        x = self.position(t)
        return x, self.rate * x


class HistoryMixin:
    """The Scene's clock register and its bodies on a rate law."""

    # --- a clock register (A0.48) -----------------------------------------------------------

    def set_clock_register(self, tick, fraction_bits):
        """Hold the time as a count of ticks times `tick` cut after `fraction_bits` binary
        places, beside the exact clock; None for tick clears it (A0.48)."""
        if tick is None:
            self._register = None
            return
        require(tick, SECOND, "a clock's tick")
        self._register = (tick, chopped(tick, fraction_bits), fraction_bits)  # A0.46

    def clock_register(self):
        """(tick, the tick as the register holds it, its binary places), or None."""
        return getattr(self, "_register", None)

    def register_ticks(self):
        """The count of ticks the register has made: the time over the tick, a whole number
        (A0.48)."""
        tick = self._register_or_refuse()[0]
        ratio = self.time / tick
        count = round(ratio.value)
        if not ratio.lower <= count <= ratio.upper:  # A0.48: the register counts whole ticks
            raise ValueError(
                f"t = {self.time} is no whole number of {tick} ticks: the register counts "
                "whole ticks (A0.48)"
            )
        return count

    def register_time(self):
        """The time the register gives: the count of ticks times the tick it holds (A0.48)."""
        return self.register_ticks() * self._register_or_refuse()[1]

    def register_lag(self):
        """How far the register's time stands behind the clock's: n (tick - held tick) (A0.48)."""
        tick, held, _ = self._register_or_refuse()
        return self.register_ticks() * (tick - held)

    def _register_or_refuse(self):
        if self.clock_register() is None:  # A0.48
            raise ValueError("the scene keeps no clock register: set one first (A0.48)")
        return self._register

    # --- bodies on a rate law (A0.49) -------------------------------------------------------

    def add_rate_object(self, name, x, rate, color=None):
        """A new body at position x whose velocity is rate times its place, v = k x (A0.47),
        on a line alone (A0.49)."""
        if self.axes != 1:  # A0.49: the rate law is Tier 0's, on one line
            raise ValueError("a body on a rate law lives on a line: set one axis (A0.49)")
        require(rate, PER_SECOND, "a rate k")
        particle = RateParticle1D(x=x, rate=rate)
        obj = self.add_object(name, x=particle.x, v=particle.v, a=particle.a, color=color)
        obj.particle = particle
        obj.phases = [RatePhase(self.time, particle.x, rate)]
        self._traces[obj.id].drop_last()
        self._record(obj)
        return obj

    @staticmethod
    def on_rate_law(obj):
        """Whether the body's velocity is given by its place (A0.49)."""
        return isinstance(obj.particle, RateParticle1D)

    def _refuse_rate_body(self, object_ids, what):
        """A0.49: a body on a rate law takes no given velocity or acceleration, and no watch."""
        for object_id in object_ids:
            if self.on_rate_law(self._objects[object_id]):  # A0.49
                raise ValueError(
                    f"{self._objects[object_id].name} moves at k x: it takes no {what} (A0.49)"
                )
