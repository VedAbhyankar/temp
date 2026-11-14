"""Tier 9's presets: springs, damping, resonance, chains, and a push that takes time.

The spec's acceptance scenarios: a block bounces on a spring in the Earth's pull; three
copies damped below, at and above the critical damping; a drive at resonance and one
beside it; chains of masses whose pulses approach the continuum's speed. Then a push that
takes time: a slinky let go at its top, and a steel bar pushed at one end. Each build
function calls the Scene's public methods and nothing else, so its explainer can show the
very same code.
"""

import math

from engine.tier0_kinematics_scalar.quantity import (
    METRE,
    METRE_PER_SECOND,
    SECOND,
    Quantity,
    decimal,
)
from engine.tier1_vectors.angles import PI, degrees, polar
from engine.tier1_vectors.vector import Vector2
from engine.tier2_dynamics.units import KILOGRAM, NEWTON
from engine.tier9_oscillation.units import DAMPING, PER_SECOND, STIFFNESS
from engine.tier9_oscillation import falling_slinky as slinky_law
from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS, sqrt
from simulation.datasets import find
from simulation.presets.preset import Preset
from simulation.presets.saved_runs import SavedRun


def spring_and_mass(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.001", SECOND))
    scene.set_integrator("symplectic euler")
    scene.set_planet("earth")
    block = scene.add_body(
        "Block",
        x=Vector2(0.0 * METRE, decimal("-0.1982022", METRE)),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=decimal("1", KILOGRAM),
    )
    scene.add_spring(
        "Spring",
        block.id,
        decimal("100", STIFFNESS),
        anchor=Vector2(0.0 * METRE, decimal("1", METRE)),
        rest_length=decimal("1", METRE),
    )
    scene.watch_velocity(block.id, 0.0 * METRE_PER_SECOND, axis=1)
    scene.stop_at_time(decimal("0.7", SECOND))


def damped_three_ways(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.001", SECOND))
    scene.set_integrator("velocity verlet")
    scene.set_planet("earth")
    for name, top, damping in (
        ("Under", "1", "4"),
        ("Critical", "-1", "20"),
        ("Over", "-3", "50"),
    ):
        anchor = Vector2(0.0 * METRE, decimal(top, METRE))
        block = scene.add_body(
            name,
            x=anchor + Vector2(0.0 * METRE, decimal("-1.1982022", METRE)),
            v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
            mass=decimal("1", KILOGRAM),
        )
        scene.add_spring(
            f"{name} spring",
            block.id,
            decimal("100", STIFFNESS),
            anchor=anchor,
            rest_length=decimal("1", METRE),
        )
        scene.add_dashpot(f"{name} dashpot", block.id, decimal(damping, DAMPING), anchor=anchor)
    scene.stop_at_time(decimal("1.5", SECOND))


def resonance(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.001", SECOND))
    scene.set_integrator("velocity verlet")
    for name, height, drive in (("At 10 rad/s", "0.5", "10"), ("At 8 rad/s", "-0.5", "8")):
        block = scene.add_body(
            name,
            x=Vector2(0.0 * METRE, decimal(height, METRE)),
            v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
            mass=decimal("1", KILOGRAM),
        )
        scene.add_spring(
            f"{name} spring",
            block.id,
            decimal("100", STIFFNESS),
            anchor=Vector2(decimal("-1", METRE), decimal(height, METRE)),
            rest_length=decimal("1", METRE),
        )
        scene.set_driving_force(
            block.id,
            "Drive",
            Vector2(decimal("1", NEWTON), 0.0 * NEWTON),
            decimal(drive, PER_SECOND),
        )
    scene.stop_at_time(decimal("1.6", SECOND))


def chain_wave_speed(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.004", SECOND))
    scene.set_integrator("velocity verlet")
    for name, count, height, spacing in (
        ("Ten", 10, "0.5", decimal("5", METRE) * (1.0 / 9)),
        ("Twenty-five", 25, "-0.5", decimal("5", METRE) * (1.0 / 24)),
    ):
        ids = scene.add_chain(
            name,
            count,
            Vector2(0.0 * METRE, decimal(height, METRE)),
            Vector2(decimal("5", METRE), decimal(height, METRE)),
            spacing * decimal("1", KILOGRAM / METRE),
            decimal("25", NEWTON) / spacing,
            ends="free",
        )
        scene.set_velocity(
            ids[0], Vector2(decimal("0.1", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND)
        )
        scene.watch_arrival(ids[count // 5], decimal("0.001", METRE), axis=0)
        scene.watch_arrival(ids[(4 * count) // 5], decimal("0.001", METRE), axis=0)
    scene.stop_at_time(decimal("1", SECOND))


def falling_slinky(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.001", SECOND))
    scene.set_integrator("velocity verlet")
    scene.set_planet("earth")
    ids = scene.add_slinky(
        "Slinky",
        decimal("0.25", KILOGRAM),
        decimal("1", STIFFNESS),
        20,
        Vector2(0.0 * METRE, decimal("2", METRE)),
    )
    scene.remove_spring("Slinky top")
    scene.add_body(
        "Rigid bottom",
        x=Vector2(decimal("0.3", METRE), scene.reading(ids[-1]).x[1]),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=decimal("0.0125", KILOGRAM),
    )
    scene.watch_arrival(ids[-1], decimal("-0.001", METRE), axis=1)
    scene.stop_at_time(decimal("0.35", SECOND))


def _hang(scene, ids, top, segment):
    """The balance add_slinky makes, with the bodies' weights as they now stand: each body sits
    its share of the weight below it over the segment's stiffness below the one above (A9.1)."""
    for _ in range(3):
        weights = [scene.weight(i) for i in ids]
        below = weights[0]
        for w in weights[1:]:
            below = below + w
        place = top
        for i, w in zip(ids, weights):
            place = place + below * (1.0 / segment)
            scene.set_position(i, place)
            below = below - w


def hanging_slinky_with_weight_of(scene, coils):
    """A slinky of `coils` bodies, mass m, stiffness k, hung from a ceiling at 3.5 m, its bottom
    body carrying the weight M (its own piece of the spring added); the top spring is removed at
    t = 0. A rigid twin of mass m + M starts at the weight's height beside it. Watches: the
    weight's first 1 mm, the weight 1 m down (the floor), the twin 1 m down (A9.13, A9.31)."""
    mass = decimal(repr(slinky_law.MODEL_MASS), KILOGRAM)
    weight = decimal(repr(slinky_law.MODEL_WEIGHT), KILOGRAM)
    stiffness = decimal(repr(slinky_law.MODEL_STIFFNESS), STIFFNESS)
    scene.set_axes(2)
    scene.set_step_size(decimal("0.0005", SECOND))
    scene.set_integrator("velocity verlet")
    scene.set_planet("earth")
    top = Vector2(0.0 * METRE, decimal(repr(slinky_law.MODEL_CEILING), METRE))
    ids = scene.add_slinky("Slinky", mass, stiffness, coils, top)
    piece = mass * (1.0 / coils)
    scene.set_mass(ids[-1], piece + weight)
    _hang(scene, ids, top, stiffness * float(coils))
    scene.remove_spring("Slinky top")
    bottom_height = scene.reading(ids[-1]).x[1]
    twin = scene.add_body(
        "Rigid bottom",
        x=Vector2(decimal("0.3", METRE), bottom_height),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=mass + weight,
    )
    scene.watch_arrival(ids[-1], decimal("-0.001", METRE), axis=1)
    floor = decimal(repr(-slinky_law.MODEL_DROP), METRE)
    scene.watch_arrival(ids[-1], floor, axis=1)
    scene.watch_arrival(twin.id, floor, axis=1)
    scene.stop_at_time(decimal("0.7", SECOND))


def hanging_slinky_with_weight(scene):
    hanging_slinky_with_weight_of(scene, 20)


def steel_rod_pushed(scene):
    scene.set_axes(2)
    scene.set_integrator("velocity verlet")
    # each of the 20 masses stands for a 5 cm cell of the 1 m bar, at the cell's centre, so
    # the spacing is L/N and k = E A / spacing = m c^2 / spacing^2 (A9.13)
    spacing = decimal("0.05", METRE)
    scene.set_step_size(spacing / decimal("5200", METRE_PER_SECOND) * 0.2)
    ids = scene.add_chain(
        "Bar",
        20,
        Vector2(decimal("0.025", METRE), 0.0 * METRE),
        Vector2(decimal("0.975", METRE), 0.0 * METRE),
        decimal("0.05", KILOGRAM),
        decimal("0.05", KILOGRAM) * decimal("5200", METRE_PER_SECOND) ** 2 / (spacing * spacing),
        ends="free",
    )
    scene.set_force(ids[0], "Push", Vector2(decimal("1000", NEWTON), 0.0 * NEWTON))
    rigid = scene.add_body(
        "Rigid bar",
        x=Vector2(decimal("0.5", METRE), decimal("0.2", METRE)),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=decimal("1", KILOGRAM),
    )
    scene.set_force(rigid.id, "Push", Vector2(decimal("1000", NEWTON), 0.0 * NEWTON))
    scene.watch_arrival(ids[-1], decimal("0.000001", METRE), axis=0)
    scene.stop_at_time(decimal("0.0006", SECOND))


def springy_newtons_cradle(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.000005", SECOND))
    scene.set_integrator("velocity verlet")
    reach = decimal("0.02", METRE)
    for row, count, law, height in (
        ("Pair", 2, "hooke", "0.1"),
        ("Hooke", 3, "hooke", "0"),
        ("Hertz", 3, "hertz", "-0.1"),
    ):
        ids = []
        for j in range(count):
            gap = decimal("-0.0002", METRE) if j == 0 else 0.0 * METRE
            speed = decimal("1", METRE_PER_SECOND) if j == 0 else 0.0 * METRE_PER_SECOND
            ball = scene.add_body(
                f"{row} {j + 1}",
                x=Vector2(reach * float(j) + gap, decimal(height, METRE)),
                v=Vector2(speed, 0.0 * METRE_PER_SECOND),
                mass=decimal("0.1", KILOGRAM),
            )
            ids.append(ball.id)
        for j in range(count - 1):
            scene.add_contact_spring(
                f"{row} contact {j + 1}",
                ids[j],
                reach,
                second_id=ids[j + 1],
                law=law,
                stiffness=decimal("1000000", STIFFNESS),
                modulus=decimal("1000000000", NEWTON / (METRE * METRE)),
                radius=decimal("0.005", METRE),
            )
    scene.stop_at_time(decimal("0.003", SECOND))


def soft_floor(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.0005", SECOND))
    scene.set_integrator("velocity verlet")
    scene.set_planet("earth")
    ball = scene.add_body(
        "Ball",
        x=Vector2(0.0 * METRE, decimal("0.5", METRE)),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=decimal("1", KILOGRAM),
    )
    scene.add_contact_spring(
        "Floor",
        ball.id,
        decimal("1", METRE),
        anchor=Vector2(0.0 * METRE, decimal("-1", METRE)),
        stiffness=decimal("1000", STIFFNESS),
    )
    scene.watch_position(ball.id, 0.0 * METRE, axis=1)
    scene.watch_velocity(ball.id, 0.0 * METRE_PER_SECOND, axis=1)
    scene.stop_at_time(decimal("0.8", SECOND))


def plucked_at_a_fifth(scene):
    scene.set_axes(2)
    scene.set_integrator("velocity verlet")
    length, speed = decimal("0.65", METRE), decimal("143", METRE_PER_SECOND)
    scene.set_step_size(length * (1.0 / 65) / speed)
    scene.add_string(
        "String",
        length,
        65,
        speed,
        ends=("fixed", "fixed"),
        mass_per_length=decimal("0.005", KILOGRAM / METRE),
    )
    scene.pluck("String", decimal("0.13", METRE), decimal("0.13", METRE), decimal("0.003", METRE))
    scene.stop_at_time(decimal("0.00909", SECOND))


def _deck(scene, name, height, mass, stiffness, damping, outside, source, sway):
    """A structure's mode as a mass on a spring and a dashpot to a fixed point, with a second
    dashpot, below zero, for what feeds it from outside (A9.3)."""
    anchor = Vector2(decimal("-1", METRE), decimal(height, METRE))
    deck = scene.add_body(
        name,
        x=Vector2(sway, decimal(height, METRE)),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=mass,
    )
    scene.add_spring(f"{name} stiffness", deck.id, stiffness, anchor=anchor,
                     rest_length=decimal("1", METRE))  # fmt: skip
    scene.add_dashpot(f"{name} damping", deck.id, damping, anchor=anchor)
    if outside is not None:
        scene.add_dashpot(f"{name} {source}", deck.id, -outside, anchor=anchor, source=source)
    return deck


def millennium_bridge_crowd(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.01", SECOND))
    scene.set_integrator("velocity verlet")
    mass, stiffness = decimal("500000", KILOGRAM), decimal("11703400", STIFFNESS)
    damping = decimal("48381", DAMPING)
    walker = decimal("300", DAMPING)
    for name, height, crowd in (("120 walkers", "0.5", 120), ("200 walkers", "-0.5", 200)):
        _deck(scene, name, height, mass, stiffness, damping, walker * float(crowd), "walkers",
              decimal("0.01", METRE))  # fmt: skip
    scene.stop_at_time(decimal("60", SECOND))


def millennium_evidence(scene):
    """The model's mode beside Dallard et al.'s measured 0.80 Hz (p. 33). No threshold row:
    the critical crowd of 165 is untraced, and a comparison of the model's threshold with
    the bridge's would need the measured modal mass and damping, which the model replaces
    with its chosen 500 t and 1%."""
    rows = find("OSCILLATORS").measurements
    mass, stiffness = decimal("500000", KILOGRAM), decimal("11703400", STIFFNESS)
    omega = sqrt(stiffness / mass)
    frequency = omega * (1.0 / (2.0 * 3.141592653589793))
    return [
        ("the mode's spring and mass", frequency, rows["Millennium Bridge, south span, lateral"]),
    ]


def dallard_limiting_number(frequency, modal_mass, damping, walker_force):
    """Dallard et al.'s limiting number of people, N_L = 8 pi f M zeta / k (2001, p. 28, from
    their equation 9 on p. 27).

    It assumes the walkers are spread uniformly over the whole span and the mode is sinusoidal
    and normalised to unity, so that the sum of the walkers' squared mode shapes is N / 2 (p.
    28). The walkers' negative damping is then k N / 2, and N_L is the number at which it equals
    the damping c = 2 zeta M omega. Dallard et al. say the numerical coefficient alters where the
    walkers are confined to part of the span.
    """
    return 8 * PI * frequency * modal_mass * damping / walker_force


def millennium_as_measured(scene):
    """Dallard et al.'s south span, every figure read from the dataset by its page: 0.80 Hz
    (p. 33), 160 t (p. 33), 0.6 and 0.8% (p. 21), 300 N s/m (p. 27), and the opening day's density
    of 1.3 and 1.5 people per square metre (p. 20) over the south span's 108 m by 4 m (p. 17)."""
    rows = find("OSCILLATORS").measurements
    frequency = rows["Millennium Bridge, south span, lateral"].value
    mass = rows["Millennium Bridge, south span, modal mass, measured"].value
    walker = rows["Millennium Bridge, damping per walker"].value
    low = rows["Millennium Bridge, damping ratio measured, low end"].value
    high = rows["Millennium Bridge, damping ratio measured, high end"].value
    lower = rows["Millennium Bridge, opening day, lower density"].value
    upper = rows["Millennium Bridge, opening day, upper density"].value
    length = rows["Millennium Bridge, south span, length"].value
    width = rows["Millennium Bridge, deck width"].value
    omega = 2 * PI * frequency
    stiffness = mass * omega * omega
    scene.set_axes(2)
    scene.set_step_size(decimal("0.01", SECOND))
    scene.set_integrator("velocity verlet")
    sway = decimal("0.01", METRE)
    _deck(scene, "Empty deck", "0.6", mass, stiffness, 2 * low * mass * omega, None, None, sway)
    _deck(scene, "Low crowd", "0", mass, stiffness, 2 * low * mass * omega,
          lower * length * width / 2 * walker, "walkers", sway)  # fmt: skip
    _deck(scene, "High crowd", "-0.6", mass, stiffness, 2 * high * mass * omega,
          upper * length * width / 2 * walker, "walkers", sway)  # fmt: skip
    scene.stop_at_time(decimal("10", SECOND))


def tacoma_twist(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.01", SECOND))
    scene.set_integrator("velocity verlet")
    mass, stiffness = decimal("1000", KILOGRAM), decimal("1579.14", STIFFNESS)
    damping, still = decimal("12.566", DAMPING), 0.0 * METRE
    forced = _deck(scene, "Vortices at 1 Hz", "1", mass, stiffness, damping, None, None, still)
    scene.set_driving_force(forced.id, "Vortices", Vector2(decimal("100", NEWTON), 0.0 * NEWTON),
                            decimal("6.283185", PER_SECOND))  # fmt: skip
    _deck(scene, "Wind in step", "0", mass, stiffness, damping, decimal("50", DAMPING), "wind",
          decimal("0.01", METRE))  # fmt: skip
    _deck(scene, "Damped", "-1", mass, stiffness, damping * 8.0, decimal("50", DAMPING), "wind",
          decimal("0.01", METRE))  # fmt: skip
    scene.stop_at_time(decimal("40", SECOND))


def tacoma_evidence(scene):
    rows = find("OSCILLATORS").measurements
    omega = sqrt(decimal("1579.14", STIFFNESS) / decimal("1000", KILOGRAM))
    frequency = omega * (1.0 / (2.0 * 3.141592653589793))
    return [
        ("the twist's spring and mass", frequency, rows["Tacoma Narrows, the twist's frequency"])
    ]


def slinky_on_the_moon(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.0005", SECOND))
    scene.set_integrator("velocity verlet")
    scene.set_planet("moon")
    rows = find("PENDULUMS").measurements
    mass = rows["Slinky B's mass"].value
    period = rows["Slinky B's observed fundamental period"].value
    ids = scene.add_slinky(
        "Slinky",
        mass,
        mass * 16.0 / (period * period),
        20,
        Vector2(0.0 * METRE, decimal("1", METRE)),
    )
    scene.remove_spring("Slinky top")
    scene.add_body(
        "Rigid bottom",
        x=Vector2(decimal("0.1", METRE), scene.reading(ids[-1]).x[1]),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=mass * (1.0 / 20),
    )
    scene.watch_arrival(ids[-1], decimal("-0.0001", METRE), axis=1)
    scene.stop_at_time(decimal("0.3", SECOND))


def slinky_moon_evidence(scene):
    rows = find("PENDULUMS").measurements
    period = rows["Slinky B's observed fundamental period"].value
    collapse = period * (1.0 / sqrt(Quantity(48.0, DIMENSIONLESS)))
    return [("T_0 / sqrt 48, on any planet", collapse, rows["Slinky B's collapse time"])]


def a_million_beads(scene):
    scene.set_axes(2)
    scene.set_integrator("velocity verlet")
    speed, bar = decimal("5200", METRE_PER_SECOND), decimal("1", METRE)
    scene.set_step_size(bar * (1.0 / 24) / speed * 0.2)
    for count, height in ((6, "0.1"), (24, "-0.1")):
        spacing = bar * (1.0 / count)
        bead = decimal("1", KILOGRAM) * (1.0 / count)
        ids = scene.add_chain(
            f"{count} beads",
            count,
            Vector2(0.0 * METRE, decimal(height, METRE)),
            Vector2(spacing * float(count - 1), decimal(height, METRE)),
            bead,
            bead * (speed / spacing) * (speed / spacing),
            ends="free",
        )
        scene.set_velocity(ids[0], Vector2(decimal("1", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND))
    scene.stop_at_time(decimal("0.0004", SECOND))


def galileo_at_eighty_degrees(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.0005", SECOND))
    scene.set_integrator("velocity verlet")
    scene.set_planet("earth")
    for name, across, swing in (("At 80 degrees", "1.5", "80"), ("At 2 degrees", "-1.5", "2")):
        pivot = Vector2(decimal(across, METRE), decimal("2", METRE))
        start = decimal(swing, DIMENSIONLESS) - decimal("90", DIMENSIONLESS)
        bob = scene.add_body(
            name,
            x=pivot + polar(decimal("1", METRE), degrees(start)),
            v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
            mass=decimal("1", KILOGRAM),
        )
        scene.add_spring(f"{name}, cord", bob.id, decimal("100000", STIFFNESS), anchor=pivot,
                         rest_length=decimal("1", METRE))  # fmt: skip
        scene.watch_position(bob.id, pivot[0], axis=0)
    scene.stop_at_time(decimal("2.9", SECOND))


def chain_becomes_string(scene):
    scene.set_axes(2)
    scene.set_integrator("velocity verlet")
    bar = decimal("1", METRE)  # the string's length L; the chains' masses total 1 kg
    scene.set_step_size(decimal("0.00046875", SECOND))  # omega_max dt = 0.3 for N = 32 (A9.7)
    tension = decimal("100", NEWTON)  # the string's tension T = K a, the same for every N
    for row, (count, mode) in enumerate(
        ((4, 1), (4, 2), (4, 3), (8, 1), (8, 2), (8, 3), (16, 1), (16, 2), (16, 3),
         (32, 1), (32, 2), (32, 3))):  # fmt: skip
        spacing = bar * (1.0 / count)
        height = decimal(f"{0.1 + 0.07 * row:.2f}", METRE)
        start = spacing * 0.5  # the cells' midpoints: the chain's ends sit half a cell in
        ids = scene.add_chain(
            f"N {count} mode {mode}",
            count,
            Vector2(start, height),
            Vector2(bar - start, height),
            decimal("1", KILOGRAM) * (1.0 / count),
            tension * float(count) / bar,
            ends="free",
        )
        amplitude = spacing * 0.01
        for j, i in enumerate(ids, start=1):
            shape = math.cos(mode * math.pi * (2 * j - 1) / (2 * count))  # A9.16: the free mode
            place = start + spacing * float(j - 1) + amplitude * shape
            scene.set_position(i, Vector2(place, height))
        scene.watch_position(ids[0], start, axis=0)
    scene.stop_at_time(decimal("0.27", SECOND))


TIER9_PRESETS = [
    Preset(
        "SPRING_AND_MASS",
        "A block bounces on a spring",
        "1 kg hung from a 100 N/m spring in the Earth's pull, pulled 0.1 m below its balance "
        "and let go: it swings as -0.1 cos 10t m, period 0.62832 s, beside its closed form.",
        spring_and_mass,
        focus="Block",
        view="vertical",
        tier=9,
    ),
    Preset(
        "DAMPED_THREE_WAYS",
        "Damped three ways",
        "Three blocks on 100 N/m springs with dashpots of 4, 20 and 50 kg/s: one rings down "
        "inside e^(-2t), one returns as fast as it can with no overshoot, one creeps back.",
        damped_three_ways,
        focus="Under",
        view="vertical",
        tier=9,
    ),
    Preset(
        "RESONANCE",
        "Driven at its own frequency",
        "1 N at 10 rad/s on a block whose own frequency is 10 rad/s grows its swing by 0.05 m "
        "a second; at 8 rad/s the swing beats within 0.0556 m, every pi seconds.",
        resonance,
        focus="At 10 rad/s",
        view="plane",
        tier=9,
    ),
    Preset(
        "CHAIN_WAVE_SPEED",
        "A pulse along a chain",
        "Chains of 10 and 25 masses over 5 m, 25 N of stiffness times spacing and 1 kg/m: a "
        "push at one end crosses at nearly 5 m/s, the continuum's speed of sound.",
        chain_wave_speed,
        focus="Ten 1",
        view="plane",
        tier=9,
    ),
    Preset(
        "FALLING_SLINKY",
        "The falling slinky",
        "A 0.25 kg slinky of 1 N/m let go at its top: its bottom hangs still for the collapse "
        "time, 0.2887 s in the continuum, while a rigid body's bottom falls at once.",
        falling_slinky,
        focus="Slinky 20",
        view="vertical",
        tier=9,
    ),
    Preset(
        "HANGING_SLINKY_WITH_WEIGHT",
        "A slinky with a weight at its end",
        "A 0.215 kg model slinky of 1 N/m and 20 coils, with a 0.1 kg weight at its end, let go "
        "at its top: the weight starts to fall at 0.3375 s (formula 0.3423 s) and lands on a "
        "floor 1 m below at 0.5635 s (formula 0.5664 s); a rigid body of the same mass beside it "
        "lands at 0.4515 s.",
        hanging_slinky_with_weight,
        focus="Weight",
        view="vertical",
        tier=9,
    ),
    Preset(
        "STEEL_ROD_PUSHED",
        "A steel bar pushed at one end",
        "A 1 m, 1 kg bar of mild steel as 20 cells of 5 cm, pushed with 1000 N: its far mass "
        "waits about 188 us for the push, then keeps within 24.65 um of a rigid bar.",
        steel_rod_pushed,
        focus="Bar 20",
        view="horizontal",
        tier=9,
    ),
    Preset(
        "SPRINGY_NEWTONS_CRADLE",
        "A Newton's cradle on springs",
        "Balls that touch pass a push through contact springs: two exchange exactly, but three "
        "part at (-0.130, 0.150, 0.980) v under Hooke's law and (-0.071, 0.076, 0.995) v under "
        "Hertz's.",
        springy_newtons_cradle,
        focus="Hooke 3",
        view="horizontal",
        tier=9,
    ),
    Preset(
        "SOFT_FLOOR",
        "A ball on a soft floor",
        "A 1 kg ball dropped 0.5 m onto a floor of 1000 N/m stays in contact 0.1056 s, 6.3% "
        "longer than half a swing on the floor alone; an instant bounce is its limit.",
        soft_floor,
        focus="Ball",
        view="vertical",
        tier=9,
    ),
    Preset(
        "PLUCKED_AT_A_FIFTH",
        "A string plucked at a fifth",
        "A 0.65 m string plucked at a fifth of its length: its 5th, 10th and 15th harmonics are "
        "silent, since sin(n pi / 5) = 0 for them, and at r = 1 every node keeps to "
        "d'Alembert's solution exactly.",
        plucked_at_a_fifth,
        focus=None,
        view="horizontal",
        tier=9,
    ),
    Preset(
        "MILLENNIUM_BRIDGE_CROWD",
        "The Millennium Bridge sways",
        "A span's sideways mode at 0.77 Hz (the south span's measured 0.80 Hz) with walkers who "
        "each feed it like a damping of -300 N s/m: 120 walkers and the sway dies, 200 and it "
        "grows, the threshold near 161.",
        millennium_bridge_crowd,
        focus="200 walkers",
        view="plane",
        tier=9,
        evidence=millennium_evidence,
    ),
    Preset(
        "MILLENNIUM_BRIDGE_AS_MEASURED",
        "The Millennium Bridge as measured",
        "Dallard et al.'s south span, 0.80 Hz and 160 t, with 0.6 to 0.8% damping. Empty, it "
        "dies away; with the opening day's 1.3 to 1.5 walkers per m2 on the span, it grows.",
        millennium_as_measured,
        focus="High crowd",
        view="plane",
        tier=9,
    ),
    Preset(
        "TACOMA_TWIST",
        "Tacoma Narrows twists",
        "A twisting mode at 0.2 Hz: driven at 1 Hz by vortices it barely moves, 1/24 of its "
        "static twist; fed by a wind in step with its own motion it grows; damped, it dies.",
        tacoma_twist,
        focus="Wind in step",
        view="plane",
        tier=9,
        evidence=tacoma_evidence,
    ),
    Preset(
        "SLINKY_ON_THE_MOON",
        "A slinky dropped on the Moon",
        "Cross and Wheatland's plastic slinky, 48.7 g with a period of 1.77 s, let go on the "
        "Moon: it hangs a sixth as long as on the Earth, and its bottom waits the same "
        "T_0 / sqrt 48 = 0.2555 s, against the 0.27 +- 0.01 s they filmed on the Earth.",
        slinky_on_the_moon,
        focus="Slinky 20",
        view="vertical",
        tier=9,
        evidence=slinky_moon_evidence,
    ),
    Preset(
        "A_MILLION_BEADS",
        "How many beads make a bar",
        "A 1 m steel bar as 6 beads and as 24, struck at one end: the lowest mode rings at "
        "2570.4 and 2598.1 Hz against the continuum's 2600 Hz. A million beads would miss it by "
        "4.1e-13 of itself, and stepping them through one ring would take 1,300 years.",
        a_million_beads,
        focus="24 beads 24",
        view="horizontal",
        tier=9,
    ),
    Preset(
        "GALILEO_AT_EIGHTY_DEGREES",
        "Galileo's pendulums at 80 and 2 degrees",
        "Two 1 m pendulums let go at 80 and at 2 degrees: Galileo held that they keep time. "
        "The exact period, by the arithmetic-geometric mean, is 2.28070 s at 80 degrees and "
        "2.00518 s at 2, and the run's crossings give 2.2810 +- 0.0005 s and 2.0055 +- 0.0005 s.",
        galileo_at_eighty_degrees,
        focus="At 80 degrees",
        view="plane",
        tier=9,
    ),
    Preset(
        "CHAIN_BECOMES_STRING",
        "A chain becomes a string",
        "Chains of 4, 8, 16 and 32 masses on springs, one metre long in all, each started in its "
        "lowest three normal modes. Their frequencies, read from the run, fall short of the "
        "string's by (ka)^2/24 to the next order, the error carried beside them.",
        chain_becomes_string,
        focus="N 32 mode 1",
        view="horizontal",
        tier=9,
        saved=SavedRun("0.27"),
    ),
]
