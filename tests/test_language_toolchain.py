"""The toolchain (docs/language/tools/toolchain.md): compile, link, build and the .world artifact, and its three targets.

Golden cases of the link codes E706, E707 and E715: an object file in tests/language/golden_link/ (a compiled program with
one external made unresolvable) and the link's output, `.out`. `python tests/test_language_toolchain.py` writes them again.
Build determinism: the same source and the same engine give the same bytes. Run from the artifact: its answers equal the
source's bit for bit, with the source deleted and with simulation/datasets closed. The sandbox opens it headless.
"""

from __future__ import annotations

import json
import os
import shutil
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT))

import world  # noqa: E402
from simulation import datasets  # noqa: E402
from simulation.language import errors, toolchain  # noqa: E402

GOLDEN = ROOT / "tests" / "language" / "golden_link"
FIXTURE = ROOT / "tests" / "language" / "fixtures" / "E706"
BALL_DROP = ROOT / "worlds" / "tier0" / "BALL_DROP.scene"
HUYGENS = ROOT / "worlds" / "examples" / "HUYGENS_SECOND.scene"


def make_object(path: Path, file: str) -> dict:
    checked, obj = toolchain.compile_text(path.read_text(encoding="utf-8"), file=file, folder=path.parent)
    assert not checked.errors
    return obj


def golden_objects() -> dict:
    """The objects of the golden cases, each a compiled program with one external made unresolvable."""
    gone = make_object(HUYGENS, "HUYGENS_SECOND.scene")
    for question in gone["form"]["questions"]:
        if question["kind"] == "evidence":
            question["args"]["key"] = {"text": "NEWTON_SUN"}
    gone["externals"]["records"][0]["key"] = "NEWTON_SUN"
    part = make_object(HUYGENS, "HUYGENS_SECOND.scene")
    part["externals"]["parts"].append({"path": "worlds/parts/moon.scene", "sha256": "cd" * 32})
    function = make_object(BALL_DROP, "BALL_DROP.scene")
    function["externals"]["functions"].append({"name": "cube_root", "span": "BALL_DROP.scene:9:1-20"})
    return {"E706_part_changed": part, "E707_function_missing": function, "E715_record_gone": gone}


def link_output(obj: dict) -> str:
    _, problems = toolchain.link(obj, root=FIXTURE)
    return errors.format_report(problems, {}) + "\n" + f"{obj['form']['source']['path']}: {len(problems)} errors.\n"


def write_golden() -> None:
    GOLDEN.mkdir(exist_ok=True)
    for name, obj in golden_objects().items():
        (GOLDEN / f"{name}.form.json").write_text(toolchain.dumps(obj), encoding="utf-8")
        (GOLDEN / f"{name}.out").write_text(link_output(obj), encoding="utf-8")


@pytest.mark.parametrize("name", ["E706_part_changed", "E707_function_missing", "E715_record_gone"])
def test_each_link_error_gives_its_golden_output(name):
    obj = toolchain.loads((GOLDEN / f"{name}.form.json").read_text(encoding="utf-8"), "object")
    expected = (GOLDEN / f"{name}.out").read_text(encoding="utf-8")
    assert link_output(obj) == expected
    assert f"error {name[:4]}:" in expected


def test_the_golden_objects_are_the_ones_the_compiler_makes_now():
    for name, obj in golden_objects().items():
        assert toolchain.dumps(obj) == (GOLDEN / f"{name}.form.json").read_text(encoding="utf-8"), name


def test_a_link_with_an_unresolved_external_writes_no_file(tmp_path, capsys):
    target = tmp_path / "gone.world"
    source = GOLDEN / "E715_record_gone.form.json"
    assert world.main(["link", str(source), "-o", str(target), "--root", str(FIXTURE)]) == 1
    assert not target.exists()
    assert "error E715" in capsys.readouterr().out


def test_a_part_whose_hash_the_lock_does_not_hold_is_refused(tmp_path):
    source = GOLDEN / "E706_part_changed.form.json"
    assert world.main(["link", str(source), "-o", str(tmp_path / "x.world"), "--root", str(FIXTURE)]) == 1
    assert not (tmp_path / "x.world").exists()


def test_a_program_with_an_error_writes_no_object(tmp_path, capsys):
    bad = tmp_path / "BAD.scene"
    bad.write_text('language 1\nscene "Bad"\naxes 2\nbody Ball\n  mass 1 kg\n  x (0, 20) m\nstop when landing\n')
    assert world.main(["compile", str(bad)]) == 1
    assert not (tmp_path / "BAD.form.json").exists()
    assert "error E" in capsys.readouterr().out
    assert world.main(["build", str(bad)]) == 1
    assert not (tmp_path / "BAD.world").exists()


def build(source: Path, tmp_path: Path, name=None) -> Path:
    target = tmp_path / (name or source.stem + ".world")
    assert world.main(["build", str(source), "-o", str(target)]) == 0
    return target


def test_building_twice_gives_the_same_bytes(tmp_path):
    first = build(BALL_DROP, tmp_path, "first.world")
    second = build(BALL_DROP, tmp_path, "second.world")
    assert first.read_bytes() == second.read_bytes()
    assert first.read_bytes().endswith(b"}\n")


def test_compile_then_link_is_build(tmp_path):
    assert world.main(["compile", str(BALL_DROP), "-o", str(tmp_path / "b.form.json")]) == 0
    assert world.main(["link", str(tmp_path / "b.form.json"), "-o", str(tmp_path / "linked.world")]) == 0
    assert (tmp_path / "linked.world").read_bytes() == build(BALL_DROP, tmp_path, "built.world").read_bytes()


def test_the_artifact_holds_the_form_the_records_and_the_stamp(tmp_path):
    document = json.loads(build(HUYGENS, tmp_path).read_text(encoding="utf-8"))
    assert list(document)[:3] == ["format", "kind", "engine"] and document["format"] == 1
    assert set(document["engine"]) == {"commit", "engine_sha256"} and len(document["engine"]["engine_sha256"]) == 64
    record = document["records"][0]
    assert (record["key"], record["kind"]) == ("NEWTON_MOON", "measurement") and record["sigma"] is None
    assert record["source"]["citation"] and record["note"]
    assert document["externals"]["parts"] == []


@pytest.mark.parametrize("source", [BALL_DROP, HUYGENS], ids=lambda p: p.stem)
def test_the_artifact_answers_what_the_source_answers(source, tmp_path, capsys):
    artifact = build(source, tmp_path)
    capsys.readouterr()
    assert world.main(["run", str(source)]) == 0
    from_source = capsys.readouterr().out
    assert world.main(["run", str(artifact), "--json", str(tmp_path / "out.json")]) == 0
    assert capsys.readouterr().out == from_source
    assert json.loads((tmp_path / "out.json").read_text(encoding="utf-8"))["status"] == 0


def test_the_artifact_runs_with_no_source_and_with_the_datasets_closed(tmp_path, capsys, monkeypatch):
    kept = tmp_path / "HUYGENS_SECOND.scene"
    shutil.copyfile(HUYGENS, kept)
    assert world.main(["build", str(kept)]) == 0
    capsys.readouterr()
    assert world.main(["run", str(kept)]) == 0
    expected = capsys.readouterr().out
    kept.unlink()

    def closed(key):
        raise AssertionError("a dataset was read")

    monkeypatch.setattr(datasets, "find", closed)
    assert world.main(["run", str(tmp_path / "HUYGENS_SECOND.world")]) == 0
    assert capsys.readouterr().out == expected


def test_a_stamp_of_another_engine_warns_and_strict_refuses(tmp_path, capsys):
    artifact = build(BALL_DROP, tmp_path)
    document = json.loads(artifact.read_text(encoding="utf-8"))
    document["engine"]["engine_sha256"] = "0" * 64
    artifact.write_text(toolchain.dumps(document), encoding="utf-8")
    assert world.main(["run", str(artifact)]) == 0
    assert "built by another engine" in capsys.readouterr().err
    assert world.main(["run", str(artifact), "--strict"]) == 2
    assert "refused" in capsys.readouterr().err


def test_a_commit_elsewhere_with_the_same_engine_hash_is_the_same_engine(tmp_path):
    artifact = toolchain.read_artifact(build(BALL_DROP, tmp_path).read_text(encoding="utf-8"))
    other = {"commit": "f" * 40, "engine_sha256": artifact.stamp["engine_sha256"]}
    assert toolchain.stamp_matches(artifact, other) == []


def test_the_engine_hash_leaves_out_the_language_and_changes_with_the_engine(tmp_path):
    for package in ("mathematics", "physics", "simulation"):
        (tmp_path / package).mkdir()
        (tmp_path / package / "a.py").write_text("x = 1\n")
    (tmp_path / "simulation" / "language").mkdir()
    (tmp_path / "simulation" / "language" / "b.py").write_text("y = 1\n")
    first = toolchain.engine_hash(tmp_path)
    (tmp_path / "simulation" / "language" / "b.py").write_text("y = 2\n")
    assert toolchain.engine_hash(tmp_path) == first
    (tmp_path / "physics" / "a.py").write_text("x = 2\n")
    assert toolchain.engine_hash(tmp_path) != first


def test_a_damaged_artifact_exits_2(tmp_path):
    broken = tmp_path / "broken.world"
    broken.write_text('{"format": 1, "kind": "artifact"}\n')
    assert world.main(["run", str(broken)]) == 2
    broken.write_text("not json")
    assert world.main(["run", str(broken)]) == 2
    assert world.main(["open", str(broken)]) == 2


def test_the_artifact_opens_in_the_sandbox_offscreen(tmp_path):
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    pytest.importorskip("PySide6.QtWidgets")
    from PySide6.QtWidgets import QApplication

    from viz.app import SandboxWindow

    artifact = build(HUYGENS, tmp_path)
    app = QApplication.instance() or QApplication([])
    window = SandboxWindow()
    try:
        assert window.open_world(artifact)
        assert [body.name for body in window.scene.objects()] == ["Ball"]
        assert window.preset.name == "A body's fall in the first second, at the Earth's surface"
        assert window.preset.stop == "stop when landing"
        broken = tmp_path / "broken.world"
        broken.write_text("{}")
        assert not window.open_world(broken)
    finally:
        window.pause()
        window.close()
    assert app is not None


@pytest.mark.skipif(shutil.which("ffmpeg") is None and not Path("/opt/homebrew/bin/ffmpeg").exists(), reason="no ffmpeg")
def test_the_artifact_renders_a_film_of_the_whole_clock(tmp_path):
    pytest.importorskip("PySide6.QtGui")
    artifact = build(BALL_DROP, tmp_path)
    out = tmp_path / "film"
    assert world.main(["render", str(artifact), "--out", str(out), "--seconds", "0.5", "--size", "320x180"]) == 0
    assert (out / "film.mp4").stat().st_size > 0
    assert len(list((out / "stills").glob("*.png"))) == 2
    assert "plane" in (out / "README.md").read_text(encoding="utf-8")


if __name__ == "__main__":
    write_golden()
