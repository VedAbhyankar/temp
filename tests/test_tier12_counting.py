"""Tier 12: entropy counted, the second law as a tendency, and the arrow of time.

Einstein's solids are counted exactly and their pair peaks where Omega_A Omega_B does; a long
run of random hops visits each macrostate as often as its share of the arrangements. Kac's
ring returns to its start after its period and retraces its ticks exactly when reversed.
Every counted system ticks on the Scene's clock and repeats its run from its seed, and every
explainer's code builds its preset's scene.
"""

import math
import random
import re

import pytest

from engine.tier0_kinematics_scalar import quantity
from engine.tier0_kinematics_scalar.quantity import SECOND, decimal
from engine.tier12_thermodynamics import counting
from simulation import presets, readings, system_readings
from simulation.presets.tier12_counting import TIER12_COUNTING_PRESETS
from simulation.scene import Scene


def test_the_counts_are_exact_and_the_pair_peaks_where_omega_does():
    assert counting.einstein_multiplicity(3, 6) == 28
    table = counting.pair_table(3, 3, 6)
    assert sum(count for _, count in table) == math.comb(6 + 6 - 1, 6) == 462
    assert max(table, key=lambda pair: pair[1])[0] == 3
    entropy = counting.entropy(462)
    assert entropy.lower <= math.log(462) <= entropy.upper
    big = counting.pair_table(300, 200, 100)
    assert max(big, key=lambda pair: pair[1])[0] == 60
    assert counting.solid_temperature(2, 0) == pytest.approx(1.0 / math.log(2.0))
    with pytest.raises(ValueError):
        counting.einstein_multiplicity(0, 3)


def test_a_long_run_visits_each_macrostate_as_often_as_its_share():
    pair, stream = counting.EinsteinPair(3, 3, 6, 0), random.Random(7).random
    seen = [0] * 7
    for _ in range(200_000):
        pair.hop(stream)
        seen[pair.quanta_first] += 1
    for found, share in zip(seen, counting.pair_probabilities(3, 3, 6)):
        assert abs(found / 200_000 - share) < 0.01
    urns = counting.Urns(10, 10)
    assert counting.mean_recurrence(10, 10) == 1024
    assert counting.urn_relaxation(100, 100, 50) == pytest.approx(50 + 50 * 0.98**50)
    with pytest.raises(ValueError):
        counting.Urns(10, 11)
    urns.tick(stream)
    assert urns.in_first == 9


def test_kacs_ring_returns_after_its_period_and_retraces_when_reversed():
    stream = random.Random(3)
    marked = [stream.random() < 0.1 for _ in range(500)]
    ring = counting.KacRing([0] * 500, marked)
    period = 500 if sum(marked) % 2 == 0 else 1000
    for _ in range(period):
        ring.tick()
    assert ring.colours == [0] * 500
    for _ in range(37):
        ring.tick()
    middle = list(ring.colours)
    for _ in range(20):
        ring.tick()
    ring.reverse()
    for _ in range(20):
        ring.tick()
    assert ring.colours == middle
    assert counting.kac_prediction(0.1, -1.0, 2) == pytest.approx(-0.64)


def test_counted_systems_tick_on_the_clock_and_repeat_from_their_seed():
    scene = Scene()
    scene.set_step_size(decimal("1", SECOND))
    scene.add_urns("Urns", 50, 50, seed=4, moves=2)
    scene.add_einstein_solids("Solids", 10, 10, 20, 0, seed=5)
    for _ in range(60):
        scene.step()
    first = list(scene.system("Urns").record["state"])
    assert scene.system("Urns").ticks == 60 and len(first) == 61
    scene.reset()
    for _ in range(60):
        scene.step()
    assert scene.system("Urns").record["state"] == first
    row = system_readings.counted(scene, "Solids")
    assert row["averages"]["q_A"] and row["exact"]["most probable q_A"] == 10
    with pytest.raises(ValueError, match="whole number"):
        scene.add_urns("Bad", 10.5, 1)


SECTIONS = ("**The question.**", "**The calculator's answer.**", "**In the scene.**",
            "**What it shows.**", "**Try.**", "**Build it yourself.**", "**Sources.**")  # fmt: skip


@pytest.mark.parametrize("preset", TIER12_COUNTING_PRESETS, ids=lambda p: p.key)
def test_each_counting_explainer_has_its_sections_and_its_code_builds_the_same_scene(preset):
    text = preset.explainer
    positions = [text.find(section) for section in SECTIONS]
    assert all(p >= 0 for p in positions) and positions == sorted(positions), preset.key
    [code] = re.findall(r"```python\n(.*?)```", text, re.DOTALL)
    by_hand = Scene()
    exec(code, {"scene": by_hand, **{name: getattr(quantity, name) for name in quantity.__all__}})
    built = presets.load(preset)

    def settings(scene):
        return [(s.name, s.kind, s.seed, s.per_tick, s.tick_time.value, s.reversals)
                for s in scene.systems()]  # fmt: skip

    assert settings(built) == settings(by_hand)
    assert readings.stop_label(built) == readings.stop_label(by_hand)
