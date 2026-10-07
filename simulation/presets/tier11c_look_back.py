"""Tier 11c's look-back presets: every force so far, shown at the speed its news travels.

Each earlier tier computed a force at once: a push down a rigid rod (Tiers 4 and 7), the
Sun's pull (Tier 5), the Coulomb push between charges (Tier 11a). Each preset here shows one
of them at a finite speed beside the model that acted at once, and the crossing ratio of
`readings.propagation` (A11.52) that says when the model at once is good: the speed of sound
in Tier 9's chain, gravitation at light's speed, the electromagnetic force by retarded
fields. Each build function calls the Scene's public methods and nothing else.
"""

from engine.tier0_kinematics_scalar.quantity import (
    DIMENSIONLESS,
    METRE,
    METRE_PER_SECOND,
    SECOND,
    decimal,
)
from engine.tier1_vectors.vector import Vector2
from engine.tier2_dynamics.units import KILOGRAM
from engine.tier11c_fields_that_move.retarded import LIGHT, Rest, Starting
from engine.tier11c_fields_that_move.units import COULOMB
from simulation.datasets import find
from simulation.presets.preset import Preset
from simulation.presets.tier11c import _still

TIER = "11c"
CHAIN_MASSES = 50  # a rod of 5 m as fifty masses


def push_a_long_rod(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.002", SECOND))
    scene.set_integrator("velocity verlet")
    spacing = decimal("5", METRE) * (1.0 / (CHAIN_MASSES - 1))
    piece = decimal("0.1", KILOGRAM)
    ids = scene.add_chain(
        "Rod of springs",
        CHAIN_MASSES,
        Vector2(0.0 * METRE, decimal("0.3", METRE)),
        Vector2(decimal("5", METRE), decimal("0.3", METRE)),
        piece,
        piece * decimal("5", METRE_PER_SECOND) ** 2 / (spacing * spacing),  # c_s = 5 m/s
        ends="free",
    )
    # a blow to the near end: 0.05 m/s on the first mass, momentum 0.1 kg x 0.05 m/s
    scene.set_velocity(ids[0], Vector2(decimal("0.05", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND))
    # the rigid rod of the same mass takes the same momentum at once: 0.005 / 5 = 0.001 m/s
    scene.add_body(
        "Rigid rod",
        x=Vector2(decimal("2.5", METRE), decimal("-0.3", METRE)),
        v=Vector2(decimal("0.001", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
        mass=piece * float(CHAIN_MASSES),
    )
    scene.stop_at_time(decimal("1.2", SECOND))


def gravity_at_light_speed(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("86400", SECOND))
    scene.set_integrator("velocity verlet")
    scene.set_gravitation(True)
    for name, side in (("Star A", "-"), ("Star B", "")):
        scene.add_body(
            name,
            x=Vector2(decimal(side + "7.48e10", METRE), 0.0 * METRE),
            v=Vector2(0.0 * METRE_PER_SECOND, decimal(side + "21064", METRE_PER_SECOND)),
            mass=decimal("1.989e30", KILOGRAM),
        )
    scene.stop_at_time(decimal("22377600", SECOND))


def gravity_evidence(scene):
    """What the pull's speed is bounded to, beside the pulls it could be: Newton's at once
    (c / c_g = 0), a pull to the retarded place at c (c / c_g = 1) and general relativity's
    waves at c (|c_g - c| / c = 0). Laplace's and GW170817's limits (D11c.8, D11c.9)."""
    data = find("GRAVITY_SPEED")
    nothing, one = decimal("0", DIMENSIONLESS), decimal("1", DIMENSIONLESS)
    laplace = data["Laplace 1805: c / c_g of a pull carried by a finite stream"]
    waves = data["GW170817: |c_g - c| / c of gravitational waves"]
    return [
        ("Newton's pull, at once", nothing, laplace),
        ("A pull to the retarded place, at c (a what if)", one, laplace),
        ("General relativity's waves, at c", nothing, waves),
    ]


def retarded_news(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.0000000001", SECOND))
    scene.set_field_formulation("retarded")
    one_nC = decimal("0.000000001", COULOMB)
    scene.add_driven_charge(
        "mover", one_nC, Starting((0.0, 0.0, 0.0), (0.0, 0.1 * LIGHT, 0.0), 1e-9)
    )
    scene.add_driven_charge("watcher", one_nC, Rest((1.0, 0.0, 0.0)))
    _still(scene, "Watcher", "1", "0")
    scene.stop_at_time(decimal("0.000000005", SECOND))


TIER11C_LOOK_BACK_PRESETS = [
    Preset(
        "PUSH_A_LONG_ROD",
        "A push down a long rod takes time",
        "A rod of 50 masses over 5 m with sound at 5 m/s, struck at one end, beside a rigid "
        "rod of the same mass: the far ends part by up to dv L / c_s, reached when the push "
        "arrives.",
        push_a_long_rod,
        focus="Rigid rod",
        view="plane",
        tier=TIER,
    ),
    Preset(
        "GRAVITY_AT_LIGHT_SPEED",
        "Gravitation as news at light's speed",
        "Two Suns in orbit, 1.5e11 m apart: light crosses between them in a ten-thousandth of "
        "the time they take to change; a pull to the retarded place would widen the orbit, "
        "and Laplace's 1805 bound and GW170817 limit the pull's speed.",
        gravity_at_light_speed,
        focus="Star A",
        view="plane",
        tier=TIER,
        evidence=gravity_evidence,
    ),
    Preset(
        "RETARDED_NEWS",
        "The far charge hears late",
        "The scene of 'What if Maxwell had not added his current', in our universe: a charge "
        "1 m away feels the mover's start only after 1 m / c = 3.33564 ns, read in the "
        "retarded formulation.",
        retarded_news,
        focus="Watcher",
        view="plane",
        tier=TIER,
    ),
]
