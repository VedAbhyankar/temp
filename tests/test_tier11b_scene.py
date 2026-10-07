"""Tier 11b in the Scene: rings, coils, magnets on bodies, brakes, the ledger and the what ifs
(docs/plans/tier11b.md, commit 13)."""

import pytest

from engine.tier0_kinematics_scalar.quantity import (
    METRE,
    METRE_PER_SECOND,
    METRE_PER_SECOND_SQUARED,
    SECOND,
    agrees,
    decimal,
)
from engine.tier1_vectors.vector import Vector2
from engine.tier2_dynamics.units import KILOGRAM
from engine.tier11a_charge.units import (
    AMPERE_METRE_SQUARED,
    COULOMB,
    FARAD,
    HENRY,
    OHM,
    TESLA,
    VOLT,
)
from engine.tier11b_induction.motional import BarOnRails
from simulation.scene import Scene


def carried_magnet(scene, start, speed):
    return scene.add_object(
        "Magnet",
        decimal(start, METRE),
        decimal(speed, METRE_PER_SECOND),
        0.0 * METRE_PER_SECOND_SQUARED,
    )


def trigger_scene(start="0.15"):
    scene = Scene()
    scene.set_step_size(decimal("0.00002", SECOND))
    magnet = carried_magnet(scene, start, "-1")
    scene.add_ring("Ring", decimal("0", METRE), decimal("0.05", METRE), decimal("0.001", METRE))
    scene.carry_magnet("M", decimal("1", AMPERE_METRE_SQUARED), magnet.id)
    return scene


def test_the_trigger_runs_in_the_scene_and_its_current_follows_emf_over_r():
    scene = trigger_scene()
    scene.stop_at_time(decimal("0.05", SECOND))
    scene.run()
    system = scene.induction()
    current = system.rings["Ring"].ring.current
    # EMF/R = 15.646 mA at 10 cm; the current lags it by at most (L/R^2) max|dEMF/dt| = 1.35 mA.
    assert -15.646e-3 < current.value < -15.646e-3 + 1.35e-3
    ledger = system.ledger()
    assert ledger["kept"] and ledger["what if"] == []
    assert ledger["heat"].value > 0.0 and ledger["work by pushes"].value < 0.0
    size, shortest, ratio, flagged = system.quasi_static()
    assert not flagged and abs(shortest.value - 0.05) < 1e-12  # a ring's radius over 1 m/s


def test_with_lenz_reversed_the_account_breaks_and_the_reading_says_so():
    scene = trigger_scene()
    scene.set_lenz_sign(-1)
    scene.stop_at_time(decimal("0.003", SECOND))
    scene.run()
    system = scene.induction()
    ledger = system.ledger()
    assert not ledger["kept"]
    assert ledger["what if"] == ["Lenz's law reversed (A11.21)"]
    # The ring's own current runs away as e^(t/tau), tau = 0.15457 ms: from microamperes to
    # amperes in 3 ms, its heat and its field both paid for by nothing.
    assert abs(system.rings["Ring"].ring.current.value) > 1.0


def test_lenz_reversed_is_a_bend_of_a11_21_that_withdraws_energy_and_unbends():
    scene = trigger_scene()
    scene.bend("A11.21", -1)  # A0.43: the universe where the induced EMF aids the change
    assert scene.bends() == {"A11.21": "-1"} and scene.law_bends() == {"energy": ["A11.21"]}
    assert scene.induction().rings["Ring"].ring.lenz_sign == -1
    assert scene.laws()["energy"][0] is False
    with pytest.raises(ValueError, match="A11.21"):
        scene.bend("A11.21", 2)
    scene.unbend("A11.21")
    assert scene.bends() == {} and scene.induction().rings["Ring"].ring.lenz_sign == 1


def test_the_bar_on_rails_in_the_scene_follows_its_closed_form():
    scene = Scene()
    scene.set_step_size(decimal("0.0001", SECOND))
    scene.set_axes(2)
    bar = scene.add_body(
        "Bar",
        Vector2(0.0 * METRE, 0.0 * METRE),
        Vector2(decimal("2", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
        decimal("0.1", KILOGRAM),
    )
    length, field, resistance = decimal("0.2", METRE), decimal("0.5", TESLA), decimal("0.01", OHM)
    scene.add_bar_on_rails("Rails", bar.id, length, field, resistance)
    scene.stop_at_time(decimal("0.2", SECOND))
    scene.run()
    exact = BarOnRails(bar.mass, length, field, resistance, decimal("2", METRE_PER_SECOND))
    speed = bar.particle.v[0]
    assert abs(speed.value / exact.speed_at(scene.time).value - 1.0) < 0.003  # h/tau = 0.001
    ledger = scene.induction().ledger()
    assert ledger["kept"]
    assert abs(ledger["heat"].value / exact.heat_at(scene.time).value - 1.0) < 0.003


def test_faradays_ring_in_the_scene_pulses_at_make_and_at_break():
    scene = Scene()
    scene.set_step_size(decimal("0.000002", SECOND))
    for name, at in (("Battery's coil", "0"), ("Galvanometer's coil", "0.05")):
        scene.add_ring(name, decimal(at, METRE), decimal("0.05", METRE), decimal("0.001", METRE))
    scene.drive_ring(
        "Battery's coil", decimal("0.001", VOLT), switched_off_at=decimal("0.002", SECOND)
    )
    rings = scene.induction().rings
    seen = []
    for stop in ("0.0002", "0.0019", "0.0022", "0.004"):
        scene.stop_at_time(decimal(stop, SECOND))
        scene.run()
        seen.append(rings["Galvanometer's coil"].ring.current.value)
    assert seen[0] < 0.0 < seen[2]  # a pulse one way at make, the other way at break
    assert abs(seen[1]) < 1e-3 * abs(seen[0]) and abs(seen[3]) < 1e-3 * abs(seen[2])


def test_the_lc_coil_sloshes_at_5_03292_khz():
    scene = Scene()
    scene.set_step_size(decimal("0.0000005", SECOND))
    scene.add_coil(
        "LC", decimal("0.001", HENRY), decimal("0", OHM), decimal("0.000001", FARAD),
        decimal("0.000001", COULOMB),
    )  # fmt: skip
    record = scene.induction().rings["LC"]
    start = scene.induction().magnetic_energy()
    scene.stop_at_time(decimal("0.000198692", SECOND))  # one period, 2 pi sqrt(L C)
    scene.run()
    assert abs(record.charge.value - 1e-6) < 1e-9
    assert agrees(scene.induction().magnetic_energy(), start.widened_by(1e-12 * start))


def test_a_ramped_solenoid_pushes_a_charge_round_and_the_scene_withholds_energy():
    """BETATRON's first 5 us: the induced E speeds the proton to (e/m) dB/dt t r along its
    circle, the guide field holds it at r (the betatron condition), and energy, momentum and
    angular momentum are withheld (A11.17, A11.25)."""
    from simulation import presets

    scene = presets.load(presets.find_preset("BETATRON"))
    for _ in range(125):  # 5 us at 40 ns
        scene.step()
    proton = scene.objects()[0]
    x, v = proton.particle.x, proton.particle.v
    radius = (x[0].value ** 2 + x[1].value ** 2) ** 0.5
    speed = (v[0].value ** 2 + v[1].value ** 2) ** 0.5
    expected = 1.602176634e-19 / 1.67262192369e-27 * 100.0 * 5e-6 * 0.075
    assert abs(radius - 0.075) < 1e-7 and abs(speed / expected - 1.0) < 1e-3
    laws = scene.laws()
    assert not laws["energy"][0] and "induced field" in laws["energy"][1]
    assert not laws["momentum"][0] and not laws["angular momentum"][0]


def test_the_scenes_energy_law_counts_the_heat_and_withholds_a_carried_magnet():
    """Tier 3's account re-opened: the bar's kinetic energy turns to heat and the law reads
    kept with the heat booked; a magnet carried at a given velocity, or Lenz reversed,
    withholds it (A11.31, A11.32)."""
    from simulation import presets, readings

    scene = presets.load(presets.find_preset("BAR_ON_RAILS_BRAKES"))
    for _ in range(1000):  # 0.1 s
        scene.step()
    rows = {row["law"]: row for row in readings.laws(scene)}
    assert rows["energy"]["expected"] and rows["energy"]["verdict"] == "kept"
    system = readings.system(scene)
    assert abs(system["joule_heat"]["value"] - 0.173047) < 1e-6
    assert abs(system["induction_gap"]["value"]) < 2e-4  # the one-step lag, k v^2 h
    assert not rows["momentum"]["expected"]
    reversed_scene = presets.load(presets.find_preset("LENZ_REVERSED"))
    reversed_scene.step()
    promise = reversed_scene.laws()["energy"]
    assert not promise[0] and "Lenz" in promise[1]
