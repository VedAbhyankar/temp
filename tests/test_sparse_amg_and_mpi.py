"""Tests for pure-Python sparse CSR, RCM ordering, Ruge-Stuben AMG, direct solvers, and live MPI."""

from __future__ import annotations

import math
from pathlib import Path
import random
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from simulation.language.codegen.mpi_amg_emitter import (
    compile_and_run_mpi,
    compile_mpi,
    emit_mpi_acoustic_fdtd_c99,
    emit_mpi_poisson_mgpcg_c99,
    run_mpi_executable,
)
from simulation.solvers.sparse_solvers import (
    RugeStubenAMG,
    SparseCSR,
    amg_pcg_solve,
    rcm_ordering,
    sparse_cholesky_solve,
    sparse_lu_solve,
)


def _read_dump(path: Path) -> list[float]:
    lines = path.read_text(encoding="utf-8").strip().splitlines()
    return [float(line) for line in lines[1:]]


def _max_abs_diff(a: list[float], b: list[float]) -> float:
    assert len(a) == len(b)
    return max(abs(x - y) for x, y in zip(a, b))


def test_sparse_csr_algebra_and_galerkin_product():
    A = SparseCSR.from_coo(
        4,
        4,
        [0, 0, 1, 1, 2, 2, 3, 3, 0, 1, 2, 1, 2, 3, 0],
        [0, 1, 0, 1, 1, 2, 2, 3, 0, 2, 1, 3, 3, 1, 1],
        [2.0, -1.0, -1.0, 4.0, -0.5, 4.0, -0.25, 4.0, 2.0, -1.0, -0.5, -0.5, -0.25, -0.5, 0.0],
    )
    assert A.is_symmetric()
    assert A.diagonal() == [4.0, 4.0, 4.0, 4.0]
    x = [1.0, -2.0, 0.5, 3.0]
    y = A.matvec(x)
    dense = A.to_dense()
    expected = [sum(dense[i][j] * x[j] for j in range(4)) for i in range(4)]
    assert _max_abs_diff(y, expected) < 1e-14

    At = A.transpose()
    assert At.to_dense() == dense

    P = SparseCSR.from_coo(
        4,
        2,
        [0, 1, 1, 2, 3],
        [0, 0, 1, 1, 1],
        [1.0, 0.5, 0.5, 1.0, 0.75],
    )
    Ac = A.galerkin_triple(P)
    Ac_dense = Ac.to_dense()
    P_d = P.to_dense()
    AP = [[sum(dense[i][k] * P_d[k][j] for k in range(4)) for j in range(2)] for i in range(4)]
    ref = [[sum(P_d[k][i] * AP[k][j] for k in range(4)) for j in range(2)] for i in range(2)]
    for i in range(2):
        for j in range(2):
            assert abs(Ac_dense[i][j] - ref[i][j]) < 1e-14


def test_rcm_ordering_shrinks_bandwidth():
    rng = random.Random(42)

    # 1. Randomly permuted 2D Poisson.
    A2 = SparseCSR.gallery_poisson_2d(12, 12)
    rand_perm = list(range(A2.nrows))
    rng.shuffle(rand_perm)
    A2_rand = A2.permute(rand_perm)
    _, _, bw_rand = A2_rand.bandwidth()
    prof_rand = A2_rand.profile()
    perm2 = rcm_ordering(A2_rand)
    A2_rcm = A2_rand.permute(perm2)
    _, _, bw_rcm = A2_rcm.bandwidth()
    prof_rcm = A2_rcm.profile()
    assert bw_rcm < bw_rand // 3
    assert prof_rcm < prof_rand // 3

    # 2. Rectangular 24 x 6 grid (natural bw = 24, RCM <= 8).
    A_rect = SparseCSR.gallery_poisson_2d(24, 6)
    _, _, bw_nat = A_rect.bandwidth()
    perm_rect = rcm_ordering(A_rect)
    _, _, bw_rect_rcm = A_rect.permute(perm_rect).bandwidth()
    assert bw_rect_rcm < bw_nat

    # 3. Randomly permuted 3D Poisson 5 x 5 x 5.
    A3 = SparseCSR.gallery_poisson_3d(5, 5, 5)
    p3 = list(range(A3.nrows))
    rng.shuffle(p3)
    A3_rand = A3.permute(p3)
    _, _, bw3_before = A3_rand.bandwidth()
    _, _, bw3_after = A3_rand.permute(rcm_ordering(A3_rand)).bandwidth()
    assert bw3_after < bw3_before // 2

    # 4. Randomly permuted 2D P1 FEM stiffness matrix.
    Af = SparseCSR.gallery_fem_2d_stiffness(10, 10)
    pf = list(range(Af.nrows))
    rng.shuffle(pf)
    Af_rand = Af.permute(pf)
    _, _, bwf_before = Af_rand.bandwidth()
    _, _, bwf_after = Af_rand.permute(rcm_ordering(Af_rand)).bandwidth()
    assert bwf_after < bwf_before // 3


def test_ruge_stuben_amg_mesh_independent_iterations():
    iters_2d: list[int] = []
    for n in (16, 24, 32, 48):
        A = SparseCSR.gallery_poisson_2d(n, n)
        b = [1.0] * A.nrows
        amg = RugeStubenAMG(A, theta=0.25, smoother_sweeps=1, interp="classical")
        assert amg.num_levels >= 2
        res = amg_pcg_solve(A, b, tol=1e-10, max_iter=100, amg=amg)
        assert res.relative_residual < 1e-10
        iters_2d.append(res.iterations)

    # Mesh-independent iteration count: growth across 9x more unknowns stays tiny.
    assert max(iters_2d) <= 18
    assert max(iters_2d) - min(iters_2d) <= 5

    # Standalone V-cycle convergence and direct interpolation option.
    A_dir = SparseCSR.gallery_poisson_2d(24, 24)
    b_dir = [math.sin(0.1 * (i + 1)) for i in range(A_dir.nrows)]
    amg_dir = RugeStubenAMG(A_dir, theta=0.25, smoother_sweeps=2, interp="direct")
    v_res = amg_dir.solve(b_dir, tol=1e-9, max_iter=80)
    assert v_res.relative_residual < 1e-9

    # Variable-coefficient 2D Poisson.
    A_var = SparseCSR.gallery_poisson_2d(
        24,
        24,
        variable_coeff=lambda x, y: 1.0 + 9.0 * (x * x + y * y),
    )
    b_var = [1.0] * A_var.nrows
    res_var = amg_pcg_solve(A_var, b_var, tol=1e-10, max_iter=100)
    assert res_var.relative_residual < 1e-10
    assert res_var.iterations <= 20

    # 3D Poisson AMG-PCG.
    A3 = SparseCSR.gallery_poisson_3d(8, 8, 8)
    b3 = [1.0] * A3.nrows
    res3 = amg_pcg_solve(A3, b3, tol=1e-10, max_iter=100)
    assert res3.relative_residual < 1e-10
    assert res3.iterations <= 20


def test_direct_sparse_cholesky_and_lu_residuals():
    cases = [
        ("poisson2d", SparseCSR.gallery_poisson_2d(18, 18)),
        ("fem2d", SparseCSR.gallery_fem_2d_stiffness(16, 16)),
        ("poisson3d", SparseCSR.gallery_poisson_3d(6, 6, 6)),
    ]
    for label, A in cases:
        b = [math.sin(0.37 * (i + 1)) + 0.5 for i in range(A.nrows)]
        chol = sparse_cholesky_solve(A, b, reorder=True)
        lu = sparse_lu_solve(A, b, reorder=True)
        assert chol.relative_residual < 1e-13, f"cholesky {label}: {chol.relative_residual}"
        assert lu.relative_residual < 1e-13, f"lu {label}: {lu.relative_residual}"
        assert _max_abs_diff(chol.x, lu.x) < 1e-12 * max(1.0, max(abs(v) for v in chol.x))

    # Nonsymmetric convection-diffusion test for banded partial-pivot LU.
    nx = 14
    n = nx * nx
    rows: list[int] = []
    cols: list[int] = []
    vals: list[float] = []
    beta = 0.35
    for j in range(nx):
        for i in range(nx):
            r = j * nx + i
            rows.append(r)
            cols.append(r)
            vals.append(4.0)
            if i > 0:
                rows.append(r)
                cols.append(r - 1)
                vals.append(-1.0 - beta)
            if i + 1 < nx:
                rows.append(r)
                cols.append(r + 1)
                vals.append(-1.0 + beta)
            if j > 0:
                rows.append(r)
                cols.append(r - nx)
                vals.append(-1.0 - 0.5 * beta)
            if j + 1 < nx:
                rows.append(r)
                cols.append(r + nx)
                vals.append(-1.0 + 0.5 * beta)
    A_ns = SparseCSR.from_coo(n, n, rows, cols, vals)
    assert not A_ns.is_symmetric()
    b_ns = [math.cos(0.21 * (i + 1)) for i in range(n)]
    lu_ns = sparse_lu_solve(A_ns, b_ns, reorder=True)
    assert lu_ns.relative_residual < 1e-13


def test_live_mpi_poisson_mgpcg_1d_and_2d_rank_invariance():
    for decomp in ("1d", "2d"):
        code = emit_mpi_poisson_mgpcg_c99(
            63,
            63,
            tol=1e-13,
            max_iter=200,
            coarse_levels=4,
            nu_smooth=2,
            decomp=decomp,
        )
        with tempfile.TemporaryDirectory(prefix=f"pe_mpi_mgpcg_{decomp}_") as tmp:
            tmp_path = Path(tmp)
            src, exe = compile_mpi(code, work_dir=tmp_path, stem=f"poisson_{decomp}")
            results = {}
            dumps = {}
            for np in (1, 2, 4):
                dump = tmp_path / f"u_{np}.txt"
                res = run_mpi_executable(
                    exe, source_path=src, nprocs=np, extra_args=("--dump", str(dump))
                )
                assert res.payload["rel_residual"] < 1e-12
                assert res.payload["max_err_exact"] < 5e-3
                assert res.payload["levels"] >= 3
                assert res.payload["iterations"] <= 20
                results[np] = res
                dumps[np] = _read_dump(dump)

            diff_2 = _max_abs_diff(dumps[1], dumps[2])
            diff_4 = _max_abs_diff(dumps[1], dumps[4])
            assert diff_2 < 1e-12, f"{decomp} diff n=1 vs n=2: {diff_2}"
            assert diff_4 < 1e-12, f"{decomp} diff n=1 vs n=4: {diff_4}"
            assert abs(results[1].payload["checksum"] - results[2].payload["checksum"]) < 1e-11
            assert abs(results[1].payload["checksum"] - results[4].payload["checksum"]) < 1e-11


def test_live_mpi_poisson_direct_lu_fallback():
    code = emit_mpi_poisson_mgpcg_c99(15, 15, use_direct_lu=True, decomp="2d")
    with tempfile.TemporaryDirectory(prefix="pe_mpi_lu_") as tmp:
        tmp_path = Path(tmp)
        src, exe = compile_mpi(code, work_dir=tmp_path, stem="poisson_lu")
        dumps = {}
        for np in (1, 2, 4):
            dump = tmp_path / f"u_lu_{np}.txt"
            res = run_mpi_executable(
                exe, source_path=src, nprocs=np, extra_args=("--dump", str(dump))
            )
            assert res.payload["solver"] == "mpi-banded-lu"
            assert res.payload["iterations"] == 1
            assert res.payload["rel_residual"] < 1e-13
            dumps[np] = _read_dump(dump)
        assert _max_abs_diff(dumps[1], dumps[2]) < 1e-13
        assert _max_abs_diff(dumps[1], dumps[4]) < 1e-13


def test_live_mpi_acoustic_fdtd_1d_and_2d_rank_invariance():
    for decomp in ("1d", "2d"):
        code = emit_mpi_acoustic_fdtd_c99(64, 64, 80, decomp=decomp)
        with tempfile.TemporaryDirectory(prefix=f"pe_mpi_ac_{decomp}_") as tmp:
            tmp_path = Path(tmp)
            src, exe = compile_mpi(code, work_dir=tmp_path, stem=f"acoustic_{decomp}")
            results = {}
            dumps = {}
            for np in (1, 2, 4):
                dump = tmp_path / f"p_{np}.txt"
                res = run_mpi_executable(
                    exe, source_path=src, nprocs=np, extra_args=("--dump", str(dump))
                )
                assert res.payload["energy_drift_rel"] < 1e-12
                results[np] = res
                dumps[np] = _read_dump(dump)
            assert _max_abs_diff(dumps[1], dumps[2]) < 1e-12
            assert _max_abs_diff(dumps[1], dumps[4]) < 1e-12
            e1 = results[1].payload["energy_final"]
            e4 = results[4].payload["energy_final"]
            assert abs(e1 - e4) / max(1.0, abs(e1)) < 1e-12

    # Smoke test one-shot compile_and_run_mpi helper.
    one_shot = compile_and_run_mpi(emit_mpi_acoustic_fdtd_c99(24, 24, 15, decomp="1d"), nprocs=2)
    assert one_shot.returncode == 0
    assert one_shot.payload["nprocs"] == 2
