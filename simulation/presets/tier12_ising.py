"""Tier 12's presets of the Ising model: lattices of spins sampled at a temperature.

Each lattice is closed on itself and swept by Metropolis's flips or Wolff's clusters, ten
sweeps a step, its averages read with their standard errors beside the exact results that
apply: every state counted, Kaufman's torus, Onsager's and Yang's infinite lattice, the
ring's transfer matrix. Each build function calls the Scene's public methods and nothing
else, so its explainer can show the very same code.
"""

from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS, SECOND, Quantity, decimal
from engine.tier12_thermodynamics import ising_exact
from simulation.datasets.ising import ISING
from simulation.presets.preset import Preset

SWEEP = decimal("1e-12", SECOND)  # a sweep stands for 1 ps of the clock (A12.69)
STEP = decimal("1e-11", SECOND)  # ten sweeps a step


def _reduced(text):
    return decimal(text, DIMENSIONLESS)


def order_and_disorder(scene):
    scene.set_step_size(STEP)
    for name, t, start, seed in (
        ("Cold, t = 1.8", "1.8", "up", 1),
        ("Critical, t = 2.269", "2.269", "random", 2),
        ("Hot, t = 3.2", "3.2", "random", 3),
    ):
        scene.add_spin_lattice(name, 32, _reduced(t), start=start, seed=seed, sweep_time=SWEEP)
    scene.stop_at_time(decimal("1.5e-9", SECOND))


def every_state_counted(scene):
    scene.set_step_size(STEP)
    scene.add_spin_lattice("Square, 4 x 4", 4, _reduced("2.5"), seed=4, sweep_time=SWEEP)
    scene.add_spin_lattice("Cube, 2 x 2 x 2", 2, _reduced("4"), axes=3, seed=5, sweep_time=SWEEP)
    scene.stop_at_time(decimal("2e-8", SECOND))


def onsagers_temperature(scene):
    scene.set_step_size(STEP)
    for side, seed in ((8, 6), (16, 7), (32, 8)):
        scene.add_spin_lattice(f"{side} x {side} at t_c", side, _reduced("2.269185"),
                               algorithm="wolff", seed=seed, sweep_time=SWEEP)  # fmt: skip
    scene.stop_at_time(decimal("3e-8", SECOND))


def spontaneous_magnetization(scene):
    scene.set_step_size(STEP)
    scene.add_spin_lattice("64 x 64 at t = 2", 64, _reduced("2"), start="up", seed=9,
                           sweep_time=SWEEP)  # fmt: skip
    scene.add_spin_lattice("64 x 64 at t = 2.2", 64, _reduced("2.2"), start="up", seed=10,
                           sweep_time=SWEEP)  # fmt: skip
    scene.stop_at_time(decimal("1e-9", SECOND))


def hysteresis(scene):
    scene.set_step_size(STEP)
    for name, t, seed in (("Below t_c, t = 1.5", "1.5", 11), ("Above t_c, t = 3", "3", 12)):
        scene.add_spin_lattice(name, 32, _reduced(t), field=_reduced("0.6"), start="up",
                               seed=seed, sweep_time=SWEEP)  # fmt: skip
        scene.ramp_spin_field(name, decimal("1e-10", SECOND), decimal("8e-10", SECOND),
                              _reduced("0.6"), _reduced("-0.6"))  # fmt: skip
        scene.ramp_spin_field(name, decimal("9e-10", SECOND), decimal("1.6e-9", SECOND),
                              _reduced("-0.6"), _reduced("0.6"))  # fmt: skip
    scene.stop_at_time(decimal("1.7e-9", SECOND))


def chain_never_orders(scene):
    scene.set_step_size(STEP)
    scene.add_spin_lattice("A ring of 1000 at t = 0.8", 1000, _reduced("0.8"), axes=1,
                           start="up", seed=13, sweep_time=SWEEP)  # fmt: skip
    scene.stop_at_time(decimal("4e-9", SECOND))


def lattice_in_space(scene):
    scene.set_step_size(STEP)
    for name, t, seed in (
        ("16^3 at t = 4", "4", 14),
        ("16^3 at t_c = 4.5115", "4.511523", 15),
        ("16^3 at t = 5", "5", 16),
    ):
        scene.add_spin_lattice(name, 16, _reduced(t), axes=3, algorithm="wolff", seed=seed,
                               sweep_time=SWEEP)  # fmt: skip
    scene.stop_at_time(decimal("1e-9", SECOND))


def four_axes(scene):
    scene.set_step_size(STEP)
    for name, t, seed in (("8^4 at t = 6.68", "6.68", 17), ("8^4 at t = 8, Weiss's t_c", "8", 18)):
        scene.add_spin_lattice(name, 8, _reduced(t), axes=4, algorithm="wolff", seed=seed,
                               sweep_time=SWEEP)  # fmt: skip
    scene.stop_at_time(decimal("1e-9", SECOND))


def critical_slowing_down(scene):
    scene.set_step_size(STEP)
    scene.add_spin_lattice("Metropolis at t_c", 32, _reduced("2.269185"), seed=19,
                           sweep_time=SWEEP)  # fmt: skip
    scene.add_spin_lattice("Wolff at t_c", 32, _reduced("2.269185"), algorithm="wolff", seed=19,
                           sweep_time=SWEEP)  # fmt: skip
    scene.stop_at_time(decimal("4e-9", SECOND))


def quench(scene):
    scene.set_step_size(STEP)
    scene.add_spin_lattice("Quenched to t = 1", 64, _reduced("1"), start="random", seed=20,
                           sweep_time=SWEEP, settle=0)  # fmt: skip
    scene.stop_at_time(decimal("1e-9", SECOND))


def _exponent_evidence(scene):
    """Onsager and Yang's exact beta = 1/8, and Weiss's 1/2, beside three real magnets."""
    rows = []
    for label in ("beta of K2CoF4", "beta of Rb2CoF4", "beta of an iron monolayer on W(110)"):
        rows.append(("Onsager and Yang's lattice: beta = 1/8", Quantity(0.125), ISING[label]))
        rows.append(("Weiss's mean field: beta = 1/2", Quantity(0.5), ISING[label]))
    return rows


def _critical_coupling_evidence(scene):
    """Weiss's critical coupling of the cube, 1/6, beside Ferrenberg, Xu and Landau's."""
    weiss = 1.0 / ising_exact.mean_field_temperature(3)
    return [("Weiss's mean field: K_c = 1/6", weiss,
             ISING["critical coupling of the simple cubic lattice"])]  # fmt: skip


def _ising(key, name, description, build, focus, evidence=None):
    return Preset(key, name, description, build, focus=focus, view="systems", tier=12,
                  evidence=evidence)  # fmt: skip


TIER12_ISING_PRESETS = [
    _ising(
        "ISING_ORDER_AND_DISORDER",
        "Spins below, at and above t_c",
        "Three 32 x 32 lattices of spins at kT/J = 1.8, 2.269 and 3.2: the cold one stays "
        "magnetized, the critical one is a froth of clusters of every size, the hot one is "
        "noise. Each energy agrees with Kaufman's exact torus.",
        order_and_disorder,
        "Critical, t = 2.269",
    ),
    _ising(
        "ISING_EVERY_STATE_COUNTED",
        "Metropolis against every state counted",
        "A 4 x 4 lattice has 65 536 states and a 2 x 2 x 2 cube 256: each is counted, and the "
        "exact averages at a temperature set beside Metropolis's. Energy, magnetization, heat "
        "capacity and susceptibility agree within three standard errors.",
        every_state_counted,
        "Square, 4 x 4",
    ),
    _ising(
        "ISING_ONSAGERS_TEMPERATURE",
        "Binder's cumulant at Onsager's t_c",
        "Lattices of 8, 16 and 32 a side at Onsager's kT_c/J = 2.269185, sampled by Wolff's "
        "clusters: Binder's cumulant is the same 0.61 at every size, the mark of the critical "
        "point, where the lattice looks alike at every scale.",
        onsagers_temperature,
        "32 x 32 at t_c",
    ),
    _ising(
        "ISING_SPONTANEOUS_MAGNETIZATION",
        "Yang's magnetization, and beta = 1/8",
        "64 x 64 lattices at kT/J = 2 and 2.2 hold 0.911 and 0.785 of their spins aligned, as "
        "Yang's exact formula gives; the exponent 1/8 it implies is the one measured in "
        "K2CoF4, Rb2CoF4 and an iron film one atom thick, and mean field's 1/2 is not.",
        spontaneous_magnetization,
        "64 x 64 at t = 2",
        _exponent_evidence,
    ),
    _ising(
        "ISING_HYSTERESIS",
        "A magnet remembers its field",
        "A field swept from +0.6 to -0.6 and back: below t_c the magnetization holds on until "
        "the field is strongly against it and then turns over at once, tracing a loop; above "
        "t_c it follows the field, and the loop closes.",
        hysteresis,
        "Below t_c, t = 1.5",
    ),
    _ising(
        "ISING_CHAIN_NEVER_ORDERS",
        "A chain of spins never orders",
        "A ring of 1000 spins started all up at kT/J = 0.8 breaks into domains: each wall costs "
        "2J and gains k ln N of entropy, so at any temperature walls appear and the "
        "magnetization falls to zero. The correlation length is the exact 6.02 sites.",
        chain_never_orders,
        "A ring of 1000 at t = 0.8",
    ),
    _ising(
        "ISING_IN_SPACE",
        "Spins in three axes",
        "Lattices of 16^3 spins at kT/J = 4, 4.5115 and 5: ordered, critical and disordered. "
        "The cube orders up to kT_c/J = 4.5115, below mean field's 6, as Ferrenberg, Xu and "
        "Landau's runs of up to 1024^3 spins place it.",
        lattice_in_space,
        "16^3 at t_c = 4.5115",
        _critical_coupling_evidence,
    ),
    _ising(
        "ISING_FOUR_AXES",
        "Spins in four axes",
        "A universe of four axes: lattices of 8^4 spins, each with eight neighbours, order "
        "below kT/J = 6.68, within a sixth of mean field's 8. The more neighbours a spin has, "
        "the better the mean of them stands for each.",
        four_axes,
        "8^4 at t = 6.68",
    ),
    _ising(
        "ISING_CRITICAL_SLOWING_DOWN",
        "Single flips slow down at t_c",
        "The same 32 x 32 lattice at t_c, swept by Metropolis's single flips and by Wolff's "
        "clusters: the flips need about a hundred sweeps to forget the magnetization, the "
        "clusters a few.",
        critical_slowing_down,
        "Metropolis at t_c",
    ),
    _ising(
        "ISING_QUENCH",
        "Domains coarsen after a quench",
        "A 64 x 64 lattice of random spins, infinitely hot, dropped to kT/J = 1: domains of "
        "each sign form and grow, their walls shortening, the energy falling toward its "
        "equilibrium -1.997 per spin as the domains' size grows as the square root of time.",
        quench,
        "Quenched to t = 1",
    ),
]
