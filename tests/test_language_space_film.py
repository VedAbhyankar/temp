"""The view lines of a space shot (camera, frame, split, table) and the quotes of a caption: checked and lowered into
the form's film (simulation/language/lowering/film.py, read_view)."""

from simulation.language import pipeline

HEAD = """scene "A wire, filmed"
tier 13b
axes 3
step 2e-12 s
bend A13.25 30000 m/s

lattice_wire "Wire"
  charge 1.602176634e-19 C
  spacing 1e-06 m
  rings 11
  around 4
  radius 4e-07 m
  drift 20000 m/s

body "Muon"
  sources off
  charge -1.602176634e-19 C
  mass 1.883531627e-28 kg
  place (0 m, 3.2e-06 m, 0 m)
  velocity (20000 m/s, 0 m/s, 0 m/s)

stop at 2e-11 s

film fps 30 size 640 x 360
"""


def _check(film):
    return pipeline.check(HEAD + film, file="space.scene")


def test_the_view_lines_lower_into_the_shots_view():
    checked = _check("""shot layout space from 0 s to 2e-11 s seconds 4
  camera orbit around (0 m, 1e-06 m, 0 m) radius 2.6e-05 m from -60 deg to 8 deg elevation 22 deg to 9 deg
  camera ease in_out
shot layout space from 0 s to 1e-11 s seconds 3
  camera follow "Muon" offset (-6e-06 m, 3.2e-06 m, 8.5e-06 m)
  frame lab to rest of "Muon"
shot layout space from 0 s to 1e-11 s seconds 3
  split lab | rest of "Muon"
  table frames of "Muon"
caption at 1 s "The push: {Muon.F}; the wire carries {Wire.net}."
""")
    assert not checked.errors, checked.errors
    first, second, third = (shot.view for shot in checked.form.film.shots)
    orbit = first["camera"][0]
    assert orbit["move"] == "orbit" and abs(orbit["radius"] - 2.6e-5) < 1e-18
    assert abs(orbit["to"] - 8.0 * 3.141592653589793 / 180.0) < 1e-12 and first["ease"] == "in_out"
    assert second["frame"] == {"from": {"kind": "lab"}, "to": {"kind": "rest", "of": "Muon"}}
    assert second["camera"][0]["offset"] == [-6e-06, 3.2e-06, 8.5e-06]
    assert third["split"] == [{"kind": "lab"}, {"kind": "rest", "of": "Muon"}] and third["table"] == "Muon"


def test_a_split_of_two_worlds_names_two_programs_and_holds_for_the_film():
    import sys
    from pathlib import Path

    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
    from scene_tools import render
    from simulation.language.lowering import film as film_module

    checked = _check("""shot layout space from 0 s to 1e-11 s seconds 3
  split world "LEFT.scene" | world "RIGHT.scene"
  camera follow "Muon"
shot layout space from 1e-11 s to 2e-11 s seconds 3
  camera follow "Muon"
""")
    assert not checked.errors, checked.errors
    first, second = (shot.view for shot in checked.form.film.shots)
    assert first["worlds"] == ["LEFT.scene", "RIGHT.scene"] and second["worlds"] is None
    film = film_module.film_dict(checked.form, 0.0)
    assert render._split_worlds(film) == ["LEFT.scene", "RIGHT.scene"]
    from viz.film import split

    half = split.side_film({**film, "size": (1920, 1080)}, [(1.0, "its own")])
    assert half["size"] == (960, 1080) and half["captions"] == [(1.0, "its own")] and not half["title"]
    assert all(shot["view"]["worlds"] is None for shot in half["shots"])
    assert [s["clock"] for s in half["shots"]] == [s["clock"] for s in film["shots"]]


def test_a_view_line_needs_the_space_layout():
    checked = _check("""shot layout plane from 0 s to 2e-11 s seconds 4
  frame rest of "Muon"
""")
    assert any(e.code == "E413" for e in checked.errors)


def test_an_orbit_takes_angles_and_a_quote_takes_a_known_reading():
    checked = _check("""shot layout space from 0 s to 2e-11 s seconds 4
  camera orbit around "Muon" radius 2.6e-05 m from 1 m to 8 deg
caption at 1 s "{Muon.colour}"
""")
    messages = [e.message for e in checked.errors]
    assert any("an orbit's first bearing is an angle" in m for m in messages)
    assert any("{Muon.colour}" in m for m in messages)
