"""Tier 12: a gas of hard discs stepped from collision to collision at the exact moments.

Two argon-like discs 0.34 nm across, 10 nm apart, closing head on at 300 m/s each, meet
when their gap of 10 - 0.34 = 9.66 nm has closed at 600 m/s: at 16.1 ps, the moment the
calculator gives, inside the range the gas proves. Every meeting is Tier 4's elastic
collision, keeping momentum and energy within its ranges. A gas run in binary64 keeps its
energy to its rounding over ten thousand events. The cells that find neighbours change no
event: 100 discs run with cells and in one big cell reach the same state, bit for bit. A
gas between thermal walls at 300 K, started at 200 K, warms to 300 K. And the proof ends:
in a gas of 100 discs at a packing fraction of 0.02, every disc's place is lost within ten
collisions per disc, as each undecided meeting and each lost partner takes a disc's proof.
"""

import math
import random

import pytest

from engine.tier0_kinematics_scalar.quantity import (
    METRE,
    METRE_PER_SECOND,
    SECOND,
    Quantity,
    agrees,
    decimal,
    sqrt,
)
from engine.tier1_vectors.vector import Vector
from engine.tier1_vectors.vector import agrees as vectors_agree
from engine.tier2_dynamics.units import KILOGRAM
from engine.tier3_energy import energy
from engine.tier4_momentum import collisions, momentum
from engine.tier12_thermodynamics import (
    diagnostics,
    distributions,
    equations_of_state,
    statistics,
    walls,
)
from engine.tier12_thermodynamics.gas import Disc, HardDiscGas

ARGON = decimal("6.6335e-26", KILOGRAM)
RADIUS = decimal("0.17e-9", METRE)


def vector(*values, unit=METRE):
    return Vector(*(decimal(v, unit) if isinstance(v, str) else Quantity(v, unit) for v in values))


def box(side):
    return vector(0.0, 0.0), vector(side, side)


def random_gas(count, side, speed, seed, arithmetic, temperature_walls=None, cell_width=None):
    """`count` discs placed at random without overlap, each at `speed` in a random direction."""
    rng = random.Random(seed)
    places, discs = [], []
    r = RADIUS.value
    while len(discs) < count:
        x = [rng.uniform(r, side - r) for _ in range(2)]
        if all((x[0] - p[0]) ** 2 + (x[1] - p[1]) ** 2 >= (2 * r) ** 2 for p in places):
            places.append(x)
            angle = rng.uniform(0.0, 2.0 * math.pi)
            v = vector(speed * math.cos(angle), speed * math.sin(angle), unit=METRE_PER_SECOND)
            discs.append(Disc(ARGON, RADIUS, vector(*x), v))
    low, high = box(side)
    planes = None
    if temperature_walls is not None:
        planes = walls.box(list(low), list(high))
        for plane in planes:
            plane.kind, plane.temperature = "thermal", temperature_walls
    return HardDiscGas(discs, low, high, arithmetic=arithmetic, planes=planes,
                       uniform=random.Random(seed + 1).random, cell_width=cell_width)  # fmt: skip


def side_for(count, eta=0.02):
    return math.sqrt(count * math.pi * RADIUS.value**2 / eta)


def test_two_discs_head_on_meet_at_the_calculators_moment_within_the_proven_range():
    left = Disc(ARGON, RADIUS, vector("10e-9", "20e-9"), vector("300", "0", unit=METRE_PER_SECOND))
    right = Disc(
        ARGON, RADIUS, vector("20e-9", "20e-9"), vector("-300", "0", unit=METRE_PER_SECOND)
    )
    gas = HardDiscGas([left, right], *box(40e-9))
    met = []
    gas.recorder = lambda kind, record: met.append(record) if kind == "meeting" else None
    gas.advance_to(20e-12)
    [(_, _, moment, before, after)] = met
    calculator = (decimal("10e-9", METRE) - 2 * RADIUS) / decimal("600", METRE_PER_SECOND)
    assert abs(moment - 16.1e-12) < 1e-15 and agrees(left.t, calculator)
    assert left.proven and right.proven
    assert vectors_agree(after[0], vector("-300", "0", unit=METRE_PER_SECOND))
    assert vectors_agree(after[1], vector("300", "0", unit=METRE_PER_SECOND))


def test_every_meeting_is_tier_4s_elastic_collision_keeping_momentum_and_energy():
    gas = random_gas(30, side_for(30), 337.198, seed=3, arithmetic="ranges")
    checked = []

    def check(kind, record):
        if kind != "meeting":
            return
        a, b, _, before, after = record
        da, db = gas.discs[a], gas.discs[b]
        if not (da.proven and db.proven):
            return
        same = collisions.elastic(da.mass, da.x, before[0], db.mass, db.x, before[1])
        assert vectors_agree(same[0], after[0]) and vectors_agree(same[1], after[1])
        p0 = momentum.of(da.mass, before[0]) + momentum.of(db.mass, before[1])
        p1 = momentum.of(da.mass, after[0]) + momentum.of(db.mass, after[1])
        e0 = energy.kinetic(da.mass, before[0]) + energy.kinetic(db.mass, before[1])
        e1 = energy.kinetic(da.mass, after[0]) + energy.kinetic(db.mass, after[1])
        assert vectors_agree(p0, p1) and agrees(e0, e1)
        checked.append(record)

    gas.recorder = check
    gas.advance_to(40e-12)
    assert len(checked) >= 20


def test_a_gas_in_binary64_keeps_its_energy_to_its_rounding_over_ten_thousand_events():
    gas = random_gas(60, side_for(60), 337.198, seed=5, arithmetic="binary64")
    while gas.events < 10_000:
        gas.step_event()
    start, now = gas.start_energy.value, gas.energy().value
    assert abs(now - start) / start < 1e-12  # each event rounds at about 1e-16


def test_the_cells_change_no_event_bit_for_bit():
    side = side_for(100)
    with_cells = random_gas(100, side, 337.198, seed=7, arithmetic="binary64")
    one_cell = random_gas(100, side, 337.198, seed=7, arithmetic="binary64", cell_width=side)
    assert one_cell.grid.counts == [1, 1] and with_cells.grid.counts[0] > 3
    with_cells.advance_to(60e-12)
    one_cell.advance_to(60e-12)
    assert with_cells.pair_events == one_cell.pair_events > 100
    assert with_cells.places() == one_cell.places()


def test_a_gas_between_thermal_walls_at_300_k_started_at_200_k_warms_to_300_k():
    speed = math.sqrt(2 * 1.380649e-23 * 200.0 / ARGON.value)  # every disc at k T = ½ m v²
    gas = random_gas(60, side_for(60), speed, seed=11, arithmetic="binary64",
                     temperature_walls=300.0)  # fmt: skip
    start = diagnostics.temperature_of_energy(gas.start_energy, 60, 2)
    assert abs(start.value - 200.0) < 1e-9
    gas.advance_to(400e-12)
    samples, masses = [], [d.m for d in gas.discs]
    t = 400e-12
    for _ in range(64):
        t += 20e-12
        gas.advance_to(t)
        samples.append(gas.velocities())
    found = diagnostics.mean_temperature(samples, 2, masses)
    assert abs(found.value - 300.0) < 4 * found.error + 1.0, found
    assert gas.heat > 0.0  # the walls gave the gas its warmth


def test_the_proof_of_every_place_ends_within_ten_collisions_per_disc():
    gas = random_gas(100, side_for(100), 337.198, seed=1, arithmetic="ranges")
    reached = []
    t = 0.0
    while gas.proven_fraction() > 0.0:
        t += 10e-12
        gas.advance_to(t)
        reached.append((gas.collisions_per_disc(), gas.proven_fraction()))
    half = next(c for c, share in reached if share <= 0.5)
    assert 1.0 < half < 5.0 and reached[-1][0] < 10.0
    assert gas.lost["an undecided meeting"] > 10 and gas.lost["a lost partner"] > 10


def test_a_disc_that_loses_its_proof_is_met_only_at_contact_and_returns_as_in_binary64():
    """A12.5: once a place is lost, no event chosen on its old range is taken. Every meeting
    of a reversed gas in ranges comes at contact, the lost discs are counted by reason, and
    the gas returns to its start as near as the same gas in binary64."""

    def turned(arithmetic, gaps):
        gas = random_gas(100, side_for(100), 337.198, seed=1, arithmetic=arithmetic)
        start = gas.places()

        def met(kind, record):
            if kind == "meeting":
                a, b = gas.discs[record[0]], gas.discs[record[1]]
                gaps.append(math.dist(a.nominal_place(record[2]), b.nominal_place(record[2])))

        gas.recorder = met
        gas.advance_to(20e-12)
        gas.reverse()
        gas.advance_to(40e-12)
        back = [math.dist(p, q) for p, q in zip(start, gas.places())]
        return gas, math.sqrt(math.fsum(g * g for g in back) / len(back))

    gaps = []
    ranges, miss = turned("ranges", gaps)
    _, floats_miss = turned("binary64", [])
    lost = sum(1 for d in ranges.discs if not d.proven)
    assert lost > 10 and sum(ranges.lost.values()) == lost  # A12.5: every lost disc counted
    assert all(abs(g - 2 * RADIUS.value) < 1e-6 * RADIUS.value for g in gaps)  # at contact
    assert miss < 1e-9 * RADIUS.value and miss < 100 * floats_miss


def test_the_statistics_read_a_correlated_series_and_a_chi_squared_tail():
    rng = random.Random(2)
    series, x = [], 0.0
    for _ in range(4096):  # each value half the last plus noise: errors correlated
        x = 0.5 * x + rng.gauss(0.0, 1.0)
        series.append(x)
    centre, error, levels = statistics.block_average(series)
    naive = levels[0][1]
    # The variance of the mean of this series is (1 + 0.5)/(1 - 0.5) = 3 times the naive one.
    assert 1.4 < error / naive < 2.0 and abs(centre) < 4 * error
    assert abs(statistics.chi_squared_tail(20.0, 2) - math.exp(-10.0)) < 1e-15
    assert abs(statistics.critical_value(20, statistics.AGREES) - 42.08) < 0.01
    assert abs(statistics.critical_value(20, statistics.DISAGREES) - 66.93) < 0.01
    assert statistics.verdict(0.01) == "agrees" and statistics.verdict(1e-5) == "in tension"
    assert statistics.verdict(1e-7) == "disagrees"


@pytest.mark.xfail(
    strict=True,
    reason="F12b: Tier 12's meeting time still reads the radius; restored by the Tier 12 sprint that reads the ends",
)
def test_a_moment_two_discs_meet_is_found_without_cancelling_digits():
    # Two discs a hair's breadth from touching: the textbook root subtracts two numbers
    # alike to 13 digits; the stable one adds two positive numbers. Both carry the decimal
    # inputs' own range, 1e-28 s here, and the stable root's range is the narrower.
    from engine.tier12_thermodynamics.arithmetic import RANGES
    from engine.tier12_thermodynamics.meeting import MEETS, MISSES, UNDECIDED, discs_meet

    sigma = decimal("0.34e-9", METRE)
    gap = vector("0.3400000000001e-9", "0")
    closing = vector("-300", "0", unit=METRE_PER_SECOND)
    outcome, dt = discs_meet(gap, closing, sigma, RANGES)
    assert outcome == MEETS and agrees(
        dt, decimal("1e-22", METRE) / decimal("300", METRE_PER_SECOND)
    )
    b, speed2 = gap.dot(closing), closing.dot(closing)
    d = b * b - speed2 * (gap.dot(gap) - sigma * sigma)
    textbook = (-b - RANGES.sqrt(d)) / speed2
    assert dt.radius < 1e-3 * dt.value and textbook.radius > 2 * dt.radius
    parting = vector("300", "0", unit=METRE_PER_SECOND)
    assert discs_meet(gap, parting, sigma, RANGES) == (MISSES, None)
    blurred = Vector(Quantity(0.34e-9, METRE, 1e-12), Quantity(0.0, METRE))
    assert discs_meet(blurred, closing, sigma, RANGES)[0] == UNDECIDED
    assert SECOND


def test_two_spheres_in_space_meet_obliquely_at_the_calculators_moment():
    # Two spheres in space, their centres 10 nm apart along x and 0.2 nm apart along z,
    # closing along x at 600 m/s: they meet when the gap along x is √(σ² - 0.2²) nm.
    first = Disc(ARGON, RADIUS, vector("10e-9", "20e-9", "20e-9"),
                 vector("300", "0", "0", unit=METRE_PER_SECOND))  # fmt: skip
    second = Disc(ARGON, RADIUS, vector("20e-9", "20e-9", "20.2e-9"),
                  vector("-300", "0", "0", unit=METRE_PER_SECOND))  # fmt: skip
    gas = HardDiscGas([first, second], vector(0.0, 0.0, 0.0), vector(40e-9, 40e-9, 40e-9))
    met = []
    gas.recorder = lambda kind, record: met.append(record) if kind == "meeting" else None
    gas.advance_to(20e-12)
    [(_, _, moment, before, after)] = met
    sigma, offset = 2 * RADIUS, decimal("0.2e-9", METRE)
    reach = sqrt(sigma * sigma - offset * offset)
    calculator = (decimal("10e-9", METRE) - reach) / decimal("600", METRE_PER_SECOND)
    assert first.proven and agrees(first.t, calculator)
    p0 = momentum.of(first.mass, before[0]) + momentum.of(second.mass, before[1])
    p1 = momentum.of(first.mass, after[0]) + momentum.of(second.mass, after[1])
    assert vectors_agree(p0, p1) and after[0][2].upper < 0.0  # pushed apart along z


def test_the_walls_pressure_gives_hendersons_z_and_the_virial_agrees():
    # 100 discs at a packing fraction near 0.05, run for 2 ns: the walls' mean pressure,
    # over the length their centres reach, gives Z = P V / (N k T) beside Henderson's 1.11.
    count = 100
    gas = random_gas(count, side_for(count, 0.05), 337.198, seed=3, arithmetic="binary64")
    start, end = 0.2e-9, 2.2e-9
    gas.advance_to(end)
    readings = [gas.pressure(plane.name, start, end) for plane in gas.planes]
    p = statistics.mean([r.value for r in readings])
    error = math.sqrt(sum(r.error**2 for r in readings)) / len(readings)
    temperature = diagnostics.temperature_of_energy(gas.start_energy, count, 2).value
    k_t = 1.380649e-23 * temperature
    z, z_error = p * gas.volume() / (count * k_t), error * gas.volume() / (count * k_t)
    eta = equations_of_state.packing_fraction(count, RADIUS.value, gas.volume(), 2)
    henderson = equations_of_state.hard_disc_z(eta)
    assert abs(z - henderson) < 3 * z_error < 0.05, (z, z_error, henderson)
    assert (z - 1.0) / z_error > 5.0  # the ideal gas's Z = 1 is five errors away at least
    virial = diagnostics.virial_pressure(count, temperature, 2, gas.volume(), gas.virial, end)
    assert abs(virial * gas.volume() / (count * k_t) - z) < 3 * z_error


def test_a_gas_reaches_its_box_less_one_radius_on_every_side():
    gas = random_gas(10, 20e-9, 300.0, seed=2, arithmetic="binary64")
    low, high = gas.reach()
    r = RADIUS.value
    assert low == [r, r] and high == [20e-9 - r, 20e-9 - r]
    assert abs(gas.volume() / (20e-9 - 2 * r) ** 2 - 1) < 1e-15
    assert abs(gas.wall_size("left wall") / (20e-9 - 2 * r) - 1) < 1e-15
    big = Disc(
        ARGON,
        decimal("0.5e-9", METRE),
        vector("5e-9", "5e-9"),
        vector("0", "0", unit=METRE_PER_SECOND),
    )
    small = Disc(ARGON, RADIUS, vector("15e-9", "15e-9"), vector("0", "0", unit=METRE_PER_SECOND))
    mixed = HardDiscGas([small, big], *box(20e-9), arithmetic="binary64")
    try:
        mixed.reach()
    except ValueError as reason:
        assert "A12.33" in str(reason)
    else:
        raise AssertionError("a gas of two radii has no one reach")


def test_one_speed_becomes_the_shell_of_fixed_energy_by_the_chi_squared_test():
    # 200 discs, every one at 337.198 m/s: after six collisions per disc, snapshots three
    # collision times apart pass the chi-squared test against the shell (A12.8, A12.9).
    count = 200
    gas = random_gas(count, side_for(count), 337.198, seed=1, arithmetic="binary64")
    t = 100e-12
    gas.advance_to(t)
    assert gas.collisions_per_disc() > 5.0
    speeds = []
    for _ in range(10):
        t += 48e-12
        gas.advance_to(t)
        speeds += [math.sqrt(sum(c * c for c in v)) for v in gas.velocities()]
    shell = distributions.shell_marginal(2, count, ARGON.value, gas.start_energy.value)
    *_, found, degrees, tail = distributions.speed_test(speeds, shell)
    assert degrees == 20 and statistics.verdict(tail) == "agrees", (found, tail)
    one_speed = [337.198] * len(speeds)
    assert statistics.verdict(distributions.speed_test(one_speed, shell)[4]) == "disagrees"


def test_a_speed_keeping_wall_keeps_every_speed_and_restitution_above_one_heats_the_gas():
    gas = random_gas(40, side_for(40), 337.198, seed=8, arithmetic="binary64")
    for plane in gas.planes:
        plane.kind = "speed-keeping"
    gas.advance_to(100e-12)
    assert abs(gas.energy().value / gas.start_energy.value - 1.0) < 1e-12  # A12.31
    bent = random_gas(40, side_for(40), 337.198, seed=8, arithmetic="binary64")
    bent.restitution = 1.1  # A12.32: each meeting gives energy
    bent.advance_to(100e-12)
    assert bent.energy().value > 1.5 * bent.start_energy.value and bent.pair_events > 50


def test_a_disc_through_a_hole_in_the_box_leaves_the_gas_counted_with_its_speed():
    gas = random_gas(60, side_for(60), 337.198, seed=4, arithmetic="binary64")
    right = gas.plane("right wall")
    right.holes = [([0.0], [side_for(60)])]  # the whole right wall open
    gas.advance_to(400e-12)
    out = [d for d in gas.discs if d.escaped]
    assert len(out) == len(right.passes) > 20 and len(gas.inside()) == 60 - len(out)
    speeds = {d.index: math.sqrt(sum(c * c for c in d.v)) for d in out}
    assert all(p[3] == speeds[p[1]] for p in right.passes)  # each counted at its own speed
    assert len(gas.velocities_inside()) == len(gas.inside())


def test_a_crowded_box_thins_its_middle_and_the_middle_reads_hendersons_z():
    # 100 discs covering 0.4 of the box, 0.464 of the box their centres reach. The walls
    # hold extra discs, so Z = P V / (N k T) on the reach reads far below Henderson's Z at
    # 0.464; it agrees with (1 - s) Z(η (1 - s)) within the range the shift widens, and the
    # density counted in the box's middle gives P / (ρ k T) beside Henderson's Z there.
    count = 100
    side = side_for(count, 0.4)
    gas = random_gas(count, side, 337.198, seed=1, arithmetic="binary64")
    r, sigma = RADIUS.value, 2.0 * RADIUS.value
    k_t = 1.380649e-23 * diagnostics.temperature_of_energy(gas.start_energy, count, 2).value
    start, t, middles = 2e-12 * 25, 2e-12 * 25, []
    gas.advance_to(start)
    while t < start + 0.2e-12 * 1200:
        t += 0.2e-12
        gas.advance_to(t)
        middles.append(
            diagnostics.middle_density(gas.places(), [0.0, 0.0], [side, side], 4 * sigma)
        )
    readings = [gas.pressure(plane.name, start, t, windows=64) for plane in gas.planes]
    p = statistics.mean([w.value for w in readings])
    p_error = math.sqrt(sum(w.error**2 for w in readings)) / len(readings)
    eta = equations_of_state.packing_fraction(count, r, gas.volume(), 2)
    z, z_error = p * gas.volume() / (count * k_t), p_error * gas.volume() / (count * k_t)
    unshifted = equations_of_state.hard_disc_z(eta)
    assert (unshifted - z) / z_error > 5.0, (z, z_error, unshifted)  # the old comparison
    sides = [side - 2 * r] * 2
    shifted = equations_of_state.reach_z(2, eta, sigma, sides)
    assert abs(z - shifted) < 3 * math.hypot(z_error, unshifted - shifted)  # A12.35
    density, density_error, _ = statistics.block_average(middles)
    middle_eta = density * math.pi * r * r
    assert 0.0 < 1.0 - middle_eta / eta < equations_of_state.wall_excess_share(2, eta, sigma, sides)
    henderson = equations_of_state.hard_disc_z(middle_eta)
    above = equations_of_state.hard_disc_z(middle_eta + 1e-6)
    slope = (above - equations_of_state.hard_disc_z(middle_eta - 1e-6)) / 2e-6
    spread = math.hypot(p_error, k_t * (henderson + middle_eta * slope) * density_error)
    assert abs(p - density * k_t * henderson) < 3 * spread, (p / (density * k_t), henderson)


def test_the_walls_excess_is_the_first_moment_of_a_half_disc_or_half_ball():
    # s = c_d ρ σ^(d+1) Σ 2/L': in a square, (32 / 3π) η σ / L'; in a cube, 9 η σ / L'.
    sigma, reach = 0.34e-9, 20e-9
    plane = equations_of_state.wall_excess_share(2, 0.2, sigma, [reach, reach])
    assert abs(plane / (32.0 / (3.0 * math.pi) * 0.2 * sigma / reach) - 1.0) < 1e-12
    space = equations_of_state.wall_excess_share(3, 0.2, sigma, [reach] * 3)
    assert abs(space / (9.0 * 0.2 * sigma / reach) - 1.0) < 1e-12
    try:
        diagnostics.middle_density([[1e-9, 1e-9]], [0.0, 0.0], [2e-9, 2e-9], 1e-9)
    except ValueError as reason:
        assert "A12.35" in str(reason)
    else:
        raise AssertionError("a box with no middle is refused")


def test_the_density_of_an_oven_beam_is_the_derivative_of_its_cumulative():
    from engine.tier12_thermodynamics import distributions

    m, t, k = 3.3938e-25, 870.0, 1.380649e-23  # thallium at 870 K
    for axes in (2, 3):
        for selector in (False, True):
            density = distributions.effusion_density(axes, m, t, k, selector)
            cumulative = distributions.effusion(axes, m, t, k, selector)
            low, high, n = 100.0, 700.0, 6000  # Simpson's rule over the speeds
            h = (high - low) / n
            total = density(low) + density(high)
            total += sum((4 if i % 2 else 2) * density(low + i * h) for i in range(1, n))
            assert math.isclose(total * h / 3.0, cumulative(high) - cumulative(low), rel_tol=1e-9)
    assert distributions.effusion_density(3, m, t, k)(0.0) == 0.0
    # the density's peak is the speed most_probable_speed gives: 325.9 and 376.3 m/s in space
    for selector, peak in ((False, 325.9), (True, 376.3)):
        expected = distributions.most_probable_speed(3, m, t, k, 2 if selector else 1)
        density = distributions.effusion_density(3, m, t, k, selector)
        assert abs(expected - peak) < 0.05
        assert density(expected) > density(expected * 0.999) and density(expected) > density(
            expected * 1.001
        )


def test_an_opening_as_wide_as_the_free_path_is_no_effusion():
    import pytest

    from engine.tier12_thermodynamics import distributions

    assert math.isclose(distributions.knudsen(40e-9, 8e-9), 5.0)
    for opening in (40e-9, 80e-9):
        with pytest.raises(ValueError, match="A12.39"):
            distributions.knudsen(40e-9, opening)
