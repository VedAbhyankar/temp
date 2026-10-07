"""Tier 11c: between moving charges the third law's strong form fails, and the field's
momentum changes at minus the forces' sum, so momentum counting the field's holds (A11.44,
A11.45, A11.53)."""

from engine.tier11c_fields_that_move.field_momentum import interaction_momentum_rate
from engine.tier11c_fields_that_move.retarded import LIGHT
from simulation import readings
from simulation.presets import find_preset
from simulation.scene import Scene


def test_the_fields_interaction_momentum_changes_at_minus_the_forces_sum():
    v = 0.5 * LIGHT
    rate, estimate = interaction_momentum_rate(
        (1e-6, (-1.0, 0.0, 0.0), (v, 0.0, 0.0)), (1e-6, (0.0, 0.0, 0.0), (0.0, v, 0.0))
    )
    assert estimate < 2e-7  # N: the refinement's estimate, a part in 10^4 of the sum
    assert abs(rate[0] - 3.63727e-3) < 3 * estimate + 1e-8
    assert abs(rate[1] - 2.59448e-3) < 3 * estimate + 1e-8
    assert abs(rate[2]) < 1e-12


def _preset_scene():
    scene = Scene()
    find_preset("THIRD_LAW_FAILS_AND_THE_FIELD_PAYS").build(scene)
    return scene


def test_the_preset_reads_the_failure_and_the_field_paying_for_it():
    account = readings.momentum_account(_preset_scene())
    total = account["sum"]
    assert total[0].upper < 0.0 and total[1].upper < 0.0  # surely not zero: the law fails
    assert [round(1e3 * f.value, 4) for f in total[:2]] == [-3.6373, -2.5945]
    assert all((d + s).value == 0.0 for d, s in zip(account["drivers"], total))  # A11.53
    assert account["holds"] is True  # A11.45


def test_an_instantaneous_field_keeps_the_third_law_and_holds_no_momentum():
    scene = _preset_scene()
    scene.set_field_formulation("instantaneous")
    account = readings.momentum_account(scene)
    assert all(f.lower <= 0.0 <= f.upper for f in account["sum"])
    assert account["field_rate"] is None and account["holds"] is None
    assert account["field_rate_proven"] is None and account["estimated"] is None


def test_the_theorems_rate_is_proven_and_the_quadratures_is_labelled_an_estimate():
    # A11.45: the field's rate by the momentum theorem is minus the forces' sum, its range
    # the forces' proven one; the quadrature's lies within it and three times its estimate
    account = readings.momentum_account(_preset_scene())
    proven, total = account["field_rate_proven"], account["sum"]
    assert all((p + f).lower <= 0.0 <= (p + f).upper for p, f in zip(proven, total))
    assert all(p.radius == f.radius for p, f in zip(proven, total))
    assert account["estimated"] is True
    for p, rate in zip(proven, account["field_rate"]):
        assert abs(rate - p.value) <= 3.0 * account["estimate"] + p.radius
