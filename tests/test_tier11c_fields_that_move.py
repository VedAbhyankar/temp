"""Tier 11c: Maxwell's equations on a Yee grid of one, two and three axes. The trigger: a
sheet of current switched on at t = 0 cannot push a sheet 1 m away before light could
cross the metre, 1 m / c = 3.33564 ns."""

import math
from fractions import Fraction

import pytest

from mathematics.core.quantity import Quantity, agrees
from physics.electromagnetism.fields_that_move import units
from physics.electromagnetism.fields_that_move.yee import CourantError, YeeGrid, courant_limit

CELL = 1.0 / 128.0  # m: a power of two, so that 1 m is 128 cells exactly


def sheet_grid():
    """A line of 1024 cells at S = 1, its origin set so that x = 0 lies half-way between
    two nodes: the sheet's current is shared equally by them."""
    return YeeGrid((1024,), CELL, 1.0, origin=(-512.5 * CELL,))


def test_a_sheet_one_metre_away_feels_nothing_before_light_could_reach_it():
    grid = sheet_grid()
    K = 1.0  # A/m, along y, switched on at t = 0
    far = 1.0  # m: the second sheet
    seen = []
    for _ in range(140):
        grid.step(grid.current_kicks(1, (0.0,), K))
        seen.append((grid.steps, grid.at("E", 1, (far,))))
    light = 1.0 / units.C.value  # 3.33564 ns
    assert grid.dt * 128 == pytest.approx(light, rel=1e-15)
    # Nothing before light crosses the metre, at step 127 = 3.30958 ns; half at the light's
    # arrival at the nearer node, 127.5 cells away; the whole field after
    sheet_field = -units.MU0 * units.C * Quantity(K, units.AMPERE / units.METRE) / 2.0
    for steps, value in seen:
        if steps * grid.dt < light * (1.0 - 1e-12):
            assert value == 0.0

    def read(value):
        return Quantity(value, units.VOLT_PER_METRE, grid.radius(value))

    assert agrees(read(seen[127][1]), 0.5 * sheet_field)
    assert agrees(read(seen[139][1]), sheet_field)
    # Every node the light has reached holds the formula -K(t - r/c) / (2 eps0 c) to rounding
    for index in range(1024):
        r = abs(grid.place("E", 1, (index, 0, 0))[0])
        value = read(grid.E[1][index])
        expected = sheet_field if 140 - r / CELL > 0 else 0.0 * sheet_field
        assert agrees(value, expected), index
    assert grid.rounding.radius() < 1e-8 * abs(sheet_field.value)


def test_the_two_laws_alternate_half_a_step_apart():
    grid = YeeGrid((16,), 0.01, 0.5)
    grid.half_step("faraday")
    with pytest.raises(ValueError, match="A11.35"):
        grid.half_step("faraday")
    grid.half_step("ampere")
    assert grid.steps == 1 and grid.time == pytest.approx(0.5 * 0.01 / units.C.value)


def test_a_step_past_the_courant_limit_is_refused_on_one_two_and_three_axes():
    YeeGrid((8,), 0.01, 1.0)
    YeeGrid((8, 8), 0.01, 0.7071)
    YeeGrid((4, 4, 4), 0.01, 0.577)
    for cells, courant in (((8,), 1.0000001), ((8, 8), 0.70711), ((4, 4, 4), 0.5774)):
        with pytest.raises(CourantError, match="A11.36"):
            YeeGrid(cells, 0.01, courant)
    with pytest.raises(CourantError, match="A11.36"):
        YeeGrid((8, 8), 0.01, 1.0 / math.sqrt(2.0) + 1e-16)


LARGEST = {2: 0.7071067811865475, 3: 0.5773502691896257}  # the largest floats S with S^2 d <= 1


def test_the_largest_float_under_the_courant_limit_is_accepted_on_a_plane_and_in_space():
    """The float nearest 1/sqrt(2) lies below the limit and the float nearest 1/sqrt(3) above
    it; each grid takes the largest float at or below, and its rounding bound stays finite and
    proven: kappa at least (1 + S sqrt d)/sqrt(1 - S^2 d), checked in exact rationals (A11.36,
    A11.39)."""
    for axes, largest in LARGEST.items():
        S = Fraction(largest)
        assert S * S * axes < 1 < Fraction(math.nextafter(largest, 2.0)) ** 2 * axes
        for courant in (largest, math.nextafter(largest, 0.0)):
            grid = YeeGrid((4,) * axes, 0.01, courant)
            assert grid.courant == courant and not grid.rounding.at_limit
            S, kappa = Fraction(courant), Fraction(grid.rounding.kappa)
            gap = 1 - S * S * axes  # exact, positive
            excess = kappa * kappa * gap - 1 - S * S * axes  # kappa^2 g - (1 + r^2) >= 2 r
            assert excess >= 0 and excess * excess >= 4 * S * S * axes
            grid.paint("E", 0, lambda place: 1.0 if place[1] < 0.02 else 0.0)
            for _ in range(10):
                grid.step()
            assert 0.0 < grid.radius() < 1e-2  # kappa near 1e8 here: proven, and wide
    assert YeeGrid((10, 10), 0.01, 0.7071067811865475).courant == 0.7071067811865475


def test_courant_limit_returns_the_float_the_grid_accepts_at_its_edge():
    """courant_limit(d) and the grid's check agree on one, two and three axes: the float it
    returns is accepted, the next float up refused. In space the float nearest 1/sqrt(3),
    0.5773502691896258, lies above the limit in exact rationals, so courant_limit(3) is the
    float below it (A11.36)."""
    assert Fraction(1.0 / math.sqrt(3.0)) ** 2 * 3 > 1  # the nearest float is past the limit
    for axes in (1, 2, 3):
        limit = courant_limit(axes)
        assert limit == {1: 1.0, **LARGEST}[axes]
        assert YeeGrid((4,) * axes, 0.01, limit).courant == limit
        with pytest.raises(CourantError, match="A11.36"):
            YeeGrid((4,) * axes, 0.01, math.nextafter(limit, 2.0))


def test_one_ulp_past_the_courant_limit_is_refused_on_a_plane_and_in_space():
    for axes, largest in LARGEST.items():
        with pytest.raises(CourantError, match=r"past 1/sqrt\(%d\).*\(A11.36\)" % axes):
            YeeGrid((4,) * axes, 0.01, math.nextafter(largest, 2.0))
    with pytest.raises(CourantError, match="A11.36"):
        YeeGrid((4, 4, 4), 0.01, 1.0 / math.sqrt(3.0))  # the nearest float lies above


def test_a_courant_number_with_a_range_is_accepted_only_when_wholly_under_the_limit():
    """S = c dt / ds as a Quantity: a range at or below the limit is accepted and the grid
    steps with its value; one wholly above is refused; one that straddles the limit is
    refused, since the true S may be past it (A11.36)."""
    for axes, largest in LARGEST.items():
        under = Quantity(largest - 4e-16, radius=2e-16)
        assert YeeGrid((4,) * axes, 0.01, under).courant == under.value
        with pytest.raises(CourantError, match=r"past 1/sqrt.*\(A11.36\)"):
            YeeGrid((4,) * axes, 0.01, Quantity(largest + 4e-16, radius=2e-16))
        with pytest.raises(CourantError, match=r"across 1/sqrt.*refused.*\(A11.36\)"):
            YeeGrid((4,) * axes, 0.01, Quantity(largest, radius=1e-15))
    with pytest.raises(CourantError, match="surely above 0"):
        YeeGrid((4, 4), 0.01, Quantity(1e-17, radius=1e-16))


def exact_line(cells, courant, painted_E, painted_B, steps):
    """The line's scheme in exact rational arithmetic: E_y at nodes, c B_z at half nodes."""
    S = Fraction(courant)
    E = [Fraction(x) for x in painted_E]
    B = [Fraction(x) for x in painted_B]
    for _ in range(steps):
        B = [B[i] - S * (E[(i + 1) % cells] - E[i]) for i in range(cells)]
        E = [E[i] - S * (B[i] - B[i - 1]) for i in range(cells)]
    return E, B


@pytest.mark.parametrize("courant", [0.5, 0.9, 1.0])
def test_the_rounding_radius_holds_every_value_against_exact_arithmetic(courant):
    cells = 48
    grid = YeeGrid((cells,), 0.01, courant)
    grid.paint("E", 1, lambda x: math.exp(-((x[0] - 0.2) ** 2) / 0.002) / 3.0)
    grid.paint("B", 2, lambda x: math.sin(40.0 * x[0]) / 7.0)
    painted_E, painted_B = grid.E[1][:cells], grid.cB[2][:cells]
    for _ in range(60):
        grid.step()
    E, B = exact_line(cells, courant, painted_E, painted_B, 60)
    radius = grid.rounding.radius()
    worst = max(abs(Fraction(grid.E[1][i]) - E[i]) for i in range(cells))
    worst = max(worst, max(abs(Fraction(grid.cB[2][i]) - B[i]) for i in range(cells)))
    assert worst <= radius
    assert 0 < radius < 1e-9


def swirl_grid(cells, polarization="in plane"):
    """A grid with a bump of c B painted as a swirl: B along z on a plane, along x in space,
    with E's curl ready to follow."""
    grid = YeeGrid(cells, 0.01, 0.5, polarization=polarization)
    middle = tuple(0.01 * n / 2.0 for n in cells)

    def bump(place):
        return math.exp(-sum((p - m) ** 2 for p, m in zip(place, middle)) / 0.0004)

    grid.paint_swirl("E", 2, bump)  # E = curl (bump z): a swirl of E with no divergence
    return grid


@pytest.mark.parametrize("cells", [(32, 32), (12, 12, 12)])
def test_a_painted_swirl_keeps_gauss_law_on_a_plane_and_in_space(cells):
    grid = swirl_grid(cells)
    assert grid.largest() > 0.1
    for _ in range(20):
        grid.step()
    assert max(map(abs, grid.divergence())) <= 4.0 * grid.rounding.radius()
    flat = YeeGrid((8, 8), 0.01, 0.5, polarization="across")
    with pytest.raises(ValueError, match="A11.42"):
        flat.paint_swirl("E", 2, lambda place: 1.0)


@pytest.mark.parametrize("cells", [(32, 32), (12, 12, 12)])
def test_the_discrete_energy_is_kept_on_a_plane_and_in_space(cells):
    grid = swirl_grid(cells)
    grid.half_step("faraday")
    grid.half_step("ampere")
    kept = grid.staggered_energy_sum()
    plain = []
    for _ in range(30):
        grid.step()
        plain.append(grid.plain_energy_sum())
    assert grid.staggered_energy_sum() == pytest.approx(kept, rel=1e-12)
    assert max(plain) - min(plain) > 1e-6 * kept  # the plain sum swings; the staggered stays


def test_a_pulse_between_conducting_walls_comes_back_inverted():
    grid = YeeGrid((200,), 0.01, 1.0, boundary="conducting")
    grid.paint("E", 1, lambda x: math.exp(-((x[0] - 1.0) ** 2) / 0.001))
    grid.start_at_rest()
    start = grid.E[1][100]
    for _ in range(200):  # each half runs 1 m to its wall and 1 m back
        grid.step()
    assert grid.E[1][100] == pytest.approx(-start, abs=1e-9)
    assert grid.E[1][0] == 0.0 and grid.E[1][200] == 0.0  # A11.41: tangential E on the wall
