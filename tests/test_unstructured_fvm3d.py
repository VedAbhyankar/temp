"""Tests for the pure-Python unstructured body-fitted 3D finite-volume CFD suite."""

from __future__ import annotations

import math
from pathlib import Path
import re
import xml.etree.ElementTree as ET

import pytest

from simulation.solvers.tet_mesh3d import AdaptiveTetMesh3D, orient3d
from simulation.solvers.unstructured_fvm3d import (
    UnstructuredCompressibleFVM3D,
    UnstructuredDiffusionFVM3D,
    UnstructuredIncompressibleFVM3D,
    UnstructuredMesh3D,
    compile_and_run_unstructured_fvm3d_c99,
    conservative_to_primitive,
    exact_sod_solution,
    export_openfoam_case,
    green_gauss_gradient,
    least_squares_gradient,
    primitive_to_conservative,
)


def _skew_interior_nodes(tet_mesh: AdaptiveTetMesh3D, amplitude: float = 0.08) -> AdaptiveTetMesh3D:
    """Perturb interior vertices smoothly while preserving positive volumes on all tets."""
    bnodes = tet_mesh.boundary_nodes()
    nodes = list(tet_mesh.nodes)
    for idx, (x, y, z) in enumerate(nodes):
        if idx in bnodes:
            continue
        dx = amplitude * math.sin(2.0 * math.pi * y) * math.cos(math.pi * z)
        dy = amplitude * math.sin(2.0 * math.pi * z) * math.cos(math.pi * x)
        dz = amplitude * math.sin(2.0 * math.pi * x) * math.cos(math.pi * y)
        cand = (x + dx, y + dy, z + dz)
        old = nodes[idx]
        nodes[idx] = cand
        # Roll back if any incident tet would invert.
        ok = True
        for t in tet_mesh.tets:
            if idx in t and orient3d(nodes[t[0]], nodes[t[1]], nodes[t[2]], nodes[t[3]]) <= 0.0:
                ok = False
                break
        if not ok:
            nodes[idx] = old
    return AdaptiveTetMesh3D(nodes, tet_mesh.tets, enforce_orientation=True)


def _sphere_sdf(cx: float = 0.0, cy: float = 0.0, cz: float = 0.0, radius: float = 0.5):
    def sdf(x: float, y: float, z: float) -> float:
        return math.sqrt((x - cx) ** 2 + (y - cy) ** 2 + (z - cz) ** 2) - radius

    return sdf


def _perforated_channel_sdf(
    length: float = 2.0,
    radius: float = 0.5,
    obs_x: float = 1.0,
    obs_radius: float = 0.16,
):
    """Smooth cylindrical duct along x with a spherical obstacle centered inside."""

    def sdf(x: float, y: float, z: float) -> float:
        r_pipe = math.sqrt(y * y + z * z) - radius
        d_ends = max(-x, x - length)
        d_channel = max(r_pipe, d_ends)
        d_obs = math.sqrt((x - obs_x) ** 2 + y * y + z * z) - obs_radius
        return max(d_channel, -d_obs)

    return sdf


def _duct_classifier(x0: float = 0.0, x1: float = 2.0, eps: float = 1e-6):
    def classify(center, normal) -> str:
        x = center[0]
        if x <= x0 + eps and normal[0] < -0.5:
            return "inlet"
        if x >= x1 - eps and normal[0] > 0.5:
            return "outlet"
        return "wall"

    return classify


def _parse_openfoam_label_list(path: Path) -> list[int]:
    text = path.read_text(encoding="utf-8")
    # Extract the body between the outer `(\n...\n)` after the count line.
    match = re.search(r"\n\s*(\d+)\s*\n\((.*?)\)\s*\n", text, flags=re.S)
    assert match is not None, f"could not parse labelList in {path}"
    expected = int(match.group(1))
    items = [int(tok) for tok in match.group(2).split()]
    assert len(items) == expected
    return items


def test_geometric_closure_and_face_orientation() -> None:
    box_tet = _skew_interior_nodes(AdaptiveTetMesh3D.box(((0, 0, 0), (1, 1, 1)), (3, 3, 3)))
    box_mesh = UnstructuredMesh3D.from_tet_mesh(box_tet)
    assert box_mesh.closure_residual() < 1e-12

    sphere_tet = AdaptiveTetMesh3D.from_sdf(
        _sphere_sdf(radius=0.5),
        ((-0.65, -0.65, -0.65), (0.65, 0.65, 0.65)),
        subdivisions=4,
        refine_passes=0,
        project_boundary=True,
    )
    sphere_mesh = UnstructuredMesh3D.from_tet_mesh(sphere_tet)
    assert sphere_mesh.closure_residual() < 1e-12

    # Verify strict OpenFOAM owner < neighbour ordering and outward normal orientation.
    for fid in range(sphere_mesh.n_internal_faces):
        own = sphere_mesh.owners[fid]
        nbr = sphere_mesh.neighbours[fid]
        assert own < nbr
        sf = sphere_mesh.face_area_vectors[fid]
        dpn = sphere_mesh.d_pn[fid]
        dot_val = sf[0] * dpn[0] + sf[1] * dpn[1] + sf[2] * dpn[2]
        assert dot_val > 0.0
        # Over-relaxed decomposition exact identity: S_f = E_f + T_f and S_f . T_f = 0.
        ef = sphere_mesh.e_vec[fid]
        tf = sphere_mesh.t_vec[fid]
        assert abs(sf[0] - (ef[0] + tf[0])) < 1e-13
        assert abs(sf[1] - (ef[1] + tf[1])) < 1e-13
        assert abs(sf[2] - (ef[2] + tf[2])) < 1e-13
        s_dot_t = sf[0] * tf[0] + sf[1] * tf[1] + sf[2] * tf[2]
        assert abs(s_dot_t) < 1e-12 * max(1.0, sphere_mesh.face_areas[fid] ** 2)


def test_diffusion_linear_patch_test_and_curved_sdf_convergence() -> None:
    tet_skew = _skew_interior_nodes(
        AdaptiveTetMesh3D.box(((0.0, 0.0, 0.0), (1.0, 1.0, 1.0)), (3, 3, 3)),
        amplitude=0.06,
    )
    mesh = UnstructuredMesh3D.from_tet_mesh(tet_skew)

    def linear_phi(x: float, y: float, z: float) -> float:
        return 2.0 * x - 3.0 * y + 5.0 * z + 1.5

    exact_cells = [linear_phi(*c) for c in mesh.cell_centroids]
    exact_bc = {
        fid: linear_phi(*mesh.face_centers[fid])
        for fid in range(mesh.n_internal_faces, mesh.n_faces)
    }

    # Check both least-squares and skewness-corrected Green-Gauss gradients.
    g_lsq = least_squares_gradient(mesh, exact_cells, exact_bc)
    g_lsq_err = max(
        math.sqrt((g[0] - 2.0) ** 2 + (g[1] + 3.0) ** 2 + (g[2] - 5.0) ** 2) for g in g_lsq
    ) / math.sqrt(38.0)
    assert g_lsq_err < 1e-12

    g_gg = green_gauss_gradient(mesh, exact_cells, exact_bc, skew_correctors=30, relax=0.8)
    g_gg_err = max(
        math.sqrt((g[0] - 2.0) ** 2 + (g[1] + 3.0) ** 2 + (g[2] - 5.0) ** 2) for g in g_gg
    ) / math.sqrt(38.0)
    assert g_gg_err < 1e-3

    # Exact linear patch test on non-orthogonal skewed tet mesh.
    solver = UnstructuredDiffusionFVM3D(mesh, diffusivity=1.7)
    res = solver.solve(0.0, dirichlet_fn=linear_phi, max_non_orth_iters=40, tol=1e-14)
    l2_num = math.sqrt(sum((a - b) ** 2 for a, b in zip(res.phi, exact_cells)))
    l2_den = math.sqrt(sum(b * b for b in exact_cells))
    rel_err = l2_num / l2_den
    assert rel_err < 1e-12

    # Convergence on a curved SDF sphere domain: phi = 1 - r^2 / R^2, -lap(phi) = 6 / R^2.
    radius = 0.5
    sdf = _sphere_sdf(radius=radius)

    def exact_sphere(x: float, y: float, z: float) -> float:
        return 1.0 - (x * x + y * y + z * z) / (radius * radius)

    errors: list[float] = []
    for nsub in (3, 5):
        tet_s = AdaptiveTetMesh3D.from_sdf(
            sdf,
            ((-0.65, -0.65, -0.65), (0.65, 0.65, 0.65)),
            subdivisions=nsub,
            refine_passes=0,
            project_boundary=True,
        )
        m_s = UnstructuredMesh3D.from_tet_mesh(tet_s)
        d_s = UnstructuredDiffusionFVM3D(m_s, diffusivity=1.0)
        r_s = d_s.solve(
            6.0 / (radius * radius),
            dirichlet_fn=exact_sphere,
            max_non_orth_iters=25,
            tol=1e-10,
        )
        num = math.fsum(
            m_s.cell_volumes[i] * (r_s.phi[i] - exact_sphere(*m_s.cell_centroids[i])) ** 2
            for i in range(m_s.n_cells)
        )
        den = math.fsum(
            m_s.cell_volumes[i] * exact_sphere(*m_s.cell_centroids[i]) ** 2
            for i in range(m_s.n_cells)
        )
        errors.append(math.sqrt(num / den))
    assert errors[1] < errors[0]


def test_simple_poiseuille_duct_and_curved_sdf_channel() -> None:
    # (a) 3D rectangular duct Poiseuille flow.
    tet_duct = AdaptiveTetMesh3D.box(((0.0, 0.0, 0.0), (2.0, 1.0, 1.0)), (4, 3, 3))
    mesh_duct = UnstructuredMesh3D.from_tet_mesh(
        tet_duct,
        boundary_classifier=_duct_classifier(0.0, 2.0),
        patch_types={"inlet": "patch", "outlet": "patch", "wall": "wall"},
    )
    simple = UnstructuredIncompressibleFVM3D(mesh_duct, rho=1.0, mu=0.1)

    def parabolic_inlet(x: float, y: float, z: float):
        return (16.0 * y * (1.0 - y) * z * (1.0 - z), 0.0, 0.0)

    bcs = {
        "inlet": {"type": "inlet", "value": parabolic_inlet},
        "outlet": {"type": "outlet", "pressure": 0.0},
        "wall": {"type": "wall", "value": (0.0, 0.0, 0.0)},
    }
    sol = simple.solve(
        bcs,
        max_iter=150,
        alpha_u=0.7,
        alpha_p=0.3,
        n_non_orth_corr=25,
        mass_tol=1e-10,
        vel_tol=1e-8,
        linear_tol=1e-12,
    )
    assert sol.converged
    assert sol.mass_residual < 1e-10
    assert sol.corrected_mass_residual < 1e-10

    # Verify positive pressure drop from inlet to outlet.
    inlet_cells = [mesh_duct.owners[f] for f in mesh_duct.boundary_faces_for("inlet")]
    outlet_cells = [mesh_duct.owners[f] for f in mesh_duct.boundary_faces_for("outlet")]
    p_in = sum(sol.p[c] for c in inlet_cells) / len(inlet_cells)
    p_out = sum(sol.p[c] for c in outlet_cells) / len(outlet_cells)
    assert p_in > p_out

    # Verify parabolic profile (core faster than wall-adjacent) and y-symmetry.
    mid_cells = [
        i for i, c in enumerate(mesh_duct.cell_centroids) if 0.7 < c[0] < 1.3 and 0.3 < c[2] < 0.7
    ]
    core_u = [sol.U[i][0] for i in mid_cells if 0.35 < mesh_duct.cell_centroids[i][1] < 0.65]
    edge_u = [
        sol.U[i][0]
        for i in mid_cells
        if mesh_duct.cell_centroids[i][1] < 0.25 or mesh_duct.cell_centroids[i][1] > 0.75
    ]
    assert core_u and edge_u
    assert (sum(core_u) / len(core_u)) > (sum(edge_u) / len(edge_u))

    # (b) Curved SDF body-fitted perforated channel (cylindrical duct with spherical obstacle).
    sdf = _perforated_channel_sdf(length=2.0, radius=0.5, obs_x=1.0, obs_radius=0.16)
    tet_ch = AdaptiveTetMesh3D.from_sdf(
        sdf,
        ((0.0, -0.58, -0.58), (2.0, 0.58, 0.58)),
        subdivisions=(5, 3, 3),
        refine_passes=0,
        project_boundary=True,
    )
    mesh_ch = UnstructuredMesh3D.from_tet_mesh(
        tet_ch,
        boundary_classifier=_duct_classifier(0.0, 2.0, eps=0.08),
        patch_types={"inlet": "patch", "outlet": "patch", "wall": "wall"},
    )
    assert mesh_ch.closure_residual() < 1e-12
    assert len(mesh_ch.boundary_faces_for("inlet")) > 0
    assert len(mesh_ch.boundary_faces_for("outlet")) > 0
    assert len(mesh_ch.boundary_faces_for("wall")) > 0

    simple_ch = UnstructuredIncompressibleFVM3D(mesh_ch, rho=1.0, mu=0.15)
    sol_ch = simple_ch.solve(
        {
            "inlet": {"type": "inlet", "value": (0.5, 0.0, 0.0)},
            "outlet": {"type": "outlet", "pressure": 0.0},
            "wall": {"type": "wall", "value": (0.0, 0.0, 0.0)},
        },
        max_iter=150,
        alpha_u=0.7,
        alpha_p=0.3,
        n_non_orth_corr=25,
        mass_tol=1e-10,
        vel_tol=1e-8,
        linear_tol=1e-12,
    )
    assert sol_ch.converged
    assert sol_ch.mass_residual < 1e-10
    assert sol_ch.corrected_mass_residual < 1e-10
    for fid in mesh_ch.boundary_faces_for("wall"):
        assert sol_ch.mass_flux[fid] == 0.0


def test_hllc_freestream_sod_and_conservation() -> None:
    # (a) Uniform freestream preservation on skewed unstructured mesh.
    tet_skew = _skew_interior_nodes(
        AdaptiveTetMesh3D.box(((0.0, 0.0, 0.0), (1.0, 1.0, 1.0)), (3, 3, 3)),
        amplitude=0.05,
    )
    mesh = UnstructuredMesh3D.from_tet_mesh(tet_skew)
    solver = UnstructuredCompressibleFVM3D(mesh, gamma=1.4)
    u_inf = primitive_to_conservative(1.3, (1.2, -0.7, 0.4), 0.95, 1.4)
    state_inf = [u_inf] * mesh.n_cells
    bcs_inf = {"boundary": {"type": "fixed", "state": u_inf}}
    rhs_inf = solver.compute_residual(state_inf, bcs_inf)
    dt_inf = solver.max_stable_dt(state_inf, cfl=0.4)
    step_inf = solver.step(state_inf, dt_inf, bcs_inf)
    max_rhs_drift = max(abs(r[k]) / max(abs(u_inf[k]), 1.0) for r in rhs_inf for k in range(5))
    max_step_drift = max(
        abs(step_inf[i][k] - u_inf[k]) / max(abs(u_inf[k]), 1.0)
        for i in range(mesh.n_cells)
        for k in range(5)
    )
    assert max_rhs_drift < 2e-14
    assert max_step_drift < 1e-14

    # (b) Closed-box mass and total energy conservation on skewed tet mesh.
    pulse_state = []
    for cx, cy, cz in mesh.cell_centroids:
        r2 = (cx - 0.35) ** 2 + (cy - 0.6) ** 2 + (cz - 0.45) ** 2
        p = 1.0 + 1.5 * math.exp(-15.0 * r2)
        pulse_state.append(
            primitive_to_conservative(1.0 + 0.5 * math.exp(-12.0 * r2), (0.2, -0.1, 0.15), p, 1.4)
        )
    bcs_wall = {"boundary": {"type": "wall"}}
    init_tot = solver.total_conserved(pulse_state)
    end_state, t_reached, _ = solver.advance(
        pulse_state, 0.12, cfl=0.4, boundary_conditions=bcs_wall
    )
    assert t_reached == pytest.approx(0.12, rel=1e-12)
    final_tot = solver.total_conserved(end_state)
    mass_drift = abs(final_tot[0] - init_tot[0]) / init_tot[0]
    energy_drift = abs(final_tot[4] - init_tot[4]) / init_tot[4]
    assert mass_drift < 1e-13
    assert energy_drift < 1e-13

    # (c) Unstructured 3D Sod shock tube vs exact Sod solution.
    tet_sod = AdaptiveTetMesh3D.box(((0.0, 0.0, 0.0), (1.0, 0.1, 0.1)), (24, 1, 1))
    mesh_sod = UnstructuredMesh3D.from_tet_mesh(
        tet_sod,
        boundary_classifier=_duct_classifier(0.0, 1.0),
        patch_types={"inlet": "patch", "outlet": "patch", "wall": "wall"},
    )
    sod_solver = UnstructuredCompressibleFVM3D(mesh_sod, gamma=1.4)
    u_l = primitive_to_conservative(1.0, (0.0, 0.0, 0.0), 1.0, 1.4)
    u_r = primitive_to_conservative(0.125, (0.0, 0.0, 0.0), 0.1, 1.4)
    sod_init = [u_l if c[0] < 0.5 else u_r for c in mesh_sod.cell_centroids]
    sod_bcs = {
        "inlet": {"type": "transmissive"},
        "outlet": {"type": "transmissive"},
        "wall": {"type": "wall"},
    }
    t_sod = 0.15
    sod_end, t_actual, _ = sod_solver.advance(sod_init, t_sod, cfl=0.4, boundary_conditions=sod_bcs)
    assert t_actual == pytest.approx(t_sod, rel=1e-12)

    l1_rho_num = 0.0
    l1_rho_den = 0.0
    for cid, st in enumerate(sod_end):
        rho, _, p, _ = conservative_to_primitive(st, 1.4)
        # Strict positivity and boundedness (no Gibbs overshoots).
        assert 0.125 - 1e-12 <= rho <= 1.0 + 1e-12
        assert 0.1 - 1e-12 <= p <= 1.0 + 1e-12
        rho_ex, _, _ = exact_sod_solution(mesh_sod.cell_centroids[cid][0], t_sod)
        v = mesh_sod.cell_volumes[cid]
        l1_rho_num += v * abs(rho - rho_ex)
        l1_rho_den += v * abs(rho_ex)
    l1_rho = l1_rho_num / l1_rho_den
    assert math.isfinite(l1_rho) and l1_rho < 0.12


def test_vtu_and_openfoam_polymesh_exporters(tmp_path: Path) -> None:
    tet_mesh = AdaptiveTetMesh3D.box(((0.0, 0.0, 0.0), (1.0, 1.0, 1.0)), (2, 2, 2))
    mesh = UnstructuredMesh3D.from_tet_mesh(
        tet_mesh,
        boundary_classifier=_duct_classifier(0.0, 1.0),
        patch_types={"inlet": "patch", "outlet": "patch", "wall": "wall"},
    )
    p_cell = [c[0] for c in mesh.cell_centroids]
    u_cell = [(c[1], c[2], 0.0) for c in mesh.cell_centroids]
    p_pt = mesh.cell_to_point_field(p_cell)

    # Validate .vtu XML output.
    vtu_path = tmp_path / "flow.vtu"
    mesh.to_vtu(vtu_path, cell_fields={"p": p_cell, "U": u_cell}, point_fields={"p_node": p_pt})
    root = ET.parse(vtu_path).getroot()
    assert root.tag == "VTKFile"
    assert root.attrib["type"] == "UnstructuredGrid"
    piece = root.find("./UnstructuredGrid/Piece")
    assert piece is not None
    assert int(piece.attrib["NumberOfPoints"]) == len(mesh.nodes)
    assert int(piece.attrib["NumberOfCells"]) == mesh.n_cells
    types_el = piece.find("./Cells/DataArray[@Name='types']")
    assert types_el is not None and types_el.text is not None
    types = [int(t) for t in types_el.text.split()]
    assert len(types) == mesh.n_cells
    assert all(t == 10 for t in types)

    # Validate OpenFOAM ASCII polyMesh + case files.
    case_dir = tmp_path / "foam_case"
    info = export_openfoam_case(mesh, case_dir, U=u_cell, p=p_cell)
    for rel in (
        "constant/polyMesh/points",
        "constant/polyMesh/faces",
        "constant/polyMesh/owner",
        "constant/polyMesh/neighbour",
        "constant/polyMesh/boundary",
        "0/U",
        "0/p",
        "system/controlDict",
        "system/fvSchemes",
        "system/fvSolution",
        "case.foam",
    ):
        assert (case_dir / rel).is_file(), f"missing {rel}"
    assert info["n_cells"] == mesh.n_cells

    owners = _parse_openfoam_label_list(case_dir / "constant/polyMesh/owner")
    neighbours = _parse_openfoam_label_list(case_dir / "constant/polyMesh/neighbour")
    assert len(owners) == mesh.n_faces
    assert len(neighbours) == mesh.n_internal_faces
    # OpenFOAM strict upper-triangular internal face ordering.
    for fid in range(len(neighbours)):
        assert owners[fid] < neighbours[fid]
        if fid > 0:
            assert (owners[fid], neighbours[fid]) >= (owners[fid - 1], neighbours[fid - 1])
    # Boundary patch contiguity.
    b_text = (case_dir / "constant/polyMesh/boundary").read_text(encoding="utf-8")
    n_faces_list = [int(v) for v in re.findall(r"nFaces\s+(\d+);", b_text)]
    starts = [int(v) for v in re.findall(r"startFace\s+(\d+);", b_text)]
    assert starts[0] == len(neighbours)
    for i in range(1, len(starts)):
        assert starts[i] == starts[i - 1] + n_faces_list[i - 1]
    assert starts[-1] + n_faces_list[-1] == len(owners)


def test_c99_openmp_face_loops_parity_and_warnings() -> None:
    tet_mesh = AdaptiveTetMesh3D.box(((0.0, 0.0, 0.0), (1.0, 1.0, 1.0)), (3, 3, 3))
    mesh = UnstructuredMesh3D.from_tet_mesh(tet_mesh)

    # HLLC mode parity + zero warnings both serial and OpenMP.
    state = [
        primitive_to_conservative(
            1.0 + 0.3 * math.sin(3.0 * c[0] + c[1]),
            (0.4 * c[1], -0.3 * c[2], 0.2 * c[0]),
            1.0 + 0.5 * c[2],
            1.4,
        )
        for c in mesh.cell_centroids
    ]
    hllc_solver = UnstructuredCompressibleFVM3D(mesh, gamma=1.4)
    py_rhs = hllc_solver.compute_residual(state, {"boundary": {"type": "wall"}})
    py_rhs_flat = [v for row in py_rhs for v in row]

    res_serial = compile_and_run_unstructured_fvm3d_c99(
        mesh,
        mode="hllc",
        gamma=1.4,
        state=state,
        use_openmp=False,
        bench_repeats=5,
        reference=py_rhs_flat,
    )
    assert res_serial["compiler_warnings"] == ""
    assert res_serial["max_rel_diff"] < 1e-12

    res_omp = compile_and_run_unstructured_fvm3d_c99(
        mesh,
        mode="hllc",
        gamma=1.4,
        state=state,
        use_openmp=True,
        num_threads=4,
        bench_repeats=5,
        reference=py_rhs_flat,
    )
    assert res_omp["compiler_warnings"] == ""
    assert res_omp["max_rel_diff"] < 1e-12

    # Diffusion mode parity + zero warnings.
    phi = [2.0 * c[0] ** 2 - c[1] + 0.5 * c[2] for c in mesh.cell_centroids]
    bmap = {
        fid: 2.0 * mesh.face_centers[fid][0] ** 2
        - mesh.face_centers[fid][1]
        + 0.5 * mesh.face_centers[fid][2]
        for fid in range(mesh.n_internal_faces, mesh.n_faces)
    }
    grads = least_squares_gradient(mesh, phi, bmap)
    diff_k = 1.5
    py_diff = [0.0] * mesh.n_cells
    for fid in range(mesh.n_internal_faces):
        own = mesh.owners[fid]
        nbr = mesh.neighbours[fid]
        w = mesh.fx[fid]
        gx = w * grads[own][0] + (1.0 - w) * grads[nbr][0]
        gy = w * grads[own][1] + (1.0 - w) * grads[nbr][1]
        gz = w * grads[own][2] + (1.0 - w) * grads[nbr][2]
        t = mesh.t_vec[fid]
        fl = diff_k * (
            (mesh.e_mag[fid] / mesh.d_pn_mag[fid]) * (phi[nbr] - phi[own])
            + t[0] * gx
            + t[1] * gy
            + t[2] * gz
        )
        py_diff[own] += fl
        py_diff[nbr] -= fl
    for fid in range(mesh.n_internal_faces, mesh.n_faces):
        own = mesh.owners[fid]
        t = mesh.t_vec[fid]
        fl = diff_k * (
            (mesh.e_mag[fid] / mesh.d_pn_mag[fid]) * (bmap[fid] - phi[own])
            + t[0] * grads[own][0]
            + t[1] * grads[own][1]
            + t[2] * grads[own][2]
        )
        py_diff[own] += fl

    res_diff_s = compile_and_run_unstructured_fvm3d_c99(
        mesh,
        mode="diffusion",
        diffusivity=diff_k,
        phi=phi,
        boundary_phi=bmap,
        use_openmp=False,
        reference=py_diff,
    )
    assert res_diff_s["compiler_warnings"] == ""
    assert res_diff_s["max_rel_diff"] < 1e-12

    res_diff_o = compile_and_run_unstructured_fvm3d_c99(
        mesh,
        mode="diffusion",
        diffusivity=diff_k,
        phi=phi,
        boundary_phi=bmap,
        use_openmp=True,
        num_threads=4,
        reference=py_diff,
    )
    assert res_diff_o["compiler_warnings"] == ""
    assert res_diff_o["max_rel_diff"] < 1e-12
