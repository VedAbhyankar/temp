"""The film pipeline (viz/film, tools/figures_cli/film.py): captions held between their times, the energy
ramp on a log scale, and a short film of a preset written with its stills, log and README."""

import importlib.util
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
FFMPEG = shutil.which("ffmpeg") or "/opt/homebrew/bin/ffmpeg"
PROBE = shutil.which("ffprobe") or "/opt/homebrew/bin/ffprobe"
needs_ffmpeg = pytest.mark.skipif(not Path(FFMPEG).exists(), reason="no ffmpeg on this machine")


def _tool():
    spec = importlib.util.spec_from_file_location("film_tool", ROOT / "tools" / "figures_cli" / "film.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_a_caption_is_held_from_its_time_until_the_next():
    from viz.film import recorder

    captions = [(2.0, "second"), (0.0, "first")]
    assert recorder.caption_at(captions, 0.0) == "first"
    assert recorder.caption_at(captions, 1.9) == "first"
    assert recorder.caption_at(captions, 2.0) == "second"
    assert recorder.caption_at([], 1.0) is None


def test_the_energy_ramp_is_on_a_log_scale_and_holds_at_its_ends():
    from viz.film import theme

    assert theme.ramp(1e-9).name() == theme.ramp(theme.RAMP_LOW).name()  # held below its range
    assert theme.ramp(1e9).name() == theme.ramp(theme.RAMP_HIGH).name()  # held above it
    cold, hot = theme.ramp(0.01), theme.ramp(30.0)
    assert cold.blue() > cold.red() and hot.red() > hot.blue()  # blue at cold, red at hot
    # equal steps of the exponent give equal steps of the colour, one decade apart
    assert theme.ramp(0.1).red() < theme.ramp(1.0).red() < theme.ramp(10.0).red()


@needs_ffmpeg
def test_a_short_film_of_a_preset_is_written_with_its_stills_log_and_readme(tmp_path):
    script = tmp_path / "short.py"
    script.write_text(
        'PRESET = "STIRLING_ENGINE"\n'
        "SHOTS = {\n"
        '    "fps": 5, "size": (320, 180),\n'
        '    "shots": [{"layout": "clock", "clock": (0.0, 1e-6), "seconds": 1}],\n'
        '    "captions": [(0.0, "a test")],\n'
        '    "stills": [0.4],\n'
        "}\n",
        encoding="utf-8",
    )
    out = tmp_path / "out"
    assert _tool().main([str(script), "--out", str(out)]) == 0
    assert (out / "film.mp4").stat().st_size > 0
    assert (out / "run.log").exists()
    assert (out / "short.py").exists()
    stills = sorted((out / "stills").glob("*.png"))
    assert len(stills) == 1
    readme = (out / "README.md").read_text(encoding="utf-8")
    for heading in ("Commit:", "Readings at the end", "Assumptions in force", "Labelled estimates"):
        assert heading in readme
    probe = subprocess.run(
        [PROBE, "-v", "error", "-count_frames", "-select_streams",
         "v:0", "-show_entries", "stream=nb_read_frames", "-of", "csv=p=0", str(out / "film.mp4")],
        capture_output=True, text=True, check=True)  # fmt: skip
    assert probe.stdout.strip() == "5"
