"""Tier 13b: events, the interval and the Lorentz transformation.

A flash from the origin reaches x = c t at time t. Its separation's Euclidean length is
√2 c t in one frame and another number in a frame at 0.6 c, while the Minkowski interval
-(c Δt)^2 + |Δx|^2 agrees with zero in both (A13.2). Michelson and Morley's arms, carried
by Galileo's rule through an ether at 10^-4 c, differ in round trip by 2 L (γ^2 - γ)/c, and
turning the apparatus through a right angle moves 2 × 10^7 wavelengths of yellow light by
4 D (γ^2 - γ) = 0.40 fringe; carried by Lorentz's boost, light runs at c along and across
the arms alike, and the fringes stay put, as they did in 1887 (under 0.02).
"""

import pytest

from engine.tier0_kinematics_scalar.quantity import (
    DIMENSIONLESS,
    METRE,
    METRE_PER_SECOND,
    SECOND,
    agrees,
    decimal,
    sqrt,
)
from engine.tier1_vectors.vector import Vector2, Vector3
from engine.tier13b_relativity import lorentz
from engine.tier13b_relativity.spacetime import (
    C,
    FourVector,
    event,
    interval,
    minkowski,
    separation_kind,
    time_of,
)
from simulation import data
from simulation.datasets import find

ZERO = 0.0 * METRE
STILL = 0.0 * METRE_PER_SECOND


def share(text):
    return decimal(text, DIMENSIONLESS)


def along(fraction):
    """A velocity along x of `fraction` of c."""
    return Vector2(share(fraction) * C, STILL)


def test_a_flashs_interval_is_zero_in_two_frames_where_its_euclidean_length_differs():
    t = decimal("1", SECOND)
    start, arrival = event(0.0 * SECOND, Vector2(ZERO, ZERO)), event(t, Vector2(C * t, ZERO))
    boost = lorentz.Boost(along("0.6"))
    moved = boost.event(arrival) - boost.event(start)
    for s2 in (interval(start, arrival), minkowski(moved, moved)):
        assert agrees(s2, 0.0 * METRE * METRE)
    lab = sqrt(2.0 * (C * t) * (C * t))
    seen = FourVector(*moved.components)
    euclid_lab = Vector2(*(arrival - start).components[:2]).magnitude()  # (ct, x) as if space
    euclid_moved = Vector2(*seen.components[:2]).magnitude()
    assert agrees(euclid_lab, lab) and euclid_moved.upper < 0.6 * lab.lower  # frames disagree
    with pytest.raises(TypeError, match="A13.2"):
        arrival.magnitude()
    with pytest.raises(TypeError, match="A13.2"):
        arrival.dot(start)
    with pytest.raises(TypeError, match="kind"):
        arrival + Vector3(ZERO, ZERO, ZERO)  # A1.1: spacetime and space never add
    assert separation_kind(start, arrival) == "undecided"  # A13.3: zero within its range
    assert separation_kind(start, arrival, lightlike=True) == "lightlike"


def test_the_order_of_a_timelike_pair_is_kept_and_a_spacelike_pairs_reverses():
    # A signal at 2 c across one light-second, seen from a frame at 0.8 c, arrives 0.5 s
    # before it leaves: Δt' = γ (Δt - v Δx/c^2) = (5/3)(0.5 s - 0.8 s).
    second = decimal("1", SECOND)
    sent = event(0.0 * SECOND, Vector2(ZERO, ZERO))
    received = event(decimal("0.5", SECOND), Vector2(C * second, ZERO))
    assert separation_kind(sent, received) == "spacelike"
    boost = lorentz.Boost(along("0.8"))
    gap = time_of(boost.event(received) - boost.event(sent))
    assert agrees(gap, decimal("-0.5", SECOND))
    ball = event(decimal("2", SECOND), Vector2(C * second, ZERO))  # a thrown ball's arrival
    assert separation_kind(sent, ball) == "timelike"
    for fraction in ("-0.99", "-0.5", "0.5", "0.8", "0.99"):
        b = lorentz.Boost(along(fraction))
        assert time_of(b.event(ball) - b.event(sent)).lower > 0.0


def test_simultaneous_on_a_train_is_three_quarters_of_a_microsecond_apart_on_the_ground():
    # A 300 m train at 0.6 c: its ends lit at one moment of the train are γ v Δx/c^2 =
    # 0.750519 μs apart on the ground.
    train = lorentz.Boost(along("0.6"))
    rear = event(0.0 * SECOND, Vector2(ZERO, ZERO))
    front = event(0.0 * SECOND, Vector2(decimal("300", METRE), ZERO))
    ground = train.inverse()
    gap = time_of(ground.event(front) - ground.event(rear))
    assert abs(gap.value - 7.50519e-7) < 1e-12 and agrees(gap, 225.0 * METRE / C)
    assert agrees(train.gamma, share("1.25"))


def _round_trip(light_speed_out, light_speed_back, arm):
    return arm / light_speed_out + arm / light_speed_back


def test_michelson_and_morleys_arms_keep_their_fringes_under_lorentz_and_move_under_galileo():
    v = share("1e-4") * C  # the Earth's orbital speed over c, as Michelson and Morley took it
    arm = decimal("11", METRE)
    wavelengths = decimal("2e7", DIMENSIONLESS)  # D: the arm in wavelengths of yellow light
    wavelength = arm / wavelengths
    # Galileo: light at c in the ether, so at c - v, c + v along and √(c^2 - v^2) across.
    along_trip = _round_trip(C - v, C + v, arm)
    across_trip = 2.0 * arm / sqrt(C * C - v * v)
    galileo = 2.0 * C * (along_trip - across_trip) / wavelength  # turned through 90°
    assert abs(galileo.value - 0.4) < 1e-6
    # Lorentz: light's 4-vector (1, n) in the ether, boosted to the apparatus's frame,
    # runs at c|k'|/k'0 along every direction the apparatus sees.
    apparatus = lorentz.Boost(Vector2(v, STILL))
    b = share("1e-4")
    directions = [
        Vector2(share("1"), share("0")),
        Vector2(share("-1"), share("0")),
        Vector2(b, sqrt(1.0 - b * b)),  # aberrated so that it runs across in the apparatus
        Vector2(b, -sqrt(1.0 - b * b)),
    ]
    speeds = []
    for n in directions:
        k = apparatus.four_vector(FourVector.of(1.0 * METRE, METRE * n))
        speeds.append(C * k.space_part.magnitude() / k.time_part)
    lorentz_shift = (
        2.0
        * C
        * (_round_trip(speeds[0], speeds[1], arm) - _round_trip(speeds[2], speeds[3], arm))
        / wavelength
    )
    assert all(agrees(s, C) for s in speeds)
    assert agrees(lorentz_shift, 0.0 * DIMENSIONLESS)
    limit = find("RELATIVITY")["fringe shift on turning through a right angle"]
    assert data.compare("Galileo", galileo, limit).verdict == "excluded"
    assert data.compare("Lorentz", lorentz_shift, limit).verdict == "allowed"


def test_velocities_compose_below_c_and_a_speed_reaching_c_is_refused():
    w = lorentz.add_velocities(along("0.5"), along("0.5"))
    assert agrees(w[0] / C, share("0.8"))
    u, half = lorentz.proper_velocity(along("0")), lorentz.proper_velocity(along("0.5"))
    for _ in range(10):  # ten boosts of 0.5 c, each from the last frame
        u = lorentz.add_proper_velocities(u, half)
    v = lorentz.velocity(u)
    assert abs((v[0] / C).value - 0.999966130397968) < 1e-12 and (v[0] / C).upper < 1.0
    assert (v[0] / C).radius < 1e-12  # composed in proper velocities, the range stays narrow
    seen = lorentz.relative_velocity(along("0.8"), along("-0.5"))
    assert agrees(seen[0] / C, share("1.3") / share("1.4"))  # (0.8 + 0.5)/(1 + 0.4)
    phi = lorentz.rapidity(along("0.5"))
    assert agrees(lorentz.speed_of_rapidity(10.0 * phi) / C, v[0] / C)
    with pytest.raises(lorentz.FasterThanLightError):
        lorentz.Boost(along("1"))  # A13.4
    with pytest.raises(lorentz.FasterThanLightError):
        lorentz.proper_velocity(Vector2(C, C))  # √2 c


def test_the_doppler_factor_of_a_twin_at_four_fifths_of_c_is_three_and_a_third():
    receding = lorentz.doppler(share("0.8"), share("-1"))
    approaching = lorentz.doppler(share("0.8"), share("1"))
    assert agrees(approaching, share("3")) and agrees(receding * 3.0, share("1"))
    across = lorentz.doppler(share("0.6"), share("0"))  # Ives and Stilwell's slow clock
    assert agrees(across, share("0.8"))
