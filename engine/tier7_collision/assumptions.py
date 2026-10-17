"""Every assumption Tier 7's engine adds, with where it is enforced and checked.

Each Assumption holds its id, a title, its statement, the code that enforces it (dotted
names) and the tests that check it. The assumptions of Tiers 0 to 6 still hold.
"""

from engine.tier0_kinematics_scalar.assumptions import Assumption

_PKG = "engine.tier7_collision"
_TESTS = "tests/test_tier7_contacts.py::"

ASSUMPTIONS = (
    Assumption(
        "A7.1",
        "A shape has an outline",
        "A disc's outline is its centre and its radius; a box with a height is a convex polygon, "
        "its four corners counterclockwise and the outward unit normal of each face, turned by "
        "the body's angle, each corner's range holding the true corner. A rod and a dumbbell have "
        "no inside for another shape to enter: they have no outline and take no part in contacts.",
        [
            f"{_PKG}.outline.has_outline",
            f"{_PKG}.outline.outline",
            f"{_PKG}.outline.of",
            f"{_PKG}.static.StaticBody",
        ],  # fmt: skip
        [
            f"{_TESTS}test_a_box_lying_flat_in_a_floor_touches_it_at_its_two_bottom_corners",
            f"{_TESTS}test_a_disc_touches_a_boxs_face_or_off_its_end_its_corner",
        ],
    ),
    Assumption(
        "A7.2",
        "The broad phase tries every pair",
        "Every pair of bodies with an outline is tried, N (N - 1) / 2 of them; a pair goes on to "
        "the narrow phase unless its bounding boxes are surely apart on some axis. Two static "
        "bodies are never paired: neither moves.",
        [f"{_PKG}.broad.apart", f"{_PKG}.broad.pairs", f"{_PKG}.outline.bounds"],
        [
            f"{_TESTS}test_boxes_with_a_gap_along_a_faces_normal_are_apart_and_the_broad_phase_says_so"
        ],
    ),
    Assumption(
        "A7.3",
        "The separating axis test",
        "Two convex outlines are apart exactly when a line separates them: for two polygons a "
        "line along one of their faces' normals, for two discs the line of centres, for a disc "
        "and a polygon a face's normal or the line from a corner to the centre. Whether they "
        "touch is decided on the values the step reached, as an event is noticed; where the "
        "ranges leave it undecided, the manifold states the undecided result in words.",
        [
            f"{_PKG}.narrow.contact",
            f"{_PKG}.narrow.separations",
            f"{_PKG}.narrow._discs",
            f"{_PKG}.narrow._polygon_disc",
            f"{_PKG}.narrow._polygons",
            f"{_PKG}.narrow._apart",
        ],  # fmt: skip
        [
            f"{_TESTS}test_two_discs_touch_along_the_line_between_their_centres",
            f"{_TESTS}test_a_disc_touches_a_boxs_face_or_off_its_end_its_corner",
            f"{_TESTS}test_boxes_with_a_gap_along_a_faces_normal_are_apart_and_the_broad_phase_says_so",
        ],
    ),
    Assumption(
        "A7.4",
        "A contact manifold: a normal, a depth and up to two points",
        "Two outlines that touch give a unit normal from the first body toward the second, along "
        "the reference face's normal (the face of least penetration), the line of centres or the "
        "line from a corner to a disc's centre; and one or two points, the incident face's corners "
        "clipped to the strip between the reference face's side lines, those beneath the face "
        "kept, each with its depth and placed halfway between the two surfaces, and the "
        "features that made it: the reference face, the incident face and the corner kept or "
        "the side that cut it, the same for the same point a step later. Faces that tie "
        "within the ranges, unless they lie flat against each other, are flagged.",
        [
            f"{_PKG}.narrow.Manifold",
            f"{_PKG}.narrow.ContactPoint",
            f"{_PKG}.narrow._polygons",
            f"{_PKG}.narrow._clipped",
        ],  # fmt: skip
        [
            f"{_TESTS}test_a_box_lying_flat_in_a_floor_touches_it_at_its_two_bottom_corners",
            f"{_TESTS}test_a_resting_boxs_two_points_carry_the_same_features_a_step_later",
        ],
    ),
    Assumption(
        "A7.5",
        "The impulse at a point changes linear and angular velocity",
        "At a contact point p, with r = p - x each body's offset, the closing speed is u = n . "
        "v_b + (r_b x n) omega_b - n . v_a - (r_a x n) omega_a. An impulse j n on b and -j n on "
        "a at p changes each body's velocity by +-j n / m and its spin by +-j (r x n) / I, and so "
        "the closing speed by j K, K = 1/m_a + 1/m_b + (r_a x n)^2 / I_a + (r_b x n)^2 / I_b: "
        "j = -(1 + e) u / K turns u into -e u. The impulses on the two bodies are equal and "
        "opposite and act at one point, so the momentum and the angular momentum of the pair are "
        "kept. A universe may bend the pushes' line (A0.43): the push on a acts on a line moved "
        "sideways by s and the push on b by -s, lever arms r x n + s and r x n - s, with s within "
        "0.1 m; momentum is kept, energy at e = 1, and the couple 2 s j changes the angular "
        "momentum. Tier 8's solver keeps one line, and refuses the bend.",
        [
            f"{_PKG}.impulse.impulse",
            f"{_PKG}.impulse.inverse_effective_mass",
            f"{_PKG}.impulse.lever_arm",
            f"{_PKG}.impulse.checked_line",
            f"{_PKG}.solver.closing_speed",
            f"{_PKG}.solver.apply_impulse",
        ],  # fmt: skip
        [
            f"{_TESTS}test_one_impulse_turns_the_closing_speed_into_minus_e_times_it",
            f"{_TESTS}test_a_box_falling_on_its_corner_starts_to_turn_and_one_falling_flat_does_not",
            f"{_TESTS}test_two_discs_meeting_off_centre_keep_momentum_angular_momentum_and_energy",
        ],
    ),
    Assumption(
        "A7.6",
        "Restitution, and a contact only pushes",
        "The coefficient of restitution e is a plain number surely within 0 (the points stay "
        "together) and 1 (elastic): a parameter of the check, which a universe may bend to a "
        "range whose lowest is at least -1, so that 1 + e is never below zero and the impulse "
        "never pulls. At a point approaching before the solve, u < 0, the closing "
        "speed after is -e u; a point separating gets no impulse; and a point's total impulse is "
        "never below zero. Whether a point closes is decided on the values the step reached, and "
        "flagged where the ranges leave it open. Re-opened (A7.23): e may be a law of the normal "
        "impact speed in place of the number, whose values lie in 0 to 1.",
        [
            f"{_PKG}.impulse.checked_range",
            f"{_PKG}.impulse.checked_restitution",
            f"{_PKG}.impulse.impulse",
            f"{_PKG}.impulse.push",
            f"{_PKG}.solver._points",
            f"{_PKG}.solver._passes",
            f"{_PKG}.solver._closing_undecided",
        ],  # fmt: skip
        [f"{_TESTS}test_one_impulse_turns_the_closing_speed_into_minus_e_times_it"],
    ),
    Assumption(
        "A7.7",
        "Sequential impulses, a fixed number of passes",
        "The points of every contact in an island of bodies touching are solved one after "
        "another, each brought to its target closing speed by the change of its total impulse, "
        "the total kept at zero or above, for ten passes a step (box2d-lite's count), with no "
        "memory from the step before. What each point's closing speed still lacks of its target "
        "is its residual, measured.",
        [
            f"{_PKG}.solver.resolve",
            f"{_PKG}.solver._solve_island",
            f"{_PKG}.solver._passes",
            f"{_PKG}.declared.unfinished",
        ],  # fmt: skip
        [f"{_TESTS}test_a_box_falling_on_its_corner_starts_to_turn_and_one_falling_flat_does_not"],
    ),
    Assumption(
        "A7.8",
        "A static body never moves",
        "A static body has a shape with an outline, a place and an angle; its velocity and "
        "acceleration are exactly zero for good, and its inverse mass and inverse moment of "
        "inertia are zero, so no impulse moves it and it joins no island.",
        [
            f"{_PKG}.static.StaticBody",
            f"{_PKG}.static._still",
            f"{_PKG}.impulse.inverse_mass",
            f"{_PKG}.impulse.inverse_inertia",
            f"{_PKG}.solver.islands",
        ],  # fmt: skip
        [f"{_TESTS}test_one_impulse_turns_the_closing_speed_into_minus_e_times_it"],
    ),
    Assumption(
        "A7.9",
        "The ranges a contact carries",
        "The solve runs on the bodies' nominal velocities and the contact's nominal geometry, "
        "every rounding counted, and then declares the ranges the velocities had before it, "
        "carried through it: for a single point by the solve's own map, S = I - (1 + e) d c^T on "
        "either side of the clamp, its entries worked over every geometry the step allows, a "
        "proven bound; for several points by the derivative of the solve along its run, an "
        "estimate.",
        [
            f"{_PKG}.declared.dofs",
            f"{_PKG}.declared.proven",
            f"{_PKG}.declared.estimated",
            f"{_PKG}.declared.derivative",
            f"{_PKG}.declared.unfinished",
            f"{_PKG}.solver.Resolution.apply",
        ],  # fmt: skip
        [
            f"{_TESTS}test_two_discs_meeting_off_centre_keep_momentum_angular_momentum_and_energy",
            f"{_TESTS}test_the_ranges_after_a_bounce_hold_the_bounce_made_at_the_moment_of_first"
            "_touch",
        ],
    ),
    Assumption(
        "A7.10",
        "The contact lag is declared",
        "A contact is found at the end of a step and began up to a step earlier. Each velocity "
        "after is widened by the impulse's change over the states the step passes through (each "
        "velocity changed by |a| dt and each spin by |alpha| dt, the normal turned and each "
        "offset moved as far as a step allows), and each place and angle by the size the change "
        "of velocity can reach times the step. Proven for a single point whose pair was surely "
        "apart at the end of the step before and whose touching, closing and faces the ranges "
        "decide; otherwise estimated: the lag carried through the solve's derivative along its "
        "run, as the ranges before are, with each point's spread over the geometries the step "
        "allows and its residual added.",
        [
            f"{_PKG}.declared.drift",
            f"{_PKG}.declared.geometry",
            f"{_PKG}.declared.line_length",
            f"{_PKG}.declared.proven",
            f"{_PKG}.declared.estimated",
            f"{_PKG}.solver._record_velocities",
        ],  # fmt: skip
        [
            f"{_TESTS}test_the_ranges_after_a_bounce_hold_the_bounce_made_at_the_moment_of_first"
            "_touch",
            f"{_TESTS}test_one_impulse_turns_the_closing_speed_into_minus_e_times_it",
        ],
    ),
    Assumption(
        "A7.11",
        "The penetration is left as it is",
        "An impulse changes velocities alone: a body found overlapping another is not moved out "
        "of it, which would move it by no law of motion. Its place is widened by the lag and kept.",
        [f"{_PKG}.solver.Resolution.apply"],
        [f"{_TESTS}test_one_impulse_turns_the_closing_speed_into_minus_e_times_it"],
    ),
    Assumption(
        "A7.23",
        "A restitution that falls with the normal impact speed",
        "The coefficient of restitution depends on the normal impact speed v alone: e(v) = "
        "min(1, (v / v_c)^(-p)), v_c = u C^(1/p), read at each contact point from its own closing "
        "speed before the solve (v = -u0), and not on the temperature, the size, the mass or the "
        "history of the surfaces. Its range follows from the speed's range by monotony: the least "
        "e at the greatest speed and the greatest at the least, over the corners of the constants' "
        "box. Below the speeds the law is stated for, e lies between the law at the lowest and 1; "
        "above the highest, between 0 and the law at the highest. A law's values lie in 0 to 1 (A7.6).",
        [
            f"{_PKG}.restitution.SpeedLaw",
            f"{_PKG}.restitution.SpeedLaw.restitution",
            f"{_PKG}.restitution.restitution_at",
            f"{_PKG}.impulse.checked_restitution",
            f"{_PKG}.solver._points",
        ],  # fmt: skip
        [
            "tests/test_tier7_restitution_law.py::test_the_range_of_e_follows_the_end_points_of_the_speed_range",
            "tests/test_tier7_restitution_law.py::test_a_law_is_within_a_restitution_range_only_if_the_range_holds_zero_to_one",
            "tests/test_tier7_ice_presets.py::test_each_impact_of_the_sphere_reads_the_law_at_its_own_normal_speed",
        ],  # fmt: skip
    ),
)

TIER = 7  # the tier that first makes these assumptions (item 111: discovered by simulation/registry.py)
LAYER = "engine"
