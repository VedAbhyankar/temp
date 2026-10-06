"""Counted systems in the Scene: two Einstein solids trading quanta, Ehrenfest's urns and
Kac's ring, each ticking on the scene's clock beside its bodies.

Each system records, tick by tick, its macrostate and the logarithm of the number of
arrangements that make it up; the readings set the record beside the exact counts
(A12.66, A12.67, A12.79). Kac's ring may be reversed at a moment, by hand or on the clock.
"""

import math
import random

from engine.tier12_thermodynamics import counting


class CountedSystem:
    """The clock, the seed and the record every counted system shares (A12.66, A12.67)."""

    def __init__(self, name, tick_time, seed, per_tick):
        self.name, self.tick_time, self.seed, self.per_tick = name, tick_time, seed, per_tick
        self.origin = 0.0
        self.reversals = []  # ticks at which a ring turns round (A12.79)
        self.reset()

    def begin(self, time):
        self.origin = time.value

    def reset(self):
        """Back to the start, from the seed (A12.67)."""
        self.random = random.Random(self.seed)
        self.model = self._start()
        self.ticks = 0
        self.record = {"tick": [], "state": [], "log count": []}
        self._note()

    def advance_to(self, time):
        """Every tick due by `time`, one per tick time from the origin (A12.66)."""
        due = math.floor((time.value - self.origin) / self.tick_time.value + 1e-9)
        while self.ticks < due:
            if self.ticks in self.reversals:
                self.model.reverse()
            for _ in range(self.per_tick):
                self._step()
            self.ticks += 1
            self._note()

    def _note(self):
        self.record["tick"].append(self.ticks)
        self.record["state"].append(self._state())
        self.record["log count"].append(self._log_count())


class EinsteinPairSystem(CountedSystem):
    """Two Einstein solids, N_A and N_B oscillators, sharing their quanta (A12.77)."""

    kind = "einstein solids"

    def __init__(self, name, first, second, quanta_first, quanta_second, tick_time, seed, hops):
        self.first, self.second = first, second
        self.quanta_first, self.quanta_second = quanta_first, quanta_second
        super().__init__(name, tick_time, seed, hops)

    def _start(self):
        return counting.EinsteinPair(self.first, self.second, self.quanta_first,
                                     self.quanta_second)  # fmt: skip

    def _step(self):
        self.model.hop(self.random.random)

    def _state(self):
        return self.model.quanta_first

    def _log_count(self):
        return math.log(self.model.multiplicity())


class UrnsSystem(CountedSystem):
    """Ehrenfest's urns: N balls, n of them in the first urn at the start (A12.77)."""

    kind = "urns"

    def __init__(self, name, count, in_first, tick_time, seed, moves):
        self.count, self.in_first = count, in_first
        super().__init__(name, tick_time, seed, moves)

    def _start(self):
        return counting.Urns(self.count, self.in_first)

    def _step(self):
        self.model.tick(self.random.random)

    def _state(self):
        return self.model.in_first

    def _log_count(self):
        return math.log(self.model.multiplicity())


class KacRingSystem(CountedSystem):
    """Kac's ring of N sites, every ball white at the start, each edge marked with the chance
    `marked_share`, drawn from the seed (A12.78)."""

    kind = "kac ring"

    def __init__(self, name, sites, marked_share, tick_time, seed):
        self.sites, self.marked_share = sites, marked_share
        stream = random.Random(seed)
        self.marked = [stream.random() < marked_share for _ in range(sites)]
        super().__init__(name, tick_time, seed, 1)

    def _start(self):
        return counting.KacRing([0] * self.sites, self.marked)

    def _step(self):
        self.model.tick()

    def _state(self):
        return self.model.difference()

    def _log_count(self):
        black = sum(self.model.colours)
        return math.log(math.comb(self.sites, black))


class CountedMixin:
    """The Scene's calls for counted systems."""

    def add_einstein_solids(self, name, first, second, quanta_first, quanta_second,
                            tick_time=None, seed=1, hops=1):  # fmt: skip
        """Two Einstein solids of `first` and `second` oscillators holding `quanta_first` and
        `quanta_second` quanta, offered `hops` random hops a tick (A12.77, A12.79)."""
        _whole(first, second, quanta_first, quanta_second, hops)
        if first + second > 100_000 or hops > 100_000:  # A12.79: a tick fits a step
            raise ValueError("at most 100 000 oscillators and 100 000 hops a tick")
        tick = self._checked_tick(self.step_size if tick_time is None else tick_time, "a tick")
        system = EinsteinPairSystem(name, first, second, quanta_first, quanta_second, tick,
                                    seed, hops)  # fmt: skip
        return self.add_system(system)

    def add_urns(self, name, count, in_first, tick_time=None, seed=1, moves=1):
        """Ehrenfest's urns: `count` balls, `in_first` of them in the first urn; `moves` balls
        change urn a tick (A12.77, A12.79)."""
        _whole(count, in_first, moves)
        if not 1 <= count <= 100_000 or in_first > count:  # A12.79
            raise ValueError(
                f"1 to 100 000 balls, at most all in the first urn: {count}, {in_first}"
            )
        tick = self._checked_tick(self.step_size if tick_time is None else tick_time, "a tick")
        return self.add_system(UrnsSystem(name, count, in_first, tick, seed, moves))

    def add_kac_ring(self, name, sites, marked_share, tick_time=None, seed=1):
        """Kac's ring of `sites` sites, every ball white, each edge marked with the chance
        `marked_share` (A12.78, A12.79)."""
        _whole(sites)
        if not 2 <= sites <= 100_000 or not 0.0 <= marked_share <= 1.0:  # A12.78
            raise ValueError(f"2 to 100 000 sites and a share in [0, 1]: {sites}, {marked_share}")
        tick = self._checked_tick(self.step_size if tick_time is None else tick_time, "a tick")
        return self.add_system(KacRingSystem(name, sites, marked_share, tick, seed))

    def reverse_ring(self, name, at=None):
        """Turn every ball of the ring round, now or at a time: the ring retraces its ticks
        exactly (A12.78)."""
        system = self.system(name)
        if system.kind != "kac ring":
            raise ValueError(f"{name!r} is a {system.kind}; only a ring is reversed")
        if at is None:
            system.model.reverse()
            return
        tick = math.floor((at.value - system.origin) / system.tick_time.value + 1e-9)
        system.reversals.append(tick)


def _whole(*values):
    for v in values:
        if isinstance(v, bool) or not isinstance(v, int) or v < 0:  # A12.77
            raise ValueError(f"a count is a whole number of 0 or more, not {v!r}")
