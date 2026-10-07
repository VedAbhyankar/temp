"""The planes that hold a gas: a box's walls, partitions, and partitions with doors.

A plane lies across the box at one coordinate of one axis. A disc that reaches it is
turned back, or passes where the plane has an open hole. How it is turned back is the
plane's kind:

- "specular": the velocity's part along the axis reverses; the speed is kept (A12.3);
- "thermal": the disc leaves with a velocity drawn at the wall's temperature, the speed
  along the normal from the flux-weighted density, each other part from a Gaussian, from
  uniform numbers the simulation's seeded stream supplies (A12.17, A12.18);
- "speed-keeping": the disc keeps its speed and leaves in a direction drawn uniformly over
  the half of the directions that point away from the wall (a universe bent: A12.31).

Derivation: docs/tier_notes/tier12.md, "Pressure is momentum delivered".
"""

import math

from engine.tier0_kinematics_scalar.portable import compensated_sum
from engine.tier0_kinematics_scalar.quantity import METRE, Quantity

KINDS = ("specular", "thermal", "speed-keeping")


class Plane:
    """A wall across the box, at coordinate `at` of axis `axis`, a length or a plain number.

    name: what readings call it; kind: one of KINDS; temperature: a thermal wall's, in
    kelvins, a plain number; holes: [(low, high)] boxes in the other axes' coordinates,
    in order, where the plane is open; door: None, or a rule (mass, velocity, side) ->
    True to let a disc through a hole (a demon); lifted_at: the moment, in seconds, from
    which the plane is gone, or None.
    """

    __slots__ = ("name", "axis", "at", "position", "kind", "temperature", "holes", "door",
                 "lifted_at", "lifted", "passes", "inner")  # fmt: skip

    def __init__(self, name, axis, at, kind="specular", temperature=None, holes=(), door=None,
                 lifted_at=None, inner=False):  # fmt: skip
        if kind not in KINDS:  # A12.17
            raise ValueError(f"a wall is one of {', '.join(KINDS)}, not {kind!r} (A12.17)")
        if kind == "thermal" and (temperature is None or temperature <= 0.0):  # A12.17
            raise ValueError("a thermal wall needs a temperature above zero kelvin (A12.17)")
        self.position = at if isinstance(at, Quantity) else Quantity(at, METRE)
        self.name, self.axis, self.at, self.kind = name, axis, self.position.value, kind
        self.temperature, self.holes, self.door = temperature, list(holes), door
        self.lifted_at, self.lifted, self.inner = lifted_at, False, inner
        self.passes = []  # (time, disc index, side it came from, speed) for each pass

    def open_at(self, across):
        """Whether the plane is open where a disc's centre meets it: `across`, the centre's
        other coordinates, in order, plain numbers."""
        for low, high in self.holes:
            if all(lo <= c < hi for c, lo, hi in zip(across, low, high)):
                return True
        return False

    def __repr__(self):
        return f"Plane({self.name!r}, axis {self.axis} at {self.at:g}, {self.kind})"


def box(low, high):
    """The 2N walls of a box from corner `low` to corner `high`, lengths in metres.

    Named "left wall", "right wall" along x, "bottom wall", "top wall" along y, and
    "back wall", "front wall" along z; "wall k-" and "wall k+" beyond."""
    names = (("left wall", "right wall"), ("bottom wall", "top wall"), ("back wall", "front wall"))
    planes = []
    for axis, (lo, hi) in enumerate(zip(low, high)):
        below, above = names[axis] if axis < len(names) else (f"wall {axis}-", f"wall {axis}+")
        planes.append(Plane(below, axis, lo))
        planes.append(Plane(above, axis, hi))
    return planes


def thermal_velocity(mass, temperature, axis, inward, axes, uniform, boltzmann):
    """A velocity drawn at a wall's temperature, leaving it (A12.17).

        v_n = √(-(2 k T / m) ln(1 - U₁)),   v_t = √(k T / m) √(-2 ln U₂) cos(2π U₃)

    The normal speed is the exact inverse of the flux-weighted distribution's cumulative
    1 - exp(-m v_n² / 2kT); each other part is Box and Muller's transform. inward: +1 or -1,
    the direction along `axis` that leaves the wall. uniform: the simulation's stream of
    numbers in [0, 1) (A12.18). Plain numbers in SI units.
    """
    scale = boltzmann * temperature / mass
    parts = []
    for k in range(axes):
        if k == axis:
            parts.append(inward * math.sqrt(-2.0 * scale * math.log(1.0 - uniform())))
        else:
            spread = math.sqrt(-2.0 * math.log(1.0 - uniform()))
            parts.append(math.sqrt(scale) * spread * math.cos(2.0 * math.pi * uniform()))
    return parts


def speed_kept_velocity(speed, axis, inward, axes, uniform):
    """A velocity of the same speed, in a direction drawn uniformly over the directions that
    leave the wall (A12.31): Gaussian parts, scaled to the speed, the normal part turned
    inward."""
    parts = []
    for _ in range(axes):
        spread = math.sqrt(-2.0 * math.log(1.0 - uniform()))
        parts.append(spread * math.cos(2.0 * math.pi * uniform()))
    size = math.sqrt(compensated_sum(p * p for p in parts)) or 1.0
    parts = [speed * p / size for p in parts]
    parts[axis] = inward * abs(parts[axis])
    return parts
