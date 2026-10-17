"""Tier 17a's calculator preset: the Casimir energy of a 1+1 lattice field against
-pi hbar c / (24 L) at N = 200, 400 and 800, and the 3D plates' pressure at one micrometre.

The figures are closed forms (simulation.casimir_readings, A17a.1). The scene draws a six-site
chain of Tier 9, its springs scaled so that sqrt(k/m) = 10 per second: the field's own c / a is
3 x 10^17 per second, a step of 10^-18 s, and the mode shapes are the same at any scale.
"""

from engine.tier0_kinematics_scalar.quantity import METRE, SECOND, decimal
from engine.tier1_vectors.vector import Vector2
from engine.tier2_dynamics.units import KILOGRAM
from engine.tier9_oscillation.units import STIFFNESS
from simulation.presets.preset import Preset


def _chain(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("1e-3", SECOND))
    scene.set_integrator("velocity verlet")
    start = Vector2(decimal("0", METRE), decimal("0", METRE))
    end = Vector2(decimal("3", METRE), decimal("0", METRE))
    scene.add_chain(
        "Lattice field",
        6,
        start,
        end,
        decimal("1", KILOGRAM),
        decimal("100", STIFFNESS),
        ends="fixed",
    )
    scene.stop_at_time(decimal("2e-3", SECOND))


TIER17A_PRESETS = [
    Preset(
        "CASIMIR_LATTICE",
        "The Casimir energy of a lattice field",
        "A free scalar field on a 1+1 lattice of 200, 400 and 800 sites, its vacuum energy from "
        "its normal modes less the bulk and surface terms, against -pi hbar c / (24 L); and the "
        "3D plates' pressure at one micrometre.",
        _chain,
        focus=None,
        view="systems",
        tier="17a",
    ),
]
