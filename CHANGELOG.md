# Changelog

## 0.2.0 (2026-12-30)

### Added
- Declarative 3D OpenGL 4.1 HDR cinema engine (`layout field3d`): full `mesh_cinema.record()` pipeline driven directly by compiled `.scene` objects, dark cinema title and end cards, physical `.wav` audio muxing, and 9 long-form (`36-44.5 s`, `1920x1080@60fps`) flagship films in `worlds/flagships/`.
- `.scene` language ergonomics: optional SI units (`scalar <unit>`) on general solver physical parameters (`sound_speed 343 m/s`, `length 100 cm`, `density 2700 kg/m^3`, `lame_mu 2.6e10 Pa`) while keeping bare floats backwards-compatible and rejecting wrong units with `E401`.
- Scratch-style zero-server WebAssembly Studio (`web/wasm/`): bidirectional visual block composer (`Blocks | Split | Code`), universal heatmap, wave, bridge, Bloch, and orbit Canvas, WCAG 2.1 AA colormaps (`Diverging`, `Viridis`, `Cividis`), in-browser microphone audio playback, and 61 curated examples.
- Interactive Engine Labs (`docs/site/codebase.html#tab=labs`): 7 offline visual explainer labs (intervals and tri-state `decide()`, symbolic Euler-Lagrange and Noether stepper, Yoshida-4 vs RK4 drift, Chorin MAC Hodge projection, Yee FDTD CFL stability, quantum tunneling and GPE norm, and clickable compiler learning tracks).
- Engineering, geometry, and pedagogy suite:
  - `simulation/solvers/geometry.py`: CSG/SDF primitives (`BoxSDF`, `CircleSDF`, `SphereSDF`, `BaffleSDF`, `AirfoilSDF`, `UnionSDF`, `SubtractSDF`) and ASCII/binary STL voxelizer wired into `AcousticWave2D.apply_sdf()`.
  - `emit_targets.py`: standalone C99 outward-rounded interval kernel (`--target c`) and WebGPU WGSL compute shader (`--target wgsl`) text emitters.
  - `simulation/api/engineering.py` and CLI: `world optimize`, `world uq` (LHS and sensitivity), `world certify` (SHA-256 V&V certificate and Richardson order), and `world grade` (rubric auto-grader with partial credit).
  - Enterprise release files (`LICENSE`, `SECURITY.md`, `.github/workflows/pages.yml`, `.github/workflows/release.yml`) and 3 vertical pilot packs in `worlds/pilots/`.
- Monograph and AI pipeline: self-contained 42-chapter monograph in `docs/book/`, live progress and NaN-alert training status parser, and sanitized SFT/RLVR detached training pipeline.

### Removed
- Retired hardcoded `tools/scene_tools/render_frontier_opus.py` (706 LOC) and 6 stale 6-second toy MP4 clips.
