"""Coverage matrix and execution tests for tier-10 constructs and solver modes."""

from __future__ import annotations

import json
import math
from pathlib import Path
import re
import tomllib

import pytest

from simulation.api.exec_bundle import solve_and_bundle

ROOT = Path(__file__).resolve().parents[1]
WORLDS_DIR = ROOT / "worlds"
TIER10_TOML = ROOT / "simulation" / "language" / "tables" / "constructs" / "tier10.toml"
SPELLING_TOML = ROOT / "simulation" / "language" / "tables" / "spelling.toml"

MULTI_WORLDS = (
    "MULTI_3D_TURBULENT_VIBRO_ACOUSTIC_CASCADE",
    "MULTI_3D_REACTING_BLAST_J2_PLASTIC_SHIELD",
    "MULTI_3D_UNSTRUCTURED_FVM_HYPERELASTIC_CONTACT",
    "MULTI_3D_LES_SOD_CANTILEVER_COUPLED",
    "MULTI_LAGRANGIAN_MAGNETIC_PARTICLE_IDEALIZATION",
    "MULTI_4D_TESSERACT_CLOTH_TET_ACOUSTIC_WORLD",
    "MULTI_GPU_METAL_3D_ACOUSTIC_FLUID_SPMV",
    "MULTI_BLIND_CASCADE_SWARM_EVENT_DRIVEN",
    "MULTI_BRIDGE_FOUR_DOMAIN_COUPLED_WORLD",
    "MULTI_QUANTUM_RELATIVISTIC_GAUGE_ENSEMBLE",
    "MULTI_FLANGE_CFD_FEM_ACOUSTIC_DIGITAL_TWIN",
    "MULTI_NONLINEAR_PLASTIC_CONTACT_REBOUND_BENT",
)

LAW_WORDS_RE = re.compile(
    r"^\s*(?:potential|kinetic|interaction|hamiltonian|constraint|dissipation)\b", re.M
)


def _standalone_scenes() -> dict[Path, str]:
    files = [
        path
        for path in sorted(WORLDS_DIR.rglob("*.scene"))
        if "parts" not in path.relative_to(WORLDS_DIR).parts
    ]
    return {path: path.read_text(encoding="utf-8", errors="ignore") for path in files}


def _block_bodies(text: str, construct: str) -> list[str]:
    """Return indented body lines for every top-level block starting with `construct`."""
    lines = text.splitlines()
    blocks: list[str] = []
    i = 0
    header_re = re.compile(rf"^{re.escape(construct)}\s+\S+")
    while i < len(lines):
        if header_re.match(lines[i]):
            body: list[str] = []
            j = i + 1
            while j < len(lines):
                ln = lines[j]
                if not ln.strip() or ln.lstrip().startswith("#"):
                    j += 1
                    continue
                if ln[0].isspace():
                    body.append(ln.strip())
                    j += 1
                else:
                    break
            blocks.append("\n".join(body))
            i = j
        else:
            i += 1
    return blocks


def test_all_tier10_constructs_used_in_standalone_scenes() -> None:
    """Assert 100% (46/46) of tier-10 constructs appear in standalone .scene worlds."""
    tier10 = tomllib.loads(TIER10_TOML.read_text(encoding="utf-8"))
    spelling = tomllib.loads(SPELLING_TOML.read_text(encoding="utf-8"))

    # Map construct key -> surface spellings defined by rule A.3 in spelling.toml.
    aliases: dict[str, set[str]] = {}
    for row in spelling.get("row", ()):
        aliases.setdefault(row["key"], set()).add(row["word"])

    words = [c["word"] for c in tier10["construct"]]
    assert len(words) == 46

    scenes = _standalone_scenes()
    counts: dict[str, int] = {}
    for key in words:
        if key == "particle":
            body_re = re.compile(r"^\s*body\b", re.M)
            counts[key] = sum(
                1 for txt in scenes.values() if body_re.search(txt) and LAW_WORDS_RE.search(txt)
            )
            continue
        surface = sorted({key} | aliases.get(key, set()))
        pat = re.compile(r"^\s*(?:" + "|".join(re.escape(w) for w in surface) + r")\b", re.M)
        counts[key] = sum(1 for txt in scenes.values() if pat.search(txt))

    zero_used = sorted(k for k, v in counts.items() if v == 0)
    assert zero_used == [], f"Unused tier-10 constructs: {zero_used}"


def test_all_solver_modes_used_in_standalone_scenes() -> None:
    """Assert 100% coverage of required solver modes across standalone .scene worlds."""
    scenes = _standalone_scenes()

    mode_specs = {
        "fluid_box_3d": ("turbulence", {"laminar", "smagorinsky_les", "k_omega_sst"}),
        "reacting_flow_3d": ("case", {"sod_3d", "blast_3d"}),
        "elasticity_fem3d": ("geometry", {"flange", "cantilever"}),
        "nonlinear_fem3d": ("model", {"p2_elastic", "neohookean", "j2_plastic", "contact"}),
        "unstructured_cfd_3d": ("mode", {"diffusion", "incompressible", "compressible"}),
        "mesh_world": ("kind", {"tri2d", "cloth3d", "tet3d", "tesseract4d"}),
        "gpu_compute": ("kind", {"acoustic_fdtd_3d", "csr_spmv", "fluid_mac_3d", "path_tracer"}),
    }

    for construct, (slot, expected) in mode_specs.items():
        found: set[str] = set()
        slot_re = re.compile(rf"^{re.escape(slot)}\s+([A-Za-z0-9_]+)\b", re.M)
        for txt in scenes.values():
            for body in _block_bodies(txt, construct):
                for match in slot_re.finditer(body):
                    found.add(match.group(1))
        missing = sorted(expected - found)
        assert not missing, f"Missing {construct}.{slot} modes: {missing} (found: {sorted(found)})"

    has_unified_mesh_file = False
    for txt in scenes.values():
        if re.search(r"^unified_world\b", txt, re.M):
            for body in _block_bodies(txt, "world_entity"):
                if re.search(r"^mesh_file\s+", body, re.M):
                    has_unified_mesh_file = True
                    break
        if has_unified_mesh_file:
            break
    assert has_unified_mesh_file, "No standalone scene combines unified_world with mesh_file"


@pytest.mark.parametrize("name", MULTI_WORLDS)
def test_multi_interaction_world_runs_with_finite_readings_and_phase_analytics(
    name: str, tmp_path: Path
) -> None:
    """Compile and run each multi-interaction world and verify answers and phase analytics."""
    scene_path = WORLDS_DIR / "general" / f"{name}.scene"
    assert scene_path.exists(), f"Missing scene file: {scene_path}"

    res = solve_and_bundle(
        scene_path.read_text(encoding="utf-8"),
        tmp_path / name,
        file=str(scene_path),
        video=False,
        verbose=False,
    )
    assert res["ok"] is True, f"{name} failed: {res['run'].get('report') or res['run'].get('diagnostics')}"

    answers = res["run"]["answers"]
    assert answers, f"{name} produced no ask answers"
    for ans in answers:
        assert ans.get("ok") is True, f"{name} ask failed: {ans}"
        raw_val = ans.get("value")
        val = float(raw_val["value"]) if isinstance(raw_val, dict) else float(raw_val)
        assert math.isfinite(val), f"{name} ask {ans.get('name')} is non-finite: {val}"

    pa_path = Path(res["artifacts"]["phase_analytics_json"])
    assert pa_path.exists(), f"{name} missing phase_analytics.json"
    pa = json.loads(pa_path.read_text(encoding="utf-8"))
    n_samples = int(pa.get("n_samples", 0))
    assert n_samples >= 20, f"{name} phase_analytics n_samples={n_samples} < 20"
