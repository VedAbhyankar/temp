"""Tier 12's presets for the gas: one speed becomes Maxwell and Boltzmann's spread, the ideal gas
law emerges as the dilute limit of hard discs, and Boyle's air is halved and quartered beside
his own table. Each build function calls the Scene's public methods and nothing else, so its
explainer can show the very same code.
"""

import math

from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS, METRE, SECOND, decimal
from engine.tier1_vectors.vector import Vector
from engine.tier2_dynamics.units import KILOGRAM
from engine.tier12_thermodynamics import distributions, kinetic
from engine.tier12_thermodynamics import equations_of_state as states
from engine.tier12_thermodynamics.units import BOLTZMANN, KELVIN
from simulation.datasets.miller_kusch import point
from simulation.datasets.thermal import BOYLE_ROWS, boyle_row
from simulation.presets.preset import Preset

ARGON = "6.6335e-26"  # kg: argon's 39.948 u
DIAMETER = "0.34e-9"  # m: chosen, argon-like; it sets only the collision rate


def one_speed_becomes_maxwell(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("10e-12", SECOND))
    side = decimal("42.6e-9", METRE)
    scene.add_gas(
        "Argon", 400, Vector(side, side), decimal("273.15", KELVIN), decimal(ARGON, KILOGRAM),
        decimal(DIAMETER, METRE), seed=1, start="one speed", settle=decimal("96e-12", SECOND),
    )  # fmt: skip
    scene.set_gas_snapshots("Argon", decimal("48e-12", SECOND))
    scene.stop_at_time(decimal("1e-9", SECOND))


def ideal_gas_law(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("20e-12", SECOND))
    for name, side, corner in (
        ("Dense", "13.5e-9", "0"), ("Middling", "21.3e-9", "20e-9"), ("Dilute", "42.6e-9", "50e-9"),
    ):  # fmt: skip
        size = Vector(decimal(side, METRE), decimal(side, METRE))
        scene.add_gas(
            name, 100, size, decimal("273.15", KELVIN), decimal(ARGON, KILOGRAM),
            decimal(DIAMETER, METRE), seed=3, low=Vector(decimal(corner, METRE), 0.0 * METRE),
            settle=decimal("0.2e-9", SECOND),
        )  # fmt: skip
    scene.stop_at_time(decimal("3e-9", SECOND))


def crowded_walls(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("10e-12", SECOND))
    for name, count, side, corner in (
        ("100 discs", 100, "4.76e-9", "0"), ("400 discs", 400, "9.53e-9", "8e-9"),
    ):  # fmt: skip  # sides that the discs cover 0.400 of: N pi r^2 / L^2
        size = Vector(decimal(side, METRE), decimal(side, METRE))
        scene.add_gas(
            name, count, size, decimal("273.15", KELVIN), decimal(ARGON, KILOGRAM),
            decimal(DIAMETER, METRE), seed=1, low=Vector(decimal(corner, METRE), 0.0 * METRE),
            settle=decimal("20e-12", SECOND),
        )  # fmt: skip
        scene.set_gas_snapshots(name, decimal("1e-12", SECOND))  # three meetings a disc apart
    scene.stop_at_time(decimal("0.3e-9", SECOND))


def miller_kusch_beam(scene):
    scene.set_axes(3)
    scene.set_step_size(decimal("50e-12", SECOND))
    side = decimal("20.2e-9", METRE)
    scene.add_gas(
        "Thallium", 400, Vector(side, side, side), decimal("870", KELVIN),
        decimal("3.3938e-25", KILOGRAM), decimal(DIAMETER, METRE), seed=7,
        walls_kind="thermal", wall_temperature=decimal("870", KELVIN),
        settle=decimal("0.1e-9", SECOND),
    )  # fmt: skip
    low, high = decimal("6.1e-9", METRE), decimal("14.1e-9", METRE)
    scene.set_gas_hole("Thallium", "right wall", Vector(low, low), Vector(high, high))
    scene.set_gas_snapshots("Thallium", decimal("0.1e-9", SECOND))
    scene.stop_at_time(decimal("2e-9", SECOND))


def miller_kusch_1955(scene):
    scene.set_axes(3)
    scene.set_step_size(decimal("50e-12", SECOND))
    side = decimal("20.2e-9", METRE)
    scene.add_gas(
        "Thallium", 400, Vector(side, side, side), decimal("870", KELVIN),
        decimal("3.3938e-25", KILOGRAM), decimal(DIAMETER, METRE), seed=7,
        walls_kind="thermal", wall_temperature=decimal("870", KELVIN),
        settle=decimal("0.1e-9", SECOND),
    )  # fmt: skip
    scene.set_gas_hole(
        "Thallium", "right wall",
        Vector(decimal("8.1e-9", METRE), decimal("2.1e-9", METRE)),
        Vector(decimal("12.1e-9", METRE), decimal("18.1e-9", METRE)),
    )  # fmt: skip
    scene.set_gas_snapshots("Thallium", decimal("0.1e-9", SECOND))
    scene.stop_at_time(decimal("2e-9", SECOND))


FIGURE_MAXIMUM = 20.0  # the figure's intensity at its maximum, V = 1: its own units
# run 99's points the evidence reads: seven of its 24, chosen by hand to span the steep rise to
# the tail; all 51 are checked in tests/test_tier12_gas_presets.py
MILLER_KUSCH_ROWS = ((99, "0.484"), (99, "0.619"), (99, "0.823"), (99, "1.226"), (99, "1.411"),
                     (99, "1.613"), (99, "1.781"))  # fmt: skip


def miller_kusch_evidence(scene):
    """The slit's beam, from the gas core's own density, beside run 99 of Miller and Kusch's
    figure: with the selector's window growing as v (v^4 e^(-x)), and without it (v^3 e^(-x)).

    Each curve is placed at 20 where V = 1, the figure's own scale and unit of speed (A12.40);
    the temperature leaves the formula, and the oven's, unread in the paper, is not needed;
    the two scales come from the figure, so the shape alone is tested.
    """
    gas = scene.gas("Thallium")
    mass, kelvin, k = gas.mass.value, gas.wall_temperature, BOLTZMANN.value
    volume = math.prod(s - gas.diameter.value for s in gas.size)
    free = kinetic.mean_free_path(gas.axes, gas.count / volume, gas.diameter.value)
    opening = max(min(h - l for l, h in zip(lows, highs)) for _, lows, highs in gas.holes)
    distributions.knudsen(free, opening)  # A12.39: the slit narrower than the free path
    top = point(99, "1.007")
    if abs(top.value.value - FIGURE_MAXIMUM) > 3 * top.sigma.value:  # A12.40: scale of 20
        raise ValueError("the figure's maximum does not read 20 at V = 1 (A12.40)")
    theories = (
        ("ideal slit and a selector whose window grows as v, v^4 e^(-m v^2/2kT)", True, 2),
        ("ideal slit, no selector, v^3 e^(-m v^2/2kT)", False, 1),
    )  # fmt: skip
    rows = []
    for theory, selector, extra in theories:
        density = distributions.effusion_density(gas.axes, mass, kelvin, k, selector)
        peak = distributions.most_probable_speed(gas.axes, mass, kelvin, k, extra)
        for run, speed in MILLER_KUSCH_ROWS:
            shape = density(float(speed) * peak) / density(peak)
            rows.append((theory, decimal(repr(FIGURE_MAXIMUM * shape), DIMENSIONLESS),
                         point(run, speed)))  # fmt: skip
    return rows


BOYLE_SPACES = (48, 36, 24, 16, 12)


def boyles_j_tube(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("50e-12", SECOND))
    width = decimal("50e-9", METRE)
    for k, spaces in enumerate(BOYLE_SPACES):
        height = decimal(f"{spaces * 3.8}e-9", METRE)  # 3.8 nm of tube a space: chosen
        scene.add_gas(
            f"{spaces} spaces", 200, Vector(width, height), decimal("288.15", KELVIN),
            decimal(ARGON, KILOGRAM), decimal(DIAMETER, METRE), seed=5,
            low=Vector(decimal(f"{60 * k}e-9", METRE), 0.0 * METRE),
            settle=decimal("0.5e-9", SECOND),
        )  # fmt: skip
    scene.stop_at_time(decimal("5e-9", SECOND))


def boyle_evidence(scene):
    """Boyle's rows beside hard discs at the run's own packing, its one constant fitted to the
    table: D = K Z(η_A) / A (a model other than the D A constant the sigma was read about)."""
    packing = {}
    for spaces in BOYLE_SPACES:
        gas = scene.gas(f"{spaces} spaces")
        volume = math.prod(s - gas.diameter.value for s in gas.size)
        packing[spaces] = states.packing_fraction(gas.count, 0.5 * gas.diameter.value, volume, 2)
    first_volume = packing[48]

    def z(spaces):  # η grows as the space shrinks, for the table's other rows too
        return states.hard_disc_z(first_volume * 48 / spaces)

    logs = [math.log(boyle_row(a).value.value * a / z(a)) for a, _ in BOYLE_ROWS]
    constant = math.exp(math.fsum(logs) / len(logs))
    theory = "hard discs at the run's packing, one constant fitted"
    return [
        (theory, decimal(repr(constant * z(a) / a), boyle_row(a).value.dimension), boyle_row(a))
        for a in BOYLE_SPACES
    ]


REVERSAL_PS = ("10", "20", "30", "40", "60", "80")  # the turns, picoseconds after the start


def reversed_gas(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("2e-12", SECOND))
    side = decimal("21.3e-9", METRE)  # 100 discs of 0.34 nm cover 0.020 of the square
    for k, turn in enumerate(REVERSAL_PS):
        name = f"Turned at {turn} ps"
        corner = Vector(decimal(f"{25 * (k % 3)}e-9", METRE), decimal(f"{25 * (k // 3)}e-9", METRE))
        scene.add_gas(
            name, 100, Vector(side, side), decimal("273.15", KELVIN), decimal(ARGON, KILOGRAM),
            decimal(DIAMETER, METRE), seed=1, low=corner, arithmetic="ranges",
        )  # fmt: skip
        scene.reverse_gas(name, at=decimal(f"{turn}e-12", SECOND))
    scene.stop_at_time(decimal("160e-12", SECOND))


TIER12_GAS_PRESETS = [
    Preset(
        "REVERSED_GAS",
        "Loschmidt's gas run backwards",
        "Six copies of one gas of 100 argon-like discs, in proven ranges, each turned round "
        "after 10 to 80 ps and run as long again. Every disc still proven comes back to its "
        "start within its range; past a few meetings per disc no proof survives the trip, "
        "and the rest miss by up to diameters.",
        reversed_gas,
        focus=None,
        view="plane",
        tier=12,
    ),
    Preset(
        "MAXWELL_BOLTZMANN_FROM_ONE_SPEED",
        "One speed becomes a spread of speeds",
        "400 argon-like discs all start at 337.198 m/s, 273.15 K exactly: after five "
        "collisions each their speeds pass the chi-squared test against the shell of fixed "
        "energy and against Maxwell and Boltzmann.",
        one_speed_becomes_maxwell,
        focus=None,
        view="plane",
        tier=12,
    ),
    Preset(
        "IDEAL_GAS_LAW",
        "The ideal gas law as a dilute limit",
        "Three gases of 100 discs at 273.15 K, packed 0.05, 0.02 and 0.005: Z = P V / N k T "
        "falls toward 1 as the gas thins, along Henderson's Z for hard discs.",
        ideal_gas_law,
        focus=None,
        view="plane",
        tier=12,
    ),
    Preset(
        "CROWDED_WALLS",
        "Discs crowd the walls of a dense gas",
        "100 and 400 discs cover 0.400 of their boxes: the walls hold extra discs, the middle "
        "is thinner than N / V, and the pressure meets Henderson's Z at the middle's density "
        "(A12.35).",
        crowded_walls,
        focus=None,
        view="plane",
        tier=12,
    ),
    Preset(
        "BOYLES_J_TUBE",
        "Boyle's air halved and quartered",
        "200 discs at 288.15 K in tubes of 48, 36, 24, 16 and 12 spaces: the pressure times "
        "the space stays constant, beside Boyle's 1662 table.",
        boyles_j_tube,
        focus=None,
        view="plane",
        tier=12,
        evidence=boyle_evidence,
    ),
    Preset(
        "MILLER_KUSCH_BEAM",
        "Atoms leaving an oven through a hole",
        "400 thallium atoms in an oven 20.2 nm across with walls at 870 K: the atoms that "
        "leave through an 8 nm hole carry the flux, their speeds weighted by v, faster than "
        "the atoms inside.",
        miller_kusch_beam,
        focus=None,
        view="solid",
        tier=12,
    ),
    Preset(
        "MILLER_KUSCH_1955",
        "Thallium atoms through a slit, beside Miller and Kusch",
        "400 thallium atoms in an oven at 870 K (chosen) with a slit 4 nm wide: the atoms "
        "that leave carry the flux, v^3 e^(-m v^2/2kT), and behind a selector whose window "
        "grows as v, v^4; the second follows Miller and Kusch's thallium beam of 1955.",
        miller_kusch_1955,
        focus=None,
        view="solid",
        tier=12,
        evidence=miller_kusch_evidence,
    ),
]
