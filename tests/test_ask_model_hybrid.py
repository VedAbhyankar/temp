"""Tests for Milestone E: hybrid API backend, CSV calibration hook, and defaults manifest in `ask_model`."""

from __future__ import annotations

import json
from pathlib import Path
import sys
import tempfile
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tools.language import ask_model

SAMPLE_SCENE = """scene "Calibration Oscillator"
  no_evidence "unit test"
tier 10
let k = 4 N/m
let mass0 = 1 kg
axes 2
step 0.02 s
theory newtonian
coordinate q
  start 1 m
  rate 0 m/s
body Bob
  mass mass0
  place = (q, 0 m)
potential spring = 1 / 2 * k * q^2
stop at 1.5708 s
ask final_x = Bob.x
"""


def test_defaults_manifest_and_override():
    manifest = ask_model.extract_assumed_defaults("Simulate a 1 kg mass oscillating", SAMPLE_SCENE)
    assert "k" in manifest["assumed_defaults"]
    patched = ask_model.apply_overrides(SAMPLE_SCENE, ["k=6 N/m", "stop_at=2.0 s"])
    assert "let k = 6 N/m" in patched
    assert "stop at 2.0 s" in patched


def test_api_generator_request_and_mocked_response():
    fake_payload = json.dumps({"choices": [{"message": {"content": f"```scene\n{SAMPLE_SCENE}```"}}]}).encode("utf-8")

    class _FakeResp:
        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def read(self):
            return fake_payload

    seen: dict[str, object] = {}

    def _fake_urlopen(req, timeout=60):
        seen["url"] = req.full_url
        seen["auth"] = req.headers.get("Authorization")
        seen["body"] = json.loads(req.data.decode("utf-8"))
        return _FakeResp()

    with mock.patch("urllib.request.urlopen", side_effect=_fake_urlopen):
        gen = ask_model._APIGenerator(base_url="https://example.invalid/v1", model="test-model", api_key="secret")
        out = gen.complete([{"role": "user", "content": "hi"}], max_tokens=128, temp=0.0)

    assert seen["url"] == "https://example.invalid/v1/chat/completions"
    assert seen["auth"] == "Bearer secret"
    assert seen["body"]["model"] == "test-model"
    assert ask_model.extract_scene_code(out).startswith('scene "Calibration Oscillator"')


def test_cli_csv_calibration_end_to_end():
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        scene_path = tmp / "in.scene"
        scene_path.write_text(SAMPLE_SCENE, encoding="utf-8")
        csv_path = tmp / "lab.csv"
        csv_path.write_text("answer,value,sigma\nfinal_x,-1.0,0.05\n", encoding="utf-8")
        out_dir = tmp / "bundle"
        rc = ask_model.main(
            [
                "Calibrate spring constant from lab data",
                "--from-scene",
                str(scene_path),
                "--csv",
                str(csv_path),
                "--out",
                str(out_dir),
                "--no-video",
            ]
        )
        assert rc == 0
        cal = json.loads((out_dir / "calibration.json").read_text(encoding="utf-8"))
        assert cal["ok"]
        assert "k" in cal["parameters"]
        assert (out_dir / "assumed_defaults.json").is_file()
        assert (out_dir / "phase.svg").is_file()
        assert (out_dir / "player.html").is_file()
