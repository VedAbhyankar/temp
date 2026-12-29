"""Tier 11c re-opened: the absorbing layer's reflection, measured (A11.41). A pulse sent at
the layer; the energy that comes back into the interior, against a reference run with vacuum
in place of the layer."""

import math

import pytest

from mathematics.core.quantity import METRE, decimal
from physics.electromagnetism.fields_that_move.layer_reflection import (
    TARGET,
    measure_reflection,
    within_target,
)
from physics.electromagnetism.fields_that_move.units import VOLT_PER_METRE
from physics.electromagnetism.fields_that_move.yee import YeeGrid
from simulation.observables import readings
from simulation.scene import Scene


def test_an_electric_loss_alone_returns_a_third_of_a_short_pulse():
    # The layer as it was: E damped, c B not; its impedance is not free space's and a
    # conductor reflects the slow part of a pulse whole
    found = measure_reflection(1, 0.5, 12, 0.5, 4.0, matched=False, check=True)
    low, high = found["returned"]
    assert 0.353 < low <= high < 0.354  # the plain sum of squares reads 35.20%
    assert found["at_once"] == pytest.approx(low, rel=1e-6)  # on a line it all comes back at once
    assert not within_target(found)  # A11.41: shown failing


def test_the_matched_layer_returns_almost_nothing_on_a_line():
    found = measure_reflection(1, 0.5, 12, 0.5, 4.0, check=True)
    low, high = found["returned"]
    assert 0.0 < low <= high < 1e-9
    assert within_target(found) and TARGET == 0.01


def test_the_faces_flux_is_the_interiors_change_of_energy_step_by_step():
    found = measure_reflection(2, 0.5, 8, 0.5, 2.0, polarization="across", check=True)
    assert found["worst_gap"] < 1e-15  # the discrete energy's account across the faces
    assert found["at_once"] <= found["returned"][1]


def test_on_a_plane_the_matched_layer_returns_below_one_percent():
    # Each wave enters the layer at its own angle; the isotropic matched layer reflects the
    # oblique ones a little
    found = measure_reflection(2, 0.5, 12, 0.5, 3.0, polarization="across")
    low, high = found["returned"]
    assert 0.003 < low <= high < 0.004 and within_target(found)


def test_the_matched_layer_never_raises_the_discrete_energy():
    # A11.39: with electric and magnetic loss the staggered energy can only fall
    grid = YeeGrid((40, 40), 1.0, 0.5, boundary="absorbing", layer=8, polarization="across")
    grid.paint("E", 2, lambda p: math.exp(-((p[0] - 20) ** 2 + (p[1] - 20) ** 2) / 8.0))
    grid.start_at_rest()
    energies = []
    for _ in range(120):
        grid.step()
        energies.append(grid.staggered_energy_sum())
    slack = 1e-12 * energies[0]
    assert all(b <= a + slack for a, b in zip(energies, energies[1:]))
    assert energies[-1] < 1e-3 * energies[0]


def test_a_negative_loss_is_refused():
    with pytest.raises(ValueError, match="A11.41"):
        YeeGrid((40,), 1.0, 0.5, boundary="absorbing", loss=-0.1)


def test_the_scene_reads_its_layers_reflection_with_a_pulse_of_its_own_width():
    scene = Scene()
    scene.add_field_grid("line", cells=(80,), cell=decimal("0.01", METRE), boundary="absorbing")
    scene.paint_field("line", "E", 1, (0.4,), 0.03, decimal("1", VOLT_PER_METRE))
    scene.release_field("line")
    (row,) = readings.layer_reflection(scene)
    assert row["width"] == pytest.approx(3.0) and row["holds"] and row["returned"][1] < 1e-8
    scene.add_field_grid("bare", cells=(80,), cell=decimal("0.01", METRE), boundary="absorbing",
                         matched_layer=False)  # fmt: skip
    rows = {row["grid"]: row for row in readings.layer_reflection(scene)}
    assert rows["bare"]["holds"] is False  # the unmatched layer, shown failing (A11.41)


def test_poyntings_account_closes_with_the_energy_the_layer_counts_it_drank():
    # A11.44, A11.41: W - W0 + work + drunk = 0, both sides held within the proven bound
    from physics.electromagnetism.fields_that_move.field_momentum import EnergyAccount

    for matched in (True, False):
        grid = YeeGrid((40, 40), 0.01, 0.5, boundary="absorbing", layer=8,
                       polarization="across", matched=matched)  # fmt: skip
        account = EnergyAccount(grid)
        for n in range(200):
            account.step(grid.current_kicks(2, (0.2, 0.2), math.sin(0.3 * n)))
        found = account.reading()
        assert found["holds"] and abs(found["residual"]) <= found["bound"]
        assert found["absorbed"].value > 1e6 * found["bound"] > 0.0
        assert found["absorbed"].value == pytest.approx(
            -found["work_on_currents"].value - found["energy"].value, rel=1e-9
        )
