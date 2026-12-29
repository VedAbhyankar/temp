"""Tests for acoustics physics, pure-Python AcousticWave1D/2D, PCM audio sonification, and stage harness."""

from __future__ import annotations

import math
from pathlib import Path
import wave

from mathematics.core.quantity import DIMENSIONLESS, METRE, METRE_PER_SECOND, Quantity
from physics.continuum import acoustics
from simulation.api.sdk import compare_with_dataset, run_file
from simulation.observables.audio import sonify_probe, sonify_scene
from simulation.solvers.acoustics import AcousticTerm, AcousticWave1D, AcousticWave2D
from simulation.solvers.state import WorldRunner, WorldState
from tools.language import verify_all_stages


def test_acoustics_laws_and_empirical_sound_dataset():
    c_air = acoustics.sound_speed_ideal_gas(
        Quantity(1.400, DIMENSIONLESS),
        Quantity(101325.0, acoustics.PASCAL),
        Quantity(1.2929, acoustics.DENSITY),
    )
    assert abs(c_air.value - 331.238) < 0.02
    comp = compare_with_dataset(c_air, "SOUND", "dry air at 0 C, Wong")
    assert comp["verdict"] in ("agrees", "undecided")

    z_air = acoustics.acoustic_impedance(1.225, 343.0)
    z_water = acoustics.acoustic_impedance(1000.0, 1480.0)
    r = acoustics.reflection_coefficient(z_air, z_water)
    t = acoustics.transmission_coefficient(z_air, z_water)
    assert 0.999 < r < 1.0
    assert abs((1.0 + r) - t) < 1e-12

    assert abs(acoustics.doppler_frequency(440.0, 343.0, v_source=34.3) - 488.8888889) < 1e-4
    assert abs(math.degrees(acoustics.mach_angle(343.0, 686.0)) - 30.0) < 1e-9
    modes = acoustics.pipe_modes(
        Quantity(343.0, METRE_PER_SECOND), Quantity(1.0, METRE), boundary="open-closed", count=3
    )
    assert abs(modes[0].value - 85.75) < 1e-6 and abs(modes[1].value - 257.25) < 1e-6
    fh = acoustics.helmholtz_frequency(343.0, 1e-4, 1e-3, 0.05)
    assert abs(fh - (343.0 / (2.0 * math.pi)) * math.sqrt(1e-4 / (1e-3 * 0.05))) < 1e-9


def test_acoustic_wave_1d_and_2d_pure_python_and_sonify(tmp_path: Path):
    w = AcousticWave1D(96, 1.0, sound_speed=343.0, density=1.225, boundary="rigid")
    assert w.backend == "python"
    w.set_pressure(lambda x: math.cos(math.pi * x))
    w.add_probe("mic", 0.25)
    e0 = w.energy()
    dt = 0.45 * w.dx / 343.0
    w.step(dt, 150)
    assert abs(w.energy() - e0) / e0 < 0.02
    # Check standing-wave oscillation against analytical cos(pi * x) * cos(pi * c * t)
    expected_mid_q = math.cos(math.pi * 0.25) * math.cos(math.pi * 343.0 * w.t)
    _, mic_ps = w.probe_history("mic")
    assert abs(mic_ps[-1] - expected_mid_q) < 0.03

    # 2D moving supersonic source + WorldRunner AcousticTerm + WAV export
    w2 = AcousticWave2D(32, 32, 2.0, 2.0, sound_speed=343.0, boundary="absorbing")
    assert w2.backend == "python"
    w2.add_probe("obs", 1.4, 1.0)
    dt2 = 0.4 * w2.dx / (343.0 * math.sqrt(2.0))
    src = lambda t: (0.4 + 450.0 * t, 1.0, 5e3 * math.sin(2.0 * math.pi * 500.0 * t))
    w2.step(dt2, 60, source=src)
    assert w2.energy() > 0.0

    ts, ps = w2.probe_history("obs")
    wav_path = sonify_probe(ts, ps, tmp_path / "mach.wav", sample_rate=16000, duration=0.5)
    with wave.open(str(wav_path), "rb") as wf:
        assert wf.getnchannels() == 1
        assert wf.getsampwidth() == 2
        assert wf.getframerate() == 16000
        assert wf.getnframes() == 8000

    # AcousticTerm inside unified WorldRunner
    state = WorldState()
    term = AcousticTerm("air", AcousticWave1D(32, 1.0, boundary="periodic"))
    runner = WorldRunner(state, [term])
    runner.run(steps=5, dt=5e-5)
    assert "air" in state.fields and len(state.fields["air"].components["p"]) == 32


def test_acoustic_scene_world_and_scene_sonification(tmp_path: Path):
    res = run_file(Path("worlds/fields/ACOUSTIC_PIPE_MODES.scene"))
    assert res.ok
    assert res.steps == 200
    assert len(res.answers) == 2
    assert abs(res.answers[1]["value"]["value"] - 331.238) < 0.05

    pend = run_file(Path("worlds/action/ROD_PENDULUM.scene"))
    assert pend.ok
    wav = sonify_scene(pend._run.scene, tmp_path / "pend.wav", duration=0.4, sample_rate=16000)
    with wave.open(str(wav), "rb") as wf:
        assert wf.getnframes() == 6400

    # Stage verification helper runs cleanly on one world
    rec = verify_all_stages.verify_one(
        Path("worlds/action/ROD_PENDULUM.scene"), do_run=True, do_phase=True, do_principles=True
    )
    assert rec["compile_ok"] and rec["run_ok"] and rec["principles_ok"] and rec["phase_ok"]
