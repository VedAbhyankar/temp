"""The action IR (docs/project/plans/action_language.md, milestone A1): a Tier 0 or 1 program lowers to an ActionWorld
whose Scene calls are today's, bit for bit, and whose Euler-Lagrange accelerations agree with the Scene's."""

from __future__ import annotations

from pathlib import Path

from simulation.language.lowering import action
from simulation.language import pipeline
from simulation.language.analysis import run as language_run

ROOT = Path(__file__).resolve().parents[1]


def _form(relative):
    path = ROOT / relative
    return pipeline.check(path.read_text(encoding="utf-8"), file=str(path)).form


def test_ball_drop_is_a_particle_in_the_planets_field():
    form = _form("worlds/tier0/BALL_DROP.scene")
    world = action.from_form(form)
    assert [p.name for p in world.particles] == ["Ball"]
    assert [t.kind for t in world.terms] == ["planet field"]
    assert action.calls(world) == form.calls


def test_launch_45_equations_agree_with_the_scene():
    form = _form("worlds/tier1/LAUNCH_45.scene")
    made_form, world = action.through(form)
    made = language_run.make_calls(made_form)
    rows = action.equations_agree(world, made.scene, made.names)
    assert rows and all(ok for *_rest, ok in rows)


BASE = """scene "x"
axes 2
tier 10
step 0.001 s
theory newtonian

body Bob
  mass MASS
  place (0.6 m, -0.8 m)
  velocity (0 m/s, 0 m/s)
anchor Pivot
  place (0 m, 0 m)
constraint rod distance(Bob, Pivot) = LEN
potential spring = POT
stop at 1 s
"""

CASES = {
    "ok": dict(MASS="1 kg", LEN="1 m", POT="1/2 * 40 N/m * (distance(Bob, Pivot) - 1 m)^2"),
    "E440": dict(MASS="1 kg", LEN="1 m", POT="1/2 * 40 N/m * (distance(Bob, Pivot2) - 1 m)^2"),
    "E441": dict(MASS="1 kg", LEN="1 m", POT="40 N/m * distance(Bob, Pivot)"),
    "E442": dict(MASS="1 kg", LEN="1 m", POT="1 kg * dot(Bob.v, Bob.v)"),
    "E444": dict(MASS="1 kg", LEN="2 m", POT="40 N/m * distance(Bob, Pivot)^2"),
    "E446": dict(MASS="-1 kg", LEN="1 m", POT="40 N/m * distance(Bob, Pivot)^2"),
}


def _check(want):
    text = BASE
    for key, value in CASES[want].items():
        text = text.replace(key, value)
    return pipeline.check(text, file="x.scene")


def test_a_rod_pendulum_lowers_to_one_action_system():
    checked = _check("ok")
    assert not checked.errors
    assert [c.method for c in checked.form.calls if c.method == "add_action_system"] == ["add_action_system"]


def test_each_refusal_of_the_action_rows_has_its_code():
    for want in ("E440", "E441", "E442", "E444", "E446"):
        assert {e.code for e in _check(want).errors} == {want}, want


def test_the_principles_of_launch_45_keep_e_and_break_both_momenta_under_the_planets_pull():
    from simulation.language.analysis import principles
    sections, _checked = principles.for_program(ROOT / "worlds/tier1/LAUNCH_45.scene")
    lines = dict(sections)["Symmetries and what they keep (Noether)"]
    assert any("shift in time" in line and "promised A10.6" in line for line in lines)
    # planet earth pulls radially toward the Earth's centre: neither momentum of the scene's axes is kept
    assert any("translation along x" in line and "broken" in line for line in lines)
    assert any("translation along y" in line and "broken" in line for line in lines)


def test_the_turning_hoops_assumptions_are_read_from_its_world():
    from simulation.language.analysis import principles
    world = principles.world_of((ROOT / "worlds/general/TURNING_HOOP.scene").read_text(), "hoop")
    lines = dict(principles.report(world))["The assumptions"]
    text = "\n".join(lines)
    assert "open system" in text and "motor of Bead's place = r(q, t)" in text
    assert "A0.3" not in text and "A0.13" not in text and "A0.15" not in text
    assert "a point in space" in text and "implicit-midpoint" in text


def test_the_turning_hoops_hamiltonian_is_the_jacobi_integral_not_e():
    from simulation.language.analysis import principles
    world = principles.world_of((ROOT / "worlds/general/TURNING_HOOP.scene").read_text(), "hoop")
    text = "\n".join(dict(principles.report(world))["Phase space (Hamilton)"])
    assert "Jacobi T2 - T0 + U; E = " in text and "differs" in text
    assert "+-" not in text and "e+" not in text


def test_the_rod_pendulums_step_is_symplectic_and_its_cloud_keeps_its_area():
    from simulation.language.analysis import principles
    sections, _checked = principles.for_program(ROOT / "worlds/general/ROD_PENDULUM.scene")
    text = "\n".join(dict(sections)["Phase space (Hamilton)"])
    assert "= T + U = E" in text
    assert "symplectic (A10.7)" in text
    assert "kept within the bound (Liouville)" in text


def test_ball_drop_steps_by_its_action_and_lands_in_the_closed_forms_step():
    from simulation.observables import readings
    from simulation.language import pipeline
    from simulation.language.analysis import run as language_run
    path = ROOT / "worlds/tier0/BALL_DROP.scene"
    checked = pipeline.check(path.read_text(), file=str(path))
    assert any(c.method == "step_by_action" for c in checked.form.calls)
    made = language_run.run(checked.form)
    scene = made.scene
    body = next(iter(scene.objects()))
    assert scene.stepped_by_action(body.id)
    assert abs(float(scene.time.value) - 2.019) < 1e-9  # the step the closed form lands in (2.018 s)
    v = readings.reading_of(scene, body.id).v.components[1]
    assert v.lower <= -19.8269 + 1e-4 and v.upper >= -19.8269 - 1e-4


def test_a_watch_on_an_action_particle_fires_at_the_rod_pendulums_half_period():
    from simulation.language.analysis import answers as A, run as language_run
    from simulation.language import pipeline
    path = ROOT / "worlds/general/ROD_PENDULUM.scene"
    checked = pipeline.check(path.read_text(), file=str(path))
    assert any(d.slot == "integrator" and getattr(d.value, "word", d.value) == "stormer-verlet" for d in checked.form.defaults)
    made = language_run.run(checked.form)
    assert made.stopped
    answer = A.answer(made, A.window("turn"))
    assert answer.label == "estimated"
    # the half period of this world's own L (the radial pull) by RK4 at h = 1e-3 s and 5e-4 s, which agree to 7e-13 s:
    # 1.0290895130421 s; Richardson's window from runs at h, h/2, h/4, no factor (A10.10)
    assert answer.value.lower <= 1.0290895130421 <= answer.value.upper
    assert answer.value.upper - answer.value.lower < 1e-9


def test_the_pendulum_written_as_h_turns_back_where_the_rod_pendulum_does():
    from simulation.language.analysis import answers as A, run as language_run
    from simulation.language import pipeline
    windows = []
    for name in ("ROD_PENDULUM", "PENDULUM_BY_HAMILTONIAN"):
        path = ROOT / f"worlds/general/{name}.scene"
        made = language_run.run(pipeline.check(path.read_text(), file=str(path)).form)
        windows.append(A.answer(made, A.window("turn")).value)
    by_l, by_h = windows
    assert by_h.lower <= by_l.upper and by_l.lower <= by_h.upper  # the two windows overlap
    assert by_h.lower <= 1.0290895130421 <= by_h.upper


def test_a_hamiltonian_names_the_momenta_of_coordinates_and_is_quadratic_in_them():
    from simulation.language import pipeline
    from simulation.language.analysis import run as language_run
    text = (ROOT / "worlds/general/PENDULUM_BY_HAMILTONIAN.scene").read_text()
    checked = pipeline.check(text.replace("p(theta)^2", "p(phi)^2"), file="h")
    assert checked.errors and checked.errors[0].code == "E440"
    quartic = text.replace("p(theta)^2 / (2 * 1 kg * 1 m^2)",
                           "p(theta)^2 / (2 * 1 kg * 1 m^2) + p(theta)^4 / (1 kg^2 * 1 m^4 * 1 J)")
    made = language_run.run(pipeline.check(quartic, file="h4").form)
    assert made.errors and "not quadratic in the momenta" in made.errors[0].message
    assert "(A10.4)" in made.errors[0].message


def test_a_name_the_run_lacks_is_a_sentence():
    from simulation.language import pipeline
    from simulation.language.analysis import run as language_run
    text = (ROOT / "worlds/general/SPRING_PAIR.scene").read_text().replace(
        "stop at 10 s", "watch w: Light.theta reaches 0 rad\nstop when w")
    checked = pipeline.check(text, file="pair")
    made = language_run.run(checked.form)
    assert made.errors and made.errors[0].code == "E801"
    assert made.errors[0].message == "the run holds no coordinate named Light.theta, so this line cannot reach it."


def test_the_rod_is_listed_under_constraints_not_the_non_variational_parts():
    from simulation.language.analysis import principles
    world = principles.world_of((ROOT / "worlds/general/ROD_PENDULUM.scene").read_text(), "rod")
    sections = dict(principles.report(world))
    assert any("holonomic" in line for line in sections["Constraints"])
    assert not any("holonomic" in line for line in sections["The non-variational parts"])


def test_friction_heats_the_sheet_and_the_balance_closes():
    import math
    from simulation.mechanics import subsystems
    from simulation.language import pipeline
    from simulation.language.analysis import run as language_run
    path = ROOT / "worlds/general/FRICTION_HEATS_FLOOR.scene"
    made = language_run.run(pipeline.check(path.read_text(), file=str(path)).form)
    found = subsystems.report(made.scene.lagrangian_component().records["world"])
    sheet = found["subsystems"][0]
    assert found["closed"] and found["least_power"] >= 0.0 and sheet["entropy"] > 0.0
    # the closed form (A19.10): half-swings about -s x_f, x_f = mu g/w^2, s the direction; it sticks where k |x| <= mu m g
    g = 398600441522203.8 / 6371008.8**2
    m, k, mu, w = 0.5, 50.0, 0.3, 10.0
    x_f, x, v, turns = mu * g / w**2, 0.0, 2.0, 0
    while True:
        s = 1.0 if v > 0 else -1.0
        x, v, turns = -s * x_f + s * math.hypot(x + s * x_f, v / w), 0.0, turns + 1
        if k * abs(x) <= mu * m * g:
            break
        v = -s * 1e-300  # at rest, about to move back
    record = made.scene.lagrangian_component().records["world"]
    assert turns == 4 and abs(float(record.phase.q[0]) - x) < 1e-11 and float(record.phase.p[0]) == 0.0
    assert abs(sheet["u"] - (0.5 * m * 2.0**2 - 0.5 * k * x * x)) < 1e-9  # the mechanical loss is the sheet's U
    assert abs(sheet["t"] - (293.15 + sheet["u"] / 8.97)) < 1e-12


def test_the_grid_places_couplings_at_their_lowest_common_ancestor():
    from physics.theories import grid, tree
    newton, special = grid.Place(tree.NEWTONIAN), grid.Place(tree.SPECIAL)
    assert grid.lca(newton, special) == special
    assert grid.lca(newton, grid.Place(tree.NEWTONIAN, grid.LUMPED)) == newton
    mixed = grid.Coupling("field", "x", ("a", "b"), (newton, grid.Place(tree.QUANTUM_MECHANICS)))
    assert not mixed.derivable and "not derivable" in mixed.note
    assert not grid.domain(newton).holds({"speed": 0.3 * tree.C}, 1e-6)
    assert grid.domain(newton).holds({"speed": 1.0}, 1e-6)


def test_the_probe_hands_over_from_newtonian_to_special_relativistic():
    import math
    from simulation.language import pipeline
    from simulation.language.analysis import regime, run as language_run
    path = ROOT / "worlds/general/PROBE_PAST_POINT_THREE_C.scene"
    checked = pipeline.check(path.read_text(), file=str(path))
    made = language_run.run(checked.form)
    record = made.scene.lagrangian_component().records["world"]
    (h,) = record.handovers
    assert (h["from"], h["to"]) == ("newtonian", "special_relativistic")
    assert h["margins"][0] > 1.0 >= h["margins"][1] and abs(h["beta"] - 0.2) < 1e-3  # (v/c)^2/4 = 0.01
    # (q, p) carry over: p = F t in both theories, so the handover keeps it and v drops by 1/sqrt(1 + beta^2)
    assert abs(h["v_after"] / h["v_before"] - 1.0 / math.sqrt(1.0 + h["beta"] ** 2)) < 1e-12
    c, force, mass = 299792458.0, 1e11, 1000.0
    t = float(record.phase.t)
    exact = force * t / math.sqrt(mass**2 + (force * t / c) ** 2)  # the exact solution from rest, constant force
    vs = [float(record.system.to_state(ph).q_dot[0]) for ph in (record.phase, record.shadow, record.quarter)]
    # the window: Richardson's |R_a - R_b| (C1) plus the rounding of 3000 steps, n eps |v|
    c1 = 2.0**2 - 1.0
    r_a, r_b = vs[1] + (vs[1] - vs[0]) / c1, vs[2] + (vs[2] - vs[1]) / c1
    window = abs(r_a - r_b) + 3000 * 2.0**-52 * abs(vs[0])
    assert abs(vs[0] - exact) <= window and abs(vs[0] / c - 0.70735) < 1e-5
    assert abs(float(record.phase.p[0]) - force * t) < 1e-12 * force * t
    text = regime.validity_map(made.scene, __import__("simulation.language.analysis.principles", fromlist=["x"]).world_of(
        path.read_text(), path))
    assert "newtonian -> special_relativistic" in text and "margin 1.002 -> 0.9986" in text and "p x 1 " in text


def test_two_probes_on_a_spring_cross_alone_and_the_spring_keeps_the_balance():
    from simulation.language import pipeline
    from simulation.language.analysis import principles, regime, run as language_run
    path = ROOT / "worlds/general/PROBES_ON_A_SPRING.scene"
    made = language_run.run(pipeline.check(path.read_text(), file=str(path)).form)
    record = made.scene.lagrangian_component().records["world"]
    assert [(h["subsystem"], h["from"], h["to"]) for h in record.handovers] == [
        ("Lead", "newtonian", "special_relativistic")]
    assert record.system.kinds == ("special_relativistic", "newtonian")
    text = regime.validity_map(made.scene, principles.world_of(path.read_text(), path))
    assert "Trailer    newtonian             0       3" in text
    assert "at special-relativistic, particles (lowest common ancestor)" in text and "sum of forces 0 " in text
    jump = record.handovers[0]
    assert abs(jump["energy"][1] - jump["energy"][0]) <= 0.01 * jump["kinetic"]  # within the share: model error
    p = [float(x) for x in record.phase.p]
    assert abs(p[0] + p[2] - 1e11 * 3.0) < 1e-12 * 3e11  # sum p = F t: the spring transfers momentum and conserves the total


def test_a_forced_newtonian_probe_reports_its_stretch_out_of_domain():
    from simulation.language.analysis import regime
    text, _ = regime.map_for_program(ROOT / "worlds/general/PROBE_FORCED_NEWTONIAN.scene")
    assert "domain  Newtonian forced; share 0.01 (given)" in text
    assert "Probe      Newtonian  0.6     3" in text and "7.711e+07" in text


def test_a_spring_hands_over_with_its_force_and_peaks_below_c():
    import math
    from simulation.language import pipeline
    from simulation.language.analysis import run as language_run
    path = ROOT / "worlds/general/SPRING_PAST_POINT_THREE_C.scene"
    made = language_run.run(pipeline.check(path.read_text(), file=str(path)).form)
    record = made.scene.lagrangian_component().records["world"]
    edges = [(h["from"], h["to"]) for h in record.handovers]
    assert edges == [("newtonian", "special_relativistic"), ("special_relativistic", "newtonian"),
                     ("newtonian", "special_relativistic")]
    c = 299792458.0
    peak = max(abs(float(record.system.variants["special_relativistic"].to_state(ph).q_dot[0]))
               for _, ph, _ in record.history[100:1100])  # within the first special-relativistic stretch
    # special relativity's energy from the handover on: gamma m c^2 at the centre = sqrt(m^2 c^4 + p^2 c^2) + k x^2/2
    t1 = record.handovers[0]["step"][1]
    _, ph, _ = next(e for e in record.history if abs(e[0] - t1) < 1e-15)
    q, p = [float(x) for x in ph.q], [float(x) for x in ph.p]
    gamma = math.sqrt(1.0 + sum(x * x for x in p) / c**2) + 0.5 * 1e17 * sum(x * x for x in q) / c**2
    assert abs(peak / c - math.sqrt(1.0 - 1.0 / gamma**2)) < 1e-6
    # against the exact start (A = 1 m from rest) the Newtonian stretch's model error shows, within the share 0.01
    exact = math.sqrt(1.0 - 1.0 / (1.0 + 0.5e17 / c**2) ** 2)
    assert 1e-5 < abs(peak / c - exact) < 0.01 * exact


# ---- ideal parts (docs/project/plans/action_language.md, section 8) -------------------------------------------------


def _verified(name):
    """theory --verify on worlds/library/NAME.scene: (estimated m, measured m), read from its lines."""
    from simulation.language.analysis import regime
    text, checked = regime.verify_for_program(ROOT / f"worlds/library/{name}.scene")
    assert not checked.errors
    lines = {line.split()[0]: line.split()[1] for line in text.splitlines() if line.split()}
    return float(lines["estimated"]), float(lines["measured"])


def _turns(name, particle, axis):
    """The times at which a particle of worlds/library/NAME.scene turns along an axis (parabola through three samples)."""
    from simulation.language.analysis import regime
    path = ROOT / f"worlds/library/{name}.scene"
    made = language_run.run(pipeline.check(path.read_text(), file=str(path)).form)
    track = regime._named_track(made.scene)[particle]
    out = []
    for (t0, a), (t1, b), (_t2, c) in zip(track, track[1:], track[2:]):
        a, b, c = a[axis], b[axis], c[axis]
        if (b - a) * (c - b) < 0:
            out.append(t1 + (a - c) / (2.0 * (a - 2.0 * b + c)) * (t1 - t0))
    return out


def test_the_ideal_spring_turns_at_half_its_period_and_the_real_spring_turns_sooner():
    import math
    ideal, real = _turns("SPRING_IDEAL", "Load", 0), _turns("SPRING_HEAVY_AND_STIFFENING", "Load", 0)
    assert abs(ideal[0] - math.pi * math.sqrt(1.0 / 40.0)) < 1e-5  # pi sqrt(m/k) = 0.49673 s
    # the cubic term (frequency up 3 k3 A^2/(8 k) = 3.75%) outweighs the beads' mass (down about m_s/(6 m) = 0.83%)
    assert 0.48 < real[0] < 0.485 and 0.96 < real[1] < 0.97


def test_the_springs_edges_estimate_its_error_within_a_factor_of_two():
    estimated, measured = _verified("SPRING_IDEAL")
    assert abs(estimated - (0.05 / 6.0 + 3.0 / 8.0 * 0.1) * 0.2) < 1e-4  # (m_s/(6 m) + 3 k3 A^2/(8 k)) x 0.2 m
    assert 0.5 < measured / estimated < 2.0


def test_the_ideal_rods_edge_reads_the_bobs_speed_over_the_speed_of_sound_along_the_rod():
    import math
    from simulation.language.analysis import regime
    inference, checked = regime.for_program(ROOT / "worlds/library/ROD_PENDULUM_IDEAL.scene")
    assert not checked.errors
    (row,) = [r for r in inference.rows if r[1] == "v/c_s"]
    # the bob at the bottom: omega^2 = 2 g (1 - cos 60) sum(m r) / sum(m r^2) for the beads of 0.15 kg at 1/3 and
    # 2/3 m and the bob of 1 kg at 1 m; c_s = L sqrt(k / m_rod) = sqrt(10^4 / 0.3) m/s
    g = 9.81
    v = math.sqrt(2.0 * g * 0.5 * 1.15 / (1.0 + 0.15 * 5.0 / 9.0))
    assert abs(row[2] - v / math.sqrt(1e4 / 0.3)) < 0.0002


def test_the_real_rod_stretches_by_its_tension_over_its_stiffness_and_swings_slower():
    import math
    from simulation.language.analysis import regime
    path = ROOT / "worlds/library/ROD_PENDULUM_STRETCHING.scene"
    made = language_run.run(pipeline.check(path.read_text(), file=str(path)).form)
    track = regime._named_track(made.scene)["Bob"]
    # at the bottom the rod holds the bob's weight and its swing, about m (g + v^2/L) = 20 N, over k = 10^4 N/m
    assert 0.002 < max(math.hypot(*x) for _, x in track) - 1.0 < 0.0035
    crossings = [t0 + a[0] / (a[0] - b[0]) * (t1 - t0) for (t0, a), (t1, b) in zip(track, track[1:]) if a[0] * b[0] < 0]
    assert 0.5225 < crossings[0] < 0.5231  # the ideal rod's bob passes the bottom at 0.52211 s


def test_the_rigid_box_slides_as_one_body_and_its_edge_reads_its_speed_over_the_speed_of_sound_across_it():
    import math
    from simulation.language.analysis import regime
    inference, checked = regime.for_program(ROOT / "worlds/library/BOX_RIGID.scene")
    assert not checked.errors
    (row,) = [r for r in inference.rows if r[1] == "v/c_s"]
    v = 0.5 + 9.82 * math.sin(math.radians(30)) * 0.7  # the box's speed at 0.7 s, from 0.5 m/s at g sin 30
    assert abs(row[2] - v / (0.2 * math.sqrt(2e4 / 2.0))) < 0.001  # c_s = side sqrt(k / m) = 20 m/s
    path = ROOT / "worlds/library/BOX_RIGID.scene"
    made = language_run.run(pipeline.check(path.read_text(), file=str(path)).form)
    track = regime._named_track(made.scene)
    front, top = track["Front"][-1][1], track["TopFront"][-1][1]
    assert abs(math.dist(front, top) - 0.2) < 1e-12  # the corners keep their places on the box


_EDGE = """scene "A bead slides off a table's edge"
  no_evidence "a bead on a table with no friction, no air"

tier 10

axes 2
step 0.001 s
planet earth
theory newtonian

body Bead
  mass 1 kg
  place (-0.05 m, 0 m)
  velocity (1 m/s, 0 m/s)
constraint table larger(Bead.y, Bead.x) at_least 0 m

stop at 0.1 s
"""


def test_a_bead_held_on_a_tables_top_leaves_the_edge_with_its_speed():
    from simulation.language.analysis import regime
    made = language_run.run(pipeline.check(_EDGE, file="edge.scene").form)
    (t, (x, y)) = regime._named_track(made.scene)["Bead"][-1]
    # decision I13: past the corner the held constraint lets go unprojected; the bead keeps 1 m/s along x and falls
    # for 0.05 s: y = -g (0.05 s)^2 / 2
    assert abs(t - 0.1) < 1e-12 and abs(x - 0.05) < 1e-9
    assert abs(y + 0.5 * 9.82 * 0.05**2) < 2e-5
    assert not made.scene.lagrangian_component().records["world"].system.impacts


def test_the_ideal_chains_pull_steps_up_by_a_quarter_of_its_weight_as_each_link_passes_the_edge():
    import math
    from simulation.language.analysis import regime
    inference, checked = regime.for_program(ROOT / "worlds/library/CHAIN_IDEAL.scene")
    assert not checked.errors
    (row,) = [r for r in inference.rows if r[1] == "1/N"]
    assert row[2] == 0.25
    path = ROOT / "worlds/library/CHAIN_IDEAL.scene"
    made = language_run.run(pipeline.check(path.read_text(), file=str(path)).form)
    track = regime._named_track(made.scene)["Link2"]
    reached = next(t for t, x in track if x[0] > -1e-9)
    # the leading link passes the edge at 0.1 s at 0.5 m/s; then g/4 for the quarter length: 0.25 = v t + g t^2 / 8
    g = 9.82
    t = (-0.5 + math.sqrt(0.25 + g / 8.0)) / (g / 4.0)
    assert abs(reached - (0.1 + t)) < 0.0015


def test_the_table_pulleys_block_falls_short_of_the_ideal_by_the_strings_and_wheels_inertia():
    from simulation.language.analysis import regime
    estimated, measured = _verified("TABLE_PULLEY_IDEAL")
    # m_s/m = 0.05/1.5 and I/(m r^2) = 1e-4/(0.05^2 x 1.5), times the extent (block to load)
    assert abs(estimated / (0.05 / 1.5 + 1e-4 / (0.0025 * 1.5)) - 1.23) < 0.01
    assert 0.012 < measured < 0.017
    path = ROOT / "worlds/library/TABLE_PULLEY_IDEAL.scene"
    made = language_run.run(pipeline.check(path.read_text(), file=str(path)).form)
    (t, (x, _y)) = regime._named_track(made.scene)["Block"][-1]
    assert abs(x + 0.8 - 0.5 * (0.5 * 9.82 / 1.5) * t**2) < 2e-4  # a = m2 g / (m1 + m2)


def test_the_movable_pulley_halves_the_counterweights_burden_and_its_wheels_slow_it_by_their_share():
    from simulation.language.analysis import regime
    estimated, measured = _verified("DOUBLE_PULLEY_IDEAL")
    share = 5.0 * 2e-4 / (0.05**2 * (2.0 + 4.0 * 1.2))  # 5 I/r^2 over m_l + 4 m_c
    assert abs(estimated / share - 0.597) < 0.002  # the extent: the counterweight's drop and the gap to the load
    # the counterweight's drop at 1 s, ideal minus heavy: (2 m_c - m_l) g t^2 [1/6.8 - 1/7.2] = 0.0321 m
    assert abs(measured - 0.4 * 9.82 * (1.0 / 6.8 - 1.0 / 7.2)) < 2e-4
    path = ROOT / "worlds/library/DOUBLE_PULLEY_IDEAL.scene"
    made = language_run.run(pipeline.check(path.read_text(), file=str(path)).form)
    track = regime._named_track(made.scene)
    rise, drop = track["Load"][-1][1][1] + 1.0, -0.5 - track["Counter"][-1][1][1]
    assert abs(drop - 2.0 * rise) < 1e-12 and abs(rise - 0.5 * 0.4 * 9.82 / 6.8) < 2e-4


def test_each_edge_of_the_spring_alone_estimates_its_error_within_a_factor_of_three(tmp_path):
    from simulation.language.analysis import regime
    text = (ROOT / "worlds/library/SPRING_IDEAL.scene").read_text()
    for binding, share in (("cubic = 0 N/m^3", 0.05 / 6.0), ("m_spring = 0.005 kg", 0.005 / 6.0 + 3.0 / 8.0 * 0.1)):
        path = tmp_path / "SPRING_ONE_EDGE.scene"
        path.write_text(text.replace("include spring\n", f"include spring with {binding}\n"))
        report, checked = regime.verify_for_program(path)
        assert not checked.errors
        lines = {line.split()[0]: float(line.split()[1]) for line in report.splitlines()
                 if line.split()[:1] in (["estimated"], ["measured"])}
        assert abs(lines["estimated"] - share * 0.2) < 1e-5  # the share times the extent, 0.2 m
        assert 1.0 < lines["measured"] / lines["estimated"] < 3.0


def test_verify_warns_where_the_resolved_run_leaves_the_motion(tmp_path):
    from simulation.language.analysis import regime
    text = (ROOT / "worlds/library/SPRING_IDEAL.scene").read_text()
    path = tmp_path / "SPRING_LIGHT.scene"
    # beads of 5e-5 kg on segments of 120 N/m ring at about 2190 rad/s: the step of 1 ms diverges
    path.write_text(text.replace("include spring\n", "include spring with m_spring = 0.0001 kg\n"))
    report, checked = regime.verify_for_program(path)
    assert not checked.errors
    assert "warning    the resolved run left the motion" in report
    report, _ = regime.verify_for_program(ROOT / "worlds/library/SPRING_IDEAL.scene")
    assert "warning" not in report.split("ideal parts")[1]
