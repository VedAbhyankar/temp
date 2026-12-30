"""Ergonomics checks for optional SI units (`scalar <unit>`) on general solver constructs."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from simulation.language import pipeline
from simulation.language.analysis import run as lang_run


def test_acoustic_accepts_bare_floats_and_si_units_identically():
    bare = """scene "Room Bare"
axes 2
step 5e-5 s
stop at 2e-4 s
acoustic_box R
  nx 12
  ny 12
  sound_speed 343.0
  length 1.0
ask e = R.energy
"""
    units = """scene "Room SI"
axes 2
step 5e-5 s
stop at 2e-4 s
acoustic_box R
  nx 12
  ny 12
  sound_speed 343 m/s
  length 100 cm
ask e = R.energy
"""
    c_bare = pipeline.check(bare, file="bare.scene")
    c_units = pipeline.check(units, file="units.scene")
    assert not c_bare.errors, c_bare.errors
    assert not c_units.errors, c_units.errors
    r_bare = lang_run.run(c_bare.form)
    r_units = lang_run.run(c_units.form)
    assert r_bare.ok and r_units.ok
    e_bare = float(r_bare.scene._general_solvers["R"].solver.energy())
    e_units = float(r_units.scene._general_solvers["R"].solver.energy())
    assert abs(e_bare - e_units) <= 1e-12 * max(1.0, abs(e_bare))


def test_elastic_and_fluid_accept_si_units():
    src = """scene "Granite SI"
axes 2
step 4e-6 s
stop at 2e-5 s
elastic_solid Slab
  nx 12
  ny 12
  length 1.0 m
  density 2700 kg/m^3
  lame_lambda 5.0e10 Pa
  lame_mu 2.6e10 Pa
  boundary periodic
ask cp = Slab.p_speed
"""
    chk = pipeline.check(src, file="granite.scene")
    assert not chk.errors, chk.errors
    ran = lang_run.run(chk.form)
    assert ran.ok, ran.errors


def test_wrong_unit_on_scalar_slot_still_fails_E401():
    bad = """scene "Bad Room"
axes 2
step 5e-5 s
stop at 2e-4 s
acoustic_box R
  nx 12
  ny 12
  sound_speed 343 kg
  length 5 s
ask e = R.energy
"""
    chk = pipeline.check(bad, file="bad.scene")
    assert [e.code for e in chk.errors] == ["E401", "E401"]
