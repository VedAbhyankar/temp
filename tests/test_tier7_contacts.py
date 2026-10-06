"""Tier 7 - where two shapes touch, and the impulse that pushes them apart.

Tier 6 closed on two spinning boxes, one dropped onto the other: where a corner
strikes a face decides how the blow turns each, and nothing in Tier 6 found
where two shapes touch. Tier 7 finds it. A body's outline in the plane, a disc's
centre and radius or a box's four corners, gives a bounding box for the broad
phase and, for the narrow phase, the separating axis test: two convex outlines
are apart exactly when the line along some face's normal separates them. Shapes
that overlap give a contact manifold: a unit normal, a depth and up to two
points. At each point an impulse j = -(1 + e) u / K, with
K = 1/m_a + 1/m_b + (r_a x n)^2 / I_a + (r_b x n)^2 / I_b, changes both bodies'
linear and angular velocities, so that a blow at a corner both moves a box and
spins it.

The scenarios, at the engine:

- a 0.4 m by 0.2 m box lying flat 1 mm deep in a floor touches it at its two
  bottom corners, along the floor's normal, each point 1 mm deep;
- two discs of radius 0.1 m whose centres are 0.19 m apart touch along the line
  between their centres, 1 cm deep; a disc against a box touches its face, or,
  off the face's end, its corner along the line from the corner to its centre;
- boxes with a gap between them along some face's normal are apart;
- a 2 kg box tilted 30 degrees counterclockwise falling at 3 m/s onto a floor is
  struck at its lowest corner, left of its centre: with e = 0.3 it leaves turning
  clockwise at the closed form's spin, j (r x n) / I, and a box falling flat
  does not turn;
- two 1 kg discs meeting off centre with e = 1 keep their total momentum, their
  angular momentum about the origin and their kinetic energy, and their spins
  stay as they were, since the push between two discs passes through both
  centres;
- Tier 6's trigger: a spinning box dropped onto a box spinning the other way is
  struck at a corner 0.0366 m off both centres, and the blow both moves and turns
  each, by j / m and j (r x n) / I.
"""

import math

from engine.tier0_kinematics_scalar.quantity import (
    DIMENSIONLESS,
    METRE,
    METRE_PER_SECOND,
    METRE_PER_SECOND_SQUARED,
    SECOND,
    agrees,
    decimal,
)
from engine.tier1_vectors import angles
from engine.tier1_vectors.vector import Vector2
from engine.tier1_vectors.vector import agrees as vectors_agree
from engine.tier2_dynamics.units import KILOGRAM
from engine.tier6_rotation import shapes
from engine.tier6_rotation.body import RigidBody
from engine.tier6_rotation.units import RADIAN_PER_SECOND, RADIAN_PER_SECOND_SQUARED
from engine.tier7_collision import broad, narrow, outline, solver
from engine.tier7_collision.assumptions import ASSUMPTIONS
from engine.tier7_collision.static import StaticBody
from registry_checks import missing_tests, numbered, uncited_enforcers

MS = METRE_PER_SECOND
STEP = decimal("0.0001", SECOND)


def place(x, y):
    return Vector2(decimal(x, METRE), decimal(y, METRE))


def velocity(x, y):
    return Vector2(decimal(x, MS), decimal(y, MS))


def floor():
    """A static box 20 m wide and 1 m deep, its top at y = 0."""
    return StaticBody(place("0", "-0.5"), shapes.Box(decimal("20", METRE), decimal("1", METRE)))


def still_rates(bodies):
    """No acceleration through the step, for each body."""
    zero_a = Vector2(0.0 * METRE_PER_SECOND_SQUARED, 0.0 * METRE_PER_SECOND_SQUARED)
    return [(zero_a, 0.0 * RADIAN_PER_SECOND_SQUARED) for _ in bodies]


def test_a_box_lying_flat_in_a_floor_touches_it_at_its_two_bottom_corners():
    box = RigidBody(place("0", "0.099"), velocity("0", "0"), decimal("2", KILOGRAM),
                    shapes.Box(decimal("0.4", METRE), decimal("0.2", METRE)))  # fmt: skip
    found = narrow.contact(outline.of(floor()), outline.of(box))
    assert found is not None and found.touching and found.undecided == []
    assert vectors_agree(found.normal, Vector2(0.0 * DIMENSIONLESS, 1.0 * DIMENSIONLESS))
    assert len(found.points) == 2
    xs = sorted(p.position[0].value for p in found.points)
    assert abs(xs[0] + 0.2) < 1e-12 and abs(xs[1] - 0.2) < 1e-12
    for point in found.points:  # each 1 mm deep, placed halfway between the surfaces
        assert abs(point.depth.value - 0.001) < 1e-12
        assert abs(point.position[1].value + 0.0005) < 1e-12
    # seen from the box, the same contact with the normal turned round
    other = narrow.contact(outline.of(box), outline.of(floor()))
    assert vectors_agree(other.normal, -found.normal) and len(other.points) == 2


def test_a_resting_boxs_two_points_carry_the_same_features_a_step_later():
    # Tier 8's memory matches a point to the same point a step later by what made it (A7.4).
    shape = shapes.Box(decimal("0.4", METRE), decimal("0.2", METRE))
    features = []
    for y, tilt in (("0.099", "0"), ("0.0989", "0.0001")):
        box = RigidBody(place("0", y), velocity("0", "0"), decimal("2", KILOGRAM), shape,
                        orientation=decimal(tilt, DIMENSIONLESS))  # fmt: skip
        found = narrow.contact(outline.of(floor()), outline.of(box))
        features.append(sorted(p.feature for p in found.points))
    assert features[0] == features[1] and len(set(features[0])) == 2
    assert all(feature[:3] == (0, 1, 3) for feature in features[0])  # the floor's top face
    wide = RigidBody(place("0", "0.099"), velocity("0", "0"), decimal("2", KILOGRAM),
                     shapes.Box(decimal("30", METRE), decimal("0.2", METRE)))  # fmt: skip
    cut = narrow.contact(outline.of(floor()), outline.of(wide))  # wider than the floor
    assert sorted(p.feature[3:] for p in cut.points) == [("cut", "end"), ("cut", "start")]
    disc = RigidBody(place("0", "0.099"), velocity("0", "0"), decimal("1", KILOGRAM),
                     shapes.Disc(decimal("0.1", METRE)))  # fmt: skip
    [point] = narrow.contact(outline.of(floor()), outline.of(disc)).points
    assert point.feature == ("face", 1)


def test_two_discs_touch_along_the_line_between_their_centres():
    a = outline.Round(place("0", "0"), decimal("0.1", METRE))
    b = outline.Round(place("0.114", "0.152"), decimal("0.1", METRE))  # 0.19 m away
    found = narrow.contact(a, b)
    assert found.touching and len(found.points) == 1
    assert vectors_agree(found.normal, Vector2(decimal("0.6", DIMENSIONLESS),
                                               decimal("0.8", DIMENSIONLESS)))  # fmt: skip
    assert abs(found.points[0].depth.value - 0.01) < 1e-12
    assert narrow.contact(a, outline.Round(place("0.3", "0"), decimal("0.1", METRE))) is None


def test_a_disc_touches_a_boxs_face_or_off_its_end_its_corner():
    box = outline.outline(shapes.Box(decimal("2", METRE), decimal("1", METRE)), place("0", "0"),
                          0.0 * DIMENSIONLESS)  # fmt: skip
    over_face = narrow.contact(box, outline.Round(place("0.3", "0.55"), decimal("0.1", METRE)))
    assert vectors_agree(over_face.normal, Vector2(0.0 * DIMENSIONLESS, 1.0 * DIMENSIONLESS))
    assert abs(over_face.points[0].depth.value - 0.05) < 1e-12
    off_corner = narrow.contact(box, outline.Round(place("1.06", "0.58"), decimal("0.12", METRE)))
    assert off_corner.normal_from == ("corner", 0)  # from the corner (1, 0.5) to the centre
    assert vectors_agree(off_corner.normal, Vector2(decimal("0.6", DIMENSIONLESS),
                                                    decimal("0.8", DIMENSIONLESS)))  # fmt: skip
    assert narrow.contact(box, outline.Round(place("1.2", "0.7"), decimal("0.1", METRE))) is None


def test_boxes_with_a_gap_along_a_faces_normal_are_apart_and_the_broad_phase_says_so():
    side = decimal("1", METRE)
    tilted = outline.outline(shapes.Box(side, side), place("2", "0"), angles.degrees(
        decimal("45", DIMENSIONLESS)))  # fmt: skip
    square = outline.outline(shapes.Box(side, side), place("0", "0"), 0.0 * DIMENSIONLESS)
    assert narrow.contact(square, tilted) is None  # 2 - 0.5 - 0.7071 = 0.79 m apart
    boxes = [outline.bounds(square), outline.bounds(tilted)]
    assert broad.pairs(boxes, [False, False]) == []
    near = outline.outline(shapes.Box(side, side), place("1.2", "0"), angles.degrees(
        decimal("45", DIMENSIONLESS)))  # fmt: skip
    assert narrow.contact(square, near).touching  # its corner 0.0071 m into the square's face
    assert broad.pairs([outline.bounds(square), outline.bounds(near)], [True, True]) == []


def test_one_impulse_turns_the_closing_speed_into_minus_e_times_it():
    ball = RigidBody(place("0", "0.099"), velocity("0", "-4"), decimal("0.5", KILOGRAM),
                     shapes.Disc(decimal("0.1", METRE)))  # fmt: skip
    ground = floor()
    manifold = narrow.contact(outline.of(ground), outline.of(ball))
    bodies = [ground, ball]
    found = solver.resolve(bodies, [(0, 1, manifold, decimal("0.5", DIMENSIONLESS))], STEP,
                           still_rates(bodies), [True])  # fmt: skip
    v, omega = found.velocities[1]
    assert agrees(v[1], decimal("2", MS)) and agrees(omega, 0.0 * RADIAN_PER_SECOND)
    [point] = found.points
    assert agrees(point.impulse, decimal("3", KILOGRAM * MS))  # (1 + e) m |u|
    assert found.islands[0]["proven"] is True


def test_the_ranges_after_a_bounce_hold_the_bounce_made_at_the_moment_of_first_touch():
    # A 0.5 kg ball of radius 0.1 m, its bottom 1 mm above the floor, falls at 4 m/s in a
    # uniform 9.8 m/s^2; a step of 1 ms takes it 3 mm into the floor. The true ball touched at
    # t_c, 0.25 ms into the step, and bounced there with e = 0.5: the solver, which bounces it at
    # the end of the step, declares the difference.
    g = decimal("9.8", METRE_PER_SECOND_SQUARED)
    dt = decimal("0.001", SECOND)
    ball = RigidBody(place("0", "0.101"), velocity("0", "-4"), decimal("0.5", KILOGRAM),
                     shapes.Disc(decimal("0.1", METRE)))  # fmt: skip
    ball.apply_force(Vector2(0.0 * g, -g) * ball.mass)
    ball.step(dt)
    ground = floor()
    manifold = narrow.contact(outline.of(ground), outline.of(ball))
    bodies = [ground, ball]
    rates = [still_rates([ground])[0], (Vector2(0.0 * g, -g), 0.0 * RADIAN_PER_SECOND_SQUARED)]
    found = solver.resolve(bodies, [(0, 1, manifold, decimal("0.5", DIMENSIONLESS))], dt, rates,
                           [True])  # fmt: skip
    found.apply(bodies)
    # the true bounce: 0.001 - 4 t - 4.9 t^2 = 0, then -e times the velocity there
    t_c = (-4.0 + math.sqrt(16.0 + 4.0 * 4.9 * 0.001)) / (2.0 * 4.9)
    after = 0.5 * (4.0 + 9.8 * t_c)
    left = 0.001 - t_c
    v_true = after - 9.8 * left
    y_true = 0.1 + after * left - 4.9 * left * left
    v_run = -0.5 * (-4.0 - 9.8 * 0.001)  # the run's own bounce, at the end of the step
    assert abs(ball.v[1].value - v_run) < 1e-12 and abs(v_run - v_true) > 0.01
    assert ball.v[1].lower <= v_true <= ball.v[1].upper  # the lag declared holds the truth
    assert ball.x[1].lower <= y_true <= ball.x[1].upper
    assert found.islands[0]["proven"] is True


def test_a_box_falling_on_its_corner_starts_to_turn_and_one_falling_flat_does_not():
    theta = angles.degrees(decimal("30", DIMENSIONLESS))
    box_shape = shapes.Box(decimal("0.4", METRE), decimal("0.2", METRE))
    lowest = outline.outline(box_shape, place("0", "0"), theta).corners
    depth = min(c[1].value for c in lowest)  # the lowest corner, below the centre
    centre_y = repr(-depth - 0.0005)  # that corner 0.5 mm into the floor
    box = RigidBody(place("0", centre_y), velocity("0", "-3"), decimal("2", KILOGRAM), box_shape,
                    orientation=theta)  # fmt: skip
    ground = floor()
    manifold = narrow.contact(outline.of(ground), outline.of(box))
    assert len(manifold.points) == 1  # its lowest corner alone
    e = decimal("0.3", DIMENSIONLESS)
    bodies = [ground, box]
    found = solver.resolve(bodies, [(0, 1, manifold, e)], STEP, still_rates(bodies), [True])
    v, omega = found.velocities[1]
    # the closed form at that corner: r x n = r_x, j = (1 + e) m |u| / (1 + m r_x^2 / I)
    corner = min(lowest, key=lambda c: c[1].value)
    r_x = corner[0].value
    inertia = 2.0 * (0.4**2 + 0.2**2) / 12.0
    j = 1.3 * 2.0 * 3.0 / (1.0 + 2.0 * r_x * r_x / inertia)
    assert abs(omega.value - j * r_x / inertia) < 1e-9 and omega.upper < 0.0  # surely turning
    assert abs(v[1].value - (-3.0 + j / 2.0)) < 1e-9
    flat = RigidBody(place("0", "0.0995"), velocity("0", "-3"), decimal("2", KILOGRAM), box_shape)
    level = narrow.contact(outline.of(ground), outline.of(flat))
    found = solver.resolve([ground, flat], [(0, 1, level, e)], STEP, still_rates(bodies), [True])
    v, omega = found.velocities[1]
    assert agrees(omega, 0.0 * RADIAN_PER_SECOND) and abs(v[1].value - 0.9) < 1e-6


def test_two_discs_meeting_off_centre_keep_momentum_angular_momentum_and_energy():
    def disc(x, y, vx, spin):
        return RigidBody(place(x, y), velocity(vx, "0"), decimal("1", KILOGRAM),
                         shapes.Disc(decimal("0.1", METRE)), omega=decimal(spin, RADIAN_PER_SECOND))  # fmt: skip

    # their centres 0.199 m apart, 0.1 m across the line of motion: a glancing blow
    a, b = disc("0", "0.05", "2", "5"), disc("0.17233", "-0.05", "0", "0")
    manifold = narrow.contact(outline.of(a), outline.of(b))
    found = solver.resolve([a, b], [(0, 1, manifold, decimal("1", DIMENSIONLESS))], STEP,
                           still_rates([a, b]), [True])  # fmt: skip
    [island] = found.islands
    before, after = island["before"], island["after"]
    assert vectors_agree(before["momentum"], after["momentum"])
    assert agrees(before["angular momentum"], after["angular momentum"])
    assert agrees(before["kinetic energy"], after["kinetic energy"])
    (va, wa), (vb, wb) = found.velocities[0], found.velocities[1]
    assert agrees(wa, decimal("5", RADIAN_PER_SECOND)) and agrees(wb, 0.0 * RADIAN_PER_SECOND)
    assert abs(va.dot(vb).value) < 1e-9  # equal masses, one at rest: they leave at right angles
    assert vb.magnitude().value > 0.5 and math.isfinite(vb[1].value)


def test_tier_6s_spinning_box_dropped_on_a_spinning_box_is_struck_at_a_corner_and_turns_both():
    # Tier 6's trigger (tests/test_tier6_spinning_boxes.py): two 1 kg boxes 0.2 m square,
    # the upper one tilted 30 degrees, falling at 2 m/s and turning at 5 rad/s, its lowest
    # corner 0.5 mm into the top face of the lower one, which turns at -5 rad/s. The corner
    # lies 0.0366 m left of both centres, so the blow there turns each box by j (r x n) / I.
    side = decimal("0.2", METRE)
    tilt = angles.degrees(decimal("30", DIMENSIONLESS))
    corner = outline.outline(shapes.Box(side, side), place("0", "0"), tilt).corners
    lowest = min(corner, key=lambda c: c[1].value)
    height = repr(0.1 - lowest[1].value - 0.0005)
    upper = RigidBody(place("0", height), velocity("0", "-2"), decimal("1", KILOGRAM),
                      shapes.Box(side, side), orientation=tilt,
                      omega=decimal("5", RADIAN_PER_SECOND))  # fmt: skip
    lower = RigidBody(place("0", "0"), velocity("0", "0"), decimal("1", KILOGRAM),
                      shapes.Box(side, side), omega=decimal("-5", RADIAN_PER_SECOND))  # fmt: skip
    manifold = narrow.contact(outline.of(lower), outline.of(upper))
    [point] = manifold.points  # the upper box's corner on the lower box's top face
    assert abs(point.position[0].value - lowest[0].value) < 1e-12
    e = decimal("0.5", DIMENSIONLESS)
    found = solver.resolve([lower, upper], [(0, 1, manifold, e)], STEP, still_rates([lower, upper]),
                           [True])  # fmt: skip
    [solved] = found.points
    j, inertia = solved.impulse.value, 1.0 * (0.04 + 0.04) / 12.0
    for k, body, sign in ((0, lower, -1.0), (1, upper, 1.0)):
        rn = (solved.rn_a if k == 0 else solved.rn_b).value
        v, omega = found.velocities[k]
        assert abs(omega.value - (body.omega.value + sign * j * rn / inertia)) < 1e-9
        assert abs(v[1].value - (body.v[1].value + sign * j)) < 1e-9  # moved by j / m
        assert abs(omega.value - body.omega.value) > 1.0  # and surely turned by the blow
    assert abs(solved.after.value + 0.5 * solved.u0.value) < 1e-12  # u' = -e u
    [island] = found.islands
    assert vectors_agree(island["before"]["momentum"], island["after"]["momentum"])
    assert agrees(island["before"]["angular momentum"], island["after"]["angular momentum"])


def test_every_tier_7_engine_assumption_names_code_that_cites_it_and_tests_that_exist():
    ids = [a.id for a in ASSUMPTIONS]
    assert numbered(ids, 7) and ids[0] == "A7.1"
    assert uncited_enforcers(ASSUMPTIONS) == []
    assert missing_tests(ASSUMPTIONS) == []
    for assumption in ASSUMPTIONS:
        assert assumption.title and assumption.statement.endswith(".")
