"""Tier 13a.0's preset: a drop of fluorescein spreading in water, followed as walkers.

The walkers are the particle picture of tier 12's Brownian grains, at fluorescein's diffusion
constant D = 4.25 × 10⁻¹⁰ m²/s (Culbertson, Jacobson and Ramsey, Talanta 56, 365 (2002); its
uncertainty is not yet recorded in docs/DATA.md).
Its radius is the Stokes-Einstein radius of that D in water at 298.15 K, a = k T / (6 π η D),
η = 0.89 mPa s: 0.577 nm.

The grid's profile against the Gaussian is in engine/tier13a_continuum/diffusion.py and its
tests; the sandbox does not yet draw a field, so the preset shows the walkers alone.

Build calls only the Scene's public methods, the calls the sandbox's controls make.
"""

from engine.tier0_kinematics_scalar.quantity import METRE, METRE_PER_SECOND, SECOND, decimal
from engine.tier12_thermodynamics.units import KELVIN, PASCAL_SECOND
from simulation.presets.preset import Preset

INTERVAL = decimal("250", SECOND)  # a place marked every 250 s, so the marks fall at 250, 500 and 1000 s


def dye_spreads(scene):
    scene.set_axes(1)
    scene.set_step_size(INTERVAL)
    scene.add_brownian_grains("Fluorescein, 0.577 nm", 10000, decimal("0.577e-9", METRE),
                              decimal("298.15", KELVIN), decimal("0.89e-3", PASCAL_SECOND),
                              INTERVAL, axes=1, seed=13)  # fmt: skip
    scene.stop_at_time(decimal("1000", SECOND))


STREAM_SPEED = decimal("1e-3", METRE_PER_SECOND)  # illustrative: a millimetre a second (A13a.1.1)


def dye_in_a_stream(scene):
    scene.set_axes(1)
    scene.set_step_size(INTERVAL)
    scene.add_brownian_grains("Fluorescein in a stream, 0.577 nm", 10000, decimal("0.577e-9", METRE),
                              decimal("298.15", KELVIN), decimal("0.89e-3", PASCAL_SECOND),
                              INTERVAL, axes=1, seed=13, drift=STREAM_SPEED)  # fmt: skip
    scene.stop_at_time(decimal("1000", SECOND))


TIER13A_PRESETS = [
    Preset(
        "DYE_IN_A_STREAM",
        "A drop of dye carried by a stream",
        "The same 10 000 fluorescein walkers, carried downstream at an illustrative 1 mm/s while "
        "they spread as in still water; each place marked every 250 s on one axis.",
        dye_in_a_stream,
        focus="Fluorescein in a stream, 0.577 nm",
        view="systems",
        tier="13a",
    ),
    Preset(
        "DYE_SPREADS",
        "A drop of dye spreading in water",
        "10 000 fluorescein walkers of radius 0.577 nm in water at 25 C, each place marked "
        "every 250 s on one axis. Their profile is noisy at the one-percent level; the grid's "
        "profile, in tier 13a's diffusion, is within one percent of the Gaussian.",
        dye_spreads,
        focus="Fluorescein, 0.577 nm",
        view="systems",
        tier="13a",
    ),
]
