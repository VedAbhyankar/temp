"""A wall of the hard-disc gas that moves along its normal: a piston that does work on the gas.

The wall lies across axis `axis`. Its face starts at `start` and moves through stretches,
each a duration at a steady speed, and rests after the last; the face's place is a broken
line in time, known in advance. A disc meets the face when the gap between its edge and the
face closes to zero; through each stretch the gap is a line in time, so its root is one
division. The disc rebounds as from a mirror moving at the wall's speed u,

    v_n' = 2u - v_n,

the other parts of its velocity kept. Its kinetic energy changes by ½ m (v_n'² - v_n²): the
work the wall does on the gas, booked rebound by rebound beside the impulse m |v_n' - v_n|
the wall receives, so the first law dU = W can be read off the books (A12.94).

The times are taken in binary64, so the wall moves only discs that run in binary64 (A12.27).
Derivation: docs/notes/tier_notes/tier12.md, "A piston in the gas of discs".
"""

TIER = (12, "")  # the tier that introduced this module

import math

from mathematics.core.arithmetic import BINARY64, Floats

EPSILON = 2.0**-52
# Below the packing where the fluid ends (A12.94): hard discs turn hexatic from 0.700 (E. P.
# Bernard and W. Krauth, Phys. Rev. Lett. 107, 155704, 2011), hard spheres freeze from 0.494
# (W. G. Hoover and F. H. Ree, J. Chem. Phys. 49, 3609, 1968).
FREEZING_PACKING = {2: 0.69, 3: 0.49}


class MovingWall:
    """A wall across axis `axis`, its face at `start` (metres) at time 0 and moved by
    `stretches`, [(duration in s, speed in m/s)], then at rest. facing: +1 if the gas lies
    above the face (the wall at the box's low end), -1 if below. Plain numbers."""

    def __init__(self, name, axis, start, stretches, facing):
        if facing not in (1, -1):  # A12.94: the gas lies on one side of the face
            raise ValueError(f"a wall faces +1 or -1, not {facing!r} (A12.94)")
        if any(d <= 0.0 or not math.isfinite(d) or not math.isfinite(u) for d, u in stretches):
            raise ValueError("each stretch is a positive duration at a finite speed (A12.94)")
        self.name, self.axis, self.start, self.facing = name, axis, float(start), facing
        self.stretches = [(float(d), float(u)) for d, u in stretches]
        self.times, self.places = [0.0], [self.start]  # the broken line's corners
        for duration, speed in self.stretches:
            self.places.append(self.places[-1] + speed * duration)
            self.times.append(self.times[-1] + duration)
        self.hit_times, self.impulses, self.works = [], [], []
        self.rounding = 0.0  # the bound on the books' rounding, J (A12.94)
        self._speeds = {}  # disc index -> the wall's speed at its last predicted meeting

    def place(self, t):
        """The face's place at moment t (seconds)."""
        for k, (duration, speed) in enumerate(self.stretches):
            if t <= self.times[k + 1]:
                return self.places[k] + speed * (max(t, 0.0) - self.times[k])
        return self.places[-1]

    def speed(self, t):
        """The face's speed at moment t: the stretch it is in, zero once it rests."""
        for k, (_, speed) in enumerate(self.stretches):
            if self.times[k] <= t < self.times[k + 1]:
                return speed
        return 0.0

    def check_in(self, gas):
        """A12.94: the face stays inside the box, on the gas's side of every disc at the start,
        and packs the gas at most to the fluid's end."""
        if any(d.proven for d in gas.discs):  # A12.94: times in binary64 (A12.27)
            raise ValueError("a moving wall moves a gas run in binary64 (A12.27, A12.94)")
        low, high = gas.low[self.axis], gas.high[self.axis]
        if any(not low <= x <= high for x in self.places):  # A12.94: inside the box
            raise ValueError(f"the wall {self.name!r} leaves the box (A12.94)")
        for disc in gas.discs:  # A12.94: every disc starts on the gas's side, clear of the face
            x = BINARY64.number(disc.nominal_place(gas.now)[self.axis])
            if self.facing * (x - self.place(gas.now)) < disc.r:
                raise ValueError(f"disc {disc.index} stands behind the wall {self.name!r}")
        r = gas.discs[0].r
        far = high - r if self.facing > 0 else low + r
        nearest = min(abs(far - (x + self.facing * r)) for x in self.places)
        sides = [hi - lo - 2.0 * r for lo, hi in zip(gas.low, gas.high)]
        sides[self.axis] = nearest
        one = math.pi * r * r if gas.axes == 2 else 4.0 / 3.0 * math.pi * r**3
        packing = len(gas.discs) * one / math.prod(sides) if nearest > 0.0 else math.inf
        if packing > FREEZING_PACKING[gas.axes]:  # A12.94: the equation of state is a fluid's
            raise ValueError(f"the wall packs the gas to {packing:.3f}, past the fluid's end "
                             f"{FREEZING_PACKING[gas.axes]} (A12.94)")  # fmt: skip

    def time(self, gas, disc):
        """(moment, moment, True) when the disc next meets the face, or None (A12.94)."""
        k = self.axis
        t0 = max(BINARY64.number(disc.t), 0.0)
        x0 = disc.nominal_place(t0)[k]
        v = BINARY64.number(disc.v[k])
        edge = x0 - self.facing * disc.r
        for j in range(len(self.stretches) + 1):
            begin = self.times[j] if j < len(self.stretches) else self.times[-1]
            end = self.times[j + 1] if j < len(self.stretches) else math.inf
            if end <= t0:
                continue
            u = self.stretches[j][1] if j < len(self.stretches) else 0.0
            a = max(begin, t0)
            gap = self.facing * ((edge + v * (a - t0)) - self.place(a))
            closing = self.facing * (v - u)  # the gap's rate of change
            if closing >= 0.0:
                continue
            moment = a + max(gap, 0.0) / -closing
            if moment <= end:
                self._speeds[disc.index] = u
                moment = max(moment, gas.now)
                return moment, moment, True
        return None

    def hit(self, gas, disc, moment):
        """The disc rebounds from the face moving at u: v_n' = 2u - v_n; the work and the
        impulse booked (A12.94)."""
        u = self._speeds.pop(disc.index, self.speed(moment))
        normal = Floats([1.0 if j == self.axis else 0.0 for j in range(gas.axes)])
        x = disc.x + disc.v * (moment - disc.t)
        along = disc.v.dot(normal)
        after = disc.v + (2.0 * (u - along)) * normal  # v' = v + 2 (u - v.n) n
        work = 0.5 * disc.m * (after.dot(after) - disc.v.dot(disc.v))
        self.rounding += 4.0 * EPSILON * 0.5 * disc.m * (after.dot(after) + disc.v.dot(disc.v))
        self.hit_times.append(moment)
        self.impulses.append(disc.m * abs(2.0 * (u - along)))
        self.works.append(work)
        disc.x, disc.v, disc.t = x, after, moment

    def work(self, start=0.0, end=math.inf):
        """The work the wall has done on the gas between two moments, J, summed exactly."""
        return math.fsum(w for t, w in zip(self.hit_times, self.works) if start <= t < end)

    def books(self, gas, start_energy):
        """The first law's books since the wall was added at `start_energy` (J): (dU, W, the
        bound). dU and W agree within the bound: the rebounds' rounding, proven, and the
        meetings' rounding, an estimate of 16 units of rounding on the energy of each meeting's
        pair, taken as 2 E / N (A12.94). Every other wall of the gas keeps the speed."""
        energy = BINARY64.number(gas.energy().value)
        change = energy - start_energy
        meetings = 16.0 * EPSILON * 2.0 * max(energy, start_energy) / len(gas.discs)
        bound = self.rounding + 4.0 * EPSILON * (energy + start_energy)
        return change, self.work(), bound + meetings * gas.pair_events

    def force(self, start, end):
        """The mean force on the face between two moments: its impulses over the time (in a
        plane, a force; read per measure of the face it is a pressure)."""
        found = math.fsum(j for t, j in zip(self.hit_times, self.impulses) if start <= t < end)
        return found / (end - start)
