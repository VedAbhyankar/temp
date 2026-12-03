"""A program of the new language opens in the sandbox (viz/programs.py, simulation/language/run.py's build).

BALL_DROP and HUYGENS_SECOND open offscreen: each Scene is installed with its bodies and its stop, the preset carries the
program's name, tier and stop, and a program with an error leaves the scene shown and says the error in the message
area as the checker prints it. Only the calls are made here; the runs are checked by tools/world.py run.
"""

import os

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
QtWidgets = pytest.importorskip("PySide6.QtWidgets")

from registry_checks import ROOT  # noqa: E402
from simulation.language import run as R  # noqa: E402

EXAMPLES = ROOT / "worlds" / "examples"
BROKEN = """language 1
scene "Broken"
axes 2
body Ball
  mass 1 kg
  x (0, 20) m
stop when landing
"""


@pytest.fixture(scope="module")
def app():
    return QtWidgets.QApplication.instance() or QtWidgets.QApplication([])


@pytest.fixture
def window(app):
    from viz.app import SandboxWindow

    sandbox = SandboxWindow()
    yield sandbox
    sandbox.pause()
    sandbox.close()


def test_the_ball_drop_program_is_built_with_its_body_and_its_stop(window):
    path = EXAMPLES / "BALL_DROP.scene"
    assert window.open_program(path)
    assert [body.name for body in window.scene.objects()] == ["Ball"]
    assert window.scene.stop is not None
    assert window.preset.name == "Ball dropped from 20 m"
    assert window.preset.stop == "stop when w1"
    assert window.preset.tier == "0"


def test_the_huygens_second_program_is_built_with_its_body_and_its_stop(window):
    path = EXAMPLES / "HUYGENS_SECOND.scene"
    assert window.open_program(path)
    assert [body.name for body in window.scene.objects()] == ["Ball"]
    assert window.scene.stop is not None
    assert window.preset.name.startswith("A body's fall in the first second")
    assert window.preset.stop == "stop when landing"
    assert window.preset.focus == "Ball"
    assert window.last_message == f"Opened the program {path.name}."


def test_a_refused_program_keeps_the_scene_and_names_the_error(window, tmp_path):
    assert window.open_program(EXAMPLES / "HUYGENS_SECOND.scene")
    shown = window.scene
    broken = tmp_path / "BROKEN.scene"
    broken.write_text(BROKEN, encoding="utf-8")
    assert not window.open_program(broken)
    assert window.scene is shown
    assert window.last_error.startswith(f"{broken}:7:11-17: error E305: landing is no name this program declares.")
    assert "help: declare a watch landing." in window.last_error


def test_the_record_reads_the_program_without_running_it():
    text = (EXAMPLES / "HUYGENS_SECOND.scene").read_text(encoding="utf-8")
    built = R.build(text, file="HUYGENS_SECOND.scene", folder=EXAMPLES)
    assert built.ok and not built.errors
    assert built.record.name.startswith("A body's fall")
    assert built.record.tier == "0"
    assert built.record.axes == 2
    assert built.record.watches == ("landing",)
    questions = [(q.kind, q.label) for q in built.record.asks]
    assert questions == [("arith", "fall"), ("window", "time"), ("evidence", None)]
    assert built.record.stop == "stop when landing"
    assert built.scene.time.value == 0  # made, not run


def test_a_file_without_the_language_line_is_not_the_new_language():
    from simulation.language.pipeline import is_language_1

    assert is_language_1("language 1\nscene \"x\"\n")
    assert not is_language_1("scene \"x\"\nlanguage 1\n")


def test_a_presets_own_program_opens_with_its_explainer_and_the_program_below_it(window):
    assert window.open_program(ROOT / "worlds" / "tier1" / "CLIMB_IN_A_CROSSWIND.scene")
    shown = window.explainer.browser.toPlainText()
    assert shown.index("The question") < shown.index("Where the model stops") < shown.index("The program")
    assert "worlds/tier1/CLIMB_IN_A_CROSSWIND.scene, the program this scene is built from" in shown
    assert window.preset.description.startswith("Climbing at")


@pytest.mark.parametrize("key", ["BALL_DROP", "LAUNCH_45"])
def test_a_preset_opened_from_the_menu_shows_its_program_where_the_recipe_was(window, key):
    from simulation import presets

    window.load_preset(key)
    shown = window.explainer.browser.toPlainText()
    assert "Build it yourself" not in shown and "scene.add_object" not in shown
    assert shown.index("Try") < shown.index("The program") < shown.index("Sources")
    assert f"worlds/tier{presets.find_preset(key).tier}/{key}.scene" in shown


def test_a_program_of_no_preset_keeps_the_compilers_text_alone(window):
    assert window.open_program(EXAMPLES / "HUYGENS_SECOND.scene")
    shown = window.explainer.browser.toPlainText()
    assert "The program, as the compiler read it" in shown and "The question" not in shown
