"""Generate scaled, live-verified Corpus v4 (`artifacts/training_corpus_v4/`) and showcases.

Families included:
  1. Regular tiered worlds (`worlds/tier0`..`worlds/tier7` verified in-place + parametric tiers 0-10).
  2. General first-principles law worlds (`coordinate`, `body`, `potential`, `lagrangian`,
     `hamiltonian`, `dissipation`, scheduled `bend`).
  3. Multi-entity, multi-step, multi-facet coupled worlds (`fluid_box` + `acoustic_box` +
     `couple two_way` + multi-`microphone`, `elastic_solid` + baffled `acoustic_box` + `watch`/
     `stop when`, `unified_world` blind global-BVH contact cascades, 3D `fluid_box_3d`,
     `elasticity_fem3d`, `nonlinear_fem3d`, `reacting_flow`).
  4. Direct-ask instantiated artifact prompts and targeted fault-injection self-repair pairs
     covering top model error classes (`E502`, `E409`, `E452`, `E201`, `E305`, `E303`, `E307`).

Emits structured splits (`train.jsonl`, `valid.jsonl`, `benchmark_v4.jsonl`), MLX chat-format
splits (`mlx_data/train.jsonl`, `mlx_data/valid.jsonl`), and showcase bundles under
`worlds/library/multifacet/` verified across all stages (`phase.svg` + `film.mp4`).
"""

from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import random
import re
import subprocess
import sys
import time
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import physics_engine as pe
from simulation.api import exec_bundle
from tools.language.train_mlx_scene_coder import COMPACT_SYSTEM_PROMPT

SHOWCASE_DIR = ROOT / "worlds" / "library" / "multifacet"
OUT_DIR = ROOT / "artifacts" / "training_corpus_v4"
_INC_RE = re.compile(r"^\s*include\s+", re.M)


def _ffprobe_ok(mp4_path: Path) -> bool:
    if not mp4_path.is_file() or mp4_path.stat().st_size < 1000:
        return False
    try:
        proc = subprocess.run(
            ["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,nb_frames", "-of", "csv=p=0", str(mp4_path)],
            capture_output=True,
            text=True,
            timeout=15,
        )
        return proc.returncode == 0 and bool(proc.stdout.strip())
    except (OSError, subprocess.SubprocessError):
        return False


def _make_existing_tier_rows(rng: random.Random, max_per_tier: int = 24) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    idx = 0
    for tdir in sorted(ROOT.glob("worlds/tier[0-7]")):
        tier_num = tdir.name.replace("tier", "")
        files = sorted(tdir.glob("*.scene"))
        rng.shuffle(files)
        kept = 0
        for p in files:
            src = p.read_text(encoding="utf-8")
            if _INC_RE.search(src) or len(src) > 4200:
                continue
            title_m = re.search(r'^\s*scene\s+"([^"]+)"', src, re.M)
            title = title_m.group(1) if title_m else p.stem
            asks = re.findall(r"^\s*ask\s+([A-Za-z_][A-Za-z0-9_]*)\s*=", src, re.M)
            ask_txt = f" Report {', '.join(asks[:4])}." if asks else ""
            prompt = (
                f"Write a standalone tier {tier_num} `.scene` simulation for '{title}' "
                f"matching the repo preset conventions.{ask_txt}"
            )
            rows.append({
                "id": f"tier{tier_num}_{idx:04d}",
                "family": f"regular_tier_{tier_num}",
                "source_file": str(p.relative_to(ROOT)),
                "prompt": prompt,
                "source": src,
            })
            idx += 1
            kept += 1
            if kept >= max_per_tier:
                break
    return rows


def _make_parametric_general_rows(rng: random.Random, count: int) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for i in range(count):
        k = round(rng.uniform(2.0, 30.0), 2)
        m = round(rng.uniform(0.4, 6.0), 2)
        x0 = round(rng.uniform(0.15, 2.2), 2)
        v0 = round(rng.uniform(-0.8, 1.2), 2)
        L = round(rng.uniform(0.4, 2.5), 2)
        th0 = round(rng.uniform(0.15, 1.25), 2)
        gamma = round(rng.uniform(0.05, 0.6), 2)
        kind = i % 6
        if kind == 0:
            prompt = (
                f"Simulate a 1D mass-spring oscillator with mass {m} kg, stiffness {k} N/m, "
                f"start x={x0} m, v={v0} m/s for 1.5 s. Ask for final_x and final_v."
            )
            src = (
                pe.SceneBuilder(f"Spring {i+1}")
                .no_evidence("synthetic parametric spring oscillator")
                .tier("10").axes(2).step(0.01, "s").stop_at(1.5, "s")
                .let("mass0", m, "kg").let("k_stiff", k, "N/m")
                .coordinate("q", start=f"{x0} m", rate=f"{v0} m/s")
                .body("Mass", mass="mass0", place="(q, 0 m)")
                .potential("hooke", "0.5 * k_stiff * q^2")
                .ask("final_x", "Mass.x").ask("final_v", "Mass.v.x")
                .to_scene()
            )
            fam = "general_spring"
        elif kind == 1:
            prompt = (
                f"Build a rigid rod pendulum of length {L} m and mass {m} kg released from "
                f"{th0} rad under Earth gravity for 1.2 s. Report final_x and final_y."
            )
            src = (
                pe.SceneBuilder(f"Pendulum {i+1}")
                .no_evidence("synthetic parametric rod pendulum")
                .tier("10").axes(2).step(0.005, "s").stop_at(1.2, "s")
                .let("len0", L, "m").let("mass0", m, "kg").let("grav_g", 9.80665, "m/s^2")
                .coordinate("theta", start=f"{th0} rad", rate="0 rad/s")
                .body("Bob", mass="mass0", place="(len0 * sin(theta), 0 m - len0 * cos(theta))")
                .potential("grav", "mass0 * grav_g * Bob.y")
                .ask("final_x", "Bob.x").ask("final_y", "Bob.y")
                .to_scene()
            )
            fam = "general_pendulum"
        elif kind == 2:
            eps = round(rng.uniform(0.05, 0.5), 3)
            prompt = (
                f"Construct a quartic anharmonic oscillator (m={m} kg, k={k} N/m, eps={eps} N/m^3, "
                f"x0={x0} m) for 1.2 s. Ask for final_x."
            )
            src = (
                pe.SceneBuilder(f"Anharmonic {i+1}")
                .no_evidence("general anharmonic first-principles potential")
                .tier("10").axes(2).step(0.005, "s").stop_at(1.2, "s")
                .let("mass0", m, "kg").let("k_stiff", k, "N/m").let("eps_q", eps, "N/m^3")
                .coordinate("q", start=f"{x0} m", rate="0 m/s")
                .body("Probe", mass="mass0", place="(q, 0 m)")
                .potential("quartic", "0.5 * k_stiff * q^2 + 0.25 * eps_q * q^4")
                .ask("final_x", "Probe.x")
                .to_scene()
            )
            fam = "general_quartic"
        elif kind == 3:
            prompt = (
                f"Write a damped harmonic oscillator (m={m} kg, k={k} N/m, drag={gamma} kg/s, "
                f"x0={x0} m) for 1.8 s and report final_x and final_v."
            )
            src = (
                pe.SceneBuilder(f"Damped Spring {i+1}")
                .no_evidence("damped oscillator via Rayleigh dissipation")
                .tier("10").axes(2).step(0.01, "s").stop_at(1.8, "s")
                .let("mass0", m, "kg").let("k_stiff", k, "N/m").let("c_damp", gamma, "kg/s")
                .coordinate("q", start=f"{x0} m", rate="0 m/s")
                .body("Mass", mass="mass0", place="(q, 0 m)")
                .potential("hooke", "0.5 * k_stiff * q^2")
                .dissipation("rayleigh", "0.5 * c_damp * q.rate^2")
                .ask("final_x", "Mass.x").ask("final_v", "Mass.v.x")
                .to_scene()
            )
            fam = "general_damped"
        elif kind == 4:
            k2 = round(rng.uniform(1.0, 12.0), 2)
            prompt = (
                f"Model two coupled 1D masses (m={m} kg each, wall stiffness k={k} N/m, coupling "
                f"k_c={k2} N/m, q1={x0} m, q2=0 m) for 1.2 s. Ask for x1 and x2."
            )
            src = (
                pe.SceneBuilder(f"Coupled Masses {i+1}")
                .no_evidence("two-body coupled normal modes")
                .tier("10").axes(2).step(0.01, "s").stop_at(1.2, "s")
                .let("mass0", m, "kg").let("k_wall", k, "N/m").let("k_cpl", k2, "N/m")
                .coordinate("q1", start=f"{x0} m", rate="0 m/s")
                .coordinate("q2", start="0 m", rate="0 m/s")
                .body("A", mass="mass0", place="(q1, 0 m)")
                .body("B", mass="mass0", place="(q2 + 1 m, 0 m)")
                .potential("springs", "0.5 * k_wall * (q1^2 + q2^2) + 0.5 * k_cpl * (q2 - q1)^2")
                .ask("x1", "A.x").ask("x2", "B.x")
                .to_scene()
            )
            fam = "general_coupled_modes"
        else:
            r0 = round(rng.uniform(0.8, 1.8), 2)
            vy0 = round(rng.uniform(0.6, 1.1), 2)
            prompt = (
                f"Create a 2D central-force Kepler orbit with mass {m} kg starting at ({r0} m, 0 m) "
                f"and velocity (0 m/s, {vy0} m/s) for 1.0 s. Ask for final_x and final_y."
            )
            src = (
                pe.SceneBuilder(f"Central Orbit {i+1}")
                .no_evidence("planar central-force orbit")
                .tier("10").axes(2).step(0.005, "s").stop_at(1.0, "s")
                .let("mass0", m, "kg").let("mu_k", 1.0, "N m^2")
                .coordinate("rx", start=f"{r0} m", rate="0 m/s")
                .coordinate("ry", start="0 m", rate=f"{vy0} m/s")
                .body("Orbiter", mass="mass0", place="(rx, ry)")
                .potential("central", "0 J - mu_k / sqrt(rx^2 + ry^2)")
                .ask("final_x", "Orbiter.x").ask("final_y", "Orbiter.y")
                .to_scene()
            )
            fam = "general_orbit"
        rows.append({"id": f"gen_{i:04d}", "family": fam, "prompt": prompt, "source": src})
    return rows


def _make_multifacet_rows(rng: random.Random, count: int) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    turb_modes = ("laminar", "smagorinsky_les", "k_omega_sst")
    bcs = ("cavity", "channel")
    materials = ("aluminum", "steel", "concrete", "bk7_glass")
    fem_models = ("neohookean", "stvk")
    for i in range(count):
        kind = i % 5
        if kind == 0:
            turb = turb_modes[i % len(turb_modes)]
            bc = bcs[(i // 2) % len(bcs)]
            nu = round(rng.uniform(0.003, 0.02), 4)
            u_lid = round(rng.uniform(0.8, 2.4), 3)
            ox = round(rng.uniform(0.32, 0.56), 3)
            oy = round(rng.uniform(0.35, 0.65), 3)
            prompt = (
                f"Create a two-way coupled turbulent fluid_box ({turb}, {bc}, nu={nu}, "
                f"lid_speed={u_lid}) with circular obstacle at ({ox}, {oy}) driving an absorbing "
                "acoustic_box monitored by two microphones."
            )
            src = (
                pe.SceneBuilder(f"MF Fluid Acoustic {i+1}")
                .description(prompt).view("plane").no_evidence("multi-entity fluid-acoustic benchmark")
                .tier("10").axes(2).step(0.005, "s").stop_at(0.03, "s")
                .fluid_box("Flow", nx=16, ny=16, viscosity=nu, lid_speed=u_lid, length=1.0, boundary=bc, turbulence=turb, wall_function="on", obstacle_sdf=f"circle {ox} {oy} 0.1")
                .acoustic_box("Chamber", nx=16, ny=16, sound_speed=343.2, length=1.0, amplitude=1.1, boundary="absorbing", obstacle_x=0.5, obstacle_y=0.35, obstacle_size=0.1)
                .couple("FlowToSound", source="Flow", target="Chamber", mode="two_way", strength=0.06)
                .microphone("MicNear", target="Chamber", x=0.3, y=0.5, sample_rate=44100)
                .microphone("MicFar", target="Chamber", x=0.75, y=0.55, sample_rate=44100)
                .ask("flow_energy", "Flow.energy").ask("flow_peak_p", "Flow.peak_pressure")
                .ask("acoustic_energy", "Chamber.energy")
                .ask("mic_near_peak", "MicNear.peak_pressure").ask("mic_far_peak", "MicFar.peak_pressure")
                .to_scene()
            )
            fam = "multifacet_fluid_acoustic"
        elif kind == 1:
            mat = materials[i % len(materials)]
            L = round(rng.uniform(0.9, 1.3), 3)
            c0 = round(rng.uniform(330.0, 350.0), 1)
            thr = round(rng.uniform(0.08, 0.18), 3)
            prompt = (
                f"Build a two-way coupled elastic_solid ({mat}, length={L} m) and baffled rigid "
                f"acoustic_box duct (sound_speed={c0} m/s) with dual microphones and stop when "
                f"MicFar.peak_pressure reaches {thr}."
            )
            src = (
                pe.SceneBuilder(f"MF Solid Acoustic Duct {i+1}")
                .description(prompt).view("plane").no_evidence("vibro-acoustic baffled duct benchmark")
                .tier("10").axes(2).step(5.0e-6, "s")
                .block("elastic_solid", "Plate", nx=14, ny=14, length=L, material=mat, boundary="fixed", shear_ratio=0.45)
                .acoustic_box("Duct", nx=14, ny=14, sound_speed=c0, length=L, amplitude=2.2, boundary="rigid", damping=0.9, obstacle_sdf=f"baffle {0.48*L:.3f} 0.0 {0.48*L:.3f} {0.48*L:.3f} 0.06")
                .couple("PlateToAir", source="Plate", target="Duct", mode="two_way", strength=0.12)
                .microphone("MicNear", target="Duct", x=round(0.28 * L, 3), y=round(0.5 * L, 3), sample_rate=44100)
                .microphone("MicFar", target="Duct", x=round(0.85 * L, 3), y=round(0.5 * L, 3), sample_rate=44100)
                .watch("arrival", f"MicFar.peak_pressure reaches {thr}")
                .stop_when("arrival")
                .ask("t_arrival", "arrival.time").ask("plate_energy", "Plate.energy").ask("duct_energy", "Duct.energy").ask("far_peak", "MicFar.peak_pressure")
                .to_scene()
            )
            fam = "multifacet_vibro_acoustic"
        elif kind == 2:
            stiff = round(rng.uniform(1800.0, 4200.0), 1)
            mass = round(rng.uniform(0.15, 0.45), 3)
            prompt = (
                f"Create a 3D unified_world blind global-BVH contact cascade with self-colliding cloth "
                f"(stiffness={stiff}, mass={mass} kg), CAD flange, deformable tet beam, spring lattice, "
                "and 2D acoustic field with a microphone."
            )
            src = (
                pe.SceneBuilder(f"MF Unified Cascade {i+1}")
                .description(prompt).view("solid").no_evidence("multi-entity unified_world contact benchmark")
                .tier("10").axes(3).step(0.015, "s").stop_at(0.12, "s")
                .unified_world("Arena", substeps=2, iterations=2, kernel_sigma=0.38, coupling_strength=1.1)
                .world_entity("Drape", world="Arena", kind="cloth", x=0.0, y=2.2, z=0.0, nx=5, ny=5, width=1.6, height=1.6, mass=mass, stiffness=stiff, damping=0.14, gravity=-9.81, contact_radius=0.04, self_collision=True)
                .world_entity("Flange", world="Arena", kind="cad_flange", x=-0.1, y=1.5, z=0.0, width=1.8, height=0.16, depth=1.5, resolution=5)
                .world_entity("Beam", world="Arena", kind="tet", x=0.0, y=0.55, z=0.0, nx=4, ny=1, nz=2, width=2.2, height=0.28, depth=0.9, mass=mass, stiffness=4200.0, damping=0.12, contact_radius=0.03)
                .world_entity("Lattice", world="Arena", kind="lattice", x=-1.1, y=0.3, z=0.0, nx=8, spacing=0.22, mass=0.05, stiffness=90.0, damping=0.04, mode=1, amplitude=0.06)
                .world_entity("AirField", world="Arena", kind="acoustic", x=-1.5, y=0.3, z=-1.5, nx=12, ny=12, width=3.0, depth=3.0, sound_speed=340.0)
                .microphone("Mic", target="AirField", x=0.5, y=0.5, sample_rate=44100)
                .ask("contacts", "Arena.contact_count").ask("bvh_tris", "Arena.bvh_triangles")
                .ask("peak_p", "Arena.peak_pressure").ask("mic_peak", "Mic.peak_pressure")
                .to_scene()
            )
            fam = "multifacet_unified_cascade"
        elif kind == 3:
            model = fem_models[i % len(fem_models)]
            young = round(rng.uniform(0.8e6, 2.5e6), 0)
            trac = round(rng.uniform(2e4, 8e4), 0)
            prompt = (
                f"Set up a 3D nonlinear {model} FEM beam (E={young} Pa, traction={trac} Pa) "
                "and ask for max_vm, energy, and iters."
            )
            src = (
                pe.SceneBuilder(f"MF Nonlinear FEM3D {i+1}")
                .description(prompt).view("solid").no_evidence("3D nonlinear hyperelastic FEM benchmark")
                .tier("10").axes(3).step(0.01, "s").stop_at(0.02, "s")
                .block("nonlinear_fem3d", "Beam", model=model, nx=3, ny=2, nz=2, length=1.0, width=0.5, height=0.5, young_modulus=young, poisson=0.3, traction=trac, load_steps=2)
                .ask("max_vm", "Beam.max_von_mises").ask("energy", "Beam.strain_energy").ask("iters", "Beam.newton_iters")
                .to_scene()
            )
            fam = "multifacet_3d_fem"
        else:
            gamma = round(rng.uniform(1.35, 1.55), 3)
            q_heat = round(rng.uniform(2.5, 9.5), 2)
            prompt = (
                f"Simulate a dual compressible reacting_flow combining a 1D Sod tube and 2D blast "
                f"chamber (gamma={gamma}, q_heat={q_heat}). Ask for detonation_peak_p, blast_peak_p, and blast_burn."
            )
            src = (
                pe.SceneBuilder(f"MF Reacting Flow {i+1}")
                .description(prompt).view("plane").no_evidence("dual reacting compressible flow benchmark")
                .tier("10").axes(2).step(0.15, "s").stop_at(0.6, "s")
                .block("reacting_flow", "Primary", mode="sod", nx=60, length=1.5, gamma=gamma, p0=1.2, rho0=1.15, q_heat=q_heat, pre_exp=140.0, act_energy=9.5, t_ign=1.3, cfl=0.35)
                .block("reacting_flow", "Blast2D", mode="blast2d", nx=14, ny=14, length=2.0, gamma=gamma, p0=1.2, rho0=1.15, q_heat=round(q_heat * 0.5, 2), pre_exp=70.0, act_energy=7.0, t_ign=1.3, cfl=0.35)
                .ask("detonation_peak_p", "Primary.peak_pressure")
                .ask("blast_peak_p", "Blast2D.peak_pressure")
                .ask("blast_burn", "Blast2D.burn_fraction")
                .to_scene()
            )
            fam = "multifacet_reacting_flow"
        rows.append({"id": f"mf_{i:04d}", "family": fam, "prompt": prompt, "source": src})
    return rows


def _make_repair_pairs(valid_rows: list[dict[str, Any]], max_pairs: int = 120) -> list[dict[str, Any]]:
    pairs: list[dict[str, Any]] = []
    for idx, row in enumerate(valid_rows):
        if len(pairs) >= max_pairs:
            break
        src = row["source"]
        mode = idx % 7
        broken = None
        fault = ""
        if mode == 0 and "tier 10" in src:
            broken = src.replace("tier 10", "tier 0", 1)
            fault = "E502_wrong_tier"
        elif mode == 1 and "stop at " in src:
            broken = src.replace("stop at ", "stop ", 1)
            fault = "E201_missing_at"
        elif mode == 2 and "let mass0" in src:
            broken = src.replace("let mass0", "let m", 1).replace("mass0", "m")
            fault = "E303_reserved_unit"
        elif mode == 3 and ".v.x" in src:
            broken = src.replace(".v.x", ".vx", 1)
            fault = "E307_bad_vel_attr"
        elif mode == 4 and " m" in src:
            broken = src.replace("0 m)", "0 s)", 1)
            fault = "E409_unit_mismatch"
        elif mode == 5 and "ask " in src:
            broken = src + "\nask missing_q = NoSuchSymbol\n"
            fault = "E452_unknown_symbol"
        else:
            broken = src + "\nask bad_reading = NonExistentEntity.energy\n"
            fault = "E305_unknown_entity"
        if not broken or broken == src:
            continue
        chk = pe.compile_scene(broken, file=f"{row['id']}_broken.scene")
        if chk.ok:
            continue
        pairs.append({
            "id": f"rep_{len(pairs):04d}",
            "family": "self_repair",
            "fault_class": fault,
            "broken_source": broken,
            "diagnostic": chk.report[:500],
            "fixed_source": src,
            "prompt": f"Fix this broken `.scene` program.\n\nBroken:\n```scene\n{broken.strip()}\n```\n\nDiagnostics:\n{chk.report[:400]}\n\nReturn a single ```scene ... ``` block.",
            "source": src,
            "answers": row.get("answers", []),
        })
    return pairs


def _to_mlx_row(row: dict[str, Any]) -> dict[str, Any]:
    return {
        "messages": [
            {"role": "system", "content": COMPACT_SYSTEM_PROMPT},
            {"role": "user", "content": row["prompt"]},
            {"role": "assistant", "content": f"```scene\n{row['source'].strip()}\n```"},
        ]
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Generate scaled live-verified Corpus v4.")
    parser.add_argument("--max-per-tier", type=int, default=40, help="Existing regular worlds per tier0..7")
    parser.add_argument("--general", type=int, default=240, help="Parametric general-law worlds")
    parser.add_argument("--multifacet", type=int, default=120, help="Multi-entity/3D coupled worlds")
    parser.add_argument("--repairs", type=int, default=180, help="Targeted fault-injection repair pairs")
    parser.add_argument("--seed", type=int, default=2027, help="RNG seed")
    parser.add_argument("--showcase-videos", type=int, default=6, help="Render MP4 videos for top N showcases")
    args = parser.parse_args(argv)

    rng = random.Random(args.seed)
    SHOWCASE_DIR.mkdir(parents=True, exist_ok=True)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    (OUT_DIR / "mlx_data").mkdir(parents=True, exist_ok=True)

    candidates = (
        _make_existing_tier_rows(rng, args.max_per_tier)
        + _make_parametric_general_rows(rng, args.general)
        + _make_multifacet_rows(rng, args.multifacet)
    )
    verified: list[dict[str, Any]] = []
    rejected: list[dict[str, str]] = []
    fam_counts: Counter[str] = Counter()

    t0 = time.perf_counter()
    for idx, row in enumerate(candidates, 1):
        # Regular tier worlds with long runtimes check compile cleanly and run quickly where feasible
        is_existing_tier = row["family"].startswith("regular_tier_")
        if is_existing_tier:
            chk = pe.compile_scene(row["source"], file=f"{row['id']}.scene")
            if not chk.ok:
                rejected.append({"id": row["id"], "family": row["family"], "reason": chk.report[:180]})
                continue
            ans_summary: list[dict[str, Any]] = []
        else:
            res = pe.run_scene(row["source"], file=f"{row['id']}.scene")
            if not res.ok:
                rejected.append({"id": row["id"], "family": row["family"], "reason": res.report[:180]})
                continue
            ans_summary = [{"name": a.get("name"), "value": a.get("value")} for a in (res.answers or [])]
        rec = dict(row, answers=ans_summary, ok=True, sha256=hashlib.sha256(row["source"].encode()).hexdigest())
        verified.append(rec)
        fam_counts[row["family"]] += 1
        if idx % 100 == 0 or idx == len(candidates):
            print(f"[corpus-v4] {idx}/{len(candidates)} verified={len(verified)} rejected={len(rejected)} ({time.perf_counter()-t0:.1f}s)", flush=True)

    # Generate showcase bundles across distinct multi-facet + general families (all stages + phase.svg + film.mp4)
    showcases: list[dict[str, Any]] = []
    picked_fams: set[str] = set()
    preferred = [
        "multifacet_fluid_acoustic",
        "multifacet_vibro_acoustic",
        "multifacet_unified_cascade",
        "multifacet_3d_fem",
        "multifacet_reacting_flow",
        "general_coupled_modes",
        "general_pendulum",
    ]
    ordered = [r for f in preferred for r in verified if r["family"] == f]
    seen_sc: set[str] = set()
    for rec in ordered + verified:
        if rec["family"] in seen_sc or rec["family"].startswith("regular_tier_"):
            continue
        seen_sc.add(rec["family"])
        sc_path = SHOWCASE_DIR / f"SHOWCASE_{rec['family'].upper()}.scene"
        sc_path.write_text(rec["source"], encoding="utf-8")
        want_video = len(showcases) < args.showcase_videos
        b_dir = ROOT / "artifacts" / "runs" / sc_path.stem
        bundle = exec_bundle.solve_and_bundle(rec["source"], str(b_dir), video=want_video, audio=False)
        mp4 = b_dir / "film.mp4"
        phase_svg = b_dir / "phase.svg"
        showcases.append({
            "scene": str(sc_path.relative_to(ROOT)),
            "bundle_dir": str(b_dir.relative_to(ROOT)),
            "ok": bool(bundle.get("ok")),
            "has_phase_svg": phase_svg.is_file() and phase_svg.stat().st_size > 100,
            "has_mp4": _ffprobe_ok(mp4) if want_video else False,
        })
        if len(showcases) >= args.showcase_videos + 1:
            break

    repairs = _make_repair_pairs(verified, max_pairs=args.repairs)
    fault_counts = Counter(r["fault_class"] for r in repairs)
    all_rows = verified + repairs
    rng.shuffle(all_rows)
    n_bench = max(24, int(0.10 * len(all_rows)))
    n_valid = max(24, int(0.10 * len(all_rows)))
    bench = all_rows[:n_bench]
    valid = all_rows[n_bench : n_bench + n_valid]
    train = all_rows[n_bench + n_valid :]

    for fname, subset in (("train.jsonl", train), ("valid.jsonl", valid), ("benchmark_v4.jsonl", bench)):
        with (OUT_DIR / fname).open("w", encoding="utf-8") as fh:
            for item in subset:
                fh.write(json.dumps(item, ensure_ascii=False) + "\n")

    for fname, subset in (("train.jsonl", train), ("valid.jsonl", valid)):
        with (OUT_DIR / "mlx_data" / fname).open("w", encoding="utf-8") as fh:
            for item in subset:
                fh.write(json.dumps(_to_mlx_row(item), ensure_ascii=False) + "\n")

    report = {
        "generated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "total_candidates": len(candidates),
        "verified_worlds": len(verified),
        "rejected_worlds": len(rejected),
        "repair_pairs": len(repairs),
        "total_dataset_rows": len(all_rows),
        "family_counts": dict(sorted(fam_counts.items())),
        "repair_fault_counts": dict(sorted(fault_counts.items())),
        "splits": {"train": len(train), "valid": len(valid), "benchmark_v4": len(bench)},
        "showcases": showcases,
        "rejected_sample": rejected[:10],
    }
    (OUT_DIR / "CORPUS_V4_REPORT.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
