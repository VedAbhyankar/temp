"""Tier 13b: the twins. Home ages 10 years and the traveller 6.0224, the turnaround's 0.1 year
included; the traveller's account of the home clock, by lines of simultaneity, adds up to the
same 10 years; and the yearly signals arrive as the Doppler factor says (A13.1, A13.21)."""

import pytest

from mathematics.core.quantity import DIMENSIONLESS, SECOND, decimal
from simulation import presets
from simulation.observables import readings

YEAR = decimal("31557600", SECOND)
Y = YEAR.value


@pytest.fixture(scope="module")
def twins():
    scene = presets.load(presets.find_preset("TWIN_PARADOX"))
    scene.run()
    home, traveller = (o.id for o in scene.objects())
    return scene, home, traveller


def at(years):
    return decimal(years, DIMENSIONLESS) * YEAR


def test_home_ages_ten_years_and_the_traveller_six_and_its_turnaround(twins):
    scene, home, traveller = twins
    # 2 x 4.95 yr at 0.8 c is 5.94 yr; the turnaround adds 2 (c/α) asinh(4/3) = 0.75 T ln 3
    turn = 0.75 * 0.1 * 1.0986122886681098
    tau = scene.proper_time(traveller)
    assert tau.lower <= (5.94 + turn) * Y <= tau.upper
    assert abs(scene.proper_time(home).value / Y - 10.0) < 1e-12


def test_each_twin_reads_the_other_and_a_moving_clock_is_refused(twins):
    scene, home, traveller = twins
    out = readings.simultaneous_reading(scene, traveller, home, at("4.95"))
    back = readings.simultaneous_reading(scene, traveller, home, at("5.05"))
    end = readings.simultaneous_reading(scene, traveller, home, at("10"))
    assert abs(out.value / Y - 1.782) < 1e-9 and abs(back.value / Y - 8.218) < 1e-9
    legs, jump = out + (end - back), back - out  # 3.564 yr of slow ticking, 6.436 yr jumped
    assert abs((legs + jump).value / Y - 10.0) < 1e-9
    with pytest.raises(ValueError, match="A13.21"):
        readings.simultaneous_reading(scene, home, traveller, at("1"))


def test_the_signals_arrive_every_three_years_going_out_and_three_a_year_coming_back(twins):
    scene, home, traveller = twins
    from_traveller = readings.signals(scene, traveller, home, YEAR)
    assert [round(r["received"].value / Y, 6) for r in from_traveller[:2]] == [3.0, 6.0]
    assert len(from_traveller) == 6 and all(r["received"] is not None for r in from_traveller)
    gaps = [
        (b["received"] - a["received"]).value / Y
        for a, b in zip(from_traveller[3:], from_traveller[4:])
    ]
    assert all(abs(g - 1 / 3) < 1e-9 for g in gaps)
    from_home = readings.signals(scene, home, traveller, YEAR)
    assert len(from_home) == 9 and abs(from_home[0]["received"].value / Y - 4.98) < 1e-9
