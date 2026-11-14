"""Tier 12's presets for a piston in the gas of hard discs: the first law and the adiabat on a
slow and a slammed compression; a push carried to a far wall at the speed of sound, Newton's
isothermal front and Laplace's adiabatic one beside it, with the cannon of 1823 and argon's
resonator; the same push in a narrow tube whose walls take the heat, and in a universe whose
molecules never meet. Each build function calls the Scene's public methods and nothing else,
so its explainer can show the very same code.
"""

import math

from engine.tier0_kinematics_scalar.quantity import (
    METRE,
    METRE_PER_SECOND,
    SECOND,
    Quantity,
    decimal,
)
from engine.tier1_vectors.vector import Vector
from engine.tier2_dynamics.units import KILOGRAM
from engine.tier12_thermodynamics.units import BOLTZMANN, KELVIN
from simulation.datasets.sound import ARGON_SOUND, SOUND, SPEED
from simulation.datasets.sound_history import SOUND_HISTORY
from simulation.presets.preset import Preset


def piston_slow_and_fast(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("20e-12", SECOND))
    side = decimal("9.5e-9", METRE)
    for name, speed, seed, corner in (
        ("Dilute, 20 m/s", "20", 1, "0"), ("Dense, 6 m/s", "6", 1, "35e-9"),
        ("Dense, 6 m/s, again", "6", 2, "50e-9"), ("Dense, 20 m/s", "20", 1, "65e-9"),
        ("Dense, 20 m/s, again", "20", 2, "80e-9"), ("Dense, 400 m/s", "400", 1, "95e-9"),
    ):  # fmt: skip
        width = decimal("30e-9", METRE) if name.startswith("Dilute") else side
        scene.add_gas(
            name, 100, Vector(width, width), decimal("273.15", KELVIN),
            decimal("6.6335e-26", KILOGRAM), decimal("0.34e-9", METRE), seed=seed,
            low=Vector(decimal(corner, METRE), 0.0 * METRE),
        )  # fmt: skip
        stroke = width / 2.0  # half the box: the area halved
        rate = decimal(speed, METRE_PER_SECOND)
        scene.set_gas_piston(name, "left wall", [(stroke / rate, rate)])
    scene.stop_at_time(decimal("0.84e-9", SECOND))


def newton_against_laplace(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("10e-12", SECOND))
    length, width = decimal("60e-9", METRE), decimal("8e-9", METRE)
    for seed in range(1, 13):
        name = f"Seed {seed}"
        scene.add_gas(
            name, 264, Vector(length, width), decimal("273.15", KELVIN),
            decimal("6.6335e-26", KILOGRAM), decimal("0.34e-9", METRE), seed=seed,
            low=Vector(0.0 * METRE, decimal(f"{10 * (seed - 1)}e-9", METRE)),
        )  # fmt: skip
        push = decimal("100", METRE_PER_SECOND)
        scene.set_gas_piston(name, "left wall", [(decimal("0.3e-9", SECOND), push)])
    scene.stop_at_time(decimal("0.24e-9", SECOND))


def sound_in_a_narrow_tube(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("10e-12", SECOND))
    length, width = decimal("60e-9", METRE), decimal("8e-9", METRE)
    for seed in range(1, 9):
        name = f"Tube {seed}"
        scene.add_gas(
            name, 264, Vector(length, width), decimal("273.15", KELVIN),
            decimal("6.6335e-26", KILOGRAM), decimal("0.34e-9", METRE), seed=seed,
            low=Vector(0.0 * METRE, decimal(f"{10 * (seed - 1)}e-9", METRE)),
        )  # fmt: skip
        for wall in ("bottom wall", "top wall"):
            scene.set_gas_wall(name, wall, "thermal", decimal("273.15", KELVIN))
        push = decimal("100", METRE_PER_SECOND)
        scene.set_gas_piston(name, "left wall", [(decimal("0.3e-9", SECOND), push)])
    scene.stop_at_time(decimal("0.24e-9", SECOND))


def sound_without_meetings(scene):
    scene.bend("A12.3", False)
    scene.set_axes(2)
    scene.set_step_size(decimal("10e-12", SECOND))
    length, width = decimal("60e-9", METRE), decimal("8e-9", METRE)
    for seed in range(1, 9):
        name = f"Free {seed}"
        scene.add_gas(
            name, 264, Vector(length, width), decimal("273.15", KELVIN),
            decimal("6.6335e-26", KILOGRAM), decimal("0.34e-9", METRE), seed=seed,
            low=Vector(0.0 * METRE, decimal(f"{10 * (seed - 1)}e-9", METRE)),
        )  # fmt: skip
        push = decimal("100", METRE_PER_SECOND)
        scene.set_gas_piston(name, "left wall", [(decimal("0.3e-9", SECOND), push)])
    scene.stop_at_time(decimal("0.24e-9", SECOND))


# Air's evidence. Newton's sound is the speed of a pulse in an isothermal gas, c² = P/ρ; he
# read P/ρ as g H, H the height of a uniform air whose weight the barometer balances,
# H = h (ρ_Hg/ρ_w) / (ρ_air/ρ_w), and g from the pendulum: a pendulum of length L swings
# there and back in 2π √(L/g), so one of two seconds has g = π² L / (1 s)². Then
# c = √(g H) = π √(H L) per second. Laplace's correction multiplies by √γ, γ = c_p / c_v.
P_STANDARD = 101325.0  # Pa: 760 mm of mercury, the standard atmosphere, exact by definition
DIATOMIC_RANGE = 1e-3  # A12.98: the share of c an estimate allows for what γ = 7/5 leaves out


def newton_from_his_data():
    """Newton's own run, from his figures: c = π √(H L) / s, H = h (Hg / water) (water / air)
    (A12.98). Its inputs are statements, so it carries only their rounding."""
    data = SOUND_HISTORY
    air = data["Newton: air to water, by weight"].value.value
    mercury = data["Newton: quicksilver to water, by weight"].value.value
    height = data["Newton: the quicksilver's height"].value.value
    pendulum = data["Newton: the pendulum of two seconds a swing there and back"].value.value
    uniform = height * mercury / air  # m: the height of a uniform air
    return math.pi * math.sqrt(uniform * pendulum)  # m/s: the pendulum of 2 s, π² L / s²


def air_ratio_range():
    """P/ρ of dry air at 0 C and the standard atmosphere, in m²/s², and the share of it its
    range spans: three sigma of the density's (A0.40)."""
    density = SOUND["dry air at 0 C and 760 mm Hg, density"]
    ratio = P_STANDARD / density.value.value
    return ratio, 3.0 * density.sigma.value / density.value.value


def air_evidence(scene):
    """Newton's and Laplace's sound in air, from the data of their time and of ours (A12.98)."""
    history, modern = SOUND_HISTORY, SOUND
    dutch = history["dry air at 0 C, Moll and van Beek, 1823"]
    paris = history["dry air at 0 C, the Bureau des longitudes, 1822"]
    hardy = modern["dry air at 0 C, Hardy, Telfair and Pielemeier"]
    ratio, share = air_ratio_range()
    rows = [("Newton 1687, from his own figures", Quantity(newton_from_his_data(), SPEED),
             history["sound measured, as Newton quotes it"])]  # fmt: skip
    theories = [
        ("Newton's isothermal sound, γ = 1", 1.0, 0.0),
        ("Laplace 1816, γ = 1.4954 of Delaroche and Bérard",
         history["Delaroche and Berard: c_p / c_v of air, as Laplace used it"].value.value, 0.0),
        ("Laplace with Gay-Lussac and Welter's γ = 1.3748",
         history["Gay-Lussac and Welter: c_p / c_v of air"].value.value, 0.0),
        ("Kinetic theory, γ = 7/5 for a diatomic gas", 1.4, DIATOMIC_RANGE),
    ]  # fmt: skip
    for theory, gamma, estimate in theories:
        speed = math.sqrt(gamma * ratio)
        radius = speed * (0.5 * share + estimate)  # A12.98: c ∝ √(P/ρ); the estimate added
        for measurement in (dutch, paris, hardy):
            rows.append((theory, Quantity(speed, SPEED, radius), measurement))
    return rows


def argon_evidence(scene):
    """The speed of sound in argon at 273.16 K and zero pressure, Moldover's resonator, beside
    kinetic theory's adiabatic √(5kT/3m) and Newton's isothermal √(kT/m), for an atom of
    Moldover's working argon; each prediction's range is three sigma of the atom's mass, half
    that share in the speed (A0.40, A12.98)."""
    measured = ARGON_SOUND["argon at 273.16 K, zero pressure, Moldover"]
    atom = ARGON_SOUND["the mass of an atom of Moldover's working argon"]
    m, share = atom.value.value, 1.5 * atom.sigma.value / atom.value.value
    k_t = BOLTZMANN.value * 273.16  # k exact since 2019
    rows = []
    for theory, gamma in (("Laplace's adiabatic sound in argon, γ = 5/3", 5.0 / 3.0),
                          ("Newton's isothermal sound in argon, γ = 1", 1.0)):  # fmt: skip
        speed = math.sqrt(gamma * k_t / m)
        rows.append((theory, Quantity(speed, SPEED, speed * share), measured))
    return rows


def sound_evidence(scene):
    return air_evidence(scene) + argon_evidence(scene)


TIER12_PISTON_PRESETS = [
    Preset(
        "PISTON_SLOW_AND_SLAMMED",
        "A piston slow and slammed",
        "Six gases of 100 argon-like discs halved in area by a piston at 6, 20 and 400 m/s: "
        "the work equals the gain of energy rebound by rebound; slow, the gas follows the "
        "adiabat of hard discs; slammed at nearly the speed of sound, it ends hotter, and the entropy it "
        "made is counted.",
        piston_slow_and_fast,
        focus=None,
        view="plane",
        tier=12,
    ),
    Preset(
        "NEWTON_AGAINST_LAPLACE",
        "Newton against Laplace",
        "Twelve channels of 264 discs, each pushed at 100 m/s by a piston: the push reaches "
        "the far wall at Laplace's adiabatic speed, not Newton's isothermal one. Beside it, "
        "Newton's 979 feet a second from his own figures, Laplace's correction with the "
        "specific heats of 1816 and 1822, the cannon of 1822 and 1823, and argon's resonator.",
        newton_against_laplace,
        focus=None,
        view="plane",
        tier=12,
        evidence=sound_evidence,
    ),
    Preset(
        "SOUND_IN_A_NARROW_TUBE",
        "Sound in a narrow tube",
        "The same push in channels whose long walls hold 273.15 K: the walls draw off the "
        "heat of compression, Newton's condition; the front's speed, read from eight seeds, "
        "lies between Laplace's and Newton's and cannot yet choose between them.",
        sound_in_a_narrow_tube,
        focus=None,
        view="plane",
        tier=12,
    ),
    Preset(
        "SOUND_WITHOUT_MEETINGS",
        "Sound where molecules never meet",
        "The same push in a universe whose molecules pass through one another (A12.3 bent): "
        "no front forms; the push reaches the far wall smeared over the molecules' speeds.",
        sound_without_meetings,
        focus=None,
        view="plane",
        tier=12,
    ),
]
