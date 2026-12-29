"""The Scene's plane wave function: one particle on a plane grid of Tier 14a's (physics/quantum/waves/plane.py), with
walls from rectangles, a Gaussian packet, and the world's own hbar (A14a.17 to A14a.21).

The grid steps the wave at every hbar: the general path, whatever the classical limit's parameter hbar t/(m L^2)
(physics/theories/tree.py, QUANTUM), t the run's horizon and L the extent the row names (the smallest feature the
packet meets: a gap, a cushion), which every reading reports. A grid past MAX_POINTS is refused cleanly. Only a
program that names a share opts in to the hand-off (A14a.21): below the share the
packet is handed to Newton at the start by a stated map: the ball's place is the packet's <r> and its
momentum the packet's <p>, both from the Gaussian's closed form (Ehrenfest's theorem: <r> and <p> follow Newton's
laws while the packet is narrow against the potential's features); the packet's spread is dropped, and its share,
the parameter itself, is the coupling's model error. Newton then moves the ball in straight lines, turned back at each
wall taller than its kinetic energy (the classical limit of the same V).

Nothing here steps a wave itself: the steps are physics/quantum/waves/plane.py's.

Derivation: docs/notes/tier_notes/tier14a.md, "The plane grid".
"""

import math

from mathematics.core.enforcement import PRECONDITION, enforce
from mathematics.core.quantity import DIMENSIONLESS, METRE, SECOND, require
from mathematics.core.units_dynamics import KILOGRAM
from mathematics.core.units_energy import JOULE
from mathematics.core.units_momentum import NEWTON_SECOND
from physics.quantum.waves import plane
from physics.quantum.waves.constants import HBAR
from physics.theories import tree

ACTION = JOULE * SECOND
DENSITY_SIDE = 96  # the most points a side of the density a reading keeps for a picture (a picture's resolution)
MAX_POINTS = 4_000_000  # the most points a plane grid takes (memory and time of the reference engine)


def _components(vector, unit, role):
    return [require(c, unit, role).value for c in getattr(vector, "components", vector)]


class PlaneReading:
    """What a film draws or a report shows of a wave plane at one time (A14a.17, A14a.21)."""

    def __init__(self, **fields):
        self.__dict__.update(fields)


class WavePlane:
    """One particle on a plane grid, or, where the tree says classical, the ball Newton moves in its place."""

    kind = "wave plane"

    def __init__(self, world, name, origin, size, mass, per_wavelength, tick, extent, horizon, share):
        self.world, self.name, self.origin_place, self.size, self.mass = world, name, origin, size, mass
        self.per_wavelength, self.tick, self.extent, self.horizon, self.share = per_wavelength, tick, extent, horizon, share
        self.walls, self.start, self.origin = [], None, 0.0
        self.grid, self.step_size = None, None
        self.reset()

    def begin(self, time):
        self.origin = time.value

    def reset(self):
        self.psi, self.stepper, self.steps, self.theory, self.ball = None, None, 0, None, None
        self.first = None

    def add_wall(self, low, high, height):
        enforce("A14a.21", self.psi is None and self.ball is None, "a wall is added before the run",
                ValueError, lift=PRECONDITION)  # A14a.21
        self.walls.append((low[0], low[1], high[0], high[1], height))

    def start_packet(self, centre, width, momentum):
        self.start = (tuple(centre), width, tuple(momentum))
        self.reset()

    @property
    def hbar(self):
        return self.world.hbar_value

    def edge(self):
        """The tree's classical-limit parameter for this run: hbar t/(m L^2) at t = the horizon, L = the extent."""
        return tree.QUANTUM.of({"time": self.horizon, "mass": self.mass, "extent": self.extent, "hbar": self.hbar})

    def _decide(self):
        enforce("A14a.1", self.start is not None, f"the wave plane {self.name!r} has no packet yet", ValueError,
                lift=PRECONDITION)  # A14a.1
        centre, width, momentum = self.start
        value = self.edge()
        if self.share is None or value >= self.share:  # the general path, or an opted-in share the edge meets
            self._grid(width, momentum)
            self.theory = tree.QUANTUM_MECHANICS
            self.potential = plane.walls_potential(self.grid, self.walls)
            psi = plane.packet(self.grid, centre, width, momentum, self.hbar)
            self.stepper = plane.Stepper(self.grid, self.potential, self.mass, self.hbar, self.step_size)
            self.psi = self.stepper.inner(psi)  # the staggered state of the split scheme (plane.Stepper)
            kinetic, potential = plane.energy(self.grid, psi, self.potential, self.mass, self.hbar)
            self.first = {"norm": plane.norm(self.grid, psi), "kinetic": kinetic, "energy": kinetic + potential}
        else:  # A14a.21: handed to Newton by the stated map, <r> and <p> of the Gaussian in closed form
            self.theory = tree.NEWTONIAN
            speed = math.hypot(*momentum) / self.mass  # Newton's sub-step: a twentieth of the extent's crossing time
            self.step_size = self.tick if self.tick is not None else self.extent / (20.0 * max(speed, 1e-300))
            self.ball = {"place": list(centre), "momentum": list(momentum), "time": 0.0}
            self.first = {"norm": 1.0, "kinetic": sum(p * p for p in momentum) / (2.0 * self.mass)}
            self.first["energy"] = self.first["kinetic"]
        self.handover = {"parameter": value, "share": self.share, "theory": self.theory,
                         "map": "r = <r>, p = <p> of the packet (Ehrenfest); its spread dropped" if self.ball else None}

    def _grid(self, width, momentum):
        """The grid and the step, derived (A14a.17, A14a.18): the spacing h = min(lambda / per_wavelength, sigma / 4),
        lambda = 2 pi hbar / |p|, so the grid's dispersion departs from the continuum's by (k h)^2 / 12 at most
        (2 pi / per_wavelength)^2 / 12 of the energy (A14a.16); the frame's sides hold a whole number of spacings, psi
        = 0 on the frame (A14a.3). The step: the tick where given, else dt = 0.1 hbar / E, E = |p|^2 / 2m, so
        Crank-Nicolson's phase error of the mean energy, (E dt / hbar)^2 / 12, is 0.08 % (A14a.18)."""
        p = math.hypot(*momentum)
        enforce("A14a.17", p > 0.0, "a plane packet's momentum is above zero: it sets the grid's spacing", ValueError,
                lift=PRECONDITION)  # A14a.17
        wavelength = 2.0 * math.pi * self.hbar / p
        h = min(wavelength / self.per_wavelength, width / 4.0)
        need = (self.size[0] / h) * (self.size[1] / h)
        enforce("A14a.17", need <= MAX_POINTS, f"the wave plane {self.name!r} needs {need:.3g} grid points at hbar = "
                f"{self.hbar:.4g} J s, above {MAX_POINTS:.0e}: a larger hbar, a smaller table, or a share to opt in to "
                f"Newton's limit (A14a.21)", ArithmeticError)  # A14a.17
        nx, ny = (max(3, round(side / h) - 1) for side in self.size)
        h = self.size[0] / (nx + 1)
        enforce("A14a.17", abs(self.size[1] / (ny + 1) - h) <= 0.5 * h, "the frame's sides hold whole spacings",
                ValueError, lift=PRECONDITION)  # A14a.17
        self.grid = plane.PlaneGrid(self.origin_place[0] + h, self.origin_place[1] + h, h, nx, ny)
        self.step_size = self.tick if self.tick is not None else 0.1 * self.hbar / (p * p / (2.0 * self.mass))

    def advance_to(self, time):
        """The steps due by the scene's time, each of step_size (a step is taken only whole)."""
        if self.start is None:
            return
        if self.theory is None:
            self._decide()
        due = math.floor((time.value - self.origin) / self.step_size + 1e-9)
        if due <= self.steps:
            return
        if self.ball is not None:
            self.ball = plane.newton_flight(self.walls, self._frame(), self.ball, self.mass,
                                            (due - self.steps) * self.step_size, self.step_size)
        else:
            self.psi = self.stepper.advance(self.psi, due - self.steps)
        self.steps = due

    def _frame(self):
        x, y = self.origin_place
        return (x, y, x + self.size[0], y + self.size[1])

    def reading(self, line=None):
        """The reading now: the theory and the edge, and for the grid the norm, <T> + <V>, the moments, a coarse
        |psi|^2 for a picture, and the share past the line x = line where given; for Newton the ball."""
        if self.theory is None:
            self._decide()
        out = {"name": self.name, "time": self.steps * self.step_size, "theory": self.theory, "frame": self._frame(),
               "walls": [list(w) for w in self.walls], "tick": self.step_size,
               "spacing": self.grid.h if self.grid else None,
               "points": [self.grid.nx, self.grid.ny] if self.grid else None,
               "handover": self.handover, "hbar": self.hbar, "mass": self.mass,
               "wavelength": 2.0 * math.pi * self.hbar / max(math.hypot(*self.start[2]), 1e-300),
               "sampling_error": 0.5 * self.grid.h if self.grid else None}
        if self.ball is not None:
            out.update(place=list(self.ball["place"]), momentum=list(self.ball["momentum"]), norm=1.0,
                       energy=sum(p * p for p in self.ball["momentum"]) / (2.0 * self.mass), drift=0.0)
            return PlaneReading(**out)
        g, psi = self.grid, self.stepper.outer(self.psi)
        kinetic, potential = plane.energy(g, psi, self.potential, self.mass, self.hbar)
        total = kinetic + potential
        drift = (total - self.first["energy"]) / self.first["kinetic"]
        enforce("A14a.18", abs(drift) <= plane.ENERGY_TOLERANCE, f"the wave plane {self.name!r} moved <H> by "
                f"{drift:.3g} of <T>, above the tolerance {plane.ENERGY_TOLERANCE}: halve its tick",
                ArithmeticError)  # A14a.18
        moments = plane.moments(g, psi, self.hbar)
        stride = max(1, math.ceil(max(g.nx, g.ny) / DENSITY_SIDE))
        density = [[abs(psi[j * g.nx + i]) ** 2 for i in range(0, g.nx, stride)] for j in range(0, g.ny, stride)]
        out.update(place=[moments["x"], moments["y"]], momentum=[moments["px"], moments["py"]],
                   spread=[moments["sigma_x"], moments["sigma_y"]], norm=plane.norm(g, psi), energy=total,
                   kinetic=kinetic, drift=drift, density=density, stride=stride,
                   past=None if line is None else plane.share_beyond(g, psi, line))
        return PlaneReading(**out)


class WavePlaneMixin:
    """The Scene's calls for its wave planes and its own hbar (A14a.17, A14a.20)."""

    @property
    def hbar_value(self):
        """hbar of this world, J s: the exact SI value (A14a.4), or the world's own where set_hbar bent it (A14a.20)."""
        return getattr(self, "_own_hbar", HBAR.value)

    def set_hbar(self, hbar):
        """A "what if" universe with Planck's reduced constant at hbar, chosen before a run; flagged (A14a.20). The wave
        planes, their packets' wavelengths and the tree's classical-limit parameter read it."""
        value = require(hbar, ACTION, "Planck's reduced constant").value
        enforce("A14a.20", value > 0.0, f"hbar is above zero, not {value!r}", ValueError,
                lift=PRECONDITION)  # A14a.20
        enforce("A14a.20", all(s.theory is None for s in self.systems() if isinstance(s, WavePlane)),
                "hbar is chosen before a run", ValueError, lift=PRECONDITION)  # A14a.20
        self._own_hbar = value

    def add_wave_plane(self, name, mass, origin, size, extent, horizon, per_wavelength=None, tick=None, share=None):
        """A particle of this mass on a table of sides `size` from its corner `origin`, psi = 0 on its frame (A14a.3,
        A14a.17); the grid's spacing and its step are derived from the packet and the world's hbar (WavePlane._grid),
        per_wavelength points to a wavelength (10 where not given), the tick where given. extent and horizon are the L
        and t of the tree's edge hbar t/(m L^2), which every reading reports; share, where given, opts in to the
        hand-off, below it Newton moves the ball (A14a.21); where not given the grid steps the wave at every hbar."""
        m = require(mass, KILOGRAM, "a mass").value
        corner = _components(origin, METRE, "the table's corner")
        sides = _components(size, METRE, "the table's sides")
        enforce("A14a.17", len(corner) == 2 and len(sides) == 2 and min(sides) > 0.0,
                "a wave plane has a corner and two sides above zero", ValueError, lift=PRECONDITION)  # A14a.17
        dt = None if tick is None else require(tick, SECOND, "a wave step").value
        enforce("A14a.18", dt is None or dt > 0.0, f"a wave's step is surely positive, not {dt!r}", ValueError,
                lift=PRECONDITION)  # A14a.18
        count = 10 if per_wavelength is None else int(getattr(per_wavelength, "value", per_wavelength))
        enforce("A14a.17", count >= 6, f"a grid holds at least 6 points a wavelength, not {count}", ValueError,
                lift=PRECONDITION)  # A14a.17
        size_l = require(extent, METRE, "the extent L of the tree's edge").value
        span = require(horizon, SECOND, "the horizon t of the tree's edge").value
        level = None if share is None else require(share, DIMENSIONLESS, "a share").value
        return self.add_system(WavePlane(self, name, corner, sides, m, count, dt, size_l, span, level))

    def wave_plane(self, name):
        system = self.system(name)
        if not isinstance(system, WavePlane):
            raise ValueError(f"{name!r} is not a wave plane")
        return system

    def add_plane_wall(self, name, low, high, height):
        """A wall on the wave plane name: V = height over the rectangle from low to high (A14a.15, A14a.17)."""
        self.wave_plane(name).add_wall(_components(low, METRE, "a wall's low corner"),
                                       _components(high, METRE, "a wall's high corner"),
                                       require(height, JOULE, "a wall's height").value)

    def start_plane_packet(self, name, centre, width, momentum):
        """A Gaussian packet of width sigma at centre with mean momentum, on the wave plane name (A14a.1)."""
        self.wave_plane(name).start_packet(_components(centre, METRE, "the packet's centre"),
                                           require(width, METRE, "a packet's width").value,
                                           _components(momentum, NEWTON_SECOND, "a packet's momentum"))

    def plane_reading(self, name, line=None):
        """The wave plane name at the scene's time (A14a.17, A14a.21)."""
        self.wave_plane(name).advance_to(self.time)
        return self.wave_plane(name).reading(line)
