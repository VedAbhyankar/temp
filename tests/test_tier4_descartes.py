"""Descartes's seven rules of impact (Principia philosophiae, Part II, arts. 46-52), as a law.

The scenario tests run each rule's case on a line: a is on the left, b on the right, closing.
Each case checks the outcome, Descartes's quantity of motion (size times speed, a scalar), and
the vector momentum that Newton keeps. The rules are in engine/tier4_momentum/descartes.py.
"""

import pytest

from engine.tier4_momentum import descartes


def _kg(x):
    from engine.tier2_dynamics.units import KILOGRAM
    from engine.tier0_kinematics_scalar.quantity import Quantity

    return Quantity(x, KILOGRAM)


def _ms(x):
    from engine.tier0_kinematics_scalar.quantity import METRE_PER_SECOND, Quantity

    return Quantity(x, METRE_PER_SECOND)


def _least():
    """The least counts of "equal" the rules are read with: a thousandth of a metre per second
    and of a kilogram (owner notes, item 79); the scene states its own."""
    from engine.tier0_kinematics_scalar.quantity import METRE_PER_SECOND, Quantity
    from engine.tier2_dynamics.units import KILOGRAM

    return Quantity(1e-3, METRE_PER_SECOND), Quantity(1e-3, KILOGRAM)


def _collide(ma, ua, mb, ub):
    return descartes.collide(_kg(ma), _ms(ua), _kg(mb), _ms(ub), *_least())


def _case(ma, ua, mb, ub):
    return descartes.case(_kg(ma), _ms(ua), _kg(mb), _ms(ub), *_least())


def _outcome(ma, ua, mb, ub):
    u_a, u_b, rule = _collide(ma, ua, mb, ub)
    return u_a.value, u_b.value, rule


def _qm(masses, velocities):
    return descartes.quantity_of_motion([_kg(m) for m in masses], [_ms(u) for u in velocities])


def _momentum(masses, velocities):
    return descartes.momentum([_kg(m) for m in masses], [_ms(u) for u in velocities])


def test_rule_1_equal_bodies_at_equal_speeds_both_rebound_art_46():
    # B and C equal, at 2 m/s each, head on: both rebound with their own speeds
    assert _outcome(1.0, 2.0, 1.0, -2.0) == (-2.0, 2.0, "1")


def test_rule_2_the_smaller_rebounds_and_both_go_on_in_the_larger_direction_art_47():
    # B larger than C at equal speeds: C alone rebounds; both move on at 2 m/s in B's direction
    assert _outcome(2.0, 2.0, 1.0, -2.0) == (2.0, 2.0, "2")
    # the same with B on the right: both move on to the left, B's direction
    assert _outcome(1.0, 2.0, 2.0, -2.0) == (-2.0, -2.0, "2")


def test_rule_3_equal_bodies_head_on_one_faster_share_half_the_difference_art_48():
    # the text's case: C from the left at 4, B from the right at 6, equal in size, head on:
    # half the excess, 1, passes from B to C, and both go on to the left at 5 (art. 48)
    assert _outcome(1.0, 4.0, 1.0, -6.0) == (-5.0, -5.0, "3")
    # the mirror: the faster on the left, both go on to the right
    assert _outcome(1.0, 6.0, 1.0, -4.0) == (5.0, 5.0, "3")


def test_rule_4_a_resting_larger_body_is_not_moved_art_49():
    # C at rest and larger: B rebounds with its own speed, C does not move, whatever B's speed
    assert _outcome(1.0, 3.0, 2.0, 0.0) == (-3.0, 0.0, "4")
    assert _outcome(1.0, 9.0, 2.0, 0.0) == (-9.0, 0.0, "4")


def test_rule_5_a_resting_smaller_body_is_carried_on_art_50():
    # C at rest and smaller: both move on together, the quantity of motion shared: 2 * 3 / 3 = 2
    assert _outcome(2.0, 3.0, 1.0, 0.0) == (2.0, 2.0, "5")


def test_rule_6_a_resting_equal_body_takes_a_quarter_art_51():
    # C at rest and equal: B rebounds with three quarters of its speed, C takes one quarter
    assert _outcome(1.0, 4.0, 1.0, 0.0) == (-3.0, 1.0, "6")


def test_rule_7i_the_faster_behind_gives_motion_until_both_move_at_one_speed_art_52():
    # the text's example: B (size 1, 5 degrees) behind C (size 2, 2 degrees): 5/2 > 2/1, so B
    # gives 2 degrees, 1 degree in C, and both go on at 3
    assert _outcome(1.0, 5.0, 2.0, 2.0) == (3.0, 3.0, "7i")


def test_rule_7ii_the_faster_behind_rebounds_with_all_its_motion_art_52():
    # B (size 1, 3 m/s) behind a larger C (size 2, 2 m/s): 3/2 < 2/1, so B rebounds and C goes on
    assert _outcome(1.0, 3.0, 2.0, 2.0) == (-3.0, 2.0, "7ii")


def test_rule_7_at_the_equal_ratio_b_rebounds_with_all_its_motion_art_52():
    # C twice B's size, B exactly twice as fast: "non duplo celerius ... non pelleret, sed in
    # contrariam partem reflecteretur" against "magis quam duplo ... pelleret": B rebounds
    assert _outcome(1.0, 4.0, 2.0, 2.0) == (-4.0, 2.0, "7ii")


def test_rule_7_beyond_the_text_c_no_larger_is_carried_along():
    # art. 52 takes C larger; C smaller or equal is the scene's extension, rule 5's reading:
    # both on at the common speed, size times speed kept
    assert _outcome(2.0, 5.0, 1.0, 2.0) == (4.0, 4.0, "7i, extended")
    assert _outcome(1.0, 6.0, 1.0, 4.0) == (5.0, 5.0, "7i, extended")


def test_descartes_quantity_of_motion_is_kept_in_every_rule_and_momentum_is_not():
    cases = [
        (1.0, 2.0, 1.0, -2.0), (2.0, 2.0, 1.0, -2.0), (1.0, 4.0, 1.0, -6.0),
        (1.0, 3.0, 2.0, 0.0), (2.0, 3.0, 1.0, 0.0), (1.0, 4.0, 1.0, 0.0),
        (1.0, 5.0, 2.0, 2.0), (1.0, 3.0, 2.0, 2.0), (1.0, 4.0, 2.0, 2.0),
        (2.0, 5.0, 1.0, 2.0),
    ]  # fmt: skip
    for ma, ua, mb, ub in cases:
        ua2, ub2, _ = _collide(ma, ua, mb, ub)
        masses = [ma, mb]
        before = _qm(masses, [ua, ub])
        after = descartes.quantity_of_motion([_kg(ma), _kg(mb)], [ua2, ub2])
        assert after.value == pytest.approx(before.value)
    # rule 4 keeps the scalar total and loses the vector momentum: 3 kg m/s becomes -3
    ua2, ub2, _ = _collide(1.0, 3.0, 2.0, 0.0)
    assert _momentum([1.0, 2.0], [3.0, 0.0]).value == pytest.approx(3.0)
    assert descartes.momentum([_kg(1.0), _kg(2.0)], [ua2, ub2]).value == pytest.approx(-3.0)


def test_two_bodies_of_unequal_sizes_meeting_head_on_at_unequal_speeds_are_not_in_the_rules():
    with pytest.raises(descartes.NotInTheRules):
        _collide(1.0, 3.0, 2.0, -1.0)


def test_bodies_that_are_not_closing_are_refused():
    with pytest.raises(descartes.NotInTheRules):
        _collide(1.0, -1.0, 1.0, 1.0)


def test_the_mirror_image_of_each_rule_is_the_same_collision_seen_from_the_right():
    # a at rest and b moving left: the same rules, with the bodies' places exchanged
    assert _outcome(2.0, 0.0, 1.0, -3.0) == (0.0, 3.0, "4")  # C = a larger: B rebounds
    assert _outcome(1.0, 0.0, 2.0, -3.0) == (-2.0, -2.0, "5")  # C = a smaller: both on at 2
    assert _outcome(1.0, 0.0, 1.0, -4.0) == (-1.0, 3.0, "6")  # C = a equal: a takes a quarter


def test_the_case_names_the_rule_it_applies():
    assert _case(1.0, 4.0, 1.0, -6.0) == "3"
    assert _case(1.0, 3.0, 2.0, 2.0) == "7ii"


# --- the scene: the bend A4.16 on a line -----------------------------------------------------

import pytest  # noqa: E402  (the scene tests follow the law's tests)

from engine.tier0_kinematics_scalar.quantity import METRE, METRE_PER_SECOND, SECOND, decimal  # noqa: E402
from engine.tier1_vectors.vector import Vector2  # noqa: E402
from engine.tier2_dynamics.units import KILOGRAM  # noqa: E402
from simulation import readings  # noqa: E402
from simulation.scene import Scene  # noqa: E402


def _line(law="descartes", step="0.0001"):
    scene = Scene(step_size=decimal(step, SECOND), axes=2)  # a body with a mass needs two axes (A2.17)
    scene.set_collisions("elastic")
    if law != "newton":
        scene.bend("A4.16", law)
    return scene


def _body(scene, name, x, v, mass, radius="0.6"):
    return scene.add_body(
        name,
        x=Vector2(decimal(str(x), METRE), 0 * METRE),
        v=Vector2(decimal(str(v), METRE_PER_SECOND), 0 * METRE_PER_SECOND),
        mass=decimal(str(mass), KILOGRAM),
        radius=decimal(radius, METRE),
    )


def _velocity(scene, body):
    return scene.reading(body.id).v[0].value


@pytest.mark.parametrize(
    "ma, ua, mb, ub, expected",
    [
        (1.0, 2.0, 1.0, -2.0, (-2.0, 2.0)),  # rule 1
        (2.0, 2.0, 1.0, -2.0, (2.0, 2.0)),  # rule 2, B larger on the left
        (1.0, 4.0, 1.0, -6.0, (-5.0, -5.0)),  # rule 3, equal bodies head on, B faster
        (1.0, 3.0, 2.0, 0.0, (-3.0, 0.0)),  # rule 4, C at rest and larger
        (2.0, 3.0, 1.0, 0.0, (2.0, 2.0)),  # rule 5, C at rest and smaller
        (1.0, 4.0, 1.0, 0.0, (-3.0, 1.0)),  # rule 6, C at rest and equal
        (1.0, 5.0, 2.0, 2.0, (3.0, 3.0)),  # rule 7i, art. 52's example: both on at 3
        (1.0, 3.0, 2.0, 2.0, (-3.0, 2.0)),  # rule 7ii, B rebounds with all its motion
    ],
)
def test_each_rule_is_the_collision_a_scene_gives_on_a_line(ma, ua, mb, ub, expected):
    scene = _line()
    left = _body(scene, "B or left", -0.5, ua, ma)
    right = _body(scene, "C or right", 0.5, ub, mb)
    scene.stop_at_time(decimal("0.1", SECOND))
    assert scene.run()
    assert _velocity(scene, left) == pytest.approx(expected[0], abs=1e-9)
    assert _velocity(scene, right) == pytest.approx(expected[1], abs=1e-9)
    [collision] = readings.collision_rows(scene)
    assert collision["bodies"] == ["B or left", "C or right"]


def test_the_bend_is_admitted_in_two_axes_and_refused_with_shapes():
    scene = Scene(step_size=decimal("0.0001", SECOND), axes=2)
    scene.set_collisions("contact")
    with pytest.raises(ValueError, match="A4.16"):
        scene.bend("A4.16", "descartes")


def test_an_oblique_head_on_collision_acts_along_the_line_of_centres_and_keeps_the_transverse():
    # centres 1 m apart on the diagonal, radii 0.6 m each: the line n = (0.6, 0.8)
    scene = _line()
    left = scene.add_body(
        "a", x=Vector2(decimal("-0.3", METRE), decimal("-0.4", METRE)),
        v=Vector2(decimal("0.8", METRE_PER_SECOND), decimal("1.9", METRE_PER_SECOND)),
        mass=decimal("1", KILOGRAM), radius=decimal("0.6", METRE),
    )  # fmt: skip
    right = scene.add_body(
        "b", x=Vector2(decimal("0.3", METRE), decimal("0.4", METRE)),
        v=Vector2(decimal("-1.2", METRE_PER_SECOND), decimal("-1.6", METRE_PER_SECOND)),
        mass=decimal("1", KILOGRAM), radius=decimal("0.6", METRE),
    )  # fmt: skip
    scene.stop_at_time(decimal("0.1", SECOND))
    assert scene.run()
    # equal bodies at 2 m/s head on along n: both reverse along n; the transverse 0.5 m/s is kept
    assert _velocity(scene, left) == pytest.approx(-1.6, abs=2e-3)  # the line is taken at the step's end (A4.9)
    assert scene.reading(left.id).v[1].value == pytest.approx(-1.3, abs=2e-3)
    assert scene.reading(right.id).v[0].value == pytest.approx(1.2, abs=2e-3)  # b's transverse is 0
    assert scene.reading(right.id).v[1].value == pytest.approx(1.6, abs=2e-3)


def test_the_scene_keeps_the_quantity_of_motion_and_loses_the_vector_momentum():
    scene = _line()
    _body(scene, "B", -0.5, 3.0, 1.0)
    _body(scene, "C", 0.5, 0.0, 2.0)  # rule 4: C does not move, B rebounds
    scene.stop_at_time(decimal("0.1", SECOND))
    assert scene.run()
    assert scene.bends() == {"A4.16": "descartes"}
    assert "momentum" in scene.law_bends()  # A4.16 withdraws it, and the Laws table names it
    [collision] = readings.collision_rows(scene)
    assert collision["momentum_kept"] is False


def test_newtons_law_on_the_same_bodies_keeps_the_momentum():
    scene = _line("newton")
    left = _body(scene, "B", -0.5, 3.0, 1.0)
    right = _body(scene, "C", 0.5, 0.0, 2.0)
    scene.stop_at_time(decimal("0.1", SECOND))
    assert scene.run()
    assert _velocity(scene, left) + 2.0 * _velocity(scene, right) == pytest.approx(3.0, abs=1e-6)
    assert _velocity(scene, right) != pytest.approx(0.0, abs=1e-3)


def test_two_bodies_meeting_at_unequal_speeds_head_on_are_refused_by_the_run():
    scene = _line()
    _body(scene, "B", -0.5, 3.0, 1.0)
    _body(scene, "C", 0.5, -1.0, 2.0)
    scene.stop_at_time(decimal("0.1", SECOND))
    with pytest.raises(ValueError, match="no outcome"):
        scene.run()


# --- sprint 14 (D8, A4.16): the rules on quantities, 'equal' within a stated least count ---------

def _quantities():
    from engine.tier0_kinematics_scalar.quantity import METRE_PER_SECOND, Quantity
    from engine.tier2_dynamics.units import KILOGRAM

    return Quantity, METRE_PER_SECOND, KILOGRAM


def test_rule_1_on_quantities_holds_both_speeds_exactly_and_names_the_rule():
    # the rules are read on quantities: rule 1 gives -2 m/s and 2 m/s, each inside its range
    Quantity, speed, kilogram = _quantities()
    least_speed, least_size = Quantity(1e-3, speed), Quantity(1e-3, kilogram)
    ua2, ub2, rule = descartes.collide(
        Quantity(1.0, kilogram), Quantity(2.0, speed),
        Quantity(1.0, kilogram), Quantity(-2.0, speed),
        least_speed, least_size,
    )  # fmt: skip
    assert rule == "1"
    assert ua2.lower <= -2.0 <= ua2.upper and ub2.lower <= 2.0 <= ub2.upper


def test_speeds_whose_ranges_straddle_the_least_count_are_undecided_not_decided_on_values():
    # a's speed 2 ± 0.01 m/s against -2 m/s: their sum 0 ± 0.01 straddles the least count 1e-3 m/s
    Quantity, speed, kilogram = _quantities()
    least_speed, least_size = Quantity(1e-3, speed), Quantity(1e-3, kilogram)
    with pytest.raises(descartes.Undecided):
        descartes.collide(
            Quantity(1.0, kilogram), Quantity(2.0, speed, radius=0.01),
            Quantity(1.0, kilogram), Quantity(-2.0, speed),
            least_speed, least_size,
        )  # fmt: skip
