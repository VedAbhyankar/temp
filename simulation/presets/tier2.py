"""Tier 2's presets: scenes of bodies with a mass, moved by forces, for every
kind of question Newton's three laws answer with a known, external force. Each
build function calls the Scene's public methods and nothing else, written out
in full so its explainer can show the very same code.
"""

from engine.tier0_kinematics_scalar.quantity import (
    DIMENSIONLESS,
    METRE,
    METRE_PER_SECOND,
    SECOND,
    Quantity,
    decimal,
)
from engine.tier1_vectors.angles import degrees, polar, spherical
from engine.tier1_vectors.vector import Vector2, Vector3
from engine.tier2_dynamics.units import KILOGRAM, NEWTON
from engine.tier5_gravitation.units import MOON_GM, MOON_RADIUS
from simulation.datasets.falling import FALLING
from simulation.datasets.moon_gravity import FREE_AIR_GRADIENT, LUNAR_GRAVITY
from simulation.presets.evidence import named, third_law_evidence
from simulation.presets.preset import Preset


def cart_and_car(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.0005", SECOND))
    cart = scene.add_body(
        "Cart",
        x=Vector2(0.0 * METRE, 0.0 * METRE),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=decimal("20", KILOGRAM),
    )
    car = scene.add_body(
        "Car",
        x=Vector2(0.0 * METRE, decimal("4", METRE)),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=decimal("1000", KILOGRAM),
    )
    for body in (cart, car):
        scene.set_force(body.id, "push", Vector2(decimal("200", NEWTON), 0.0 * NEWTON))
        scene.schedule_force(body.id, decimal("2", SECOND), "push", None)
    scene.watch_velocity(cart.id, decimal("10", METRE_PER_SECOND), axis=0)
    scene.watch_velocity(car.id, decimal("0.2", METRE_PER_SECOND), axis=0)
    scene.stop_at_time(decimal("3", SECOND))


def block_pushed(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.001", SECOND))
    block = scene.add_body(
        "Block",
        x=Vector2(0.0 * METRE, 0.0 * METRE),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=decimal("1", KILOGRAM),
    )
    scene.set_force(block.id, "push", Vector2(decimal("5", NEWTON), 0.0 * NEWTON))
    harder = scene.add_body(
        "Block pushed twice as hard",
        x=Vector2(0.0 * METRE, decimal("2", METRE)),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=decimal("1", KILOGRAM),
    )
    scene.set_force(harder.id, "push", Vector2(decimal("10", NEWTON), 0.0 * NEWTON))
    scene.watch_velocity(harder.id, decimal("10", METRE_PER_SECOND), axis=0)
    scene.watch_velocity(block.id, decimal("10", METRE_PER_SECOND), axis=0)
    scene.stop_at_time(decimal("2", SECOND))


def masses_fall_together(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.001", SECOND))
    scene.set_planet("earth")
    for name, along, mass in (
        ("10 g marble", "0", "0.01"),
        ("2 kg ball", "1", "2"),
        ("10 kg ball", "2", "10"),
    ):
        ball = scene.add_body(
            name,
            x=Vector2(decimal(along, METRE), decimal("20", METRE)),
            v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
            mass=decimal(mass, KILOGRAM),
        )
        landing = scene.watch_position(ball.id, 0.0 * METRE, axis=1)
    scene.stop_when(landing)


def cannon_push(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.001", SECOND))
    scene.set_planet("earth")
    launched = scene.add_object(
        "Launched ball",
        x=Vector2(0.0 * METRE, 0.0 * METRE),
        v=polar(decimal("20", METRE_PER_SECOND), degrees(decimal("45", DIMENSIONLESS))),
        a=scene.field_at(Vector2(0.0 * METRE, 0.0 * METRE)),
    )
    ball = scene.add_body(
        "Cannonball",
        x=Vector2(0.0 * METRE, 0.0 * METRE),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=decimal("5", KILOGRAM),
    )
    scene.set_force(
        ball.id, "cannon", polar(decimal("100000", NEWTON), degrees(decimal("45", DIMENSIONLESS)))
    )
    scene.schedule_force(ball.id, decimal("0.001", SECOND), "cannon", None)
    scene.watch_velocity(ball.id, 0.0 * METRE_PER_SECOND, axis=1)
    scene.watch_position(ball.id, 0.0 * METRE, axis=1)
    scene.stop_when(scene.watch_position(launched.id, 0.0 * METRE, axis=1))


def first_law(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.001", SECOND))
    scene.add_body(
        "Puck",
        x=Vector2(0.0 * METRE, 0.0 * METRE),
        v=Vector2(decimal("3", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
        mass=decimal("0.17", KILOGRAM),
    )
    sled = scene.add_body(
        "Sled",
        x=Vector2(0.0 * METRE, decimal("2", METRE)),
        v=Vector2(decimal("2", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
        mass=decimal("20", KILOGRAM),
    )
    scene.set_force(sled.id, "rope ahead", Vector2(decimal("40", NEWTON), 0.0 * NEWTON))
    scene.set_force(sled.id, "rope behind", Vector2(decimal("-40", NEWTON), 0.0 * NEWTON))
    scene.schedule_force(sled.id, decimal("5", SECOND), "rope behind", None)
    scene.watch_velocity(sled.id, decimal("4", METRE_PER_SECOND), axis=0)
    scene.stop_at_time(decimal("8", SECOND))


def forces_add(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.001", SECOND))
    box = scene.add_body(
        "Box",
        x=Vector2(0.0 * METRE, 0.0 * METRE),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=decimal("1", KILOGRAM),
    )
    scene.set_force(box.id, "east", Vector2(decimal("3", NEWTON), 0.0 * NEWTON))
    scene.set_force(box.id, "north", Vector2(0.0 * NEWTON, decimal("4", NEWTON)))
    ring = scene.add_body(
        "Ring",
        x=Vector2(decimal("6", METRE), 0.0 * METRE),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=decimal("1", KILOGRAM),
    )
    scene.set_force(ring.id, "east", Vector2(decimal("3", NEWTON), 0.0 * NEWTON))
    scene.set_force(ring.id, "north", Vector2(0.0 * NEWTON, decimal("4", NEWTON)))
    scene.set_force(ring.id, "back", Vector2(decimal("-3", NEWTON), decimal("-4", NEWTON)))
    scene.watch_position(box.id, decimal("6", METRE), axis=0)
    scene.stop_when(scene.watch_position(box.id, decimal("8", METRE), axis=1))


def tug_of_war(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.001", SECOND))
    crate = scene.add_body(
        "Crate pulled both ways",
        x=Vector2(0.0 * METRE, 0.0 * METRE),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=decimal("100", KILOGRAM),
    )
    scene.set_force(crate.id, "east team", Vector2(decimal("520", NEWTON), 0.0 * NEWTON))
    scene.set_force(crate.id, "west team", Vector2(decimal("-500", NEWTON), 0.0 * NEWTON))
    single = scene.add_body(
        "Crate pulled by 20 N",
        x=Vector2(0.0 * METRE, decimal("3", METRE)),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=decimal("100", KILOGRAM),
    )
    scene.set_force(single.id, "rope", Vector2(decimal("20", NEWTON), 0.0 * NEWTON))
    scene.watch_velocity(crate.id, decimal("1", METRE_PER_SECOND), axis=0)
    scene.stop_when(scene.watch_position(crate.id, decimal("10", METRE), axis=0))


def skaters_push_apart(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.00025", SECOND))
    light = scene.add_body(
        "Light skater",
        x=Vector2(0.0 * METRE, 0.0 * METRE),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=decimal("50", KILOGRAM),
    )
    heavy = scene.add_body(
        "Heavy skater",
        x=Vector2(decimal("1", METRE), 0.0 * METRE),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=decimal("100", KILOGRAM),
    )
    scene.set_force_pair(heavy.id, light.id, "push", Vector2(decimal("200", NEWTON), 0.0 * NEWTON))
    scene.schedule_force_pair(heavy.id, light.id, decimal("0.5", SECOND), "push", None)
    scene.watch_velocity(light.id, decimal("-1", METRE_PER_SECOND), axis=0)
    scene.watch_velocity(heavy.id, decimal("0.5", METRE_PER_SECOND), axis=0)
    scene.stop_at_time(decimal("2", SECOND))


def skaters_without_the_third_law(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.00025", SECOND))
    light = scene.add_body(
        "Light skater",
        x=Vector2(0.0 * METRE, 0.0 * METRE),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=decimal("50", KILOGRAM),
    )
    heavy = scene.add_body(
        "Heavy skater",
        x=Vector2(decimal("1", METRE), 0.0 * METRE),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=decimal("100", KILOGRAM),
    )
    scene.set_third_law(False)
    scene.set_force_pair(heavy.id, light.id, "push", Vector2(decimal("200", NEWTON), 0.0 * NEWTON))
    scene.schedule_force_pair(heavy.id, light.id, decimal("0.5", SECOND), "push", None)
    scene.watch_velocity(heavy.id, decimal("0.5", METRE_PER_SECOND), axis=0)
    scene.stop_at_time(decimal("2", SECOND))


def pair_pushes_itself(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.001", SECOND))
    rear = scene.add_body(
        "Rear cart",
        x=Vector2(0.0 * METRE, 0.0 * METRE),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=decimal("50", KILOGRAM),
    )
    front = scene.add_body(
        "Front cart",
        x=Vector2(decimal("1", METRE), 0.0 * METRE),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=decimal("50", KILOGRAM),
    )
    scene.set_third_law(False)
    forward = Vector2(decimal("100", NEWTON), 0.0 * NEWTON)
    scene.set_force_pair(front.id, rear.id, "rear pushes front", forward)
    scene.set_force_pair(rear.id, front.id, "front pushes rear", forward)
    scene.watch_velocity(rear.id, decimal("2", METRE_PER_SECOND), axis=0)
    scene.watch_position(front.id, decimal("2", METRE), axis=0)
    scene.stop_at_time(decimal("2", SECOND))


def apple_in_a_falling_elevator(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.001", SECOND))
    scene.set_planet("earth")
    elevator = scene.add_body(
        "Elevator",
        x=Vector2(0.0 * METRE, decimal("100", METRE)),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=decimal("1000", KILOGRAM),
    )
    scene.add_body(
        "Apple",
        x=Vector2(0.0 * METRE, decimal("101.5", METRE)),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=decimal("0.2", KILOGRAM),
    )
    scene.set_frame(elevator.id)
    scene.stop_at_time(decimal("1", SECOND))


def pulled_together(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.001", SECOND))
    light = scene.add_body(
        "Light skater",
        x=Vector2(0.0 * METRE, 0.0 * METRE),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=decimal("50", KILOGRAM),
    )
    heavy = scene.add_body(
        "Heavy skater",
        x=Vector2(decimal("10", METRE), 0.0 * METRE),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=decimal("100", KILOGRAM),
    )
    scene.set_force_pair(light.id, heavy.id, "rope", Vector2(decimal("30", NEWTON), 0.0 * NEWTON))
    scene.stop_when(scene.watch_meeting(light.id, heavy.id, axis=0))


def crate_on_the_moon(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.001", SECOND))
    scene.set_planet("moon")
    pushed = scene.add_body(
        "Pushed crate",
        x=Vector2(0.0 * METRE, decimal("5", METRE)),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=decimal("10", KILOGRAM),
    )
    scene.set_force(pushed.id, "push", Vector2(decimal("50", NEWTON), 0.0 * NEWTON))
    dropped = scene.add_body(
        "Dropped crate",
        x=Vector2(0.0 * METRE, decimal("5", METRE)),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=decimal("10", KILOGRAM),
    )
    scene.watch_velocity(pushed.id, decimal("5", METRE_PER_SECOND), axis=0)
    scene.watch_position(pushed.id, 0.0 * METRE, axis=1)
    scene.stop_when(scene.watch_position(dropped.id, 0.0 * METRE, axis=1))


def masses_on_one_path(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.001", SECOND))
    scene.set_planet("earth")
    for name, mass in (("0.1 kg ball", "0.1"), ("10 kg ball", "10")):
        ball = scene.add_body(
            name,
            x=Vector2(0.0 * METRE, 0.0 * METRE),
            v=polar(decimal("20", METRE_PER_SECOND), degrees(decimal("45", DIMENSIONLESS))),
            mass=decimal(mass, KILOGRAM),
        )
        landing = scene.watch_position(ball.id, 0.0 * METRE, axis=1)
    scene.stop_when(landing)


def wind_on_light_and_heavy(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.001", SECOND))
    scene.set_planet("earth")
    for name, mass in (("0.5 kg ball", "0.5"), ("5 kg ball", "5")):
        ball = scene.add_body(
            name,
            x=Vector2(0.0 * METRE, decimal("20", METRE)),
            v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
            mass=decimal(mass, KILOGRAM),
        )
        scene.set_force(ball.id, "wind", Vector2(decimal("1", NEWTON), 0.0 * NEWTON))
        landing = scene.watch_position(ball.id, 0.0 * METRE, axis=1)
    scene.stop_when(landing)


def crosswind_kick(scene):
    scene.set_axes(3)
    scene.set_step_size(decimal("0.001", SECOND))
    scene.set_planet("earth")
    for name in ("Kick in still air", "Kick in a crosswind"):
        ball = scene.add_body(
            name,
            x=Vector3(0.0 * METRE, 0.0 * METRE, 0.0 * METRE),
            v=spherical(
                decimal("20", METRE_PER_SECOND),
                degrees(decimal("45", DIMENSIONLESS)),
                degrees(decimal("0", DIMENSIONLESS)),
            ),
            mass=decimal("0.45", KILOGRAM),
        )
        landing = scene.watch_position(ball.id, 0.0 * METRE, axis=1)
    scene.set_force(ball.id, "wind", Vector3(0.0 * NEWTON, 0.0 * NEWTON, decimal("1", NEWTON)))
    scene.stop_when(landing)


def model_rocket(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.001", SECOND))
    scene.set_planet("earth")
    rocket = scene.add_body(
        "Rocket",
        x=Vector2(0.0 * METRE, 0.0 * METRE),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=decimal("2", KILOGRAM),
    )
    scene.set_force(rocket.id, "thrust", Vector2(0.0 * NEWTON, decimal("50", NEWTON)))
    scene.schedule_force(rocket.id, decimal("2", SECOND), "thrust", None)
    scene.watch_position(rocket.id, decimal("30.36", METRE), axis=1)
    scene.watch_velocity(rocket.id, 0.0 * METRE_PER_SECOND, axis=1)
    scene.stop_when(scene.watch_position(rocket.id, 0.0 * METRE, axis=1))


def docking(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.002", SECOND))
    craft = scene.add_body(
        "Spacecraft",
        x=Vector2(0.0 * METRE, 0.0 * METRE),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=decimal("1000", KILOGRAM),
    )
    scene.set_force(craft.id, "thruster", Vector2(decimal("500", NEWTON), 0.0 * NEWTON))
    scene.schedule_force(craft.id, decimal("10", SECOND), "thruster", None)
    scene.schedule_force(
        craft.id, decimal("30", SECOND), "thruster", Vector2(decimal("-500", NEWTON), 0.0 * NEWTON)
    )
    scene.schedule_force(craft.id, decimal("40", SECOND), "thruster", None)
    scene.watch_position(craft.id, decimal("100", METRE), axis=0)
    scene.watch_velocity(craft.id, decimal("2.5", METRE_PER_SECOND), axis=0)
    scene.stop_at_time(decimal("40", SECOND))


def hover(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.001", SECOND))
    scene.set_planet("earth")
    drone = scene.add_body(
        "Drone",
        x=Vector2(0.0 * METRE, decimal("10", METRE)),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=decimal("2", KILOGRAM),
    )
    hold = -scene.weight(drone.id)
    scene.set_force(drone.id, "rotors", hold)
    scene.schedule_force(
        drone.id, decimal("2", SECOND), "rotors", hold + Vector2(0.0 * NEWTON, decimal("5", NEWTON))
    )
    scene.schedule_force(drone.id, decimal("4", SECOND), "rotors", hold)
    scene.watch_velocity(drone.id, decimal("2.5", METRE_PER_SECOND), axis=1)
    scene.stop_at_time(decimal("6", SECOND))


# --- evidence: what was measured (simulation.data, A0.40) ---------------------------------

TWO = decimal("2", DIMENSIONLESS)
# A float's relative rounding, twice over: a ratio W / (m g) worked in floats from the
# engine's own product W = m g lies within this of 1 (A0.8).
ROUNDING = 4.5e-16


def _weight_per_mass(scene, obj):
    """A body's weight over its mass and the pull at its place, |W| / (m |g|): the share of
    its matter gravity acts on (A2.14). Worked from the nominal figures, the measured G M
    cancelling from it, its range the floats' rounding."""
    weight = scene.weight(obj.id).magnitude().value
    pull = scene.gravity_on(obj.id).magnitude().value
    return weight / (obj.mass.value * pull)


def eotvos(first, second):
    """The Eotvos ratio of two accelerations at one place, 2 |a1 - a2| / |a1 + a2|."""
    return TWO * abs(first - second) / (first + second)


def _falling_evidence(scene):
    """Newton's weight in proportion to mass, and Aristotle's speed in proportion to weight,
    beside Newton's pendulums and MICROSCOPE."""
    marble, ball = named(scene, "10 g marble"), named(scene, "10 kg ball")
    ratios = [_weight_per_mass(scene, body) for body in (marble, ball)]
    newton = Quantity(2 * abs(ratios[0] - ratios[1]) / (ratios[0] + ratios[1]), DIMENSIONLESS,
                      radius=2 * ROUNDING)  # fmt: skip
    platinum, titanium = (
        FALLING["MICROSCOPE's platinum mass"],
        FALLING["MICROSCOPE's titanium mass"],
    )
    pendulums, microscope = FALLING["Newton's pendulums, eta"], FALLING["MICROSCOPE, eta(Ti, Pt)"]
    equal = decimal("0", DIMENSIONLESS)  # equal weights: Aristotle's speeds are equal
    aristotle = "Aristotle, read as a fall in proportion to weight"
    return [
        ("Newton, weight in proportion to mass", newton, pendulums),
        (aristotle + ", equal weights", equal, pendulums),
        ("Newton, weight in proportion to mass", newton, microscope),
        (aristotle, eotvos(platinum.value, titanium.value), microscope),
    ]


# The scene's pull is that of a sphere of the Moon's mean radius. The gravimeter stood in the
# Taurus-Littrow valley, 2.6 km below that sphere, where the pull is greater. The report's own
# free-air gradient, 0.19 mgal/m, carries the pull down to the site's radius; the radius is the
# lunar module's, read in Haase and others (2019, Table 3) from a terrain model tied to laser
# altimetry (docs/sources: the paper, section 2.1.1).
SITE_RADIUS = LUNAR_GRAVITY["Apollo 17 lunar module site, the distance from the Moon's centre of mass"]


def moon_pull_range(scene):
    """The Moon's pull at the Apollo 17 site as the sphere of the scene gives it: the pull at
    the mean radius, carried down by the report's free-air gradient over the depth of the site
    below the mean sphere. The range holds the radius's 3 sigma, the gradient's rounding
    (0.19 is the value of 2 g / r to two digits), the gradient's own curvature (the terms of
    g (1 - x)^-2 beyond 1 + 2 x, g x^2 (3 - 2 x) / (1 - x)^2 for x the depth over the radius,
    each positive) and the turning left out (A5.27, decisions 9). It holds no mass anomaly
    and no flattening: the sphere has none (A5.27)."""
    drop = named(scene, "Dropped crate")
    pull = scene.gravity_on(drop.id).magnitude()
    depth = MOON_RADIUS - SITE_RADIUS.range
    carried = pull + FREE_AIR_GRADIENT * depth
    share = depth.upper / MOON_RADIUS.lower
    curvature = pull.upper * share * share * (3 - 2 * share) / ((1 - share) * (1 - share))
    reach = curvature + scene.turning_left_out(drop.id).upper
    return carried.widened_by(Quantity(reach, pull.dimension))


def _moon_evidence(scene):
    """The Moon's pull from its mass and radius, beside Apollo 17's gravimeter."""
    theory = "Newton's law, the Moon's G M and mean radius, carried to the site by the free-air gradient"
    return [
        (
            theory,
            moon_pull_range(scene),
            LUNAR_GRAVITY["Apollo 17 gravimeter, the pull at the lunar module's site"],
        )
    ]


TIER2_PRESETS = [
    Preset(
        "CART_AND_CAR",
        "One push, a cart and a car",
        "200 N for 2 s: a 20 kg cart reaches 20 m/s and a 1000 kg car 0.4 m/s. Fifty times the "
        "mass, a fiftieth of the speed.",
        cart_and_car,
        focus="Cart",
        view="plane",
        strobe=decimal("0.5", SECOND),
        tier=2,
    ),
    Preset(
        "BLOCK_PUSHED",
        "Blocks pushed by 5 N and 10 N",
        "1 kg under 5 N reaches 10 m/s after 2 s, 10 m on; under 10 N, twice the acceleration, "
        "it reaches 10 m/s after 1 s.",
        block_pushed,
        focus="Block",
        view="plane",
        strobe=decimal("0.5", SECOND),
        tier=2,
    ),
    Preset(
        "MASSES_FALL_TOGETHER",
        "Heavy and light fall together",
        "10 g, 2 kg and 10 kg dropped from 20 m on the Earth: weights of 0.0982, 19.64 and "
        "98.20 N, one acceleration, all down at 2.0182 s.",
        masses_fall_together,
        focus="2 kg ball",
        view="plane",
        strobe=decimal("0.25", SECOND),
        compare=(decimal("0.01", SECOND), decimal("0.001", SECOND)),
        tier=2,
        evidence=_falling_evidence,
    ),
    Preset(
        "CANNON_PUSH",
        "A cannon's push",
        "100 000 N for one 1 ms step gives a 5 kg ball 20 m/s at 45 degrees; it then flies "
        "beside a ball launched at 20 m/s, 1 cm behind it.",
        cannon_push,
        focus="Cannonball",
        view="plane",
        strobe=decimal("0.25", SECOND),
        tier=2,
    ),
    Preset(
        "FIRST_LAW",
        "No net force, no change",
        "A puck with no force on it and a sled held by two equal ropes keep their velocities "
        "exactly; when one rope lets go at 5 s, the sled speeds up at 2 m/s^2.",
        first_law,
        focus="Sled",
        view="plane",
        strobe=decimal("1", SECOND),
        tier=2,
    ),
    Preset(
        "FORCES_ADD",
        "Forces add as vectors",
        "3 N east and 4 N north give 1 kg 5 m/s^2 toward (3, 4); add 5 N back along that line "
        "and the ring stays where it is.",
        forces_add,
        focus="Box",
        view="plane",
        strobe=decimal("0.5", SECOND),
        tier=2,
    ),
    Preset(
        "TUG_OF_WAR",
        "Tug of war on ice",
        "520 N against 500 N on a 100 kg crate: 20 N net, 0.2 m/s^2, the motion of a crate "
        "pulled by 20 N alone; 10 m in 10 s.",
        tug_of_war,
        focus="Crate pulled both ways",
        view="plane",
        strobe=decimal("1", SECOND),
        tier=2,
    ),
    Preset(
        "SKATERS_PUSH_APART",
        "Skaters push apart",
        "50 kg and 100 kg push apart with 200 N for 0.5 s, one push, equal and opposite: "
        "-2 m/s and +1 m/s.",
        skaters_push_apart,
        focus="Light skater",
        view="plane",
        strobe=decimal("0.25", SECOND),
        tier=2,
        evidence=third_law_evidence("Heavy skater", "Light skater"),
    ),
    Preset(
        "SKATERS_WITHOUT_THE_THIRD_LAW",
        "Skaters push apart with the third law off",
        "The same 200 N push for 0.5 s, on the heavy skater alone: it leaves at 1 m/s, the light "
        "one stays put, and the pair gains 100 kg m/s from nothing.",
        skaters_without_the_third_law,
        focus="Heavy skater",
        view="plane",
        strobe=decimal("0.25", SECOND),
        tier=2,
        evidence=third_law_evidence("Heavy skater", "Light skater"),
    ),
    Preset(
        "PAIR_PUSHES_ITSELF",
        "A pair that pushes itself along",
        "With the third law off, two 50 kg carts each push the other forward with 100 N: both "
        "speed up at 2 m/s^2, together, and the pair gains 200 kg m/s every second.",
        pair_pushes_itself,
        focus="Rear cart",
        view="plane",
        strobe=decimal("0.5", SECOND),
        tier=2,
        evidence=third_law_evidence("Rear cart", "Front cart"),
    ),
    Preset(
        "APPLE_IN_A_FALLING_ELEVATOR",
        "An apple in a falling elevator",
        "An elevator and an apple fall from 100 m in the Earth's real pull, read from the "
        "elevator: the apple floats, its weight balanced by the frame's force -m A, and drifts "
        "up 2.3 micrometres in a second, the tide.",
        apple_in_a_falling_elevator,
        focus="Apple",
        view="plane",
        strobe=decimal("0.25", SECOND),
        tier=2,
    ),
    Preset(
        "PULLED_TOGETHER",
        "Skaters pull on a rope",
        "50 kg and 100 kg, 10 m apart, pull on a rope with 30 N: they meet 6.667 m from the "
        "light one's start, after 4.714 s.",
        pulled_together,
        focus="Light skater",
        view="plane",
        strobe=decimal("0.5", SECOND),
        tier=2,
    ),
    Preset(
        "CRATE_ON_THE_MOON",
        "A crate on the Moon",
        "10 kg weighs 16.24 N on the Moon, yet 50 N still gives it 5 m/s^2, as on the Earth; "
        "from 5 m it lands at 2.4813 s.",
        crate_on_the_moon,
        focus="Pushed crate",
        view="plane",
        strobe=decimal("0.5", SECOND),
        tier=2,
        evidence=_moon_evidence,
    ),
    Preset(
        "MASSES_ON_ONE_PATH",
        "Launched masses share one path",
        "0.1 kg and 10 kg launched at 20 m/s and 45 degrees: one path, both down 40.732 m away "
        "at 2.880 s.",
        masses_on_one_path,
        focus="10 kg ball",
        view="plane",
        strobe=decimal("0.25", SECOND),
        tier=2,
    ),
    Preset(
        "WIND_ON_LIGHT_AND_HEAVY",
        "One wind, a light and a heavy ball",
        "A 1 N wind on 0.5 kg and 5 kg balls dropped from 20 m: both land at 2.0182 s, the light "
        "one 4.073 m downwind, ten times as far.",
        wind_on_light_and_heavy,
        focus="0.5 kg ball",
        view="plane",
        strobe=decimal("0.25", SECOND),
        tier=2,
    ),
    Preset(
        "CROSSWIND_KICK",
        "A kick in a crosswind",
        "0.45 kg kicked at 20 m/s and 45 degrees with 1 N of wind across: down at 2.880 s, "
        "40.732 m along as in still air and 9.217 m to the side.",
        crosswind_kick,
        focus="Kick in a crosswind",
        view="solid",
        strobe=decimal("0.25", SECOND),
        tier=2,
    ),
    Preset(
        "MODEL_ROCKET",
        "A model rocket's thrust",
        "2 kg, 50 N up for 2 s on the Earth: 15.18 m/s^2, 30.36 m up at 30.36 m/s at burnout; "
        "top 77.289 m at 5.092 s; down at 9.059 s.",
        model_rocket,
        focus="Rocket",
        view="plane",
        strobe=decimal("0.5", SECOND),
        tier=2,
    ),
    Preset(
        "DOCKING",
        "A spacecraft docks",
        "1000 kg: 500 N for 10 s, a 20 s coast at 5 m/s, 500 N back for 10 s: at rest 150 m on "
        "at 40 s.",
        docking,
        focus="Spacecraft",
        view="plane",
        strobe=decimal("5", SECOND),
        tier=2,
    ),
    Preset(
        "HOVER",
        "A drone hovers, climbs, and climbs on",
        "2 kg on rotors set to its weight at 10 m, 19.640 N, hovers there; 5 N more for 2 s lifts "
        "it to 5 m/s; its weight again and it climbs on at 5 m/s, 25 m up at 6 s.",
        hover,
        focus="Drone",
        view="plane",
        strobe=decimal("0.5", SECOND),
        tier=2,
    ),
]
