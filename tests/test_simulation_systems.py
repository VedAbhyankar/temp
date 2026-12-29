"""Tier 10 in the scene: systems in generalized coordinates, twins, clouds, and the Noether
table, each built by the Scene's public calls and read by simulation.readings.

- A 1 m pendulum at 60 degrees, stepped by Stormer-Verlet on the scene's 10 ms clock, keeps
  H within its band; the Noether table promises its energy (a shift in time) and keeps
  it, and reads its angle's shift as broken.
- Twin double pendulums 10^-9 rad apart at 120 degrees stay within 10^-6 for a second.
- A cloud of pendulum states keeps its area under Verlet within its estimate.
- Verlet is refused the double pendulum (A10.9); a reset brings every system to its start.
- With L = T + U (the what-if, A10.1) a pendulum let go near the bottom swings away from it.
- A section gathers points with windows (A10.14); a turning planet turns Foucault's plane
  (A5.30); a bent metric takes angular momentum from the laws (A1.3, A10.18).
"""

import math

import pytest

from mathematics.core.quantity import DIMENSIONLESS, METRE, SECOND, Quantity, decimal
from simulation.observables import readings
from simulation.scene import Scene

RATE = DIMENSIONLESS / SECOND
MS = METRE / SECOND


def angles(*degrees):
    return [Quantity(math.radians(d)) for d in degrees], [0.0 * RATE for _ in degrees]


def scene_with(step="0.01"):
    scene = Scene()
    scene.set_step_size(decimal(step, SECOND))
    return scene


def test_a_pendulum_keeps_its_energy_in_a_band_and_the_noether_table_says_why():
    scene = scene_with()
    scene.add_lagrangian_system("Pendulum", "pendulum", angles(60.0))
    for _ in range(300):
        scene.step()
    [row] = readings.lagrangian_systems(scene)
    assert row["method"] == "stormer-verlet" and abs(row["time"] - 3.0) < 1e-9
    assert abs(row["hamiltonian_start"] + 4.91011) < 1e-4  # -m g l cos 60 degrees, in joules
    assert abs(row["hamiltonian_drift"]) < 1e-3 * 4.91  # Verlet's band at omega h = 0.03
    table = {r["symmetry"]: r for r in readings.symmetries(scene)}
    assert table["a shift in time"]["verdict"] == "promised"
    assert table["a shift of theta"]["verdict"] == "broken"
    assert all(r["coordinates"][0]["q_estimate"] < 1e-4 for r in readings.lagrangian_systems(scene))


def test_twin_double_pendulums_start_a_billionth_apart_and_stay_close_for_a_second():
    scene = scene_with("0.005")
    scene.add_lagrangian_system("A", "double pendulum", angles(120.0, 120.0))
    scene.set_system_integrator("A", "rk4")
    scene.add_twin("B", "A", "theta_1", 1e-9)
    for _ in range(200):
        scene.step()
    [twin] = readings.twins(scene)
    assert twin["history"][0][1] == pytest.approx(1e-9, rel=1e-6)
    assert 1e-10 < twin["separation"] < 1e-6


def test_a_cloud_of_pendulum_states_keeps_its_area_under_verlet():
    scene = scene_with()
    scene.add_lagrangian_system("Pendulum", "pendulum", angles(30.0))
    scene.add_phase_cloud("Disc", "Pendulum", 0.1, 0.1, 64)
    for _ in range(100):
        scene.step()
    [cloud] = readings.clouds(scene)
    assert abs(cloud["start_area"] - math.pi * 0.01) < 1e-3
    assert abs(cloud["area"] - cloud["start_area"]) <= 3.0 * (
        cloud["estimate"] + cloud["start_estimate"]
    )
    view = readings.phase(scene, "Pendulum")
    assert len(view["path"]) == 101 and len(view["hamiltonian"]) == 25



def test_the_grid_of_h_is_worked_again_only_when_the_phase_plane_widens():
    """A pendulum's H reads no time, so a step that keeps its path inside the plane read before reads the same grid;
    the plane holds the path."""
    scene = scene_with()
    scene.add_lagrangian_system("Pendulum", "pendulum", angles(30.0))
    for _ in range(400):
        scene.step()
    first = readings.phase(scene, "Pendulum")
    scene.step()
    second = readings.phase(scene, "Pendulum")
    assert second["hamiltonian"] is first["hamiltonian"] and second["q_range"] == first["q_range"]
    (q_lo, q_hi), qs = second["q_range"], [q for q, _ in second["path"]]
    assert q_lo < min(qs) and max(qs) < q_hi

def test_verlet_is_refused_the_double_pendulum_and_a_reset_brings_every_system_back():
    scene = scene_with()
    scene.add_lagrangian_system("A", "double pendulum", angles(30.0, -20.0))
    with pytest.raises(ValueError, match="A10.9"):
        scene.set_system_integrator("A", "stormer-verlet")
    for _ in range(10):
        scene.step()
    scene.reset()
    [row] = readings.lagrangian_systems(scene)
    assert row["time"] == 0.0 and row["coordinates"][0]["q"] == pytest.approx(math.radians(30.0))


def test_a_pendulum_whose_l_is_t_plus_u_swings_away_from_the_bottom():
    scene = scene_with()
    scene.add_lagrangian_system("Upside", "pendulum", angles(5.0))
    scene.set_lagrangian_sign("Upside", -1)
    for _ in range(100):
        scene.step()
    [row] = readings.lagrangian_systems(scene)
    assert row["what_if"] and row["coordinates"][0]["q"] > math.radians(30.0)


def test_a_section_of_a_double_pendulum_gathers_points_each_with_its_window():
    """A10.14: the section theta_1 = 0, crossed upward, of a double pendulum released from
    30 and 30 degrees: each crossing a point (theta_2, p_2) at the run's energy, its window
    under a microsecond at 5 ms steps; a reset clears the points."""
    scene = scene_with("0.005")
    scene.add_lagrangian_system("A", "double pendulum", angles(30.0, 30.0))
    scene.set_system_integrator("A", "rk4")
    scene.add_section("Cut", "A", 0, 0.0, upward=True)
    for _ in range(1200):
        scene.step()
    cut = readings.section(scene, "Cut")
    assert cut["coordinate"] == "theta_1" and len(cut["points"]) >= 2
    energy = cut["points"][0]["energy"]
    for point in cut["points"]:
        assert abs(point["q"][0]) < 1e-12 and 0.0 < point["window"] < 1e-6
        assert abs(point["energy"] - energy) < 1e-6 * abs(energy)
    scene.reset()
    assert readings.section(scene, "Cut")["points"] == []


def test_a_turning_planet_turns_foucaults_plane_and_refuses_a_body_of_the_world():
    """A5.30: the Earth turns only when the scene asks, at the Pantheon's latitude here. A
    Foucault pendulum takes the scene's planet, rate and latitude; released 3 m east, after
    one swing of 16.41 s it comes back south of its line, by 3 m times the plane's turn,
    Omega sin phi_a t (1 - 3/8 (a/L)^2) = 9.00e-4 rad, within 2% (the turning point's own
    shift in that step). A body of the World under the turning pull is refused at the step."""
    from mathematics.geometry.vector import Vector2
    from mathematics.core.units_dynamics import KILOGRAM

    scene = scene_with("0.02")
    zero = Quantity(0.0, METRE / SECOND)
    start = ([Quantity(3.0, METRE), Quantity(0.0, METRE)], [zero, zero])
    with pytest.raises(ValueError, match="A5.30"):
        scene.add_lagrangian_system("F", "foucault pendulum", start)
    scene.set_axes(3)
    scene.set_planet("earth", turning=True, latitude=decimal("0.8525270170876542", DIMENSIONLESS))
    scene.add_lagrangian_system("F", "foucault pendulum", start)
    scene.set_system_integrator("F", "rk4")
    period = 2.0 * math.pi * math.sqrt(67.0 * 6371008.8**2 / 3.986004418e14)
    best = None
    for _ in range(int(round(period / 0.02)) + 25):
        scene.step()
        [row] = readings.lagrangian_systems(scene)
        x, z = (c["q"] for c in row["coordinates"])
        if row["time"] > period - 0.5 and (best is None or x > best[0]):
            best = (x, z)
    turn = 5.486439e-5 * period  # rad/s, 11.3166 degrees an hour
    assert best[1] < 0.0 and abs(-best[1] / best[0] / turn - 1.0) < 0.02
    world = scene_with()
    world.set_axes(2)
    world.set_planet("earth", turning=True, latitude=decimal("0.5", DIMENSIONLESS))
    world.add_body("Ball", x=Vector2(Quantity(0.0, METRE), Quantity(5.0, METRE)),
                   v=Vector2(zero, zero), mass=Quantity(1.0, KILOGRAM))  # fmt: skip
    with pytest.raises(ValueError, match="A5.30"):
        world.step()


def test_a_bent_metric_takes_angular_momentum_from_the_laws_and_keeps_the_energy():
    """A10.18 with A1.3 bent: a body about a centre pulling 1 N at 1 m, from r = 1 m at
    phi = 0.3 rad with 0.8 rad/s across. In our universe the shift of phi is a symmetry of L
    and p_phi is kept; in Manhattan's the pull's distance r (abs cos phi + abs sin phi)
    depends on phi, Noether promises nothing for p_phi, the Laws table names A1.3, and the
    run changes p_phi while the energy function, promised by the shift in time, is kept."""
    rows = {}
    for metric in ("euclidean", "manhattan"):
        scene = scene_with()
        if metric != "euclidean":
            scene.bend("A1.3", metric)
        start = ([Quantity(1.0, METRE), Quantity(0.3)], [0.0 * MS, 0.8 * RATE])
        scene.add_lagrangian_system("Orbit", "central power", start)
        scene.set_system_integrator("Orbit", "rk4")
        for _ in range(300):
            scene.step()
        rows[metric] = {r["symmetry"]: r for r in readings.laws(scene)}
    ours, bent = rows["euclidean"], rows["manhattan"]
    assert ours["a shift of phi"]["expected"] and ours["a shift of phi"]["verdict"] == "kept"
    assert not bent["a shift of phi"]["expected"] and bent["a shift of phi"]["bent"] == ["A1.3"]
    assert bent["a shift of phi"]["verdict"] == "changes, as L allows"
    assert bent["a shift in time"]["expected"] and bent["a shift in time"]["verdict"] == "kept"
    assert all(r["at_once"] for r in bent.values())
