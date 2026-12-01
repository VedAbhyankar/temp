"""Tier 0's alternate universes, built at Stop 1: the assumptions of Tier 0 a scene may bend.

Each preset bends one assumption by a Scene switch on its id: A0.2 (a lattice of cells), A0.17 (time run
backwards) and A0.44 (a register of set binary places). Each build function calls the Scene's public methods.
Derivation: docs/notes/tier_notes/tier0.md, "Methods and proofs", `tier0_bends.py`.
"""

from mathematics.quantity import METRE, METRE_PER_SECOND, METRE_PER_SECOND_SQUARED, SECOND, decimal
from simulation.presets.preset import Preset
from simulation.presets.tier0_history import patriot_clock
from simulation.uniform_field import surface_pull

CELL = decimal("0.001", METRE)  # the lattice's cell, 1 mm: far below a body's size, 1000 times the float's resolution at 1 m
TICK = decimal("0.001", SECOND)  # the tick: one step, 1 ms


def _runner(scene, name, x, v):
    return scene.add_object(
        name, x=decimal(x, METRE), v=decimal(v, METRE_PER_SECOND), a=0.0 * METRE_PER_SECOND_SQUARED
    )


def cruising_on_a_lattice(scene):
    scene.set_step_size(TICK)
    scene.bend("A0.2", CELL)  # a lattice of 1 mm cells: 10 m/s is 10 cells a tick, 1 m/s one cell a tick
    fast = _runner(scene, "Fast", "0", "10")
    slow = _runner(scene, "Slow", "0", "1")
    scene.watch_position(fast.id, decimal("100", METRE))
    arrival = scene.watch_position(slow.id, decimal("100", METRE))
    scene.stop_when(arrival)


def zeno_on_a_lattice(scene):
    scene.set_step_size(TICK)
    scene.bend("A0.2", CELL)
    achilles = _runner(scene, "Achilles", "0", "10")
    tortoise = _runner(scene, "Tortoise", "100", "1")
    meeting = scene.watch_meeting(achilles.id, tortoise.id)
    scene.stop_when(meeting)


def time_run_backwards(scene):
    scene.bend("A0.17", "backward")  # a step is surely a negative time
    scene.set_step_size(decimal("-0.001", SECOND))
    # the forward run's end: x = 20.369380 m, v = 0.359560 m/s after 2 s of a throw at 20 m/s in the Earth's pull
    scene.add_object(
        "Ball", x=decimal("20.36938", METRE), v=decimal("0.35956", METRE_PER_SECOND), a=-surface_pull("earth")
    )
    scene.stop_at_time(decimal("-2", SECOND))


def clock_that_rounds(scene):
    scene.bend("A0.44", "nearest")  # the register rounds its tenth to the nearest place
    patriot_clock(scene)


def clock_without_a_least_count(scene):
    scene.bend("A0.44", "exact")  # the register keeps the tenth as the real number it is
    patriot_clock(scene)


def ranges_that_miss(scene):
    scene.bend("A0.8", False)  # a range is not rounded outward: its ends are where the arithmetic put them
    scene.set_step_size(decimal("0.1", SECOND))
    scene.add_object("Body", x=decimal("0", METRE), v=decimal("1", METRE_PER_SECOND),
                     a=0.0 * METRE_PER_SECOND_SQUARED)  # fmt: skip
    scene.stop_at_time(decimal("1.3", SECOND))


TIER0_BENDS_PRESETS = [
    Preset(
        "CRUISING_ON_A_LATTICE",
        "Cruising on a lattice",
        "On a lattice of 1 mm cells with a tick of 1 ms, a speed is a whole number of cells a tick: 10 m/s and "
        "1 m/s exist, and 0.5 m/s, half a cell a tick, is refused. The fast body reaches 100 m in 10 s, the "
        "slow one in 100 s.",
        cruising_on_a_lattice,
        focus="Fast",
        view="horizontal",
        tier=0,
        no_evidence="an alternate universe: a switch of the scene bends the law, and no measured motion of our universe is modelled",
    ),
    Preset(
        "ZENO_ON_A_LATTICE",
        "Zeno's race on a lattice",
        "On a lattice of 1 mm cells Zeno's stages stop after six: the seventh gap is a tenth of a cell, and "
        "Achilles passes the tortoise between two ticks, 11.111 s and 11.112 s, in finitely many steps.",
        zeno_on_a_lattice,
        focus="Achilles",
        view="horizontal",
        tier=0,
        no_evidence="an alternate universe: a switch of the scene bends the law, and no measured motion of our universe is modelled",
    ),
    Preset(
        "TIME_RUN_BACKWARDS",
        "Time run backwards",
        "The forward Euler run of a throw ends at 20.369380 m and 0.359560 m/s; run backward with a step of "
        "-1 ms it returns to the throw's 20 m/s at 0.0196 m above the origin: the equations do not point "
        "the arrow of time, and the Euler step does not run back to where it began.",
        time_run_backwards,
        focus="Ball",
        view="vertical",
        tier=0,
        no_evidence="an alternate universe: a switch of the scene bends the law, and no measured motion of our universe is modelled",
    ),
    Preset(
        "CLOCK_THAT_ROUNDS",
        "A clock that rounds",
        "A register that rounds a tenth of a second to the nearest of 23 binary places runs ahead by a "
        "quarter of the cut register's lag: the Patriot's gate shift after 100 hours is -143.887 m, not "
        "+575.546 m.",
        clock_that_rounds,
        focus="Range gate",
        view="horizontal",
        tier=0,
        no_evidence="an alternate universe: a switch of the scene changes the register; the Patriot's measured gate belongs to PATRIOT_CLOCK, and this world keeps its own register",
    ),
    Preset(
        "CLOCK_WITHOUT_A_LEAST_COUNT",
        "A clock without a least count",
        "A register that keeps a tenth of a second as the real number it is has no lag: the Patriot's gate "
        "holds for ever, and the 575.5 m of the 100th hour is the price of 23 binary places.",
        clock_without_a_least_count,
        focus="Range gate",
        view="horizontal",
        tier=0,
        no_evidence="an alternate universe: a switch of the scene changes the register; the Patriot's measured gate belongs to PATRIOT_CLOCK, and this world keeps its own register",
    ),
    Preset(
        "RANGES_THAT_MISS",
        "Ranges that miss the truth",
        "A world whose arithmetic does not round outward keeps ranges as narrow as ours and no longer "
        "holds the exact answer: after 13 steps of 0.1 s at 1 m/s its range is [1.3, 1.3000000000000003] m, "
        "and 1.3 m is outside it; our range holds it. At t = 1.8 s its own validation refuses the motion.",
        ranges_that_miss,
        focus="Body",
        view="horizontal",
        tier=0,
        no_evidence="an alternate universe: a switch of the scene bends the law, and no measured motion of our universe is modelled",
    ),
]
