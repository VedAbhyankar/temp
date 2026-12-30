"""The film statements of the scene language (section 3.9 of docs/project/plans/language_spec.md, note 153).

The checks: the layout words are the layouts of viz/film; a film statement lowers into the form's `film` section and adds no
Scene call; the form's JSON holds the film and reads back; the printer writes the film group last and its output
parses to the same tree; and a program renders, through `render_form`, a film and its stills.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from simulation.language.lowering import film as film_module  # noqa: E402
from simulation.language.lowering import form as F  # noqa: E402
from simulation.language import pipeline  # noqa: E402

BODY = """scene "A launch, filmed"

tier 1

axes 2
step 0.001 s

body Ball
  place (0.0, 0.0) m
  velocity polar(20 m/s, 45 deg)
  acceleration (0.0 m/s^2, -surface_pull(earth))

watch landing: Ball.y reaches 0.0 m

stop when landing
"""
FILM = """
film fps 6 size 320 x 180
shot layout plane from 0 s to 2.9 s seconds 1
caption at 0 s "A ball leaves the ground."
still at 0.5 s
"""


def _check(text):
    return pipeline.check(text, file="film.scene")


def test_the_layout_words_are_the_layouts_of_viz_film():
    from viz.film.layouts import LAYOUT_NOTES, LAYOUTS

    assert tuple(film_module.layout_name(word) for word in film_module.LAYOUTS) == tuple(LAYOUTS)
    assert set(LAYOUT_NOTES) == set(LAYOUTS)


def test_a_film_lowers_into_its_own_section_and_adds_no_scene_call():
    plain, filmed = _check(BODY), _check(BODY + FILM)
    assert not filmed.errors
    assert plain.form.film is None
    assert filmed.form.calls == plain.form.calls
    film = filmed.form.film
    assert (film.fps, film.size) == (6, (320, 180))
    assert [s.layout for s in film.shots] == ["plane"]
    assert film.shots[0].end.value == 2.9 and film.shots[0].seconds == "1.0"
    assert [c.text for c in film.captions] == ["A ball leaves the ground."]
    assert [s.at.value for s in film.stills] == [0.5]


def test_the_form_json_holds_the_film_and_reads_back():
    form = _check(BODY + FILM).form
    assert F.form_from_json(F.form_to_json(form)) == form
    assert F.form_from_json(F.form_to_json(_check(BODY).form)).film is None


def test_the_printer_writes_the_film_last_and_the_program_is_stable():
    text = pipeline.format_text(BODY + FILM.replace("still at 0.5 s\n", "") + "still at 0.5 s\n", "film.scene")
    assert text.endswith('film fps 6 size 320 x 180\nshot layout plane from 0 s to 2.9 s seconds 1\n'
                         'caption at 0 s "A ball leaves the ground."\nstill at 0.5 s\n')
    assert pipeline.format_text(text, "film.scene") == text


def test_a_part_holds_no_film_statement():
    part = 'part "A part"\nfilm fps 30\n'
    found = pipeline.check(part, file="part.scene").errors
    assert [e.code for e in found] == ["E202"]


def test_the_default_film_is_one_plane_shot_over_the_run():
    form = _check(BODY).form
    film = film_module.film_dict(form, 2.882)
    assert film["fps"] == 60 and film["size"] == (1920, 1080)  # DEFAULTS: 60 fps since the films moved to it
    assert film["shots"] == [{"layout": "plane", "clock": (0.0, 2.882), "seconds": 24.0}]


def test_field3d_layout_checks_lowers_roundtrips_and_formats():
    field_scene = """scene "A 3D cavity, filmed"

tier 10

axes 3
step 0.01 s
stop at 1.5 s

fluid_box Cavity
  nx 12
  ny 12
  viscosity 0.02
  lid_speed 1.0
  length 1.0

film fps 30 size 1280 x 720
shot layout field3d from 0 s to 1.5 s seconds 30
  camera orbit around (0, 0, 0) m radius 20 m from -40 deg to 60 deg elevation 32 deg to 24 deg
  camera ease in_out
caption at 0 s "3D field surface."
still at 10 s
"""
    checked = _check(field_scene)
    assert not checked.errors, checked.errors
    form = checked.form
    assert [s.layout for s in form.film.shots] == ["field3d"]
    assert form.film.shots[0].seconds == "30.0"
    assert F.form_from_json(F.form_to_json(form)) == form
    formatted = pipeline.format_text(field_scene, "film.scene")
    assert pipeline.format_text(formatted, "film.scene") == formatted


def test_a_program_renders_a_film_and_its_stills(tmp_path):
    from scene_tools import render

    program = tmp_path / "launch.scene"
    program.write_text(BODY + FILM, encoding="utf-8")
    form = _check(BODY + FILM).form
    result = render.render_form(form, tmp_path / "out", program=str(program))
    out = tmp_path / "out"
    from viz.film.recorder import END_SECONDS, TITLE_SECONDS

    cards = round(TITLE_SECONDS * 6) + round(END_SECONDS * 6)  # the title and end cards around the shot's 6 frames
    assert result["frames"] == 6 + cards and (out / "film.mp4").stat().st_size > 0
    assert [p.name for p in (out / "stills").iterdir()] == ["still_000.50s.png"]
    assert (out / "launch.scene").exists() and (out / "run.log").exists()
    assert "Program: launch.scene" in (out / "README.md").read_text(encoding="utf-8")
