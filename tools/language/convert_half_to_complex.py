"""Deterministically convert every second standalone `.scene` file into a multi-entity general world.

Selects indices 0, 2, 4, ... (sorted alphabetically inside each directory) across the 12 standalone
`worlds/` directories (`tier0` through `tier7`, `book`, `general`, `films`, `library`), skips
`worlds/parts/` include fragments, skips nested subdirectories, and leaves the 6 flagship complex
scenes in `worlds/general/` untouched.

Every converted file preserves its path, stem, `scene "..."` title, and `no_evidence "..."` header
annotation while replacing the body with a deterministic, seeded, multi-entity general-solver
program drawn from 6 balanced archetypes:
  1. `unified_blind`  -- `unified_world` blind global-BVH contact discovery (`cloth`, obstacles,
                         deformable `tet` beam, `lattice`, `acoustic`, `microphone`).
  2. `vibro_acoustic` -- two-way coupled `elastic_solid` + baffled `acoustic_box` with dual
                         microphones and an emergent `watch`/`stop when` threshold event.
  3. `turbulent_cfd`  -- turbulent `fluid_box` (`smagorinsky_les`, `k_epsilon`, or `k_omega_sst`,
                         `wall_function on`) coupled with `acoustic_box` monitoring.
  4. `reacting_flow`  -- dual compressible reacting flow domains (`znd`/`sod` + `blast2d`).
  5. `adaptive_fem3d` -- 3D adaptive CSG CAD tetrahedral FEM (`cad_flange`/`box`) paired with
                         `acoustic_box` and virtual microphone monitoring.
  6. `chaotic_swarm`  -- 6 to 8 mutually gravitating bodies with a mid-run `bend A5.3 3` law bend
                         and an emergent `watch`/`stop when` escape event.

Usage:
    python3 tools/language/convert_half_to_complex.py --dry-run
    python3 tools/language/convert_half_to_complex.py --write
    python3 tools/language/convert_half_to_complex.py --verify --workers 8
"""

from __future__ import annotations

import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor, as_completed
import hashlib
import json
import math
import os
from pathlib import Path
import random
import re
import statistics
import sys
import time

ROOT = Path(__file__).resolve().parents[2]
WORLDS_DIR = ROOT / "worlds"

STANDALONE_DIRS = (
    "tier0",
    "tier1",
    "tier2",
    "tier3",
    "tier4",
    "tier5",
    "tier6",
    "tier7",
    "book",
    "general",
    "films",
    "library",
)

FLAGSHIP_GENERAL = frozenset(
    {
        "BLIND_CLOTH_SCULPTED_CAD_TET_ACOUSTIC.scene",
        "BLIND_OBSTACLE_SWAP_DISCOVERY.scene",
        "TURBULENT_SST_BAFFLED_CAVITY_ACOUSTIC.scene",
        "REACTING_ZND_DETONATION_AND_BLAST.scene",
        "ADAPTIVE_3D_CAD_FLANGE_TET_FEM.scene",
        "BENT_TWELVE_BODY_CHAOTIC_SWARM.scene",
    }
)

ARCHETYPES = (
    "unified_blind",
    "vibro_acoustic",
    "turbulent_cfd",
    "reacting_flow",
    "adaptive_fem3d",
    "chaotic_swarm",
)

SOLID_MATERIALS = (
    "aluminum",
    "bk7_glass",
    "concrete",
    "copper",
    "fused_silica",
    "silicon",
    "steel_304",
    "titanium",
)

TURBULENCE_MODELS = (
    "smagorinsky_les",
    "k_epsilon",
    "k_omega_sst",
)

DOMAIN_PATTERNS: tuple[tuple[str, re.Pattern[str], tuple[str, ...]], ...] = (
    (
        "acoustic",
        re.compile(
            r"acoustic|sound|echo|horn|organ|flute|violin|guitar|bell|drum|chirp|doppler|"
            r"reson|siren|music|pitch|tone|helmholtz|sonar|mic|vibro|pipe_mode|wave_guide|whisper"
        ),
        ("unified_blind", "vibro_acoustic"),
    ),
    (
        "fluid",
        re.compile(
            r"fluid|flow|navier|stokes|turbul|reynolds|vortex|eddy|wake|airfoil|wing|channel|"
            r"poiseuille|couette|bernoulli|venturi|boundary_layer|cavity|buoyanc|plume|jet|"
            r"viscos|cfd|les|rans|sst|river|ocean|water|rain|drift|drag"
        ),
        ("turbulent_cfd", "reacting_flow"),
    ),
    (
        "react",
        re.compile(
            r"thermo|blast|shock|detonat|combust|flame|burn|explos|sod|riemann|compressib|"
            r"mach|ideal_gas|adiabat|carnot|otto|entropy|fire|bomb|spark|ignit|boil|steam|"
            r"reaction|arrhenius|gas_|heat|thermal|calori|joule|gas\b"
        ),
        ("reacting_flow",),
    ),
    (
        "solid",
        re.compile(
            r"solid|elastic|stress|strain|beam|bridge|plate|flange|rod|truss|fem|mesh|cloth|"
            r"drape|fabric|tet|spring|lattice|anvil|cad|sculpt|fracture|crack|cantilever|"
            r"torsion|shear|young|poisson|arch|lever|pulley|crane|column|contact|collision|"
            r"impact|bounce|rigid|atwood|pendulum"
        ),
        ("unified_blind", "adaptive_fem3d"),
    ),
    (
        "astro",
        re.compile(
            r"orbit|planet|kepler|newton|comet|moon|earth|mars|jupiter|saturn|uranus|neptune|"
            r"mercury|venus|solar|star|binary|galaxy|gravit|tide|tidal|roche|lagrange|perihel|"
            r"aphel|eccentric|ellips|three_body|n_body|swarm|chaos|chaotic|asteroid|meteor|"
            r"satellite|halley|adams|verrier|bode|escape|slingshot|eclipse|ephemer|apollo|"
            r"bssn|black_hole"
        ),
        ("chaotic_swarm",),
    ),
)

_SCENE_RE = re.compile(r'^scene "((?:[^"\\\n]|\\.)*)"[ \t]*$', re.M)
_NO_EVIDENCE_RE = re.compile(r'^[ \t]+no_evidence "((?:[^"\\\n]|\\.)*)"[ \t]*$', re.M)


def _escape_quoted(text: str) -> str:
    clean = " ".join(text.replace("\r", " ").replace("\n", " ").split())
    clean = clean.replace("\\", "\\\\").replace('"', '\\"')
    return clean


def _unescape_quoted(text: str) -> str:
    return re.sub(r'\\(["\\])', r"\1", text)


def _humanize_stem(stem: str) -> str:
    return stem.replace("_", " ").strip().capitalize()


def _seed_int(rel_path: str) -> int:
    digest = hashlib.sha256(rel_path.encode("utf-8")).digest()
    return int.from_bytes(digest[:8], "big")


def _extract_header(path: Path) -> tuple[str, str]:
    text = path.read_text(encoding="utf-8")
    m_scene = _SCENE_RE.search(text)
    title = _unescape_quoted(m_scene.group(1)) if m_scene else _humanize_stem(path.stem)
    m_ev = _NO_EVIDENCE_RE.search(text)
    if m_ev:
        no_ev = _unescape_quoted(m_ev.group(1))
    else:
        no_ev = "first-principles multi-entity general-solver conversion"
    return title, no_ev


def collect_targets() -> list[Path]:
    """Return every second standalone `.scene` file across the 12 directories."""
    targets: list[Path] = []
    for dirname in STANDALONE_DIRS:
        folder = WORLDS_DIR / dirname
        if not folder.is_dir():
            continue
        files = sorted(folder.glob("*.scene"))
        if dirname == "general":
            files = [f for f in files if f.name not in FLAGSHIP_GENERAL]
        targets.extend(files[::2])
    return targets


def _match_domain(path: Path) -> tuple[str, tuple[str, ...]] | None:
    key = path.stem.lower()
    for name, pattern, preferred in DOMAIN_PATTERNS:
        if pattern.search(key):
            return name, preferred
    return None


def assign_archetypes(targets: list[Path]) -> dict[Path, tuple[str, str]]:
    """Assign each target `(archetype, domain_label)` with domain alignment and balance."""
    counts: Counter[str] = Counter({a: 0 for a in ARCHETYPES})
    assigned: dict[Path, tuple[str, str]] = {}
    unmatched: list[Path] = []

    for path in targets:
        rel = path.relative_to(ROOT).as_posix()
        hit = _match_domain(path)
        if hit is None:
            unmatched.append(path)
            continue
        domain_name, preferred = hit
        tie = _seed_int(rel)
        chosen = min(preferred, key=lambda arch: (counts[arch], (tie + ARCHETYPES.index(arch)) % 7))
        counts[chosen] += 1
        assigned[path] = (chosen, domain_name)

    for path in unmatched:
        rel = path.relative_to(ROOT).as_posix()
        tie = _seed_int(rel)
        chosen = min(
            ARCHETYPES, key=lambda arch: (counts[arch], (tie + ARCHETYPES.index(arch)) % 13)
        )
        counts[chosen] += 1
        assigned[path] = (chosen, "balanced")

    return assigned


def _fmt(value: float, digits: int = 3) -> str:
    return f"{value:.{digits}f}"


def _build_header(title: str, description: str, view: str, no_evidence: str) -> list[str]:
    return [
        f'scene "{_escape_quoted(title)}"',
        f'  description "{_escape_quoted(description)}"',
        f"  view {view}",
        f'  no_evidence "{_escape_quoted(no_evidence)}"',
        "",
    ]


def _render_unified_blind(rel: str, title: str, no_ev: str, rng: random.Random) -> str:
    substeps = 2
    iterations = rng.choice((2, 3))
    kernel_sigma = rng.uniform(0.28, 0.44)
    coupling_strength = rng.uniform(0.85, 1.25)

    cloth_y = rng.uniform(2.22, 2.48)
    cloth_w = rng.uniform(1.40, 1.65)
    cloth_mass = rng.uniform(0.14, 0.24)
    cloth_k = rng.uniform(2200.0, 3400.0)
    cloth_damp = rng.uniform(0.11, 0.20)
    cloth_cr = rng.uniform(0.03, 0.05)

    primary_kind = rng.choice(("sculpted_ridge", "cad_anvil", "cad_flange"))
    ox = rng.uniform(-0.22, 0.22)
    oz = rng.uniform(-0.18, 0.18)

    lines = _build_header(
        title,
        (
            "Converted to a multi-entity unified_world with blind global-BVH contact discovery: "
            f"self-colliding cloth with zero obstacle lists drops onto an unknown {primary_kind}, "
            "a deformable 3D tet beam, a discrete spring lattice, and a continuum 2D acoustic field "
            "monitored by a virtual microphone."
        ),
        "solid",
        no_ev,
    )
    lines += [
        "tier 10",
        "axes 3",
        "step 0.02 s",
        "stop at 0.44 s",
        "",
        "unified_world Arena",
        f"  substeps {substeps}",
        f"  iterations {iterations}",
        f"  kernel_sigma {_fmt(kernel_sigma)}",
        f"  coupling_strength {_fmt(coupling_strength)}",
        "",
        "world_entity Drape",
        "  world Arena",
        "  kind cloth",
        "  x 0.0",
        f"  y {_fmt(cloth_y)}",
        "  z 0.0",
        "  nx 6",
        "  ny 6",
        f"  width {_fmt(cloth_w)}",
        f"  height {_fmt(cloth_w)}",
        f"  mass {_fmt(cloth_mass)}",
        f"  stiffness {_fmt(cloth_k, 1)}",
        f"  damping {_fmt(cloth_damp)}",
        "  gravity -9.81",
        f"  contact_radius {_fmt(cloth_cr)}",
        "  self_collision on",
        "",
    ]

    if primary_kind == "sculpted_ridge":
        ridge_y = rng.uniform(1.52, 1.70)
        ridge_r = rng.uniform(0.36, 0.46)
        sculpt_s = rng.uniform(0.14, 0.24)
        flange_w = rng.uniform(1.85, 2.15)
        flange_d = rng.uniform(1.35, 1.55)
        lines += [
            "world_entity Ridge",
            "  world Arena",
            "  kind sculpted_ridge",
            f"  x {_fmt(ox)}",
            f"  y {_fmt(ridge_y)}",
            f"  z {_fmt(oz)}",
            f"  radius {_fmt(ridge_r)}",
            f"  sculpt_strength {_fmt(sculpt_s)}",
            "  contact_radius 0.02",
            "",
            "world_entity Flange",
            "  world Arena",
            "  kind cad_flange",
            "  x 0.0",
            "  y 1.12",
            "  z 0.0",
            f"  width {_fmt(flange_w)}",
            "  height 0.16",
            f"  depth {_fmt(flange_d)}",
            "  resolution 6",
            "",
        ]
    elif primary_kind == "cad_anvil":
        anvil_y = rng.uniform(1.56, 1.74)
        anvil_r = rng.uniform(0.28, 0.36)
        anvil_h = rng.uniform(0.28, 0.38)
        flange_w = rng.uniform(1.85, 2.15)
        lines += [
            "world_entity Anvil",
            "  world Arena",
            "  kind cad_anvil",
            f"  x {_fmt(ox)}",
            f"  y {_fmt(anvil_y)}",
            f"  z {_fmt(oz)}",
            f"  radius {_fmt(anvil_r)}",
            f"  height {_fmt(anvil_h)}",
            "  resolution 6",
            "",
            "world_entity BaseFlange",
            "  world Arena",
            "  kind cad_flange",
            "  x 0.0",
            "  y 1.10",
            "  z 0.0",
            f"  width {_fmt(flange_w)}",
            "  height 0.15",
            "  depth 1.45",
            "  resolution 6",
            "",
        ]
    else:
        flange_y = rng.uniform(1.48, 1.66)
        flange_w = rng.uniform(1.80, 2.15)
        flange_d = rng.uniform(1.30, 1.55)
        lines += [
            "world_entity Flange",
            "  world Arena",
            "  kind cad_flange",
            f"  x {_fmt(ox)}",
            f"  y {_fmt(flange_y)}",
            f"  z {_fmt(oz)}",
            f"  width {_fmt(flange_w)}",
            "  height 0.16",
            f"  depth {_fmt(flange_d)}",
            "  resolution 6",
            "",
            "world_entity Ridge",
            "  world Arena",
            "  kind sculpted_ridge",
            f"  x {_fmt(-ox * 0.6)}",
            "  y 1.08",
            "  z 0.0",
            "  radius 0.38",
            "  sculpt_strength 0.16",
            "  contact_radius 0.02",
            "",
        ]

    beam_w = rng.uniform(2.40, 2.85)
    beam_mass = rng.uniform(0.20, 0.32)
    beam_k = rng.uniform(3600.0, 4800.0)
    lat_nx = rng.choice((10, 12))
    lat_spacing = rng.uniform(0.20, 0.24)
    lat_mode = rng.choice((1, 2, 3))
    lat_amp = rng.uniform(0.04, 0.07)
    air_w = rng.uniform(3.40, 3.90)
    c0 = rng.uniform(332.0, 354.0)
    mic_x = rng.uniform(0.35, 0.72)
    mic_y = rng.uniform(0.35, 0.70)

    lines += [
        "world_entity Beam",
        "  world Arena",
        "  kind tet",
        "  x 0.0",
        "  y 0.55",
        "  z 0.0",
        "  nx 5",
        "  ny 1",
        "  nz 2",
        f"  width {_fmt(beam_w)}",
        "  height 0.28",
        "  depth 0.9",
        f"  mass {_fmt(beam_mass)}",
        f"  stiffness {_fmt(beam_k, 1)}",
        "  damping 0.12",
        "  contact_radius 0.03",
        "",
        "world_entity Lattice",
        "  world Arena",
        "  kind lattice",
        f"  x {_fmt(-0.5 * lat_nx * lat_spacing)}",
        "  y 0.30",
        "  z 0.0",
        f"  nx {lat_nx}",
        f"  spacing {_fmt(lat_spacing)}",
        "  mass 0.05",
        "  stiffness 90.0",
        "  damping 0.04",
        f"  mode {lat_mode}",
        f"  amplitude {_fmt(lat_amp)}",
        "",
        "world_entity AirField",
        "  world Arena",
        "  kind acoustic",
        f"  x {_fmt(-0.5 * air_w)}",
        "  y 0.30",
        f"  z {_fmt(-0.5 * air_w)}",
        "  nx 16",
        "  ny 16",
        f"  width {_fmt(air_w)}",
        f"  depth {_fmt(air_w)}",
        f"  sound_speed {_fmt(c0, 1)}",
        "",
        "microphone Mic",
        "  target AirField",
        f"  x {_fmt(mic_x)}",
        f"  y {_fmt(mic_y)}",
        "  sample_rate 44100",
        "",
        "ask contact_count = Arena.contact_count",
        "ask first_contact_time = Arena.first_contact_time_s",
        "ask total_impulse = Arena.total_impulse",
        "ask peak_tet_deflection = Arena.peak_tet_deflection",
        "ask peak_pressure = Arena.peak_pressure",
        "ask bvh_triangles = Arena.bvh_triangles",
        "ask mic_peak = Mic.peak_pressure",
        "ask mic_rms = Mic.rms_pressure",
        "",
    ]
    return "\n".join(lines)


def _render_vibro_acoustic(rel: str, title: str, no_ev: str, rng: random.Random) -> str:
    mat = rng.choice(SOLID_MATERIALS)
    nx = rng.choice((14, 16, 18))
    length = rng.uniform(0.90, 1.15)
    boundary_solid = rng.choice(("free", "fixed"))
    shear_ratio = rng.uniform(0.26, 0.50)

    ac_n = rng.choice((16, 18))
    c0 = rng.uniform(330.0, 358.0)
    amp = rng.uniform(1.9, 2.5)
    boundary_ac = "rigid"
    damping = rng.uniform(0.8, 1.8)
    strength = rng.uniform(0.08, 0.16)
    b1_x = 0.48 * length
    b1_y1 = rng.uniform(0.48, 0.58) * length
    b2_x = 0.72 * length
    b2_y0 = rng.uniform(0.42, 0.52) * length
    thick = 0.06 * length
    thresh = rng.uniform(0.10, 0.18)
    step_str = "3.5e-6 s" if mat == "silicon" else "5.0e-6 s"

    lines = _build_header(
        title,
        (
            f"Converted to a two-way coupled elastic_solid ({mat}) and baffled acoustic_box duct "
            "with staggered CSG baffles, dual virtual microphones, and an emergent watch/stop when "
            "threshold arrival event."
        ),
        "plane",
        no_ev,
    )
    lines += [
        "tier 10",
        "axes 2",
        f"step {step_str}",
        "",
        "elastic_solid Plate",
        f"  nx {nx}",
        f"  ny {nx}",
        f"  length {_fmt(length)}",
        f"  material {mat}",
        f"  boundary {boundary_solid}",
        f"  shear_ratio {_fmt(shear_ratio)}",
        "",
        "acoustic_box Duct",
        f"  nx {ac_n}",
        f"  ny {ac_n}",
        f"  sound_speed {_fmt(c0, 1)}",
        f"  length {_fmt(length)}",
        f"  amplitude {_fmt(amp)}",
        f"  boundary {boundary_ac}",
        f"  damping {_fmt(damping)}",
        (
            f'  obstacle_sdf "baffle {_fmt(b1_x)} 0.0 {_fmt(b1_x)} {_fmt(b1_y1)} {_fmt(thick)}; '
            f'baffle {_fmt(b2_x)} {_fmt(b2_y0)} {_fmt(b2_x)} {_fmt(length)} {_fmt(thick)}"'
        ),
        "",
        "couple PlateToAir",
        "  source Plate",
        "  target Duct",
        "  mode two_way",
        f"  strength {_fmt(strength)}",
        "",
        "microphone MicNear",
        "  target Duct",
        f"  x {_fmt(0.30 * length)}",
        f"  y {_fmt(0.50 * length)}",
        "  sample_rate 44100",
        "",
        "microphone MicFar",
        "  target Duct",
        f"  x {_fmt(0.85 * length)}",
        f"  y {_fmt(0.50 * length)}",
        "  sample_rate 44100",
        "",
        f"watch arrival: MicFar.peak_pressure reaches {_fmt(thresh)}",
        "stop when arrival",
        "",
        "ask t_arrival = arrival.time",
        "ask plate_energy = Plate.energy",
        "ask duct_energy = Duct.energy",
        "ask near_rms = MicNear.rms_pressure",
        "ask far_peak = MicFar.peak_pressure",
        "",
    ]
    return "\n".join(lines)


def _render_turbulent_cfd(rel: str, title: str, no_ev: str, rng: random.Random) -> str:
    idx = _seed_int(rel) % len(TURBULENCE_MODELS)
    turb = TURBULENCE_MODELS[idx]
    nx = rng.choice((14, 16))
    length = rng.uniform(0.85, 1.25)
    visc = rng.uniform(0.0025, 0.0075)
    lid_speed = rng.uniform(1.1, 2.3)
    boundary = rng.choice(("cavity", "channel"))
    ac_boundary = rng.choice(("absorbing", "rigid"))
    c0 = rng.uniform(332.0, 358.0)
    amp = rng.uniform(0.85, 1.50)
    strength = rng.uniform(0.05, 0.11)

    if rng.random() < 0.65:
        bx = rng.uniform(0.42, 0.58) * length
        by = rng.uniform(0.35, 0.55) * length
        sdf = f"baffle {_fmt(bx)} 0.0 {_fmt(bx)} {_fmt(by)} {_fmt(0.07 * length)}"
    else:
        cx = rng.uniform(0.42, 0.58) * length
        cy = rng.uniform(0.38, 0.62) * length
        rad = rng.uniform(0.09, 0.14) * length
        sdf = f"circle {_fmt(cx)} {_fmt(cy)} {_fmt(rad)}"

    lines = _build_header(
        title,
        (
            f"Converted to a turbulent fluid_box ({turb}, wall_function on) with CSG obstacle "
            "geometry, coupled with an acoustic_box chamber monitored by a virtual microphone."
        ),
        "plane",
        no_ev,
    )
    lines += [
        "tier 10",
        "axes 2",
        "step 0.005 s",
        "stop at 0.04 s",
        "",
        "fluid_box Cavity",
        f"  nx {nx}",
        f"  ny {nx}",
        f"  viscosity {_fmt(visc, 4)}",
        f"  lid_speed {_fmt(lid_speed)}",
        f"  length {_fmt(length)}",
        f"  boundary {boundary}",
        f"  turbulence {turb}",
        "  wall_function on",
    ]
    if turb == "smagorinsky_les":
        cs = rng.uniform(0.12, 0.20)
        lines.append(f"  smagorinsky_cs {_fmt(cs)}")
    lines += [
        f'  obstacle_sdf "{sdf}"',
        "",
        "acoustic_box Chamber",
        "  nx 16",
        "  ny 16",
        f"  sound_speed {_fmt(c0, 1)}",
        f"  length {_fmt(length)}",
        f"  amplitude {_fmt(amp)}",
        f"  boundary {ac_boundary}",
        f"  obstacle_x {_fmt(0.50 * length)}",
        f"  obstacle_y {_fmt(0.35 * length)}",
        f"  obstacle_size {_fmt(0.12 * length)}",
        "",
        "couple FlowToSound",
        "  source Cavity",
        "  target Chamber",
        "  mode two_way",
        f"  strength {_fmt(strength)}",
        "",
        "microphone Listener",
        "  target Chamber",
        f"  x {_fmt(0.74 * length)}",
        f"  y {_fmt(0.64 * length)}",
        "  sample_rate 44100",
        "",
        "ask max_nu_t = Cavity.max_nu_t",
        "ask wall_shear = Cavity.wall_shear",
        "ask flow_peak_pressure = Cavity.peak_pressure",
        "ask flow_energy = Cavity.energy",
        "ask flow_div = Cavity.divergence",
        "ask acoustic_energy = Chamber.energy",
        "ask mic_peak = Listener.peak_pressure",
        "ask mic_rms = Listener.rms_pressure",
        "",
    ]
    return "\n".join(lines)


def _render_reacting_flow(rel: str, title: str, no_ev: str, rng: random.Random) -> str:
    mode1 = rng.choice(("znd", "znd", "sod"))
    nx1 = rng.choice((64, 80))
    len1 = rng.uniform(12.0, 18.0) if mode1 == "znd" else rng.uniform(1.0, 2.0)
    gamma = rng.uniform(1.32, 1.56)
    p0 = rng.uniform(0.85, 1.35)
    rho0 = rng.uniform(0.85, 1.30)
    q1 = rng.uniform(7.0, 12.0)
    pre1 = rng.uniform(170.0, 260.0)
    ea1 = rng.uniform(9.0, 13.5)
    t_ign1 = rng.uniform(1.35, 1.65)

    n2 = rng.choice((14, 16))
    len2 = rng.uniform(1.8, 2.5)
    q2 = rng.uniform(3.2, 5.8)
    pre2 = rng.uniform(60.0, 105.0)
    ea2 = rng.uniform(4.8, 7.2)
    t_ign2 = rng.uniform(1.15, 1.45)

    lines = _build_header(
        title,
        (
            f"Converted to a dual compressible reacting flow world pairing a 1D {mode1} wave tube "
            "with a 2D reacting circular blast chamber using HLLC fluxes, MUSCL-Hancock "
            "reconstruction, and Arrhenius chemistry."
        ),
        "plane",
        no_ev,
    )
    lines += [
        "tier 10",
        "axes 2",
        "step 0.15 s",
        "stop at 1.05 s",
        "",
        "reacting_flow Primary",
        f"  mode {mode1}",
        f"  nx {nx1}",
        f"  length {_fmt(len1, 2)}",
        f"  gamma {_fmt(gamma, 3)}",
        f"  p0 {_fmt(p0, 3)}",
        f"  rho0 {_fmt(rho0, 3)}",
        f"  q_heat {_fmt(q1, 2)}",
        f"  pre_exp {_fmt(pre1, 1)}",
        f"  act_energy {_fmt(ea1, 2)}",
        f"  t_ign {_fmt(t_ign1, 2)}",
        "  cfl 0.35",
        "",
        "reacting_flow Blast2D",
        "  mode blast2d",
        f"  nx {n2}",
        f"  ny {n2}",
        f"  length {_fmt(len2, 2)}",
        f"  gamma {_fmt(gamma, 3)}",
        f"  p0 {_fmt(p0, 3)}",
        f"  rho0 {_fmt(rho0, 3)}",
        f"  q_heat {_fmt(q2, 2)}",
        f"  pre_exp {_fmt(pre2, 1)}",
        f"  act_energy {_fmt(ea2, 2)}",
        f"  t_ign {_fmt(t_ign2, 2)}",
        "  cfl 0.35",
        "",
        "ask detonation_speed = Primary.detonation_speed",
        "ask cj_speed = Primary.cj_speed",
        "ask detonation_peak_p = Primary.peak_pressure",
        "ask detonation_burn = Primary.burn_fraction",
        "ask detonation_max_y = Primary.max_progress",
        "ask blast_peak_p = Blast2D.peak_pressure",
        "ask blast_burn = Blast2D.burn_fraction",
        "ask blast_mass = Blast2D.mass",
        "",
    ]
    return "\n".join(lines)


def _render_adaptive_fem3d(rel: str, title: str, no_ev: str, rng: random.Random) -> str:
    geom = "cad_flange" if (_seed_int(rel) % 2 == 0) else "box"
    subdivisions = rng.choice((3, 4))
    refine_passes = 1
    fraction = rng.uniform(0.15, 0.24)
    diffusivity = rng.uniform(0.65, 1.90)
    source_strength = rng.uniform(6.5, 15.5)
    length = rng.uniform(0.85, 1.35)
    hole_radius = rng.uniform(0.16, 0.28)
    c0 = rng.uniform(332.0, 358.0)
    amp = rng.uniform(0.85, 1.45)
    ac_boundary = rng.choice(("absorbing", "rigid"))

    lines = _build_header(
        title,
        (
            f"Converted to a 3D adaptive CSG CAD tetrahedral P1 FEM solve ({geom}) with "
            "gradient-driven Rivara longest-edge bisection paired with an acoustic_box cavity "
            "and virtual microphone."
        ),
        "solid",
        no_ev,
    )
    lines += [
        "tier 10",
        "axes 3",
        "step 0.01 s",
        "stop at 0.2 s",
        "",
        "adaptive_fem3d Solid",
        f"  geometry {geom}",
        f"  subdivisions {subdivisions}",
        f"  refine_passes {refine_passes}",
        f"  fraction {_fmt(fraction)}",
        f"  diffusivity {_fmt(diffusivity)}",
        f"  source_strength {_fmt(source_strength, 2)}",
        f"  length {_fmt(length)}",
        f"  hole_radius {_fmt(hole_radius)}",
        "",
        "acoustic_box Cavity",
        "  nx 14",
        "  ny 14",
        f"  sound_speed {_fmt(c0, 1)}",
        f"  length {_fmt(length)}",
        f"  amplitude {_fmt(amp)}",
        f"  boundary {ac_boundary}",
        "",
        "microphone Mic",
        "  target Cavity",
        f"  x {_fmt(0.72 * length)}",
        f"  y {_fmt(0.54 * length)}",
        "  sample_rate 44100",
        "",
        "ask initial_tets = Solid.initial_tets",
        "ask final_tets = Solid.tets",
        "ask splits = Solid.splits",
        "ask nodes = Solid.nodes",
        "ask conforming = Solid.conforming",
        "ask min_dihedral_deg = Solid.min_dihedral_deg",
        "ask volume = Solid.volume",
        "ask u_peak = Solid.u_peak",
        "ask energy = Solid.energy",
        "ask mic_rms = Mic.rms_pressure",
        "",
    ]
    return "\n".join(lines)


def _render_chaotic_swarm(rel: str, title: str, no_ev: str, rng: random.Random) -> str:
    n_orbs = rng.choice((4, 5, 6))
    n_bodies = 2 + n_orbs
    m_a = rng.uniform(0.85, 1.25) * 1.0e11
    m_b = rng.uniform(0.65, 0.95) * 1.0e11
    m_orb = rng.uniform(0.85, 1.65) * 1.0e9

    ax = rng.uniform(-1.55, -1.25)
    bx = rng.uniform(1.55, 1.90)
    orb1_x = rng.uniform(3.35, 3.85)
    orb1_y = rng.uniform(3.05, 3.35)
    orb1_vx = rng.uniform(0.35, 0.65)
    orb1_vy = rng.uniform(2.20, 2.60)
    t_bend = rng.uniform(0.10, 0.14)
    y_esc = orb1_y + rng.uniform(0.45, 0.56)

    base_orbs = (
        ((-3.8, 0.25), (-0.18, -1.70)),
        ((0.25, 4.10), (-1.65, 0.08)),
        ((-0.20, -4.10), (1.62, -0.06)),
        ((2.70, 2.80), (-1.20, 1.35)),
        ((-2.70, 2.70), (-1.15, -1.25)),
    )

    n_pairs = n_bodies * (n_bodies - 1) // 2
    lines = _build_header(
        title,
        (
            f"Converted to a {n_bodies}-body mutually gravitating chaotic swarm ({n_pairs} pair "
            f"interactions) with a mid-run power-law bend (bend A5.3 3 at {_fmt(t_bend, 2)} s) "
            "switching gravity from inverse-square to inverse-cube, halted by an emergent escape "
            "watch."
        ),
        "plane",
        no_ev,
    )
    lines += [
        "tier 5",
        "axes 2",
        "planet none",
        "gravitation on",
        "step 0.08 s",
        "",
        f"let mA = {m_a:.3e} kg",
        f"let mB = {m_b:.3e} kg",
        f"let m_orb = {m_orb:.3e} kg",
        "",
        "body BinaryA",
        "  mass mA",
        f"  place ({_fmt(ax, 2)} m, 0.0 m)",
        f"  velocity (0.0 m/s, {_fmt(rng.uniform(-0.92, -0.74), 2)} m/s)",
        "",
        "body BinaryB",
        "  mass mB",
        f"  place ({_fmt(bx, 2)} m, 0.0 m)",
        f"  velocity (0.0 m/s, {_fmt(rng.uniform(0.92, 1.18), 2)} m/s)",
        "",
        "body Orb1",
        "  mass m_orb",
        f"  place ({_fmt(orb1_x, 2)} m, {_fmt(orb1_y, 2)} m)",
        f"  velocity ({_fmt(orb1_vx, 2)} m/s, {_fmt(orb1_vy, 2)} m/s)",
        "",
    ]
    for i in range(n_orbs - 1):
        (px, py), (vx, vy) = base_orbs[i]
        px += rng.uniform(-0.22, 0.22)
        py += rng.uniform(-0.22, 0.22)
        vx += rng.uniform(-0.14, 0.14)
        vy += rng.uniform(-0.14, 0.14)
        lines += [
            f"body Orb{i + 2}",
            "  mass m_orb",
            f"  place ({_fmt(px, 2)} m, {_fmt(py, 2)} m)",
            f"  velocity ({_fmt(vx, 2)} m/s, {_fmt(vy, 2)} m/s)",
            "",
        ]

    lines += [
        f"bend A5.3 3 at {_fmt(t_bend, 2)} s",
        "",
        f"watch escape_1: Orb1.y reaches {_fmt(y_esc, 2)} m",
        "watch turn_2: Orb2.v.x reaches 0 m/s",
        "",
        "stop when escape_1",
        "",
        "ask t_escape = escape_1.time",
        "ask orb1_speed = sqrt(Orb1.v.x^2 + Orb1.v.y^2)",
        "ask orb2_x = Orb2.x",
        "ask orb3_y = Orb3.y",
        "",
    ]
    return "\n".join(lines)


RENDERERS = {
    "unified_blind": _render_unified_blind,
    "vibro_acoustic": _render_vibro_acoustic,
    "turbulent_cfd": _render_turbulent_cfd,
    "reacting_flow": _render_reacting_flow,
    "adaptive_fem3d": _render_adaptive_fem3d,
    "chaotic_swarm": _render_chaotic_swarm,
}


def _verify_one(item: tuple[str, str, str]) -> dict:
    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))
    rel_path, archetype, category = item
    path = ROOT / rel_path
    src = path.read_text(encoding="utf-8")
    from simulation.api import sdk

    t0 = time.perf_counter()
    compiled = sdk.compile_scene(src, file=str(path), folder=path.parent)
    t1 = time.perf_counter()
    if not compiled.ok:
        err = compiled.diagnostics[0].message if compiled.diagnostics else compiled.lowering_reason
        return {
            "path": rel_path,
            "archetype": archetype,
            "category": category,
            "compile_ok": False,
            "run_ok": False,
            "finite": False,
            "compile_s": t1 - t0,
            "run_s": 0.0,
            "steps": 0,
            "stop": "",
            "error": f"compile: {err}",
        }
    run_res = sdk.run_scene(src, file=str(path), folder=path.parent)
    t2 = time.perf_counter()
    finite = True
    bad_ans = ""
    for ans in run_res.answers:
        val = ans.get("value") if isinstance(ans, dict) else getattr(ans, "value", None)
        if isinstance(val, dict) and "value" in val:
            num = val["value"]
            if isinstance(num, (int, float)) and not math.isfinite(float(num)):
                finite = False
                bad_ans = str(ans.get("name", "?"))
                break
        elif isinstance(val, (int, float)) and not math.isfinite(float(val)):
            finite = False
            bad_ans = str(ans.get("name", "?")) if isinstance(ans, dict) else "?"
            break
    err_msg = ""
    if not run_res.ok:
        if run_res.diagnostics:
            err_msg = f"run: {run_res.diagnostics[0].message}"
        else:
            err_msg = f"run: {run_res.report or 'failed'}"
    elif not finite:
        err_msg = f"non-finite answer: {bad_ans}"
    return {
        "path": rel_path,
        "archetype": archetype,
        "category": category,
        "compile_ok": True,
        "run_ok": bool(run_res.ok and finite),
        "finite": finite,
        "compile_s": t1 - t0,
        "run_s": t2 - t1,
        "steps": int(run_res.steps or 0),
        "stop": str(run_res.stop or ""),
        "error": err_msg,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dry-run", action="store_true", help="Print plan without writing files.")
    parser.add_argument("--write", action="store_true", help="Write all converted .scene files.")
    parser.add_argument(
        "--verify", action="store_true", help="Compile and run all converted files."
    )
    parser.add_argument("--workers", type=int, default=min(8, os.cpu_count() or 4))
    parser.add_argument("--json-report", type=str, default="", help="Optional JSON report path.")
    args = parser.parse_args(argv)

    if not (args.dry_run or args.write or args.verify):
        args.dry_run = True

    targets = collect_targets()
    assigned = assign_archetypes(targets)

    by_category: Counter[str] = Counter()
    archetype_counts: Counter[str] = Counter()
    domain_counts: Counter[str] = Counter()
    for path in targets:
        by_category[path.parent.name] += 1
        arch, domain = assigned[path]
        archetype_counts[arch] += 1
        domain_counts[domain] += 1

    print(f"total_converted={len(targets)}")
    print("by_category:", dict(sorted(by_category.items())))
    print("archetype_counts:", dict(sorted(archetype_counts.items())))
    print("domain_counts:", dict(sorted(domain_counts.items())))

    if args.write:
        for path in targets:
            rel = path.relative_to(ROOT).as_posix()
            arch, _ = assigned[path]
            title, no_ev = _extract_header(path)
            rng = random.Random(_seed_int(rel))
            rendered = RENDERERS[arch](rel, title, no_ev, rng)
            path.write_text(rendered, encoding="utf-8")
        print(f"wrote {len(targets)} files.")

    if args.verify:
        items = [(p.relative_to(ROOT).as_posix(), assigned[p][0], p.parent.name) for p in targets]
        results: list[dict] = []
        t_start = time.perf_counter()
        with ProcessPoolExecutor(max_workers=max(1, args.workers)) as pool:
            futs = [pool.submit(_verify_one, item) for item in items]
            done = 0
            for fut in as_completed(futs):
                res = fut.result()
                results.append(res)
                done += 1
                if not res["run_ok"]:
                    print(
                        f"FAIL [{done}/{len(items)}] {res['path']} ({res['archetype']}): {res['error']}"
                    )
                elif done % 100 == 0 or done == len(items):
                    print(
                        f"progress {done}/{len(items)} elapsed={time.perf_counter() - t_start:.1f}s"
                    )

        compile_ok = sum(1 for r in results if r["compile_ok"])
        run_ok = sum(1 for r in results if r["run_ok"])
        failures = [r for r in results if not r["run_ok"]]
        runtimes = [r["run_s"] for r in results if r["compile_ok"]]
        sorted_rt = sorted(runtimes)
        p50 = statistics.median(sorted_rt) if sorted_rt else 0.0
        p95 = sorted_rt[int(0.95 * (len(sorted_rt) - 1))] if sorted_rt else 0.0
        mx = sorted_rt[-1] if sorted_rt else 0.0
        over_3s = sum(1 for x in sorted_rt if x > 3.0)
        summary = {
            "total_converted": len(targets),
            "compile_ok": compile_ok,
            "run_ok": run_ok,
            "failures": len(failures),
            "failed_items": failures[:30],
            "archetype_counts": dict(sorted(archetype_counts.items())),
            "by_category": dict(sorted(by_category.items())),
            "runtime_s": {
                "min": round(sorted_rt[0], 3) if sorted_rt else 0.0,
                "p50": round(p50, 3),
                "p95": round(p95, 3),
                "max": round(mx, 3),
                "over_3s": over_3s,
                "wall_s": round(time.perf_counter() - t_start, 2),
            },
        }
        print(json.dumps(summary, indent=2))
        if args.json_report:
            Path(args.json_report).write_text(json.dumps(summary, indent=2), encoding="utf-8")
        return 0 if not failures else 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
