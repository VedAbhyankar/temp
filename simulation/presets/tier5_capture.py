"""Tier 5's capture presets: whether a body arriving from far away can be captured into orbit.

- FLYBY_CANNOT_CAPTURE: a visitor arrives at the Earth on a hyperbola, the two bodies alone.
  Its energy and angular momentum, read from the run, are those of its start, and they fix the
  conic (eccentricity 1.171); it swings 117 degrees round the Earth and leaves.
- THREE_BODY_CAPTURE: a visitor of 10^20 kg meets the Earth and the Moon, the encounter
  planned by running a chosen meeting backward in time. Passing 4000 km from the Moon's
  centre, it gives the Moon energy and is left bound to the Earth.
- CAPTURE_BY_DRAG: the flyby's visitor in a thin medium filling the space round the Earth,
  dragged back by -b v (Tier 9's linear drag, A9.3): it loses energy all along its path and
  is left bound after its pass, then sinks on.

Each build function calls the Scene's public methods and nothing else, written out in full
so its explainer can show the very same code. Derivations: docs/tier_notes/tier5.md,
"Capture into orbit". The readings (energy, angular momentum, eccentricity vector) are
simulation.orbit_readings.kepler_state's (A5.45).
"""

from engine.tier0_kinematics_scalar.quantity import METRE, METRE_PER_SECOND, SECOND, decimal
from engine.tier1_vectors.vector import Vector2
from engine.tier2_dynamics.units import KILOGRAM
from engine.tier5_gravitation.units import EARTH_GM, EARTH_RADIUS, MOON_GM, MOON_RADIUS
from simulation.presets.preset import Preset
from simulation.presets.saved_runs import SavedRun

# 6480 steps of three bodies with the World's estimate: longer than a preset may take, so the
# run is saved and played from its file (decision 6 of docs/plans/decisions.md).
CAPTURE_RUN = SavedRun("3888000", moments=("1728000", "1900800", "2592000"))


def flyby_cannot_capture(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("240", SECOND))
    scene.set_integrator("velocity verlet")
    scene.set_gravitation(True)
    scene.add_body(
        "Earth",
        x=Vector2(0.0 * METRE, 0.0 * METRE),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        gm=EARTH_GM,
        radius=EARTH_RADIUS,
    )
    scene.add_body(
        "Visitor",
        x=Vector2(decimal("-3e8", METRE), decimal("1e8", METRE)),
        v=Vector2(decimal("2000", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
        mass=decimal("1000", KILOGRAM),
    )
    scene.stop_at_time(decimal("320000", SECOND))


def three_body_capture(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("600", SECOND))
    scene.set_integrator("velocity verlet")
    scene.set_gravitation(True)
    scene.add_body(
        "Earth",
        x=Vector2(decimal("4.698120e5", METRE), decimal("-4.607405e6", METRE)),
        v=Vector2(decimal("12.409504", METRE_PER_SECOND), decimal("1.247936", METRE_PER_SECOND)),
        gm=EARTH_GM,
        radius=EARTH_RADIUS,
    )
    scene.add_body(
        "Moon",
        x=Vector2(decimal("-3.776163e7", METRE), decimal("3.766433e8", METRE)),
        v=Vector2(
            decimal("-1009.572976", METRE_PER_SECOND), decimal("-102.211158", METRE_PER_SECOND)
        ),
        gm=MOON_GM,
        radius=MOON_RADIUS,
    )
    scene.add_body(
        "Visitor",
        x=Vector2(decimal("-3.190656e8", METRE), decimal("-1.512207e9", METRE)),
        v=Vector2(decimal("494.562690", METRE_PER_SECOND), decimal("553.307464", METRE_PER_SECOND)),
        mass=decimal("1e20", KILOGRAM),
    )
    scene.stop_at_time(decimal("3888000", SECOND))


def capture_by_drag(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("120", SECOND))
    scene.set_integrator("velocity verlet")
    scene.set_planet("earth")
    visitor = scene.add_body(
        "Visitor",
        x=Vector2(decimal("-3e8", METRE), decimal("1e8", METRE)),
        v=Vector2(decimal("2000", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
        mass=decimal("1000", KILOGRAM),
    )
    scene.set_drag(visitor.id, decimal("0.001", KILOGRAM / SECOND))
    scene.stop_at_time(decimal("600000", SECOND))


TIER5_CAPTURE_PRESETS = [
    Preset(
        "FLYBY_CANNOT_CAPTURE",
        "A flyby cannot capture",
        "A visitor meets the Earth on a hyperbola, the two bodies alone: its energy and angular momentum stay those of its start, fix the conic (e = 1.171) and send it away.",
        flyby_cannot_capture,
        focus="Visitor",
        view="plane",
        tier=5,
        shows=("velocity", "acceleration", "orbit"),
    ),
    Preset(
        "THREE_BODY_CAPTURE",
        "A third body captures",
        "A visitor meets the Earth and the Moon, passes 4000 km from the Moon's centre, gives the Moon energy and is left bound to the Earth.",
        three_body_capture,
        focus="Visitor",
        view="plane",
        tier=5,
        saved=CAPTURE_RUN,
        shows=("velocity", "orbit"),
    ),
    Preset(
        "CAPTURE_BY_DRAG",
        "Capture by drag",
        "The visitor of the flyby, now in a thin medium that drags it back with 0.001 kg/s: it loses 1.5 MJ/kg on its pass by the Earth and is left bound, the lost energy turned to heat.",
        capture_by_drag,
        focus="Visitor",
        view="plane",
        tier=5,
        shows=("velocity", "forces"),
    ),
]
