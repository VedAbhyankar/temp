"""A dye grid in the Scene: the engine's concentration field of Tier 13a, on the scene's clock.

The grid holds c(x, t) in kg/m^3 at uniform places, as Tier 13a's engine does, and is held as a
statistical system beside the bodies and the walkers (A12.66). Each tick of the grid, of length
dt, takes the current's first-order upwind step when its speed is not zero (A13a.1.1, A13a.1.3),
then one diffusion step by the named scheme (A13a.0.2 to A13a.0.4). The diffusion's ends pass
no dye (A13a.0.1); the current's step wraps its last face to the first place (A13a.1.2), so a
grid with a current keeps its dye off both ends for either rule to describe it. A grid's clock is in whole ticks: the grid stands at the last whole tick at or
before the scene's time.

add_field refuses a grid whose explicit step is past its stability bound (A13a.0.3) or whose
current's Courant number is past one (A13a.1.1); set_field_speed refuses the same Courant bound
for a new speed, from the scene's present moment on. reset returns the grid to the profile and
speed it was made with (A12.67).

The calls a preset and the sandbox make are GridFieldMixin's; the Scene inherits them.
"""

import math

from engine.tier0_kinematics_scalar.quantity import (
    METRE,
    METRE_PER_SECOND,
    SECOND,
    Quantity,
    require,
)
from engine.tier12_thermodynamics.units import KILOGRAM_PER_CUBIC_METRE
from engine.tier13a_continuum import advection, diffusion
from engine.tier13a_continuum.advection import CFL_TOLERANCE

SQUARE_METRE_PER_SECOND = METRE**2 / SECOND  # a diffusivity
SCHEMES = tuple(diffusion.STEPS)  # "explicit" and "crank_nicolson" (A13a.0.3, A13a.0.4)


class GridField:
    """A dye grid of concentrations on uniform places, advanced in whole ticks (A13a.0.1)."""

    kind = "dye grid"

    def __init__(self, name, values, dx, dt, diffusivity, speed, scheme, centre, signs=diffusion.POSITIVE):
        self.name, self.scheme, self.signs = name, scheme, signs  # signs: the universe's A13a.0.2
        self.dx, self.dt, self.diffusivity = dx, dt, diffusivity
        self.centre = centre.value  # the place of the window's middle, in metres
        self.initial_profile = list(values)
        self.initial_speed = speed.value
        self.r = diffusion.diffusion_number(diffusivity.value, dt.value, dx.value, signs)  # A13a.0.2, as the universe has it
        self.reset()

    def begin(self, time):
        self.origin = time.value

    def reset(self):
        """The profile and the speed as the grid was made, from its first tick (A12.67)."""
        self.c = list(self.initial_profile)
        self.speed = self.initial_speed
        self.ticks = 0

    def advance_to(self, time):
        """Every whole tick due by `time` (A12.66)."""
        due = math.floor((time.value - self.origin) / self.dt.value + 1e-9)
        while self.ticks < due:
            self._tick()

    def _tick(self):
        dx, dt = self.dx.value, self.dt.value
        if self.speed != 0.0:  # A13a.1.1, A13a.1.3: the current's upwind step, then the diffusion
            self.c = advection.upwind_step(self.c, self.speed, dx, dt)
        if self.scheme == "explicit":  # A13a.0.2, A13a.0.3: the explicit step reads the universe's sign
            self.c = diffusion.explicit_step(self.c, self.r, self.signs)
        else:  # A13a.0.4: Crank-Nicolson keeps r above zero in every universe
            self.c = diffusion.crank_nicolson_step(self.c, self.r)
        self.ticks += 1

    def time(self):
        """The grid's own clock: its whole ticks, in seconds."""
        return Quantity(self.ticks * self.dt.value, SECOND)


def _profile(values):
    """The profile as plain numbers, each a density in kg/m^3, at least two places (A13a.0.1)."""
    if len(values) < 2:  # A13a.0.1: a grid of two or more places
        raise ValueError(f"a grid of two or more places, not {len(values)}")
    return [require(v, KILOGRAM_PER_CUBIC_METRE, "a concentration").value for v in values]


def _check_courant(speed, dt, dx):
    """The Courant number at the largest speed and time step, over the smallest spacing,
    at most one (A13a.1.1)."""
    largest = max(abs(speed.lower), abs(speed.upper))  # A13a.1.1: the speed's whole range
    courant = advection.courant_number(largest, dt.upper, dx.lower)
    if courant > 1.0 + CFL_TOLERANCE:  # A13a.1.1: |u| dt / dx at most one
        raise ValueError(
            f"the current's Courant number |u| dt / dx must be at most 1 (A13a.1.1), not {courant:.6g} "
            f"for speed {speed.value:.6g} m/s, dt {dt.value:.6g} s, dx {dx.value:.6g} m"
        )


class GridFieldMixin:
    """The Scene's calls for dye grids."""

    def add_field(self, name, profile, dx, dt, diffusivity, speed=None, scheme="crank_nicolson",
                  centre=None):
        """A dye grid `name` of concentrations `profile` (kg/m^3 at each place), spaced `dx`,
        stepped every `dt`, diffusing with `diffusivity` and carried at `speed` (zero unless
        given) by the named `scheme`: "crank_nicolson" or "explicit" (A13a.0.2 to A13a.0.4).
        Its window is centred on `centre` (zero unless given), so that a current can carry the
        dye across it."""
        values = _profile(profile)
        dx = require(dx, METRE, "a spacing")
        centre = Quantity(0.0, METRE) if centre is None else require(centre, METRE, "a window's centre")
        if dx.lower <= 0.0:  # A13a.0.1: a spacing above zero
            raise ValueError(f"a spacing above zero, not {dx!r}")
        dt = self._checked_tick(dt, "a grid's time step")  # A12.66: a tick surely above zero
        diffusivity = require(diffusivity, SQUARE_METRE_PER_SECOND, "a diffusivity")
        signs = self.rule("A13a.0.2")  # A13a.0.2, as the universe has it: D above zero, or of either sign
        if diffusivity.lower <= 0.0 and (signs == diffusion.POSITIVE or diffusivity.upper >= 0.0):  # A13a.0.2
            raise ValueError(f"a diffusivity {'above zero' if signs == diffusion.POSITIVE else 'surely not zero'}, "
                             f"not {diffusivity!r} (A13a.0.2)")
        if diffusivity.upper < 0.0 and scheme != "explicit":  # A13a.0.4: Crank-Nicolson's r stays above zero
            raise ValueError("a diffusivity below zero runs the explicit scheme alone: Crank-Nicolson's r stays "
                             "above zero (A13a.0.4)")
        if speed is None:
            speed = Quantity(0.0, METRE_PER_SECOND)
        speed = require(speed, METRE_PER_SECOND, "a current's speed")
        if scheme not in SCHEMES:  # A13a.0.3, A13a.0.4: the schemes named here, no others
            raise ValueError(f"a scheme of {sorted(SCHEMES)}, not {scheme!r}")
        r = diffusion.diffusion_number(max(abs(diffusivity.lower), abs(diffusivity.upper)), dt.upper, dx.lower)
        if scheme == "explicit" and r > 0.5:  # A13a.0.3: dt <= dx^2 / (2 D), that is r <= 1/2
            raise ValueError(
                f"the explicit scheme is stable only for r = D dt / dx^2 at most 1/2 (A13a.0.3), not {r:.6g}"
            )
        _check_courant(speed, dt, dx)  # A13a.1.1: refused at the call, before the grid exists
        grid = GridField(name, values, dx, dt, diffusivity, speed, scheme, centre, signs)
        return self.add_system(grid)

    def set_field_speed(self, name, speed):
        """Set a dye grid's current to `speed` from the scene's present moment (A13a.1.1). The
        grid is first brought to the present at its old speed; a speed past the Courant bound
        is refused and the grid is left as it was."""
        grid = self._dye_grid(name)
        speed = require(speed, METRE_PER_SECOND, "a current's speed")
        _check_courant(speed, grid.dt, grid.dx)  # A13a.1.1: refused before the grid moves
        grid.advance_to(self.time)
        grid.speed = speed.value

    def grid_fields(self):
        """The names of the scene's dye grids, in the order added (A12.66)."""
        return [s.name for s in self.systems() if s.kind == GridField.kind]

    def field_profile(self, name):
        """A dye grid as its readings: its places x, its concentrations c(x) in kg/m^3, its own
        time, its speed and its total dye, the sum c dx in kg/m^2 (A13a.0.1)."""
        grid = self._dye_grid(name)
        dx = grid.dx.value
        places = diffusion.positions(len(grid.c), dx)
        return {
            "x": [Quantity(grid.centre + x, METRE) for x in places],
            "c": [Quantity(c, KILOGRAM_PER_CUBIC_METRE) for c in grid.c],
            "time": grid.time(),
            "speed": Quantity(grid.speed, METRE_PER_SECOND),
            "mass": Quantity(diffusion.mass(grid.c, dx), KILOGRAM_PER_CUBIC_METRE * METRE),
        }

    def _dye_grid(self, name):
        system = self.system(name)  # KeyError if the scene holds no system of this name
        if not isinstance(system, GridField):
            raise ValueError(f"the system {name!r} is not a dye grid")
        return system
