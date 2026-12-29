"""Tier 11b in the Scene: rings, coils, magnets on bodies, brakes, the ledger and the what ifs
(docs/project/plans/archive/tier11b.md, commit 13)."""

from mathematics.core.quantity import (
    METRE,
    METRE_PER_SECOND,
    METRE_PER_SECOND_SQUARED,
    SECOND,
    agrees,
    decimal,
)
from mathematics.geometry.vector import Vector2
from mathematics.core.units_dynamics import KILOGRAM
from physics.electromagnetism.charge.units import (
    AMPERE_METRE_SQUARED,
    COULOMB,
    FARAD,
    HENRY,
    OHM,
    TESLA,
    VOLT,
)
from physics.electromagnetism.induction.motional import BarOnRails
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
