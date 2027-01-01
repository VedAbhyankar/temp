# Commercial Head-to-Head Peer Benchmarks

Generated directly from `artifacts/benchmarks/peer_suite_live.json` via
`tools/bench/peers/render_benchmark_md.py`.

- Generated (UTC): `2027-01-01T09:43:18Z`
- Platform: `macOS-26.2-arm64-arm-64bit` (arm64)
- Docker peer daemon: online (29.10.2)
- Measurement method: isolated child process `ru_maxrss` on host and `/proc/<pid>/status` `VmHWM` inside Linux Docker containers.

## Verticals V1 to V7

| Input | Tool Used | Output |
| --- | --- | --- |
| 2D Poisson -lap(u)=2*pi^2*sin(pi*x)*sin(pi*y), Dirichlet u=0, P1 tris | physics-engine 0.2.0 (Pure-Python P1 CG) | N=24: 13.96 ms (Linf=2.38e-03); N=32: 33.03 ms (Linf=1.34e-03); RSS 51.22 MB |
| 2D Poisson -lap(u)=2*pi^2*sin(pi*x)*sin(pi*y), Dirichlet u=0, P1 tris | scikit-fem 13.1.0 + SciPy LU | N=24: 5.37 ms (Linf=1.43e-03); N=32: 5.25 ms (Linf=8.03e-04); RSS 63.22 MB |
| 2D Poisson -lap(u)=2*pi^2*sin(pi*x)*sin(pi*y), Dirichlet u=0, P1 tris | Docker dolfinx 0.12.0 / PETSc 3.26.1 LU | N=24: 1.89 ms (Linf=1.43e-03); N=32: 2.63 ms (Linf=8.03e-04); RSS 196.90 MB |
| 2D lid-driven cavity Re=100 (nu=0.01, u_lid=1.0), 64x64 T=1.0s (400 steps, dt=0.0025) | physics-engine 0.2.0 (MAC + C99 MGPCG) | Py 32x32x200: 18343.14 ms; C99 64x64x400 compile 389.47 ms, warm 6036.91 ms; RSS 23.16 MB |
| 2D lid-driven cavity Re=100 (nu=0.01, u_lid=1.0), 64x64 T=1.0s (400 steps, dt=0.0025) | OpenFOAM v2512 (icoFoam) | warm 9980.18 ms; RSS 32.32 MB |
| 2-level GKSL Lindblad qubit (omega=1, gamma_relax=0.2, gamma_dephase=0.1, /+&gt; init, T=2.0) | physics-engine 0.2.0 (Pure-Python RK4) | 200 steps: 16.29 ms (p0=0.335160); 2000 steps: 175.26 ms (p0=0.335160); RSS 16.48 MB; max /dp0/=2.68e-09 |
| 2-level GKSL Lindblad qubit (omega=1, gamma_relax=0.2, gamma_dephase=0.1, /+&gt; init, T=2.0) | QuTiP 5.3.1 | 200 steps: 2.52 ms (p0=0.335160); 2000 steps: 18.44 ms (p0=0.335160); RSS 103.48 MB |
| Rod pendulum L=1m, g=9.80665, theta0=0.5 rad, T=2.0s, dt=1e-3 (2000 steps) | physics-engine 0.2.0 (ref / emitted-py / C99) | ref 637.56 ms; emitted-py 249.10 ms; C99 compile 178.58 ms, warm 4.96 ms; x=0.476413074; RSS 58.27 MB |
| Rod pendulum L=1m, g=9.80665, theta0=0.5 rad, T=2.0s, dt=1e-3 (2000 steps) | SciPy 1.17.1 DOP853 | warm 1.41 ms; x=0.476412949; RSS 75.20 MB |
| Rod pendulum L=1m, g=9.80665, theta0=0.5 rad, T=2.0s, dt=1e-3 (2000 steps) | SymPy 1.14.0 lambdify + DOP853 | codegen 6.59 ms; warm 4.14 ms; x=0.476412949; RSS 111.03 MB |
| Rod pendulum L=1m, g=9.80665, theta0=0.5 rad, T=2.0s, dt=1e-3 (2000 steps) | MuJoCo 4.2.0 RK4 | warm 12.80 ms; x=0.476412949; RSS 50.42 MB |
| 2D acoustic FDTD 80x80 (334 steps, rigid walls) + 3D Metal GPU 64^3 (100 steps) | physics-engine 0.2.0 (Python 2D + Metal 3D GPU) | Py 2D: 1292.11 ms (1.65 Mcs/s); Metal 3D 64^3: 5.59 ms (4692.14 Mcs/s, max_err=None); RSS 57.50 MB |
| 2D acoustic FDTD 80x80 (334 steps, rigid walls) + 3D Metal GPU 64^3 (100 steps) | NumPy 2.4.6 vectorized 2D FDTD | warm 16.48 ms (129.73 Mcs/s); RSS 29.48 MB |
| 2D acoustic FDTD 80x80 (334 steps, rigid walls) + 3D Metal GPU 64^3 (100 steps) | OpenFOAM v2512 (acousticFoam) | warm 156.77 ms (13.64 Mcs/s); RSS 66.68 MB |
| 8x8 deformable cloth, 50 frames (dt=0.01s, T=0.5s, 4 substeps) | physics-engine 0.2.0 (XPBD Python / C99) | Py 65.74 ms; C99 kernel 0.55 ms; RSS 20.44 MB |
| 8x8 deformable cloth, 50 frames (dt=0.01s, T=0.5s, 4 substeps) | MuJoCo 4.2.0 | warm 11.40 ms; RSS 52.38 MB |
| 3D linear elasticity tet cantilever (72 tets, 81 DOFs, E=1 MPa) | physics-engine 0.2.0 (3D FEM PCG / C99) | Py PCG 9.55 ms; C99 kernel 0.059 ms; max_vm=10556.01 Pa; RSS 23.62 MB |
| 3D linear elasticity tet cantilever (72 tets, 81 DOFs, E=1 MPa) | SciPy 1.17.1 sparse spsolve | warm 0.18 ms; max /u/=1.019004e-02; RSS 57.78 MB |

## Vertical V8: Interop and Toolchain Round-Trips

| Input | Tool Used | Output |
| --- | --- | --- |
| ROD_PENDULUM.scene -&gt; static .a + header | clang++ -std=c++17 | PASS: stdout=0.476629 |
| ROD_PENDULUM.scene -&gt; FMI 2.0 .fmu | FMPy 0.3.32 | PASS: rows=6, t_end=0.5, peak_rss_mb=37.62 |
| ROD_PENDULUM.scene -&gt; FMI 3.0 .fmu | FMPy 0.3.32 | PASS: rows=6, t_end=0.5, peak_rss_mb=37.03 |
| Binary zlib tetrahedron .vtu | PyVista 0.48.4 / VTK 9.6.2 | PASS: n_points=4, n_cells=1, peak_rss_mb=93.31 |
| Binary zlib tetrahedron .vtu | ParaView 6.2.1 pvpython | PASS: stdout=PV 4 1 |
| Binary Gmsh v4.1 tetrahedron .msh | Gmsh 5.0.0-git -check | PASS |
| ROD_PENDULUM.scene -&gt; MJCF .xml | MuJoCo 4.2.0 | PASS: nq=1, t=0.10000000000000007, peak_rss_mb=50.56 |
| Binary glTF 2.0 tetrahedron .glb | Blender 5.3.1 headless | PASS: stdout= INFO: glTF import finished in 0.01s
BLD 4
Blender 5.3.1 (hash 6dba84d904e6 built 2026-12-08 01:43:02)

Blender quit |

Reproduce with:

```bash
/opt/anaconda3/envs/physics-engine/bin/python tools/bench/peers/run_peer_benchmarks.py
python3 tools/bench/peers/render_benchmark_md.py
python3 tools/build_docs.py
```
