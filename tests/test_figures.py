"""The figures' library and the two figures: every shape renders valid SVG, labels never overlap,
a figure's caption and names are required, and each stored SVG is the script's current output.

Derivation and conventions: figures/README.md.
"""

import math
import wave
import xml.etree.ElementTree as ET

import pytest

from figures.forces_add import make as forces_add
from figures.lib import bodies, marks, sound, style
from figures.lib.canvas import Canvas
from figures.lib.caption import Caption
from figures.lib.geometry import Box, Frame, P
from figures.lib.motion import moving_dot
from figures.newtons_mountain import make as newtons_mountain

SVG = "{http://www.w3.org/2000/svg}"
MAGNITUDES = style.Magnitudes(1.0, 10.0, "N")


def _canvas():
    return Canvas(400, 300, "a test figure")


def _arrow(c):
    marks.arrow(c, P(60, 200), P(160, 120), "force", origin="bob")


def _vector(c):
    marks.vector(c, P(150, 200), {"components": [{"value": 3.0}, {"value": 4.0}]}, 10, MAGNITUDES, "v")


def _reference(c):
    marks.reference_line(c, P(50, 50), P(200, 150), "guide", label=True)


def _angle(c):
    marks.angle_arc(c, P(100, 200), 0.0, 1.0, 30.0, "angle")


def _dimension(c):
    marks.dimension_line(c, P(50, 250), P(250, 250), "200 m")


def _scale(c):
    marks.scale_bar(c, P(20, 280), 60.0, "1 m")


def _exaggeration(c):
    marks.exaggeration(c, P(150, 150), 100, ["the drawn value", "the true value"])


def _axes(c):
    frame = Frame(Box(40, 40, 300, 260), (0, 10), (0, 10))
    marks.axes(c, frame, [(0, "0"), (10, "10")], [(0, "0"), (10, "10")], "x (m)", "y (m)")


def _colour(c):
    marks.colour_bar(c, P(100, 280), MAGNITUDES, [(1.0, "1 N"), (10.0, "10 N")], length=120.0, title="N")


def _origin(c):
    marks.origin_name(c, P(200, 200), "bob", away=(1, -1))


def _angle_arc_label(c):
    marks.angle_arc(c, P(300, 200), 0.0, -1.0, 25.0, "-57°")


def _bodies(c):
    bodies.point(c, P(40, 40), "dot", label=True)
    bodies.disc(c, P(120, 60), 18.0, "disc", label=True)
    bodies.rectangle(c, P(200, 60), 40.0, 20.0, "block", angle=0.3, label=True)
    bodies.hemisphere(c, P(300, 200), 40.0, "hill", label=True)
    bodies.ground(c, P(20, 230), P(380, 230), name="ground", label=True)


def _spring_rope(c):
    bodies.spring(c, P(40, 120), P(200, 120), "spring", label=True)
    bodies.rope(c, P(40, 160), P(200, 160), "rope", label=True)


SHAPES = [
    _arrow, _vector, _reference, _angle, _dimension, _scale, _exaggeration, _axes, _colour,
    _origin, _angle_arc_label, _bodies, _spring_rope,
]  # fmt: skip


@pytest.mark.parametrize("draw", SHAPES, ids=lambda f: f.__name__)
def test_each_shape_renders_valid_svg(draw):
    c = _canvas()
    draw(c)
    root = ET.fromstring(c.svg())
    assert root.tag == SVG + "svg"
    left, top, width, height = (float(v) for v in root.get("viewBox").split())
    assert width > 0 and height > 0
    assert len(list(root.iter())) > 3, "the shape drew something"
    assert c.overlaps() == [], "its labels overlap nothing"
    for box, _ in c.texts:  # the frame holds every label, with the margin around it
        assert box.left >= left and box.top >= top and box.right <= left + width and box.bottom <= top + height


def test_the_frame_fits_the_drawing_with_a_margin():
    c = _canvas()
    _arrow(c)
    left, top, width, height = (float(v) for v in ET.fromstring(c.svg()).get("viewBox").split())
    assert width < 400 and height < 300, "a small shape does not fill the page"
    assert width > 100 and height > 50


def test_units_are_set_with_superscripts():
    assert style.typeset("m/s^2") == "m/s²"
    assert style.typeset("kg m^-1") == "kg m⁻¹"
    c = _canvas()
    c.text(P(20, 40), "9.8 m/s^2")
    assert c.texts[0][1] == "9.8 m/s²"


def test_a_moving_dot_animates_along_its_points():
    c = _canvas()
    extra = moving_dot([P(10, 10), P(100, 50), P(200, 10)], 2.0)
    root = ET.fromstring(c.svg(extra))
    animations = [e for e in root.iter(SVG + "animate")]
    assert len(animations) == 2 and all(a.get("dur") == "2s" for a in animations)


def test_the_wav_file_holds_the_samples_at_16_bits(tmp_path):
    samples = [math.sin(2 * math.pi * k / 50) for k in range(500)]
    path = sound.write_wav(tmp_path / "tone.wav", samples)
    with wave.open(str(path), "rb") as read:
        assert (read.getnchannels(), read.getsampwidth(), read.getframerate()) == (1, 2, sound.RATE)
        assert read.getnframes() == len(samples)


def test_an_arrow_without_a_name_is_refused():
    with pytest.raises(ValueError, match="named"):
        marks.arrow(_canvas(), P(10, 10), P(90, 90), "")


def test_a_mark_named_nowhere_is_refused_at_write(tmp_path):
    c = _canvas()
    marks.reference_line(c, P(10, 10), P(90, 90), "guide")  # unlabelled, and absent from the key
    caption = Caption("idea", "Look at the guide.", "shows", "source")
    with pytest.raises(ValueError, match="named nowhere"):
        c.write(tmp_path / "x.svg", caption)


def test_a_text_drawn_across_a_later_line_is_found():
    c = _canvas()
    c.text(P(50, 100), "a label", size=style.TEXT)
    c.avoid_segment(P(0, 100), P(200, 100))  # a line drawn after the label
    assert c.overlaps(), "the label and the line cross"


def test_overlapping_labels_are_refused_at_write(tmp_path):
    c = _canvas()
    c.text(P(50, 100), "first label")
    c.text(P(55, 102), "second label")
    caption = Caption("idea", "Look at the labels.", "shows", "source")
    with pytest.raises(ValueError, match="overlapping text"):
        c.write(tmp_path / "x.svg", caption)


def test_a_caption_says_what_to_look_at():
    with pytest.raises(ValueError, match="Look at"):
        Caption("idea", "Find the arrow.", "shows", "source")


def _labels_in_page(canvas):
    return all(box.inside(canvas.page) for box, _ in canvas.texts)


@pytest.mark.parametrize("module", [newtons_mountain, forces_add], ids=["newtons_mountain", "forces_add"])
def test_a_figure_has_no_overlapping_labels_and_all_labels_on_the_page(module):
    canvas, caption = module.build()
    assert canvas.overlaps() == []
    assert _labels_in_page(canvas)
    assert caption.text()


@pytest.mark.parametrize("module", [newtons_mountain, forces_add], ids=["newtons_mountain", "forces_add"])
def test_the_stored_svg_is_the_scripts_current_output(module):
    canvas, caption = module.build()
    stored = module.OUT.read_text(encoding="utf-8")
    assert stored == canvas.svg("", caption), f"run: python3 -m {module.__name__}"
