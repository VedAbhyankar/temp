"""The showcase's magnetic bottle: a charge's path and its guiding centre's readings (simulation/observables/gyration_readings.py),
the principles sections of the guiding centre and of magnetic charge, and the film's `plot` line and quoted names."""

import math

from simulation.observables import gyration_readings as gyration
from simulation.language.lowering import film
from simulation.language import pipeline
from simulation.language.analysis import principles_magnetic
from simulation.language.analysis import run as language_run

ELECTRON = """
  charge -1.602176634e-19 C
  mass 9.1093837139e-31 kg"""

MIRROR = """scene "A short mirror"
tier 11a
axes 3
step 5e-09 s
electrostatics off

loop "Coil 1"
  centre (0.0 m, 0.0 m, -0.8577 m)
  radius 0.5 m
  current 1000.0 A
  axis (0.0, 0.0, 1.0)
loop "Coil 2"
  centre (0.0 m, 0.0 m, 0.8577 m)
  radius 0.5 m
  current 1000.0 A
  axis (0.0, 0.0, 1.0)

body "Held"{e}
  place (0.043043 m, 0.132471 m, 0.0 m)
  velocity (-2066386.42 m/s, 671409.65 m/s, -1521360.01 m/s)
body "Lost"{e}
  place (0.033983 m, -0.10459 m, 0.0 m)
  velocity (524476.38 m/s, 170412.7 m/s, -2594448.7 m/s)

stop at 6e-07 s
""".format(e=ELECTRON)


def _run(text):
    checked = pipeline.check(text, file="mirror.scene")
    assert not checked.errors, checked.errors
    return language_run.run(checked.form).scene


def test_a_sample_in_a_uniform_field_gives_mu_the_pitch_and_the_centre():
    m, q, b = 9.1093837139e-31, -1.602176634e-19, 1e-3
    v = (0.0, 3e6, 4e6)
    found = gyration.sample(0.0, (0.1, 0.0, 0.0), v, (0.0, 0.0, b), m, q)
    assert math.isclose(found["mu"], m * 9e12 / (2.0 * b))
    assert math.isclose(found["pitch"], math.atan2(3.0, 4.0))
    assert math.isclose(found["r_L"], m * 3e6 / (abs(q) * b))
    # the centre lies one gyroradius from the charge, across v and B
    assert math.isclose(math.dist(found["centre"], (0.1, 0.0, 0.0)), found["r_L"])


def test_the_mirror_holds_the_charge_outside_the_loss_cone_and_loses_the_one_inside():
    scene = _run(MIRROR)
    ids = {o.name: o.id for o in scene.objects()}
    held = gyration.outcome(scene, ids["Held"], 0.01)
    lost = gyration.outcome(scene, ids["Lost"], 0.01)
    assert 4.0 < held["mirror"]["ratio"] < 4.2  # Bm / B0 on the line 0.1 m off the axis
    assert math.isclose(math.degrees(held["mirror"]["loss_cone"]), 29.5, abs_tol=0.2)
    assert held["predicted"] == "trapped" and held["run"] == "held" and held["turns"] >= 1
    assert lost["predicted"] == "lost" and lost["run"] == "lost" and lost["turns"] == 0
    mu0, low, high, _mean = held["mu"]
    assert (high - low) / mu0 < 0.1  # the adiabatic invariant swings within a gyration by a few per cent
    assert 0.0 < held["r_L"] / held["scale"] < 0.3  # L_B read where the guiding centre goes: the regime holds
    lines = principles_magnetic.guiding_centre(scene)
    assert any("held (as predicted)" in line for line in lines)
    assert any("lost (as predicted)" in line for line in lines)
    assert principles_magnetic.monopole(scene) is None


def test_with_a_pole_alone_the_angular_momentum_with_the_field_s_part_is_kept():
    text = """scene "A pole"
tier 11a
bend A11.9 off
axes 3
step 1.04397e-10 s
electrostatics off

monopole Pole
  place (0.0 m, 0.0 m, 0.0 m)
  strength 1000.0 m A
body Proton
  charge 1.602176634e-19 C
  place (0.01 m, 0.0 m, 0.0 m)
  velocity (0.0 m/s, 100000.0 m/s, 0.0 m/s)
  mass 1.67262192595e-27 kg

stop at 3e-08 s
"""
    scene = _run(text)
    rows = principles_magnetic.monopole(scene, rows_only=True)
    assert [label for _name, label, _reach, _drift in rows] == ["x", "y", "z"]
    for _name, _label, reach, drift in rows:
        assert drift < 1e-3 * max(reach, 1e-30)  # m r x v swings; J = m r x v - (q mu0 g / 4 pi) r_hat does not
    assert max(reach for *_rest, reach, _drift in rows) > 1e-24


def test_the_plot_line_and_a_quoted_name_in_a_caption():
    text = MIRROR + """
film fps 30 size 640 x 360
shot layout space from 0 s to 6e-07 s seconds 4
  camera orbit around (0 m, 0 m, 0 m) radius 3 m from -60 deg to 0 deg
  plot v_parallel over z
caption at 1 s "mu is {'Held'.mu}; the cone is {'Held'.loss_cone}."
"""
    checked = pipeline.check(text, file="mirror.scene")
    assert not checked.errors, checked.errors
    assert checked.form.film.shots[0].view["plot"] == {"x": "z", "y": "v_parallel"}
    assert film.caption_quotes("{'Electron, 55°'.mu} and {Muon.F}") == [("Electron, 55°", "mu"), ("Muon", "F")]
    bad = pipeline.check(text.replace("plot v_parallel over z", "plot colour over z"), file="mirror.scene")
    assert any(e.code == "E413" for e in bad.errors)
