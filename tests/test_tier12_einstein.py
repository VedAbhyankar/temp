"""Tier 12: Einstein's relation, D = μ k T, read in the hard-disc gas (EINSTEINS_RELATION)."""

import math
import random

import pytest

from engine.tier0_kinematics_scalar.quantity import METRE, SECOND, Quantity
from engine.tier1_vectors.vector import Vector
from engine.tier2_dynamics.units import KILOGRAM
from engine.tier4_momentum.units import NEWTON_SECOND
from engine.tier12_thermodynamics import einstein, kinetic
from engine.tier12_thermodynamics.gas import Disc, HardDiscGas

MPS = METRE / SECOND
K = 1.380649e-23


def _lone(arithmetic):
    disc = Disc(Quantity(2.0, KILOGRAM), Quantity(0.1, METRE),
                Vector(Quantity(5.0, METRE), Quantity(5.0, METRE)),
                Vector(Quantity(0.0, MPS), Quantity(0.0, MPS)))  # fmt: skip
    far = Vector(Quantity(10.0, METRE), Quantity(10.0, METRE))
    gas = HardDiscGas([disc], Vector(Quantity(0.0, METRE), Quantity(0.0, METRE)), far,
                      arithmetic=arithmetic)  # fmt: skip
    return gas, disc


@pytest.mark.parametrize("arithmetic", ["ranges", "binary64"])
def test_a_train_of_impulses_at_the_steps_middles_is_a_steady_force_at_every_step(arithmetic):
    """A12.101: J = F Δ at (j + 1/2) Δ gives x = F t² / (2m) at every t = k Δ, exactly."""
    gas, disc = _lone(arithmetic)
    force, step, mass = 0.3, 0.1, 2.0
    impulse = Vector(Quantity(force * step, NEWTON_SECOND), Quantity(0.0, NEWTON_SECOND))
    for k in range(1, 21):
        gas.advance_to((k - 0.5) * step)
        gas.push(disc, impulse)
        gas.advance_to(k * step)
        t = k * step
        x = list(disc.nominal_place(gas.now))[0] - 5.0
        assert x == pytest.approx(force * t * t / (2.0 * mass), rel=1e-12)
    with pytest.raises(ValueError, match="axes"):  # A12.101: the gas's own axes
        gas.push(disc, Vector(Quantity(1.0, NEWTON_SECOND)))


def test_a_pushed_disc_chooses_its_next_meeting_again():
    """A12.101: a push changes the course, and the meeting the old course promised is gone."""
    a = Disc(Quantity(1.0, KILOGRAM), Quantity(0.1, METRE),
             Vector(Quantity(2.0, METRE), Quantity(5.0, METRE)),
             Vector(Quantity(1.0, MPS), Quantity(0.0, MPS)))  # fmt: skip
    b = Disc(Quantity(1.0, KILOGRAM), Quantity(0.1, METRE),
             Vector(Quantity(6.0, METRE), Quantity(5.0, METRE)),
             Vector(Quantity(0.0, MPS), Quantity(0.0, MPS)))  # fmt: skip
    far = Vector(Quantity(10.0, METRE), Quantity(10.0, METRE))
    gas = HardDiscGas([a, b], Vector(Quantity(0.0, METRE), Quantity(0.0, METRE)), far,
                      arithmetic="binary64", cell_width=1.0)  # fmt: skip
    gas.advance_to(1.0)
    gas.push(a, Vector(Quantity(0.0, NEWTON_SECOND), Quantity(1.0, NEWTON_SECOND)))
    gas.advance_to(4.0)  # without the push a would have met b at t = 3.8
    assert gas.pair_events == 0
    assert list(b.nominal_place(gas.now)) == [6.0, 5.0]


def test_a_push_counts_its_work_so_the_gas_energy_books_close():
    """A12.101: the gas's energy after pushes is its start plus the work the pushes did."""
    gas, disc = _lone("binary64")
    impulse = Vector(Quantity(0.03, NEWTON_SECOND), Quantity(0.01, NEWTON_SECOND))
    for k in range(1, 11):
        gas.advance_to((k - 0.5) * 0.1)
        gas.push(disc, impulse)
    change = gas.energy().value - gas.start_energy.value
    assert change == pytest.approx(gas.pushed, rel=1e-12) and gas.pushed > 0.0


def _quadrature_drag(speed, s=1.0, n=4000):
    """A plane's specular drag per 2 m n a by quadrature over the rim: ∮ cos θ I(V cos θ) dθ,
    I(μ) = ∫ over u < μ of (u − μ)² φ(u) du, a Gaussian of spread s."""

    def inner(mu, m=4000):
        low, h = -12.0, (mu + 12.0) / m
        total = 0.0
        for j in range(m):
            u = low + (j + 0.5) * h
            total += (u - mu) ** 2 * math.exp(-u * u / 2.0) / math.sqrt(2.0 * math.pi)
        return total * h

    h = 2.0 * math.pi / n
    return sum(math.cos((k + 0.5) * h) * inner(speed * math.cos((k + 0.5) * h), 400)
               for k in range(n)) * h  # fmt: skip


def test_epsteins_drag_in_a_plane_is_the_rims_integral_and_rises_as_v_squared_over_8():
    """A12.104: ζ = 2 √(2π) n a √(m k T) from the rim's integral at small V; the rise V²/8."""
    for v in (0.05, 0.3):
        found = _quadrature_drag(v, n=400) / (v * math.sqrt(2.0 * math.pi))
        assert found - 1.0 == pytest.approx(kinetic.drag_rise(v, 1.0, 1.0, 1.0), abs=2e-5)
    m, t, n, a = 6.6335e-26, 273.15, 1.1e18, 1.02e-9
    zeta = kinetic.epstein_drag(2, n, a, m, t, K)
    assert zeta == pytest.approx(2.0 * math.sqrt(2.0 * math.pi) * n * a * math.sqrt(m * K * t))
    space = kinetic.epstein_drag(3, n, a, m, t, K)
    assert space == pytest.approx(4.0 / 3.0 * math.pi * n * m * a * a
                                  * math.sqrt(8.0 * K * t / (math.pi * m)))  # fmt: skip
    with pytest.raises(ValueError):  # A12.104
        kinetic.epstein_drag(1, n, a, m, t, K)


def _walks(count, drift, spread, steps, seed):
    draws = random.Random(seed)
    runs = []
    for _ in range(count):
        x, y, run = 0.0, 0.0, [[0.0, 0.0]]
        for _ in range(steps):
            x += drift + draws.gauss(0.0, spread)
            y += draws.gauss(0.0, spread)
            run.append([x, y])
        runs.append(run)
    return runs


def test_the_relation_reads_d_and_mu_from_walks_made_to_obey_it():
    """A12.102: walks with D = σ²/2 and a drift μ F = D F / k T read back D / (μ k T) = 1."""
    step, spread, force, temperature = 1.0, 1.0, 0.2, 1.0 / K
    d = spread**2 / (2.0 * step)
    drift = d * force / (K * temperature) * step
    times = [k * step for k in range(41)]
    free = _walks(400, 0.0, spread, 40, 1)
    driven = _walks(400, drift, spread, 40, 2)
    found = einstein.relation(times, free, driven, force, (10.0, 40.0), temperature, K)
    value, error = found["ratio"]
    assert abs(value - 1.0) < 3.0 * error < 0.5
    assert abs(found["diffusion"][0] - d) < 3.0 * found["diffusion"][1]
    with pytest.raises(ValueError):  # A12.102: three pairs at least
        einstein.relation(times, free[:2], driven[:2], force, (10.0, 40.0), temperature, K)


def _small(scene, pairs=3, seed=4, stored=None, start="3e-9"):
    """A small gas for quick runs: 60 light discs in 8 nm by 8 nm, 10 ps sampled."""
    from engine.tier0_kinematics_scalar.quantity import decimal
    from engine.tier2_dynamics.units import NEWTON
    from engine.tier12_thermodynamics.units import KELVIN

    scene.set_axes(2)
    scene.set_step_size(decimal("12e-12", SECOND))
    return scene.add_einstein_pairs(
        "Small", 60, Vector(decimal("8e-9", METRE), decimal("8e-9", METRE)),
        decimal("273.15", KELVIN), decimal("6.6335e-26", KILOGRAM), decimal("0.34e-9", METRE),
        decimal("6.6335e-25", KILOGRAM), decimal("1.7e-9", METRE), decimal("6e-12", NEWTON),
        step=decimal("1e-12", SECOND), settle=decimal("2e-12", SECOND),
        duration=decimal("10e-12", SECOND),
        start=Vector(decimal(start, METRE), decimal("4e-9", METRE)), pairs=pairs, seed=seed,
        stored=stored,
    )  # fmt: skip


def test_a_pair_of_runs_repeats_from_its_seed_and_the_settings_are_checked():
    """A12.103: a pair repeats bit for bit from its seed; the scene refuses what is not a heavy
    disc in a plane; a reading needs three pairs and refuses a disc that met a wall."""
    from simulation import system_readings
    from simulation.scene import Scene

    scene = Scene()
    system = _small(scene)
    first = system.run(0, driven=True)
    assert system.run(0, driven=True) == first
    assert system.run(1, driven=True) != first
    assert len(first[0]) == 11 and first[0][0] == [0.0, 0.0]
    system.advance_to(Quantity(24e-12, SECOND))
    assert len(system.free) == 2
    assert system_readings.einstein_relation(scene, "Small")["ratio"] is None  # A12.102
    system.hits[0] = 1
    with pytest.raises(ValueError, match="A12.102"):
        system_readings.einstein_relation(scene, "Small")
    with pytest.raises(ValueError, match="A12.103"):  # starts reaching past the wall
        _small(Scene(), start="0.5e-9")
    with pytest.raises(ValueError, match="other settings"):  # decision 6
        _small(Scene(), stored="einstein_relation_seed1")
    with pytest.raises(ValueError, match="A12.103"):
        _small(Scene(), pairs=2)


def _saved():
    from simulation.presets import find_preset, load

    return load(find_preset("EINSTEINS_RELATION"))


def test_einsteins_relation_holds_in_the_saved_pairs_of_runs():
    """A12.102: the 120 saved pairs give D / (μ k T) within three standard errors of 1, the
    heavy disc never at a wall, and the drag within a factor 2 of Epstein's estimate."""
    from simulation import system_readings
    from simulation.presets.tier12_einstein import PAIRS

    scene = _saved()
    system = scene.system("Heavy disc")
    system.advance_to(Quantity(70e-12 * PAIRS, SECOND))
    row = system_readings.einstein_relation(scene, "Heavy disc")
    assert row["pairs"] == PAIRS and row["wall meetings"] == 0
    value, error = row["ratio"]
    assert abs(value - 1.0) < 3.0 * error < 0.4
    assert 0.5 < row["drag over epstein"] < 2.0  # A12.104: an estimate
    assert row["drag rise"] < 0.02  # A12.104: the force small
    assert row["predictions"][0]["verdict"] == "agrees"


@pytest.mark.slow
def test_the_saved_pairs_are_the_runs_of_their_seed():
    """Decision 6: pairs 0 and 119 re-run from the preset's settings and seed match the saved."""
    scene = _saved()
    system = scene.system("Heavy disc")
    for k in (0, 119):
        free, free_hits = system.run(k, driven=False)
        driven, driven_hits = system.run(k, driven=True)
        for mine, saved in ((free, system.stored["free"][k]), (driven, system.stored["driven"][k])):
            for a, b in zip(mine, saved):
                assert a == pytest.approx(b, abs=1e-18)
        assert free_hits + driven_hits == system.stored["hits"][k]


def test_the_explainer_has_its_sections_and_its_code_builds_the_presets_scene():
    import re

    from engine.tier0_kinematics_scalar import quantity
    from engine.tier2_dynamics.units import NEWTON
    from engine.tier12_thermodynamics.units import KELVIN
    from simulation.presets import find_preset
    from simulation.scene import Scene

    text = find_preset("EINSTEINS_RELATION").explainer
    sections = ("### The question", "### The calculator's answer", "### In the scene",
                "### Look", "### What it shows", "### Try", "### Build it yourself",
                "### Sources")  # fmt: skip
    positions = [text.find(s) for s in sections]
    assert all(p >= 0 for p in positions) and positions == sorted(positions)
    [code] = re.findall(r"```python\n(.*?)```", text, re.DOTALL)
    by_hand = Scene()
    names = {"KELVIN": KELVIN, "KILOGRAM": KILOGRAM, "NEWTON": NEWTON, "Vector": Vector}
    exec(code, {"scene": by_hand, **names,
                **{name: getattr(quantity, name) for name in quantity.__all__}})  # fmt: skip
    mine, theirs = by_hand.system("Heavy disc"), _saved().system("Heavy disc")
    for key in ("light", "heavy", "size", "temperature", "force", "step", "settle",
                "duration", "start", "pairs", "seed"):  # fmt: skip
        assert getattr(mine, key) == getattr(theirs, key), key
