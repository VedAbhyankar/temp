"""Tier 13a's presets: a drop of fluorescein spreading in water, followed as walkers and as the
grid's concentration c(x, t), and the same drop carried by a stream.

The walkers are the particle picture of tier 12's Brownian grains, at fluorescein's diffusion
constant D = 4.25 × 10⁻¹⁰ m²/s (Culbertson, Jacobson and Ramsey, Talanta 56, 365 (2002); its
uncertainty is not yet recorded in docs/guides/data.md).
Its radius is the Stokes-Einstein radius of that D in water at 298.15 K, a = k T / (6 π η D),
η = 0.89 mPa s: 0.577 nm.

The grid is the field of 13a.0 and 13a.1 held in the Scene (add_field). Its drop is the closed
form of a point release of 1 kg/m² at the origin, RELEASE seconds before the grid starts: the
walkers start from a point, which no grid can hold, so the grid starts from that Gaussian.

Build calls only the Scene's public methods, the calls the sandbox's controls make.
"""

from engine.tier0_kinematics_scalar.quantity import METRE, METRE_PER_SECOND, SECOND, Quantity, decimal
from engine.tier12_thermodynamics.units import KELVIN, KILOGRAM_PER_CUBIC_METRE, PASCAL_SECOND
from engine.tier13a_continuum import diffusion
from simulation.grid_field import SQUARE_METRE_PER_SECOND
from simulation.presets.preset import Preset

D = 4.25e-10  # m²/s, fluorescein in water (Culbertson et al. 2002)
RELEASE = 50.0  # s: the grid's drop is the closed form this long before the grid starts (A13a.0.2)
CELLS = 1000  # the window's places: 20 mm at 20 um, fitted to pure Python's run time
DX = decimal("2e-5", METRE)  # m: 20 um, as in 13a.0 and 13a.1


def drop(window_centre, diffusivity=D, cells=CELLS, dx=DX.value):
    """The grid's drop on its window: 1 kg/m² released at the origin RELEASE s before the start,
    the closed form of 13a.0 at each place (A13a.0.2)."""
    return [
        Quantity(diffusion.gaussian(window_centre + x, diffusivity, RELEASE), KILOGRAM_PER_CUBIC_METRE)
        for x in diffusion.positions(cells, dx)
    ]  # fmt: skip


INTERVAL = decimal("250", SECOND)  # a place marked every 250 s, so the marks fall at 250, 500 and 1000 s
GRID_STEP = decimal("2.5", SECOND)  # the grid's tick: r = D dt / dx² = 2.66, a Crank-Nicolson step (A13a.0.4)


def dye_spreads(scene):
    scene.set_axes(1)
    scene.set_step_size(INTERVAL)
    scene.add_brownian_grains("Fluorescein, 0.577 nm", 10000, decimal("0.577e-9", METRE),
                              decimal("298.15", KELVIN), decimal("0.89e-3", PASCAL_SECOND),
                              INTERVAL, axes=1, seed=13)  # fmt: skip
    scene.add_field("Fluorescein grid", drop(0.0), DX, GRID_STEP,
                    decimal(str(D), SQUARE_METRE_PER_SECOND))  # fmt: skip
    scene.stop_at_time(decimal("1000", SECOND))


COARSE_DX = decimal("5e-4", METRE)  # m: 0.5 mm, about 1.8 places per spread at 1000 s (breakdown: grid too coarse)
COARSE_CELLS = 80  # places: a 40 mm window, 21 spreads at 1000 s on each side
TEN_D = 4.25e-9  # m²/s: ten times fluorescein's D, the sweep's second point (grid only)
TEN_D_STOP = decimal("100", SECOND)  # s: read 150 s after the release, so D t is that of fluorescein at 1500 s


def dye_spreads_coarse_grid(scene):
    scene.set_axes(1)
    scene.set_step_size(INTERVAL)
    scene.add_field("Fluorescein grid, 0.5 mm places", drop(0.0, cells=COARSE_CELLS, dx=COARSE_DX.value),
                    COARSE_DX, GRID_STEP, decimal(str(D), SQUARE_METRE_PER_SECOND))  # fmt: skip
    scene.stop_at_time(decimal("1000", SECOND))


def dye_spreads_ten_times_d(scene):
    scene.set_axes(1)
    scene.set_step_size(decimal("25", SECOND))
    scene.add_field("Fluorescein grid at ten times D", drop(0.0, diffusivity=TEN_D), DX, GRID_STEP,
                    decimal(str(TEN_D), SQUARE_METRE_PER_SECOND))  # fmt: skip
    scene.stop_at_time(TEN_D_STOP)


STREAM_SPEED = decimal("1e-3", METRE_PER_SECOND)  # illustrative: a millimetre a second (A13a.1.1)
STREAM_INTERVAL = decimal("1", SECOND)  # a place marked every second: the span is 15 s
STREAM_TICK = decimal("0.02", SECOND)  # C = u dt / dx = 1: the upwind step is an exact shift (A13a.1.1)
STREAM_CENTRE = 7.5e-3  # m: the window runs from -2.5 mm to 17.5 mm, the drop starts at the origin
STREAM_SPAN = decimal("15", SECOND)  # u t = 15 mm stays inside the window's 17.5 mm


def _dye_in_a_stream(scene, tick):
    scene.set_axes(1)
    scene.set_step_size(STREAM_INTERVAL)
    scene.add_brownian_grains("Fluorescein in a stream, 0.577 nm", 10000, decimal("0.577e-9", METRE),
                              decimal("298.15", KELVIN), decimal("0.89e-3", PASCAL_SECOND),
                              STREAM_INTERVAL, axes=1, seed=13, drift=STREAM_SPEED)  # fmt: skip
    scene.add_field("Fluorescein grid in a stream", drop(STREAM_CENTRE), DX, tick,
                    decimal(str(D), SQUARE_METRE_PER_SECOND), speed=STREAM_SPEED,
                    centre=decimal(str(STREAM_CENTRE), METRE))  # fmt: skip
    scene.stop_at_time(STREAM_SPAN)


def dye_in_a_stream(scene):
    _dye_in_a_stream(scene, STREAM_TICK)


STREAM_TICK_HALF = decimal("0.01", SECOND)  # C = 0.5: the sweep's second point, twice the numerical diffusion
STREAM_TICK_TWO = decimal("0.04", SECOND)  # C = 2: above the Courant bound, so the Scene's check refuses the step


def dye_in_a_stream_half_courant(scene):
    _dye_in_a_stream(scene, STREAM_TICK_HALF)


def dye_in_a_stream_courant_two(scene):
    _dye_in_a_stream(scene, STREAM_TICK_TWO)


TIER13A_PRESETS = [
    Preset(
        "DYE_IN_A_STREAM",
        "A drop of dye carried by a stream",
        "The same 10 000 fluorescein walkers, carried downstream at an illustrative 1 mm/s while "
        "they spread as in still water; each place marked every second for 15 s, and the grid's "
        "profile across a 20 mm window beside them.",
        dye_in_a_stream,
        focus="Fluorescein in a stream, 0.577 nm",
        view="systems",
        tier="13a",
    ),
    Preset(
        "DYE_SPREADS",
        "A drop of dye spreading in water",
        "10 000 fluorescein walkers of radius 0.577 nm in water at 25 C, each place marked "
        "every 250 s on one axis, and the grid's profile across a 20 mm window beside them. "
        "The walkers' profile is noisy at the one-percent level; the grid's profile, in tier "
        "13a's diffusion, is within one percent of the Gaussian.",
        dye_spreads,
        focus="Fluorescein, 0.577 nm",
        view="systems",
        tier="13a",
    ),
    Preset(
        "DYE_SPREADS_COARSE_GRID",
        "A drop of dye on a grid of 0.5 mm places",
        "The same drop of fluorescein on 80 places 0.5 mm apart, a 40 mm window: about 1.8 places per spread at "
        "1000 s, so the grid's peak falls short of the closed form. The breakdown of 13a.0's grid.",
        dye_spreads_coarse_grid,
        focus="Fluorescein grid, 0.5 mm places",
        view="systems",
        tier="13a",
    ),
    Preset(
        "DYE_SPREADS_TEN_TIMES_D",
        "The same drop at ten times the diffusion constant",
        "The grid's drop with D = 4.25 × 10⁻⁹ m²/s, ten times fluorescein's, read at 100 s, 150 s after its "
        "release: its profile is fluorescein's at 1500 s, and the grid matches the closed form to 10⁻⁵ of its peak. "
        "The sweep across D.",
        dye_spreads_ten_times_d,
        focus="Fluorescein grid at ten times D",
        view="systems",
        tier="13a",
    ),
    Preset(
        "DYE_IN_A_STREAM_HALF_COURANT",
        "A drop of dye in a stream, at half the Courant number",
        "The same stream and drop with the step halved to a Courant number of one half: the sweep's second point, "
        "where the upwind scheme's numerical diffusion is about twice the base case's.",
        dye_in_a_stream_half_courant,
        focus="Fluorescein in a stream, Courant 1/2",
        view="systems",
        tier="13a",
    ),
    Preset(
        "DYE_IN_A_STREAM_COURANT_TWO",
        "A drop of dye in a stream past the Courant bound",
        "The same stream and drop with the step doubled to a Courant number of two: the upwind step is refused, and the "
        "refusal is the run's breakdown.",
        dye_in_a_stream_courant_two,
        focus="Fluorescein in a stream, Courant 2",
        view="systems",
        tier="13a",
    ),
]
