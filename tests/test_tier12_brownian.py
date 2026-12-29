"""Tier 12: Brownian grains against Perrin's measurements, and the universes that bend the
molecules' collisions, the liquid's kicks and the price of a bit.

Einstein's relation counts the atoms from Stokes's drag; an interval within the grain's
memory is refused; grains walk on the Scene's clock, repeat from their seed and fall in
Gauss's rings; bent, grains fly straight and a gas's molecules keep their one speed.
"""

import math
import re

import pytest

from mathematics.core import quantity
from mathematics.core.quantity import METRE, SECOND, decimal
from mathematics.geometry.vector import Vector
from mathematics.core.units_dynamics import KILOGRAM
from physics.electromagnetism.charge.units import ELECTRON_MASS
from physics.thermodynamics import brownian
from physics.thermodynamics.units import AVOGADRO, BOLTZMANN, GAS_CONSTANT, KELVIN
from physics.thermodynamics.units import PASCAL_SECOND
from simulation import presets
from simulation.observables import readings, system_readings
from simulation.datasets.brownian import RINGS_1916
from simulation.presets.tier12_bent import TIER12_BENT_PRESETS
from simulation.presets.tier12_brownian import TIER12_BROWNIAN_PRESETS
from simulation.presets.tier12_ising import TIER12_ISING_PRESETS
from simulation.presets.tier12_transport import TIER12_TRANSPORT_PRESETS
from simulation.presets.tier12_trigger import TIER12_TRIGGER_PRESETS
from simulation.presets.tier12_fluctuations import TIER12_FLUCTUATION_PRESETS
from simulation.scene import Scene

K = BOLTZMANN.value


def test_einsteins_relation_counts_the_atoms_from_stokess_drag():
    # Chaudesaigues's grains: a = 0.212 um, eta = 1.1 mPa s, T = 290.15 K. By hand:
    # zeta = 6 pi eta a = 4.3956e-9 kg/s, D = k T / zeta = 9.1133e-13 m^2/s, 2 D t = 54.680 um^2.
    zeta = brownian.drag_coefficient(1.1e-3, 0.212e-6)
    assert zeta == pytest.approx(6 * math.pi * 1.1e-3 * 0.212e-6, rel=1e-15)
    diffusion = brownian.diffusion_constant(290.15, zeta, K)
    assert 2 * diffusion * 30 == pytest.approx(54.680e-12, rel=1e-4)
    # The count read back from that very mean square is the SI's N_A.
    count = brownian.avogadro(GAS_CONSTANT.value, 290.15, 1.1e-3, 0.212e-6, 30.0,
                              2 * diffusion * 30)  # fmt: skip
    assert count == pytest.approx(AVOGADRO.value, rel=1e-12)
    with pytest.raises(ValueError):
        brownian.drag_coefficient(0.0, 1e-7)  # A12.85
    with pytest.raises(ValueError):
        brownian.diffusion_constant(-1.0, zeta, K)  # A12.86


def test_an_interval_shorter_than_the_grains_memory_is_refused():
    # A 0.367 um gamboge grain: m = 2.48e-16 kg, tau = m / zeta = 3.6e-8 s.
    mass = 4 / 3 * math.pi * 0.367e-6**3 * 1200
    tau = brownian.velocity_memory(mass, brownian.drag_coefficient(1e-3, 0.367e-6))
    assert 3.5e-8 < tau < 3.7e-8
    fluid = brownian.liquid_memory(1000, 0.367e-6, 1e-3)  # 1.35e-7 s
    assert brownian.check_walk(30.0, tau, fluid) < 1e-4  # 30 s: the walk within 10^-4
    with pytest.raises(ValueError, match="memory"):
        brownian.check_walk(1e-5, tau, fluid)  # A12.87: 10 us is within the liquid's memory
    # Ornstein's solution tends to the walk: at t = 1000 tau the shortfall is tau / t.
    full = brownian.mean_square(1, 1.0, 1000 * tau, tau)
    assert full == pytest.approx(2 * 1000 * tau * (1 - 1e-3), rel=1e-12)


def test_perrins_atmosphere_has_boltzmanns_scale_height():
    # 0.212 um gamboge, 1206 kg/m^3, in water 1000 kg/m^3 at 288.15 K, g = 9.81 m/s^2:
    # m' = 4/3 pi a^3 (206) = 8.233e-18 kg, k T / (m' g) = 49.3 um.
    buoyant = 4 / 3 * math.pi * 0.212e-6**3 * 206
    height = brownian.scale_height(288.15, buoyant, 9.81, K)
    assert 49.0e-6 < height < 49.5e-6
    with pytest.raises(ValueError):
        brownian.scale_height(288.15, -buoyant, 9.81, K)  # A12.88: a grain that floats


def test_perrins_own_rings_agree_with_gauss():
    e = RINGS_1916["root mean square"]
    edges = [k * e / 4 for k in range(10)] + [math.inf]
    expected = [500 * p for p in brownian.ring_shares(2, edges, e / math.sqrt(2))]
    chi, degrees, tail = brownian.shape_test(list(RINGS_1916["observed"]) + [0], expected, 1)
    assert degrees == 7 and chi < 2.0 and tail > 0.9


def grain_scene(axes=2, seed=4, bent=False):
    scene = Scene()
    if bent:
        scene.bend("A12.90", False)
    scene.set_axes(max(axes, 1))
    scene.set_step_size(decimal("30", SECOND))
    scene.add_brownian_grains("Grains", 400, decimal("0.367e-6", METRE),
                              decimal("293.15", KELVIN), decimal("1.0e-3", PASCAL_SECOND),
                              decimal("30", SECOND), axes=axes, seed=seed)  # fmt: skip
    return scene


@pytest.mark.parametrize("axes", (1, 2, 3))
def test_grains_walk_on_the_clock_repeat_from_their_seed_and_obey_gauss(axes):
    scene = grain_scene(axes)
    for _ in range(4):
        scene.step()
    system = scene.system("Grains")
    assert system.ticks == 4
    first = system.displacements()
    scene.reset()
    for _ in range(4):
        scene.step()
    assert scene.system("Grains").displacements() == first
    row = system_readings.grains(scene, "Grains")
    assert {p["verdict"] for p in row["predictions"]} == {"agrees"}
    assert row["rings"]["verdict"] == "agrees"
    with pytest.raises(ValueError):
        grain_scene(4)  # A12.89: a line, a plane or space


def test_unkicked_grains_fly_straight_and_count_no_atoms():
    scene = grain_scene(bent=True)
    for _ in range(3):
        scene.step()
    record = scene.system("Grains").record["mean square"]
    assert record[3] == pytest.approx(9 * record[1], rel=1e-9)  # distance grows as t
    row = system_readings.grains(scene, "Grains")
    assert {p["verdict"] for p in row["predictions"]} == {"disagrees"}
    scene.reset()
    scene.unbend("A12.90")
    assert scene.system("Grains").kicks


def test_a_gas_whose_molecules_never_meet_keeps_one_speed():
    scene = Scene()
    scene.bend("A12.3", False)
    scene.set_axes(2)
    scene.set_step_size(decimal("10e-12", SECOND))
    side = decimal("20e-9", METRE)
    scene.add_gas("Never", 100, Vector(side, side), decimal("273.15", KELVIN),
                  decimal("6.6335e-26", KILOGRAM), decimal("0.34e-9", METRE), seed=2,
                  start="one speed")  # fmt: skip
    for _ in range(20):
        scene.step()
    gas = scene.gas("Never").engine
    speeds = {round(math.sqrt(sum(c * c for c in v)), 6) for v in gas.velocities()}
    assert gas.pair_events == 0 and gas.events > 0 and len(speeds) == 1


SECTIONS = ("### The question", "### The calculator's answer", "### In the scene",
            "### Look", "### What it shows", "### Try", "### Build it yourself",
            "### Sources")  # fmt: skip


EXPLAINED = [
    p
    for p in TIER12_BROWNIAN_PRESETS + TIER12_BENT_PRESETS + TIER12_TRANSPORT_PRESETS
    + TIER12_ISING_PRESETS + TIER12_TRIGGER_PRESETS + TIER12_FLUCTUATION_PRESETS
    if not p.explainer.startswith("stub")
]  # fmt: skip


@pytest.mark.parametrize("preset", EXPLAINED, ids=lambda p: p.key)
def test_each_explainer_has_its_sections_and_its_code_builds_the_same_scene(preset):
    text = preset.explainer
    positions = [text.find(section) for section in SECTIONS]
    assert all(p >= 0 for p in positions) and positions == sorted(positions), preset.key
    assert re.search(r"^(?:At|From) t = [0-9.]+", text, re.MULTILINE)
    [code] = re.findall(r"```python\n(.*?)```", text, re.DOTALL)
    by_hand = Scene()
    names = {"KELVIN": KELVIN, "ELECTRON_MASS": ELECTRON_MASS, "PASCAL_SECOND": PASCAL_SECOND,
             "KILOGRAM": KILOGRAM, "Vector": Vector, "INTERVAL": decimal("30", SECOND)}  # fmt: skip
    exec(code, {"scene": by_hand, **names,
                **{name: getattr(quantity, name) for name in quantity.__all__}})  # fmt: skip
    built = presets.load(preset)

    def settings(scene):
        held = [(s.name, s.kind, s.seed) for s in scene.systems()]
        gases = [(g.name, g.count, g.seed, g.meet, g.wall_settings) for g in scene.gases()]
        return held + gases

    assert by_hand.bends() == built.bends() and by_hand.axes == built.axes
    assert settings(built) == settings(by_hand)
    assert readings.stop_label(built) == readings.stop_label(by_hand)
