"""Tier 11c: the field holds energy and momentum, and Poynting's theorem is kept on the grid,
exactly up to a proven bound from its rounding (A11.44)."""

import math

import pytest

from engine.tier0_kinematics_scalar.quantity import Quantity
from engine.tier11c_fields_that_move import units
from engine.tier11c_fields_that_move.field_momentum import (
    EnergyAccount,
    energy_density,
    momentum_density,
    poynting_vector,
)
from engine.tier11c_fields_that_move.yee import YeeGrid
from simulation import readings
from simulation.presets import find_preset
from simulation.scene import Scene


def _antenna(grid, account, at, component, steps):
    omega = 2.0 * math.pi * 3e9
    for _ in range(steps):
        t = grid.time + 0.5 * grid.dt
        account.step(grid.current_kicks(component, at, math.sin(omega * t)))
    return account.reading()


def test_a_plane_waves_energy_flows_at_c_and_its_momentum_is_its_flux_over_c_squared():
    volt, tesla = units.VOLT_PER_METRE, units.TESLA
    E = (Quantity(1.0, volt), Quantity(0.0, volt), Quantity(0.0, volt))  # 1 V/m along x
    B = (Quantity(0.0, tesla), Quantity(1.0, volt) / units.C, Quantity(0.0, tesla))  # E / c
    u = energy_density(E, B)
    S = poynting_vector(E, B)
    g = momentum_density(E, B)
    assert math.isclose(u.value, units.EPSILON0.value, rel_tol=1e-12)  # eps0 E^2
    assert math.isclose(S[2].value, units.C.value * u.value, rel_tol=1e-9)  # S = c u
    assert math.isclose(g[2].value * units.C.value**2, S[2].value, rel_tol=1e-9)
    assert S[0].value == S[1].value == 0.0


def test_an_antenna_between_walls_gives_the_field_exactly_the_work_its_driver_does():
    for cells, polarization, component, at in (
        ((60, 60), "across", 2, (0.3, 0.3)),
        ((60, 60), "in plane", 0, (0.3, 0.3)),
        ((400,), "in plane", 1, (1.0,)),
    ):
        grid = YeeGrid(cells, 0.01, 0.5, boundary="conducting", polarization=polarization)
        found = _antenna(grid, EnergyAccount(grid), at, component, 200)
        assert found["holds"] and found["bound"] < 1e-12
        assert found["energy"].value > 0.0
        assert math.isclose(found["energy"].value, -found["work_on_currents"].value, rel_tol=1e-9)


def test_on_a_line_at_the_magic_step_the_account_holds_too():
    grid = YeeGrid((400,), 0.01, 1.0, boundary="periodic")
    found = _antenna(grid, EnergyAccount(grid), (1.0,), 1, 200)
    assert found["holds"] and abs(found["residual"]) <= found["bound"]


def test_an_absorbing_edge_drinks_what_the_antenna_radiates():
    grid = YeeGrid((60, 60), 0.01, 0.5, boundary="absorbing", polarization="across", layer=8)
    found = _antenna(grid, EnergyAccount(grid), (0.3, 0.3), 2, 400)
    assert found["holds"]
    assert found["absorbed"].lower > 0.0  # surely radiated out of the region
    total = found["energy"].value + found["absorbed"].value
    assert math.isclose(total, -found["work_on_currents"].value, rel_tol=1e-9)


def test_a_current_left_out_of_the_account_breaks_it():
    grid = YeeGrid((60, 60), 0.01, 0.5, boundary="conducting", polarization="across")
    account = EnergyAccount(grid)
    _antenna(grid, account, (0.3, 0.3), 2, 50)
    grid.step(grid.current_kicks(2, (0.3, 0.3), 1.0))  # a kick the account never saw
    assert account.reading()["holds"] is False


def test_with_faradays_law_switched_off_the_theorem_is_not_claimed():
    grid = YeeGrid((60, 60), 0.01, 0.5, boundary="conducting", polarization="across")
    grid.faraday_on = False
    found = _antenna(grid, EnergyAccount(grid), (0.3, 0.3), 2, 20)
    assert found["holds"] is None


def test_the_scenes_antenna_reads_its_account_with_the_energy_drunk_by_the_edge():
    scene = Scene()
    find_preset("RADIO_ANTENNA_RADIATES").build(scene)
    scene.run()
    (grid,) = readings.moving_fields(scene)["grids"]
    account = grid["energy_account"]
    assert account["holds"] and account["absorbed"].lower > 0.0


# --- A closed box: carriers and field, their energies computed apart (A11.88) ---------------


def test_a_line_of_electrons_in_a_closed_square_keeps_its_summed_energy():
    # On a plane the carriers are a line across it, 2e14 electrons per square metre times the
    # 2^-7 m cell per metre of the line, at 1e6 m/s in a square of 16 cells: after 200 steps
    # the carriers hold 93.4% of their energy and the sum's change is within its bound
    from engine.tier11c_fields_that_move.cavity import ChargedSheetInCavity

    n, e, m_e, cell = 2e14, 1.602176634e-19, 9.1093837015e-31, 2.0**-7
    grid = YeeGrid((16, 16), cell, 0.5, boundary="conducting", polarization="across")
    box = ChargedSheetInCavity(grid, (5, 7), 2, -n * e * cell, n * m_e * cell, 1e6)
    for _ in range(200):
        box.step()
    found = box.reading()
    assert 0.933 < found["carriers"].value / found["carriers_at_start"].value < 0.935
    assert found["holds"] and found["bound"] < 1e-15


def test_a_box_needs_walls_carriers_moving_along_their_sheet_and_a_live_node():
    from engine.tier11c_fields_that_move.cavity import ChargedSheetInCavity

    walls = YeeGrid((20,), 0.01, 0.5, boundary="conducting", polarization="in plane")
    open_line = YeeGrid((20,), 0.01, 0.5, boundary="periodic", polarization="in plane")
    with pytest.raises(ValueError, match="conducting walls"):
        ChargedSheetInCavity(open_line, (5,), 1, -1e-5, 1e-16, 1e6)
    with pytest.raises(ValueError, match="A11.88"):
        ChargedSheetInCavity(walls, (5,), 0, -1e-5, 1e-16, 1e6)  # across the sheet: it moves
    with pytest.raises(ValueError, match="A11.41"):
        ChargedSheetInCavity(walls, (0,), 1, -1e-5, 1e-16, 1e6)  # on the wall, E along it is 0
    with pytest.raises(ValueError, match="mass"):
        ChargedSheetInCavity(walls, (5,), 1, -1e-5, 0.0, 1e6)


def test_the_boxs_exact_ratios_agree_with_pythons_fractions():
    from fractions import Fraction

    from engine.tier11c_fields_that_move.exact import Exact

    a, b = Exact.of(0.1), Exact.of(-3.75)
    fa, fb = Fraction(0.1), Fraction(-3.75)
    for x, y in ((a + b, fa + fb), (a - b, fa - fb), (a * b, fa * fb), (a / b, fa / fb),
                 (a**3, fa**3), (abs(b), abs(fb)), (2 * a - 1, 2 * fa - 1)):  # fmt: skip
        assert (x.num, x.den) == (y.numerator, y.denominator)
        assert float(x) == float(y)
    assert b < a and a <= 0.1 and a == 0.1 and Exact(1, 3) != 0.3333333333333333
    with pytest.raises(TypeError):
        Exact.of(float("inf"))
