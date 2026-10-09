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

from engine.tier0_kinematics_scalar.quantity import METRE, METRE_PER_SECOND, SECOND, decimal
from engine.tier1_vectors.vector import Vector2
from engine.tier2_dynamics.units import KILOGRAM
from engine.tier9_oscillation.units import CUBIC_STIFFNESS, STIFFNESS
from simulation.presets.preset import Preset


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


def patch_euler(scene):
    _glider(scene, "explicit euler")


def patch_symplectic_euler(scene):
    _glider(scene, "symplectic euler")


def patch_leapfrog(scene):
    _glider(scene, "velocity verlet")


def patch_rk4(scene):
    _glider(scene, "rk4")


def patch_stiffening_spring(scene):
    _glider(scene, "velocity verlet", cubic=decimal("10000", CUBIC_STIFFNESS))


TIER5_PHASE_PRESETS = [
    Preset(
        "PHASE_PATCH_EULER",
        "Forward Euler swells phase space",
        "A square of a glider's starting states carried by forward Euler at h w = 0.25: each "
        "step multiplies its area by 1 + h^2 w^2 = 1.0625, 4.552 times after 25 steps.",
        patch_euler,
        focus="Glider",
        view="plane",
        tier=5,
    ),
    Preset(
        "PHASE_PATCH_SYMPLECTIC_EULER",
        "Symplectic Euler: a kick, then a drift",
        "The same square carried by symplectic Euler: a vertical shear, then a horizontal one, "
        "each keeping the area; after 25 steps the area is the start's to 1 part in 10^15.",
        patch_symplectic_euler,
        focus="Glider",
        view="plane",
        tier=5,
    ),
    Preset(
        "PHASE_PATCH_LEAPFROG",
        "The leapfrog: half kick, drift, half kick",
        "The same square carried by velocity Verlet as three shears, K(1/2) D(1) K(1/2): the "
        "area kept at every stage, and the energy held within 1.6% for good.",
        patch_leapfrog,
        focus="Glider",
        view="plane",
        tier=5,
    ),
    Preset(
        "PHASE_PATCH_RK4",
        "RK4 shrinks phase space a little",
        "The same square carried by classical Runge-Kutta: no shear, and the area falls by "
        "(h w)^6 / 72 a step, 8.41 parts in 10^5 after 25 steps.",
        patch_rk4,
        focus="Glider",
        view="plane",
        tier=5,
    ),
    Preset(
        "PHASE_PATCH_STIFFENING_SPRING",
        "Curved shears: a stiffening spring",
        "A spring of 100 N/m and 10^4 N/m^3: the kick's shift depends on x nonlinearly, the "
        "square's edges bend, and the leapfrog still keeps the area.",
        patch_stiffening_spring,
        focus="Glider",
        view="plane",
        tier=5,
    ),
]
