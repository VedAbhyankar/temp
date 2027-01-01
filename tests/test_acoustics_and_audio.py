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
    res = run_file(Path("worlds/general/ACOUSTIC_PIPE_MODES.scene"))
    assert res.ok
    assert res.steps > 100
    vals = {a["name"]: a["value"]["value"] for a in res.answers}
    assert vals["t_arrival"] > 0.0 and vals["plate_energy"] > 0.0 and vals["far_peak"] > 0.1

    pend = run_file(Path("worlds/general/ROD_PENDULUM.scene"))
    assert pend.ok
    wav = sonify_scene(pend._run.scene, tmp_path / "pend.wav", duration=0.4, sample_rate=16000)
    with wave.open(str(wav), "rb") as wf:
        assert wf.getnframes() == 6400

    # Stage verification helper runs cleanly on one canonical ODE world
    rec = verify_all_stages.verify_one(
        Path("worlds/general/canonical/ROD_PENDULUM.scene"), do_run=True, do_phase=True, do_principles=True
    )
    assert rec["compile_ok"] and rec["run_ok"] and rec["principles_ok"] and rec["phase_ok"]


def test_tier10_plane_traces_anchors_links_and_shot_audio_sync(tmp_path: Path):
    import struct

    from simulation.observables import film_readings
    from simulation.observables.audio import sonify_shots

    kepler = run_file(Path("worlds/films/FLAGSHIP_KEPLER_ELLIPSE.scene"))
    assert kepler.ok
    traces = film_readings.plane_traces(kepler._run.scene)
    assert len(traces) == 1 and traces[0][0] == "Planet"
    assert len(traces[0][1].time) > 100
    anchors = film_readings.plane_anchors(kepler._run.scene)
    assert anchors and anchors[0][0] == "Star"

    rod = run_file(Path("worlds/films/FLAGSHIP_DOUBLE_PENDULUM_CHAOS.scene"))
    assert rod.ok
    links = film_readings.plane_links(rod._run.scene)
    assert ("Pivot", "Bob") in links

    shots = [{"clock": (0.0, 2.0), "seconds": 1.0}]
    wav_path = sonify_shots(
        kepler._run.scene,
        shots,
        tmp_path / "sync.wav",
        fps=60,
        sample_rate=8000,
        lead_silence=0.5,
        tail_silence=0.5,
    )
    with wave.open(str(wav_path), "rb") as wf:
        raw = wf.readframes(wf.getnframes())
    pcm = struct.unpack(f"<{len(raw) // 2}h", raw)
    assert len(pcm) == 16000
    # Title card (first 0.5 s = 4000 samples) and end card (last 0.5 s) must be exact silence
    assert max(abs(x) for x in pcm[:4000]) == 0
    assert max(abs(x) for x in pcm[12000:]) == 0
    # Active shot window [4000:12000] must contain audible signal
    assert max(abs(x) for x in pcm[4500:11500]) > 1000


def test_textbook_problem_suite_compiles():
    from simulation.api.sdk import compile_scene

    problems = sorted(Path("worlds/general").glob("*.scene"))
    assert len(problems) >= 18
    for path in problems:
        res = compile_scene(path.read_text(encoding="utf-8"), file=str(path), folder=path.parent)
        assert res.ok, f"{path.name} failed: {res.diagnostics}"


def test_dimensional_hamiltonian_and_mandatory_phase_diagrams():
    import sys

    from simulation.api.sdk import run_scene
    from simulation.observables import film_readings

    # Dimensional Cartesian Hamiltonian without explicit tier line
    src = (
        'scene "Cartesian Hamiltonian"\n'
        '  no_evidence "unit test"\n\n'
        "axes 2\n"
        "step 0.01 s\n"
        "theory newtonian\n\n"
        "coordinate x\n"
        "  start 1.5 m\n"
        "  rate 0 m/s\n\n"
        "body Block\n"
        "  mass 1 kg\n"
        "  place = (x, 0 m)\n\n"
        "hamiltonian kinetic = p(x)^2 / (2 * 1 kg)\n"
        "potential spring = 1 / 2 * 4 N/m * x^2\n\n"
        "stop at 3.14159 s\n"
    )
    res = run_scene(src)
    assert res.ok, res.diagnostics
    energy = film_readings.plane_energy(res._run.scene, 1.0)
    assert energy is not None and abs(energy[2] - 4.5) < 1e-2
    assert film_readings.plane_end_report_lines(res._run.scene)

    # Mandatory phase-space SVG across ODEs, fields, and faulty programs
    tools_dir = str(Path("tools").resolve())
    if tools_dir not in sys.path:
        sys.path.insert(0, tools_dir)
    from scene_tools import phase as phase_cmd

    rlc = Path("worlds/general/PROB_RLC_SERIES_CIRCUIT.scene")
    r_ode = phase_cmd.phase_svg_for_source(rlc.read_text(), file=str(rlc), folder=rlc.parent)
    assert r_ode["ok"] and len(r_ode["panel_data"]) >= 1 and "<svg" in r_ode["svg"]

    pipe = Path("worlds/general/ACOUSTIC_PIPE_MODES.scene")
    r_fld = phase_cmd.phase_svg_for_source(pipe.read_text(), file=str(pipe), folder=pipe.parent)
    assert r_fld["ok"] and len(r_fld["panel_data"]) >= 1 and "<svg" in r_fld["svg"]

    bad = 'scene "Bad"\n  no_evidence "fault"\naxes 2\nstep 0.01 s\nbody B\n  mass 1 kg\n  place (1 s, 0 m)\nstop at 1 s\n'
    r_bad = phase_cmd.phase_svg_for_source(bad, file="BAD.scene")
    assert not r_bad["ok"] and r_bad["stage"] == "check"
    assert "<svg" in r_bad["svg"] and "DIAGNOSTIC PHASE DIAGRAM" in r_bad["svg"]
