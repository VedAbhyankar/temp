"""Descartes's seven rules of impact (Principia philosophiae, Part II, arts. 46-52), as a law.

The scenario tests run each rule's case on a line: a is on the left, b on the right, closing.
Each case checks the outcome, Descartes's quantity of motion (size times speed, a scalar), and
the vector momentum that Newton keeps. The rules are in engine/tier4_momentum/descartes.py.
"""

import pytest

from engine.tier4_momentum import descartes


def _outcome(ma, ua, mb, ub):
    found = descartes.collide(ma, ua, mb, ub)
    return found[0], found[1], found[2]


def test_rule_1_equal_bodies_at_equal_speeds_both_rebound_art_46():
    # B and C equal, at 2 m/s each, head on: both rebound with their own speeds
    assert _outcome(1.0, 2.0, 1.0, -2.0) == (-2.0, 2.0, "1")


def test_rule_2_the_smaller_rebounds_and_both_go_on_in_the_larger_direction_art_47():
    # B larger than C at equal speeds: C alone rebounds; both move on at 2 m/s in B's direction
    assert _outcome(2.0, 2.0, 1.0, -2.0) == (2.0, 2.0, "2")
    # the same with B on the right: both move on to the left, B's direction
    assert _outcome(1.0, 2.0, 2.0, -2.0) == (-2.0, -2.0, "2")


def test_rule_3_equal_bodies_one_faster_share_half_the_difference_art_48():
    # B at 6 m/s overtakes C at 4 m/s, equal in size: both move on at 5 m/s, B's direction
    assert _outcome(1.0, 6.0, 1.0, 4.0) == (5.0, 5.0, "3")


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
    # B (size 2, 5 m/s) behind C (size 1, 2 m/s): 5/2 > 1/2, so both go on at (10 + 2) / 3 = 4
    assert _outcome(2.0, 5.0, 1.0, 2.0) == (4.0, 4.0, "7i")


def test_rule_7ii_the_faster_behind_rebounds_with_all_its_motion_art_52():
    # B (size 1, 3 m/s) behind a larger C (size 2, 2 m/s): 3/2 < 2/1, so B rebounds and C goes on
    assert _outcome(1.0, 3.0, 2.0, 2.0) == (-3.0, 2.0, "7ii")


def test_rule_7iii_the_equal_ratio_is_split_and_keeps_the_quantity_of_motion():
    # ratio 4/2 = size ratio 2/1: the text gives no number; the split keeps the scalar total 8
    ua, ub, rule = _outcome(1.0, 4.0, 2.0, 2.0)
    assert rule == "7iii"
    assert ua == pytest.approx(-10.0 / 3.0)
    assert ub == pytest.approx(7.0 / 3.0)
    assert descartes.quantity_of_motion([1.0, 2.0], [ua, ub]) == pytest.approx(8.0)


def test_descartes_quantity_of_motion_is_kept_in_every_rule_and_momentum_is_not():
    cases = [
        (1.0, 2.0, 1.0, -2.0), (2.0, 2.0, 1.0, -2.0), (1.0, 6.0, 1.0, 4.0),
        (1.0, 3.0, 2.0, 0.0), (2.0, 3.0, 1.0, 0.0), (1.0, 4.0, 1.0, 0.0),
        (2.0, 5.0, 1.0, 2.0), (1.0, 3.0, 2.0, 2.0),
    ]  # fmt: skip
    for ma, ua, mb, ub in cases:
        ua2, ub2, _ = descartes.collide(ma, ua, mb, ub)
        masses = [ma, mb]
        before = descartes.quantity_of_motion(masses, [ua, ub])
        after = descartes.quantity_of_motion(masses, [ua2, ub2])
        assert after == pytest.approx(before)
    # rule 4 keeps the scalar total and loses the vector momentum: 3 kg m/s becomes -3
    ua2, ub2, _ = descartes.collide(1.0, 3.0, 2.0, 0.0)
    assert descartes.momentum([1.0, 2.0], [3.0, 0.0]) == pytest.approx(3.0)
    assert descartes.momentum([1.0, 2.0], [ua2, ub2]) == pytest.approx(-3.0)


def test_two_bodies_meeting_head_on_at_unequal_speeds_are_not_in_the_rules():
    with pytest.raises(descartes.NotInTheRules):
        descartes.collide(1.0, 3.0, 1.0, -1.0)


def test_bodies_that_are_not_closing_are_refused():
    with pytest.raises(descartes.NotInTheRules):
        descartes.collide(1.0, -1.0, 1.0, 1.0)


def test_the_case_names_the_rule_it_applies():
    assert descartes.case(1.0, 6.0, 1.0, 4.0) == "3"
    assert descartes.case(1.0, 3.0, 2.0, 2.0) == "7ii"
