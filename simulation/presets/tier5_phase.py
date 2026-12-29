"""Tier 5's presets of phase space: one oscillator's patch of starting states carried by four
maps (A5.44).

A glider of 1 kg on a level air track, seen from above, tied to the origin by a 100 N/m
spring of zero rest length: w = 10 rad/s, a period of 0.6283 s. The Earth's pull is across
the plane and the track's push balances it, so neither enters the motion along the track.
The glider starts 0.1 m out at rest, and a square of starting states, 0.04 m by 0.4 kg m/s,
is carried by forward Euler, symplectic Euler, the leapfrog and RK4, each at a step of
0.025 s, h w = 0.25: a step forty times the run's own, so that a step's shears can be seen.
The glider's own run is stepped by velocity Verlet every millisecond.
"""

from mathematics.core.quantity import METRE, METRE_PER_SECOND, SECOND, decimal
from mathematics.geometry.vector import Vector2
from mathematics.core.units_dynamics import KILOGRAM
from mathematics.core.units_oscillation import STIFFNESS
from simulation.presets.programs import from_programs


def _glider(scene, method, cubic=None):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.001", SECOND))
    scene.set_integrator("velocity verlet")
    glider = scene.add_body(
        "Glider",
        x=Vector2(decimal("0.1", METRE), 0.0 * METRE),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=decimal("1", KILOGRAM),
    )
    scene.add_spring(
        "Spring",
        glider.id,
        decimal("100", STIFFNESS),
        anchor=Vector2(0.0 * METRE, 0.0 * METRE),
        rest_length=0.0 * METRE,
        cubic=cubic,
    )
    scene.show_phase_patch(
        glider.id,
        decimal("0.02", METRE),
        decimal("0.2", KILOGRAM * METRE_PER_SECOND),
        method=method,
        step=decimal("0.025", SECOND),
        steps=25,
    )
    scene.stop_at_time(decimal("0.625", SECOND))


TIER5_PHASE_PRESETS = from_programs(
    5,
    (
        "PHASE_PATCH_EULER",
        "PHASE_PATCH_SYMPLECTIC_EULER",
        "PHASE_PATCH_LEAPFROG",
        "PHASE_PATCH_RK4",
        "PHASE_PATCH_STIFFENING_SPRING",
    ),
)
