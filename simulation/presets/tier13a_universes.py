"""Tier 13a's alternate universes: each a Scene switch on the assumption it bends (A0.43), a logged re-opening of 13a.

- DIFFUSION_RUN_BACKWARDS: A13a.0.2 bent to a diffusivity of either sign; the dye grid of DYE_SPREADS with D below zero,
  stepped by the explicit scheme until its values leave every bound.
- VORTEX_WITHOUT_THE_PROJECTION: A13a.2.1 bent off; the periodic vortex carried by its own velocity, nothing removing
  the divergence, read until it passes 1 per second (the vortex's own velocity gradient).
- CAVITY_OF_NEGATIVE_VISCOSITY: A13a.2.2 bent to a viscosity of either sign; the lid-driven cavity at Re = -100.

Build calls only the Scene's public methods, the calls the sandbox's controls make.
"""

from engine.tier0_kinematics_scalar.quantity import METRE_PER_SECOND, SECOND, Quantity, decimal
from simulation.grid_field import SQUARE_METRE_PER_SECOND
from simulation.presets.preset import Preset
from simulation.presets.tier13a_diffusion import DX, drop

BACKWARD_D = decimal("-4.25e-10", SQUARE_METRE_PER_SECOND)  # m²/s: fluorescein's D with its sign reversed
BACKWARD_CELLS = 200  # places: 4 mm at 20 um, the drop's spread 10 places at the start
BACKWARD_TICK = decimal("0.375", SECOND)  # r = D dt / dx² = -0.398: inside |r| <= 1/2, the explicit step is taken (A13a.0.3)
BACKWARD_STOP = decimal("22.5", SECOND)  # 60 steps: the largest |c| is six orders above the start's peak, past BLOW_UP
BLOW_UP = 1e6  # the stated bound: the run has blown up once the largest |c| passes a million times the start's peak

NO_PROJECTION_CELLS = 32
NO_PROJECTION_STOP = decimal("1.5", SECOND)  # 15 steps of h / 2: the divergence has passed 1 per second, the vortex's own gradient

NEGATIVE_RE = -100.0
NEGATIVE_RE_STOP = decimal("0.08", SECOND)  # 6 steps: the fastest face is 1.39 m/s; step 7 (0.0887 s) passes the bound (A13a.2.2)


def diffusion_run_backwards(scene):
    scene.bend("A13a.0.2", "either")
    scene.add_field("Fluorescein grid, D below zero", drop(0.0, cells=BACKWARD_CELLS), DX, BACKWARD_TICK, BACKWARD_D,
                    scheme="explicit")  # fmt: skip
    scene.stop_at_time(BACKWARD_STOP)


def vortex_without_the_projection(scene):
    scene.bend("A13a.2.1", False)
    scene.add_flow("Taylor-Green vortex, no projection", kind="taylor_green", n=NO_PROJECTION_CELLS)
    scene.stop_at_time(NO_PROJECTION_STOP)


def cavity_of_negative_viscosity(scene):
    scene.bend("A13a.2.2", "either")
    scene.add_flow("Lid-driven cavity, Re = -100", kind="cavity", n=24, Re=NEGATIVE_RE,
                   lid=Quantity(1.0, METRE_PER_SECOND))  # fmt: skip
    scene.stop_at_time(NEGATIVE_RE_STOP)


TIER13A_UNIVERSE_PRESETS = [
    Preset(
        "DIFFUSION_RUN_BACKWARDS",
        "Diffusion run backwards (a diffusivity below zero)",
        "The drop of fluorescein on 200 places, with the diffusivity's sign reversed (D = -4.25 × 10⁻¹⁰ m²/s) and the "
        "explicit step at r = -0.398: the drop narrows as a Gaussian for about 12 s, and the grid's highest mode, "
        "growing by 1 + 4 |r| sin² each step, takes over; the values leave every bound by 22.5 s.",
        diffusion_run_backwards,
        focus="Fluorescein grid, D below zero",
        view="systems",
        tier="13a",
    ),
    Preset(
        "VORTEX_WITHOUT_THE_PROJECTION",
        "The vortex without the pressure projection",
        "The periodic vortex of TAYLOR_GREEN_PROJECTED carried by its own velocity, with no projection step: its divergence "
        "grows from rounding to over 4 per second, past the vortex's own velocity gradient of 1 per second, in 1.5 s.",
        vortex_without_the_projection,
        focus="Taylor-Green vortex, no projection",
        view="systems",
        tier="13a",
    ),
    Preset(
        "CAVITY_OF_NEGATIVE_VISCOSITY",
        "The cavity at a viscosity below zero (Re = -100)",
        "The lid-driven cavity of LID_DRIVEN_CAVITY at Re = -100 on 24 by 24 places: the viscous term steepens the "
        "velocity in place of smoothing it, the fastest face passes the lid's speed by 0.063 s, and the seventh step, at "
        "0.0887 s, is refused: the explicit bound read at the fastest face is passed.",
        cavity_of_negative_viscosity,
        focus="Lid-driven cavity, Re = -100",
        view="systems",
        tier="13a",
    ),
]
