"""Tier 0's presets built at Stop 1 from the specs of docs/project/stops/stop01_specs.md, section 3.

Each build function calls the Scene's public methods alone (the test of every Tier 0 preset). The ranges
are written as the spec writes them: "3.0 m/s +- 0.05 m/s" is the range [2.95, 3.05] m/s, a labelled
least count where the spec labels it. Derivations and the runs' readings: docs/notes/tier_notes/tier0.md.
"""

from mathematics.quantity import DIMENSIONLESS, METRE, METRE_PER_SECOND, METRE_PER_SECOND_SQUARED, SECOND, between, decimal
from simulation.datasets.galileo import PUNTO, PUNTO_166R
from simulation.presets.preset import Preset

MPS = METRE_PER_SECOND
MPSS = METRE_PER_SECOND_SQUARED
PUNTO_RANGE = between(PUNTO, PUNTO_166R)


def _q(text, unit):
    """A quantity as written: "3.0" exact; ("2.95", "3.05") the range between the two ends."""
    if not isinstance(text, (str, tuple)):
        return text  # already a quantity
    if isinstance(text, tuple):
        low, high = text
        return between(decimal(low, unit), decimal(high, unit))
    return decimal(text, unit)


def _body(scene, name, x="0.0", v="0.0", a="0.0"):
    return scene.add_object(name, x=_q(x, METRE), v=_q(v, MPS), a=_q(a, MPSS))


def cruising_sweep(scene):
    scene.set_step_size(decimal("0.01", SECOND))
    speeds = (("Cart 2 m/s", "2.0"), ("Cart 5 m/s", "5.0"), ("Cart 10 m/s", "10.0"),
              ("Cart 20 m/s", "20.0"), ("Cart 40 m/s", "40.0"))  # fmt: skip
    watches = []
    for name, speed in speeds:
        cart = _body(scene, name, v=speed)
        watches.append(scene.watch_position(cart.id, decimal("100.0", METRE)))
    scene.stop_when(watches[0])  # the slowest cart's arrival


def two_cars_that_may_have_met(scene):
    scene.set_step_size(decimal("0.01", SECOND))
    ahead = _body(scene, "Car ahead", x="5.0", v=("2.95", "3.05"))
    behind = _body(scene, "Car behind", x="0.0", v=("2.95", "3.05"))
    scene.watch_meeting(behind.id, ahead.id)
    scene.stop_at_time(decimal("80", SECOND))


def meeting_of_ranges(scene):
    scene.set_step_size(decimal("0.001", SECOND))
    achilles = _body(scene, "Achilles", v=("9.9", "10.1"))
    tortoise = _body(scene, "Tortoise", x=("99.5", "100.5"), v=("0.95", "1.05"))
    meet = scene.watch_meeting(achilles.id, tortoise.id)
    scene.stop_when(meet)


def zeno_speed_ratios(scene):
    scene.set_step_size(decimal("0.001", SECOND))
    achilles = _body(scene, "Achilles", v="10.0")
    for name, speed in (("Tortoise r=0.5", "5.0"), ("Tortoise r=0.2", "2.0"),
                        ("Tortoise r=0.1", "1.0"), ("Tortoise r=0.01", "0.1")):  # fmt: skip
        tortoise = _body(scene, name, x="100.0", v=speed)
        scene.watch_meeting(achilles.id, tortoise.id)
    scene.stop_at_time(decimal("21", SECOND))


def tortoise_speeds_up(scene):
    scene.set_step_size(decimal("0.001", SECOND))
    achilles = _body(scene, "Achilles", v="10.0")
    tortoise = _body(scene, "Tortoise", x="100.0", v="1.0", a="0.1")
    scene.watch_meeting(achilles.id, tortoise.id)
    scene.stop_at_time(decimal("200", SECOND))


def chase_at_equal_speeds(scene):
    scene.set_step_size(decimal("0.01", SECOND))
    achilles = _body(scene, "Achilles", v="10.0")
    tortoise = _body(scene, "Tortoise", x="100.0", v="10.0")
    scene.watch_meeting(achilles.id, tortoise.id)
    scene.stop_at_time(decimal("30", SECOND))


def timed_finish(scene):
    scene.set_step_size(decimal("0.01", SECOND))
    runner_a = _body(scene, "A", v=("9.995", "10.005"))
    runner_b = _body(scene, "B", v=("10.025", "10.035"))
    a_finishes = scene.watch_position(runner_a.id, decimal("100.0", METRE))
    scene.watch_position(runner_b.id, decimal("100.0", METRE))
    scene.stop_when(a_finishes)


def range_in_motion(scene):
    scene.set_step_size(decimal("0.001", SECOND))
    _body(scene, "Cart", x=("-0.01", "0.01"), v=("2.95", "3.05"), a=("1.9", "2.1"))
    scene.stop_at_time(decimal("5.0", SECOND))


def galileos_truncated_roots(scene):
    scene.set_step_size(decimal("0.001", SECOND))
    for root in (1306, 1329, 1460, 1131, 1159):  # the written roots of folio 116v's blocks C06, C07, C08, C01, C10
        _body(scene, f"Root {root} punti", x=between(decimal(str(root), DIMENSIONLESS) * PUNTO, decimal(str(root + 1), DIMENSIONLESS) * PUNTO_166R))  # [n, n+1) punti
    scene.stop_at_time(decimal("0.001", SECOND))


def range_by_its_input(scene):
    scene.set_step_size(decimal("0.001", SECOND))
    for name, spread in (("Cart, a +-0", ("2.0", "2.0")), ("Cart, a +-0.05", ("1.95", "2.05")),
                         ("Cart, a +-0.1", ("1.9", "2.1")), ("Cart, a +-0.2", ("1.8", "2.2"))):  # fmt: skip
        _body(scene, name, x=("-0.01", "0.01"), v=("2.95", "3.05"), a=spread)
    scene.stop_at_time(decimal("5.0", SECOND))


def galileos_ship_cabin(scene):
    scene.set_step_size(decimal("0.001", SECOND))
    _body(scene, "Jumper, forward", v="7.0")
    _body(scene, "Jumper, aft", v="3.0")
    _body(scene, "Mark on the deck", v="5.0")
    scene.stop_at_time(decimal("0.8", SECOND))


def deck_speed_sweep(scene):
    scene.set_step_size(decimal("0.001", SECOND))
    for ship, forward, aft in (("0", "2.0", "-2.0"), ("2", "4.0", "0.0"), ("5", "7.0", "3.0"),
                               ("10", "12.0", "8.0"), ("20", "22.0", "18.0")):  # fmt: skip
        _body(scene, f"Mark, ship {ship} m/s", v=ship)
        _body(scene, f"Jumper forward, ship {ship} m/s", v=forward)
        _body(scene, f"Jumper aft, ship {ship} m/s", v=aft)
    scene.stop_at_time(decimal("0.8", SECOND))


def ship_that_flutters(scene):
    scene.set_step_size(decimal("0.001", SECOND))
    _body(scene, "Jumper, forward", v="7.0")
    _body(scene, "Jumper, aft", v="3.0")
    _body(scene, "Mark on the deck", v="5.0", a="0.5")
    scene.stop_at_time(decimal("0.8", SECOND))


TIER0_STOP01_PRESETS = [
    Preset("CRUISING_SWEEP", "Cruising at five speeds",
           "Five carts at 2, 5, 10, 20 and 40 m/s from the origin: each reaches 100 m at 100 / v, "
           "so doubling the speed halves the time.",
           cruising_sweep, focus="Cart 2 m/s", view="horizontal", no_evidence="a method case: it shows what the step, the ranges or the arithmetic do, and no measured motion is modelled"),
    Preset("TWO_CARS_THAT_MAY_HAVE_MET", "Two cars that may have met",
           "Two cars at 3 m/s, five metres apart, each speed given a range of 0.05 m/s: the ranges "
           "cannot decide the meeting until the gap's range reaches zero, and the watch refuses.",
           two_cars_that_may_have_met, focus="Car behind", view="horizontal", no_evidence="a method case: it shows what the step, the ranges or the arithmetic do, and no measured motion is modelled"),
    Preset("MEETING_OF_RANGES", "The meeting of two ranges",
           "Achilles at 10 m/s and a tortoise 100 m ahead at 1 m/s, each with its range: the meeting "
           "is an interval, 11.115 s to within 0.25 s.",
           meeting_of_ranges, focus="Achilles", view="horizontal", no_evidence="a method case: it shows what the step, the ranges or the arithmetic do, and no measured motion is modelled"),
    Preset("CHASE_AT_EQUAL_SPEEDS", "A chase at equal speeds",
           "Achilles and a tortoise both at 10 m/s, the tortoise 100 m ahead: the gap never closes, "
           "and the meeting watch has no moment.",
           chase_at_equal_speeds, focus="Achilles", view="horizontal", no_evidence="a method case: it shows what the step, the ranges or the arithmetic do, and no measured motion is modelled"),
    Preset("RANGE_IN_MOTION", "A range in motion",
           "A cart whose place, speed and acceleration each carry the least count of a plain reading: "
           "its place at 5 s is 40 m with a range of 1.6 m.",
           range_in_motion, focus="Cart", view="horizontal", no_evidence="a method case: it shows what the step, the ranges or the arithmetic do, and no measured motion is modelled"),
    Preset("GALILEOS_TRUNCATED_ROOTS", "Galileo's own roots on folio 116v",
           "The five roots Galileo wrote for folio 116v, each read as the range of the values that "
           "cut to it, beside the exact roots of the folio's own inputs.",
           galileos_truncated_roots, focus="Root 1306 punti", view="horizontal", no_evidence="a calculation written on folio 116v: the roots are arithmetic on the folio's inputs, not a measured phenomenon; CALCULATIONS_116V holds the written roots as statements with no uncertainty, so a comparison could only be undecided"),
    Preset("RANGE_BY_ITS_INPUT", "Range by its input",
           "Four carts with the same place and speed and accelerations of 2 m/s^2 with ranges of "
           "0, 0.05, 0.1 and 0.2 m/s^2: the band's radius at 5 s grows in step with that range.",
           range_by_its_input, focus="Cart, a +-0", view="horizontal", no_evidence="a method case: it shows what the step, the ranges or the arithmetic do, and no measured motion is modelled"),
    Preset("GALILEOS_SHIP_CABIN", "Galileo's cabin: the jump fore and aft",
           "A mark on the deck of a ship at 5 m/s, and two jumpers, one forward at 7 m/s and one aft at "
           "3 m/s: the jumps are equal on the deck and unequal from the shore.",
           galileos_ship_cabin, focus="Mark on the deck", view="horizontal", no_evidence="a thought experiment: the argument is the scenario's, and no measured motion is modelled"),
    Preset("DECK_SPEED_SWEEP", "The deck jump at five ship speeds",
           "Five ships at 0, 2, 5, 10 and 20 m/s, each with two jumpers at 2 m/s either side of it: "
           "the deck jumps stay at 1.6 m while the shore jumps change with the ship.",
           deck_speed_sweep, focus="Mark, ship 0 m/s", view="horizontal", no_evidence="a method case: it shows what the step, the ranges or the arithmetic do, and no measured motion is modelled"),
    Preset("SHIP_THAT_FLUTTERS", "A ship that flutters",
           "The cabin of Galileo's ship with the deck accelerating at 0.5 m/s^2: the two jumps "
           "are no longer equal, and their sum is minus a t squared.",
           ship_that_flutters, focus="Mark on the deck", view="horizontal", no_evidence="an idealized motion with the scenario's own numbers: no measured motion is modelled"),
    Preset("ZENO_SPEED_RATIOS", "Zeno's race at four speed ratios",
           "Achilles at 10 m/s and four tortoises 100 m ahead at 5, 2, 1 and 0.1 m/s: each race meets at "
           "100 / (10 - v) s, and the meeting falls toward 10 s as the ratio falls toward 0.",
           zeno_speed_ratios, focus="Achilles", view="horizontal", no_evidence="a thought experiment: the argument is the scenario's, and no measured motion is modelled"),
    Preset("TORTOISE_SPEEDS_UP", "The tortoise speeds up",
           "Achilles at 10 m/s and a tortoise 100 m ahead at 1 m/s gaining 0.1 m/s^2: the gap's equation "
           "is a quadratic, and the tortoise is caught twice.",
           tortoise_speeds_up, focus="Tortoise", view="horizontal", no_evidence="an idealized motion with the scenario's own numbers: no measured motion is modelled"),
    Preset("TIMED_FINISH", "A timed finish",
           "Two runners at 10.00 and 10.03 m/s, each with its range of 0.005 m/s: the finish is told "
           "apart by a clock whose step is below the windows' width, and a tie beyond it.",
           timed_finish, focus="A", view="horizontal", no_evidence="a method case: it shows what the step, the ranges or the arithmetic do, and no measured motion is modelled"),
]
