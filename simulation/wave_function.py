"""The Scene's wave function: one particle on a uniform grid of Tier 14a's, stepped by Crank-Nicolson on the scene's
clock and read in the sandbox's views (slice 14a.3 of docs/plans/phase_a_rest.md; A14a.13 to A14a.15).

A wave function is added by its grid, its mass and a named potential, and started as a Gaussian packet. Each scene step
takes the Crank-Nicolson steps that are due on the scene's clock (A14a.13), each checked against the counted rounding
budget (A14a.2) and carrying its l2 radius (schrodinger.crank_nicolson_step_with_bound). A reading is computed on demand,
from the stored amplitudes: the norm and the mean place with their proven ranges (observables, A14a.1), and the momentum
view through the radix-2 FFT of Tier 14a (fft_float, A14a.14). Nothing here computes a wave's evolution itself.

Derivation: docs/tier_notes/tier14a.md, "The wave in the Scene".
"""

import math

from engine.tier0_kinematics_scalar.enforcement import PRECONDITION, enforce
from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS, METRE, SECOND, Quantity, require
from engine.tier2_dynamics.units import KILOGRAM
from engine.tier3_energy.units import JOULE
from engine.tier4_momentum.units import NEWTON_SECOND
from engine.tier14a_waves_of_matter.constants import HBAR
from engine.tier14a_waves_of_matter.errors import norm_budget
from engine.tier14a_waves_of_matter.fft import fft_float
from engine.tier14a_waves_of_matter.grid import Grid
from engine.tier14a_waves_of_matter.observables import mean_position, norm_range, norm_squared, spread
from engine.tier14a_waves_of_matter.schrodinger import StepBudgetError, crank_nicolson_step_with_bound

SHAPES = ("free", "box", "step", "barrier", "harmonic")  # A14a.15: the named potentials the Scene offers
SHAPE_PARAMETERS = {
    "free": (),
    "box": ("low", "high", "depth"),  # V = 0 between low and high, depth outside (a well with walls of finite height)
    "step": ("at", "height"),  # V = height beyond the place at
    "barrier": ("low", "high", "height"),  # V = height between low and high
    "harmonic": ("centre", "omega"),  # V = m omega^2 (x - centre)^2 / 2
}
FREQUENCY = DIMENSIONLESS / SECOND  # 1/s, the harmonic oscillator's angular frequency


def _power_of_two(n):
    return n >= 1 and n & (n - 1) == 0


def _length(value, role):
    return require(value, METRE, role).value


def _energy(value, role):
    return require(value, JOULE, role).value


def potential_values(grid, shape, mass, parameters):
    """V_j at each point of the grid, in J, for the named shape (A14a.15).

    The shape is sampled at the points: an edge of the shape falls between two points, and the sampling moves it by at
    most half a spacing (sampling_error below), which the reading carries as the model error of the potential."""
    enforce("A14a.15", shape in SHAPES, f"the potential is one of {SHAPES}, not {shape!r}", ValueError,
            lift=PRECONDITION)  # A14a.15: the named shapes
    needed = SHAPE_PARAMETERS[shape]
    enforce("A14a.15", set(parameters) == set(needed),
            f"the {shape} potential takes {needed}, not {tuple(sorted(parameters))}", ValueError,
            lift=PRECONDITION)  # A14a.15
    x = grid.points()
    if shape == "free":
        return [0.0] * grid.n
    if shape == "harmonic":
        centre = _length(parameters["centre"], "the oscillator's centre")
        omega = require(parameters["omega"], FREQUENCY, "an angular frequency").value
        return [0.5 * mass * omega * omega * (v - centre) ** 2 for v in x]
    if shape == "step":
        at = _length(parameters["at"], "the step's place")
        height = _energy(parameters["height"], "the step's height")
        return [height if v > at else 0.0 for v in x]
    low = _length(parameters["low"], "the shape's low edge")
    high = _length(parameters["high"], "the shape's high edge")
    enforce("A14a.15", low < high, f"a shape's low edge {low!r} lies below its high edge {high!r}", ValueError,
            lift=PRECONDITION)  # A14a.15
    if shape == "box":
        depth = _energy(parameters["depth"], "the box's depth")
        return [0.0 if low <= v <= high else depth for v in x]
    height = _energy(parameters["height"], "the barrier's height")
    return [height if low <= v <= high else 0.0 for v in x]


def sampling_error(grid):
    """The model error of sampling a shape's edges at the points: half a spacing, in metres (A14a.15)."""
    return 0.5 * grid.dx


def packet_values(grid, mass, centre, width, momentum):
    """psi(x) = (2 pi sigma^2)^(-1/4) exp(-(x - c)^2 / 4 sigma^2) exp(i p x / hbar), normalised on the grid (A14a.1).

    Refused where the packet's probability beyond a wall, the wall one spacing beyond each end point (A14a.3), exceeds
    the counted budget: the grid's psi = 0 at the walls would otherwise cut the packet (its closed-form tail is the
    Gaussian's, one half erfc(d / sigma sqrt 2) on each side)."""
    enforce("A14a.1", width > 0.0, f"a packet's width is positive, not {width!r}", ValueError,
            lift=PRECONDITION)  # A14a.1
    raw = []
    for v in grid.points():
        envelope = (2.0 * math.pi * width * width) ** -0.25 * math.exp(-((v - centre) ** 2) / (4.0 * width * width))
        raw.append(complex(envelope * math.cos(momentum * v / HBAR.value), envelope * math.sin(momentum * v / HBAR.value)))
    total = math.fsum(abs(z) ** 2 for z in raw) * grid.dx
    tails = 0.0
    for wall in (grid.x0 - grid.dx, grid.position(grid.n - 1) + grid.dx):  # A14a.3: the walls beyond the end points
        distance = abs(wall - centre)
        tails += 0.5 * math.erfc(distance / (width * math.sqrt(2.0)))
    enforce("A14a.3", tails <= norm_budget(grid.n),
            f"the packet's probability beyond the walls is {tails!r}, above the counted budget "
            f"{norm_budget(grid.n)!r}: widen the grid", ValueError, lift=PRECONDITION)  # A14a.3
    scale = 1.0 / math.sqrt(total)
    return [z * scale for z in raw]


def _float_norm(grid, psi):
    """sum dx |psi_j|^2 in binary64, the guard of each step's drift (A14a.2)."""
    return math.fsum(abs(z) ** 2 for z in psi) * grid.dx


def momentum_view(grid, psi):
    """The momentum distribution of psi through the radix-2 FFT (A14a.14).

    The transform y_k = sum_j exp(-2 pi i j k / n) psi_j has its index k at the momentum 2 pi hbar k' / (n dx), with
    k' = k below n/2 and k' = k - n above (the packet's e^(i p x / hbar) peaks at k' = p dx n / (2 pi hbar)). The
    probability at k is |y_k|^2 over the sum of |y_k|^2 (Parseval: that sum is n times the grid's norm). Returns the
    momenta in kg m/s, the probabilities, and their mean and spread, as binary64 numbers: a labelled estimate. The
    float transform's error is bounded by Tier 14a's fft_error_bound, which the reading does not yet carry (A14a.14)."""
    n = grid.n
    transform = fft_float(psi)
    weights = [abs(y) ** 2 for y in transform]
    total = math.fsum(weights)
    step = 2.0 * math.pi * HBAR.value / (n * grid.dx)
    momenta = [step * (k if k < n // 2 else k - n) for k in range(n)]
    probability = [w / total for w in weights]
    mean = math.fsum(p * q for p, q in zip(momenta, probability))
    variance = math.fsum((p - mean) ** 2 * q for p, q in zip(momenta, probability))
    return {
        "momenta": momenta,
        "probability": probability,
        "mean": mean,
        "spread": math.sqrt(max(variance, 0.0)),
        "step": step,
        "nyquist": math.pi * HBAR.value / grid.dx,  # A14a.14: the momenta a grid of spacing dx can hold, |p| < pi hbar / dx
    }


class WaveReading:
    """Everything a sandbox draws or shows of a wave function at one time (A14a.1, A14a.14, A14a.15)."""

    def __init__(self, **fields):
        self.__dict__.update(fields)


class WaveFunction:
    """One particle's wave function on a grid, with its potential and its packet, held in the Scene as a system."""

    kind = "wave function"

    def __init__(self, name, grid, mass, potential, step, shape, parameters):
        self.name, self.grid, self.mass, self.potential = name, grid, mass, potential
        self.step_size, self.shape, self.parameters = step, shape, dict(parameters)
        self.origin = 0.0
        self.start = None
        self.psi = None
        self.radius = 0.0
        self.steps = 0

    def begin(self, time):
        self.origin = time.value

    def reset(self):
        self.psi = None if self.start is None else list(self.start)
        self.radius, self.steps = 0.0, 0

    def start_packet(self, centre, width, momentum):
        self.start = packet_values(self.grid, self.mass, centre, width, momentum)
        self.reset()

    def advance_to(self, time):
        """The Crank-Nicolson steps due by the scene's time, each of step_size (A14a.13): a step is taken only whole."""
        if self.psi is None:
            return
        due = math.floor((time.value - self.origin) / self.step_size + 1e-9)
        while self.steps < due:
            self._step()

    def _step(self):
        before = _float_norm(self.grid, self.psi)
        psi, bound = crank_nicolson_step_with_bound(self.grid, self.psi, self.potential, self.mass, self.step_size)
        after = _float_norm(self.grid, psi)
        if abs(after - before) > norm_budget(self.grid.n) * before:  # A14a.2: the step's drift is counted
            raise StepBudgetError(f"step {self.steps + 1} changed the norm from {before!r} to {after!r} (A14a.2)")
        self.psi = psi
        self.radius = (Quantity(self.radius) + Quantity(bound)).upper
        self.steps += 1

    def reading(self):
        enforce("A14a.1", self.psi is not None, f"the wave function {self.name!r} has no packet yet (A14a.1)",
                ValueError, lift=PRECONDITION)  # A14a.1
        grid, psi, radius = self.grid, self.psi, self.radius
        place = mean_position(grid, psi, radius)
        width = spread(grid, psi, radius)
        momentum = momentum_view(grid, psi)
        return WaveReading(
            name=self.name,
            steps=self.steps,
            time=self.steps * self.step_size,
            x=grid.points(),
            density=[abs(z) ** 2 for z in psi],
            phase=[math.atan2(z.imag, z.real) for z in psi],
            norm=norm_range(grid, psi, radius),  # A14a.1: the dx-weighted norm, as a range
            norm_squared=norm_squared(grid, psi, radius),  # A14a.1: the probability, as a range
            mean_place=place.value,
            mean_place_range=place,
            spread_place=width.value,
            spread_place_range=width,
            mean_momentum=momentum["mean"],
            spread_momentum=momentum["spread"],
            momenta=momentum["momenta"],
            momentum_probability=momentum["probability"],
            momentum_step=momentum["step"],
            nyquist=momentum["nyquist"],
            potential=list(self.potential),
            sampling_error=sampling_error(grid),  # A14a.15: the edges' model error, in metres
            radius=radius,  # A14a.2: the l2 radius carried by the stored state
        )


class WaveFunctionMixin:
    """The Scene's calls for its wave functions (A14a.13)."""

    def add_wave_function(self, name, mass, origin, spacing, points, step, shape="free", **parameters):
        """A particle of this mass on `points` grid points from origin, spaced by spacing, under the named shape's
        potential; its Crank-Nicolson steps are of size step on the scene's clock (A14a.13).

        points must be a power of two, so that the momentum view is the radix-2 FFT (A14a.12)."""
        require(mass, KILOGRAM, "a mass")
        x0 = _length(origin, "the grid's first point")
        dx = require(spacing, METRE, "a grid spacing").value
        dt = require(step, SECOND, "a wave step").value
        enforce("A14a.12", _power_of_two(points),
                f"the grid's points {points} are a power of two, for the momentum view", ValueError,
                lift=PRECONDITION)  # A14a.12
        enforce("A14a.13", dt > 0.0, f"a wave's step is surely positive, not {dt!r}", ValueError,
                lift=PRECONDITION)  # A14a.13
        grid = Grid(x0, dx, points)
        potential = potential_values(grid, shape, mass.value, parameters)
        return self.add_system(WaveFunction(name, grid, mass.value, potential, dt, shape, parameters))

    def wave_function(self, name):
        system = self.system(name)
        if not isinstance(system, WaveFunction):
            raise ValueError(f"{name!r} is not a wave function")
        return system

    def start_packet(self, name, centre, width, momentum):
        """A Gaussian packet of width sigma, centred at centre with mean momentum, on the wave function name (A14a.1)."""
        self.wave_function(name).start_packet(
            _length(centre, "the packet's centre"),
            require(width, METRE, "a packet's width").value,
            require(momentum, NEWTON_SECOND, "a packet's momentum").value,
        )

    def wave_reading(self, name):
        """What the sandbox shows of the wave function name at the scene's time (A14a.1, A14a.14)."""
        self.wave_function(name).advance_to(self.time)
        return self.wave_function(name).reading()
