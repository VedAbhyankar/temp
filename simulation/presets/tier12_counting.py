"""Tier 12's presets of systems small enough to count: two Einstein solids, Ehrenfest's urns
and Kac's ring. Each tick stands for one step of the scene's clock, 1 s.

Each build function calls the Scene's public methods and nothing else, so its explainer can
show the very same code.
"""

from engine.tier0_kinematics_scalar.quantity import SECOND, decimal
from simulation.presets.preset import Preset

TICK = decimal("1", SECOND)


def two_solids(scene):
    scene.set_step_size(TICK)
    scene.add_einstein_solids("Solids A and B", 300, 200, 100, 0, seed=1, hops=50)
    scene.stop_at_time(decimal("2000", SECOND))


def small_solids(scene):
    scene.set_step_size(TICK)
    scene.add_einstein_solids("Three and three", 3, 3, 6, 0, seed=1, hops=1)
    scene.stop_at_time(decimal("20000", SECOND))


def urns(scene):
    scene.set_step_size(TICK)
    scene.add_urns("100 balls", 100, 100, seed=1)
    scene.stop_at_time(decimal("4000", SECOND))


def recurrence(scene):
    scene.set_step_size(TICK)
    scene.add_urns("10 balls", 10, 10, seed=1)
    scene.stop_at_time(decimal("20000", SECOND))


def fluctuations(scene):
    scene.set_step_size(TICK)
    for count, seed, moves in ((10, 1, 1), (100, 2, 1), (1000, 3, 10)):
        scene.add_urns(f"{count} balls", count, count // 2, seed=seed, moves=moves)
    scene.stop_at_time(decimal("20000", SECOND))


def kac_ring(scene):
    scene.set_step_size(TICK)
    scene.add_kac_ring("Ring of 2000", 2000, 0.1, seed=1)
    scene.stop_at_time(decimal("4100", SECOND))


def kac_backwards(scene):
    scene.set_step_size(TICK)
    scene.add_kac_ring("Ring of 2000", 2000, 0.1, seed=1)
    scene.reverse_ring("Ring of 2000", at=decimal("100", SECOND))
    scene.stop_at_time(decimal("300", SECOND))


def _counted(key, name, description, build, focus):
    return Preset(key, name, description, build, focus=focus, view="systems", tier=12)


TIER12_COUNTING_PRESETS = [
    _counted(
        "TWO_EINSTEIN_SOLIDS",
        "Two solids share their energy",
        "100 quanta start in a solid of 300 oscillators beside an empty one of 200. Hops at "
        "random spread them until the first solid holds 60 on average: the macrostate with "
        "the most arrangements, 4 × 10^18 times as many as the start.",
        two_solids,
        "Solids A and B",
    ),
    _counted(
        "SMALL_SOLIDS_COUNTED",
        "Every arrangement counted",
        "Two solids of three oscillators share six quanta in 462 arrangements. A long run "
        "visits each equally often, so the first solid holds 3 quanta on average, and the "
        "start, all six in the first, recurs in 28 of every 462 ticks.",
        small_solids,
        "Three and three",
    ),
    _counted(
        "EHRENFEST_URNS",
        "Ehrenfest's urns empty one into the other",
        "100 balls start in one urn; each tick one ball, chosen at random, changes urn. The "
        "count falls as 50 + 50 (0.98)^t and then wanders about 50 by 5: the second law as a "
        "tendency.",
        urns,
        "100 balls",
    ),
    _counted(
        "EHRENFEST_RECURRENCE",
        "Every state returns",
        "10 balls start in one urn. They spread, and every 1024 ticks on average all ten are "
        "back in it, as Kac's theorem gives: 2^10 / C(10, 10). With 100 balls the wait would "
        "be 10^30 ticks.",
        recurrence,
        "10 balls",
    ),
    _counted(
        "FLUCTUATIONS_SHRINK",
        "Fluctuations shrink as one over root N",
        "Urns of 10, 100 and 1000 balls, each started even: their counts wander about N/2 by "
        "sqrt(N)/2, so the share in the first urn wanders by 16, 5 and 1.6 percent. A mole "
        "would wander by a part in 10^12.",
        fluctuations,
        "1000 balls",
    ),
    _counted(
        "KAC_RING",
        "Kac's ring: an arrow, and its return",
        "2000 white balls move round a ring with 10 percent of its edges marked; a ball that "
        "crosses a mark changes colour. The colours even out as Boltzmann's count predicts, "
        "and after 2000 ticks, each of the 200 marks crossed once by every ball, every ball is "
        "white again.",
        kac_ring,
        "Ring of 2000",
    ),
    _counted(
        "KAC_RING_BACKWARDS",
        "Kac's ring run backwards",
        "The ring of 2000 is turned round at tick 100, its colours evened out. In 100 more "
        "ticks every ball is white again, exactly: the motion runs backwards as well as "
        "forwards, and the arrow lies in the start.",
        kac_backwards,
        "Ring of 2000",
    ),
]
