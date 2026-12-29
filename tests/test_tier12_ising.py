"""Tier 12: proven exponentials, the statistics of a correlated run, and the Ising model.

The exponentials' ranges hold values computed to 60 digits by Python's decimal module. A
first-order autoregressive series of known correlation gives back its own standard error.
Metropolis's sweeps of a 4 x 4 torus agree with every one of its 65 536 states counted;
Kaufman's partition function of the same torus gives the same energy and heat capacity as
the count; Onsager's and Yang's closed forms hold their values. The Scene runs a lattice on
its clock, repeats it from its seed, and sets each average beside its exact prediction.
"""

import math
import random
from decimal import Decimal, getcontext

import pytest
from registry_checks import missing_tests, numbered, uncited_enforcers

from mathematics.core.quantity import DIMENSIONLESS, SECOND, Quantity, decimal
from mathematics.special import exponential as ex
from physics.thermodynamics import ising, ising_exact
from mathematics.spectral import montecarlo
from physics.assumptions.tier12_statistical import ASSUMPTIONS
from simulation.observables import system_readings
from simulation.scene import Scene
from simulation.tier_assumptions.tier12 import ASSUMPTIONS as TIER12_STATISTICAL_ASSUMPTIONS

getcontext().prec = 60


def holds(found, exact):
    return Decimal(found.lower) <= exact <= Decimal(found.upper)


def test_every_statistical_assumption_names_code_that_cites_it_and_tests_that_exist():
    for registry in (ASSUMPTIONS, TIER12_STATISTICAL_ASSUMPTIONS):
        assert uncited_enforcers(registry) == []
        assert missing_tests(registry) == []
        assert numbered([a.id for a in registry], 12)


def test_exponentials_and_logarithms_hold_the_exact_values():
    for a in (-699.0, -20.5, -1.0, -0.3, 1e-300, 1e-10, 0.3, 1.0, 2.5, 100.0, 699.0):
        assert holds(ex.exp(Quantity(a)), Decimal(a).exp())
    for a in (1e-300, 1e-10, 0.3, 0.7071067811865476, 1.0, 1.0000001, 2.0, 1e300):
        assert holds(ex.log(Quantity(a)), Decimal(a).ln())
    wide = ex.exp(Quantity(1.0, DIMENSIONLESS, radius=0.25))
    assert holds(wide, Decimal(0.75).exp()) and holds(wide, Decimal(1.25).exp())
    assert holds(ex.log_of_whole(math.factorial(1000)), Decimal(math.factorial(1000)).ln())
    assert ex.exp(Quantity(-800.0)).lower <= 0.0 <= ex.exp(Quantity(-800.0)).upper
    with pytest.raises(OverflowError):
        ex.exp(Quantity(800.0))


def test_the_elliptic_integral_and_the_mean_of_means_hold_the_exact_values():
    # Gauss's constant: M(1, sqrt 2) = 1.19814023473559220743992249228032387822...
    found = ex.mean_of_means(Quantity(1.0), ex.sqrt(Quantity(2.0)))
    assert holds(found, Decimal("1.19814023473559220743992249228032387822"))
    assert found.radius < 1e-14
    # K(1/2) = 1.68575035481259604287120365779907698950...
    assert holds(ex.elliptic_k(Quantity(0.5)), Decimal("1.68575035481259604287120365779907698950"))


def test_a_correlated_series_gives_back_its_own_standard_error():
    # x_(n+1) = r x_n + noise: tau = (1 + r)/(2 (1 - r)) = 9.5 for r = 0.9; the mean's error
    # over many independent runs is the spread of their means.
    r, n, runs = 0.9, 4000, 40
    means, errors = [], []
    for seed in range(runs):
        draw, x, series = random.Random(seed), 0.0, []
        for _ in range(n):
            x = r * x + draw.gauss(0.0, 1.0)
            series.append(x)
        found = montecarlo.estimate(series)
        means.append(found.mean)
        errors.append(found.error)
    spread = math.sqrt(sum(m * m for m in means) / runs)
    typical = sum(errors) / runs
    assert 0.75 < typical / spread < 1.33
    assert 6.0 < montecarlo.integrated_time(series) < 15.0


def test_a_lattice_keeps_its_energy_and_magnetization_exact_through_every_flip():
    draw = random.Random(2)
    for side, axes in ((5, 1), (4, 2), (3, 3), (2, 4)):
        lattice = ising.SpinLattice(side, axes, [draw.choice((1, -1)) for _ in range(side**axes)])
        for _ in range(30):
            ising.metropolis_sweep(lattice, 2.0, 0.3, draw.random)
            ising.wolff_step(lattice, 2.0, draw.random)
            assert lattice.bond_sum == lattice._bond_sum()
            assert lattice.magnetization == sum(lattice.spins)


def test_a_lattice_refuses_a_temperature_at_or_below_zero():
    lattice = ising.SpinLattice(4, 2)
    with pytest.raises(ValueError):
        ising.metropolis_sweep(lattice, 0.0, 0.0, random.Random(1).random)
    with pytest.raises(ValueError):
        ising_exact.spontaneous_magnetization(-1.0)


def run_lattice(algorithm, temperature, sweeps, seed):
    lattice, draw = ising.SpinLattice(4, 2), random.Random(seed)
    energies, sizes = [], []
    clusters = ising.clusters_per_sweep(lattice, temperature, draw.random)
    for k in range(sweeps):
        ising.sweep(lattice, algorithm, temperature, 0.0, draw.random, clusters=clusters)
        if k >= 500:
            energies.append(lattice.energy() / 16)
            sizes.append(abs(lattice.magnetization) / 16)
    return montecarlo.estimate(energies), montecarlo.estimate(sizes)


def test_metropolis_on_a_4x4_torus_agrees_with_every_state_counted():
    counts = ising_exact.density_of_states(4, 2)
    assert sum(counts.values()) == 2**16
    for temperature, seed in ((1.8, 11), (2.5, 12), (4.0, 13)):
        exact = ising_exact.exact_averages(counts, 16, Quantity(temperature))
        energy, size = run_lattice("metropolis", temperature, 20_000, seed)
        for found, key in ((energy, "energy"), (size, "absolute magnetization")):
            assert montecarlo.separation(found, exact[key].lower, exact[key].upper) < 3.0, key


def test_wolff_and_metropolis_sample_the_same_lattice_alike():
    exact = ising_exact.exact_averages(ising_exact.density_of_states(4, 2), 16, Quantity(2.3))
    energy, size = run_lattice("wolff", 2.3, 8_000, 21)
    assert montecarlo.separation(energy, exact["energy"].lower, exact["energy"].upper) < 3.0
    assert montecarlo.separation(size, exact["absolute magnetization"].lower,
                                 exact["absolute magnetization"].upper) < 3.0  # fmt: skip


def test_kaufmans_torus_equals_every_state_counted():
    counts = ising_exact.density_of_states(4, 2)
    for temperature in (1.5, 2.269, 3.0):
        exact = ising_exact.exact_averages(counts, 16, Quantity(temperature))
        energy, heat = ising_exact.torus_energy_and_heat_capacity(4, Quantity(temperature))
        assert (energy - exact["energy"]).lower <= 0.0 <= (energy - exact["energy"]).upper
        difference = heat - exact["heat capacity"]
        assert difference.lower <= 0.0 <= difference.upper
        assert energy.radius < 1e-11 and heat.radius < 1e-10


def test_onsager_and_yang_hold_their_exact_values():
    # 2/ln(1 + sqrt 2) and Yang's (1 - sinh(1)^-4)^(1/8) at t = 2, to 30 digits
    two = Decimal(2)
    critical = two / (1 + two.sqrt()).ln()
    assert holds(ising_exact.critical_temperature(), critical)
    sinh_one = (Decimal(1).exp() - Decimal(-1).exp()) / 2
    yang = (1 - 1 / sinh_one**4) ** (Decimal(1) / 8)
    assert holds(ising_exact.spontaneous_magnetization(2.0), yang)
    assert ising_exact.spontaneous_magnetization(3.0).value == 0.0
    # Onsager's energy at t = 2 matches Kaufman's torus as it grows: 64 x 64 within 1e-6
    infinite = ising_exact.energy_per_spin(2.0)
    torus, _ = ising_exact.torus_energy_and_heat_capacity(64, Quantity(2.0))
    assert abs(infinite.value - torus.value) < 1e-6 and infinite.radius < 1e-11


def test_the_ring_and_the_mean_field_hold_their_exact_values():
    counts = ising_exact.density_of_states(10, 1)
    exact = ising_exact.exact_averages(counts, 10, Quantity(1.2), Quantity(0.2))
    energy, moment = ising_exact.ring_averages(10, Quantity(1.2), Quantity(0.2))
    assert (energy - exact["energy"]).lower <= 0.0 <= (energy - exact["energy"]).upper
    assert (moment - exact["magnetization"]).lower <= 0.0 <= (moment - exact["magnetization"]).upper
    m = ising_exact.mean_field_magnetization(2, Quantity(3.0))
    gap_low = m.lower - math.tanh(4.0 * m.lower / 3.0)
    gap_high = m.upper - math.tanh(4.0 * m.upper / 3.0)
    assert gap_low <= 1e-15 and gap_high >= -1e-15 and m.radius < 1e-12
    assert ising_exact.mean_field_magnetization(2, Quantity(5.0)).value == 0.0


def lattice_scene(seed=7):
    scene = Scene()
    scene.set_step_size(decimal("1e-11", SECOND))
    scene.add_spin_lattice("Lattice", 4, decimal("2.5", DIMENSIONLESS), seed=seed,
                           sweep_time=decimal("1e-12", SECOND), settle=100)  # fmt: skip
    return scene


def test_a_lattice_sweeps_once_per_sweep_time_on_the_scenes_clock():
    scene = lattice_scene()
    for _ in range(7):
        scene.step()
    assert scene.system("Lattice").sweeps == 70


def test_a_reset_lattice_repeats_its_run_bit_for_bit():
    scene = lattice_scene()
    for _ in range(20):
        scene.step()
    first = list(scene.system("Lattice").record["magnetization"])
    scene.reset()
    for _ in range(20):
        scene.step()
    assert scene.system("Lattice").record["magnetization"] == first


def test_a_change_of_temperature_starts_a_new_stretch_and_a_reset_forgets_it():
    scene = lattice_scene()
    for _ in range(10):
        scene.step()
    scene.set_spin_temperature("Lattice", decimal("1.5", DIMENSIONLESS))
    system = scene.system("Lattice")
    assert system.stretch_start == 100 and system.settings["temperature"].value == 1.5
    scene.reset()
    assert system.settings["temperature"].value == 2.5 and system.stretch_start == 0


def test_a_lattices_reading_sets_each_average_beside_its_exact_prediction():
    scene = lattice_scene()
    for _ in range(300):
        scene.step()
    reading = system_readings.spin_lattice(scene, "Lattice")
    assert reading["samples"] == 2900
    theories = {row["theory"] for row in reading["predictions"]}
    assert theories == {"every state of the 4^2 lattice counted", "Kaufman's exact torus (1949)"}
    assert all(row["verdict"] == "agrees" and row["kind"] == "statistical"
               for row in reading["predictions"])  # fmt: skip
