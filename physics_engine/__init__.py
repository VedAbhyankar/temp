"""Top-level public facade for physics-engine.

Exposes the verified `.scene` compiler, pure-Python interval execution engine, parameter sweeps,
inverse parameter fitting, Assumption-Space Explorer, general pure-Python numerical solvers
(acoustics, 2D Navier-Stokes Chorin projection, 1D/2D unitary Crank-Nicolson quantum wavepackets,
1+1D Dirac/Pauli spin dynamics, Sturm-Liouville / Hartree-Fock eigensolver, QFT RG / Casimir,
stiff Newton-GMRES PDEs, SU(3)/Gauge-Higgs lattice samplers, 3+1 BSSN AMR/GRHD numerical
relativity, and composite Lie-Trotter/Strang WorldRunner), scientific exporters (CSV, NumPy
`.npy` v1.0, VTK Structured Points), PCM WAV audio sonification, and the RLVR/MCP verifier.
"""

from __future__ import annotations

from simulation.api.assumptions_explorer import assumption_space_graph, compare_universes
from simulation.api.engineering import (
    PhysicsGymEnv,
    benchmark_solvers,
    bundle_scene_app,
    certify_scene,
    compare_python_vs_c,
    compile_to_binary,
    generate_student_variant,
    grade_batch,
    grade_submission,
    optimize_scene,
    run_pde_c99_snapshots,
    sensitivity_analysis,
    uq_scene,
)
from simulation.api.exec_bundle import phase_svg, solve_and_bundle
from simulation.api.exporters import (
    export_csv,
    export_fmu_bundle,
    export_npy,
    export_obj_mesh,
    export_usda_scene,
    export_vtk_structured_points,
    load_npy,
)
from simulation.datasets.materials import MATERIALS, get_material, list_materials
from simulation.api.fitting import FitResult, fit_scene
from simulation.api.sdk import (
    compare_with_dataset,
    compile_file,
    compile_scene,
    emit_scene,
    get_assumption,
    get_dataset,
    infer_theory,
    inspect_principles,
    list_assumptions,
    list_datasets,
    list_worlds,
    run_file,
    run_scene,
    stream_scene,
    theory_tree,
)
from simulation.api.server import decode_pes1_stream, encode_pes1_stream
from simulation.api.sweep import SweepPoint, SweepReport, sweep_scene
from simulation.api.verifier import CandidateScore, score_scene_candidate
from simulation.api.video_conditioning import export_video_conditioning, verify_video_physics
from simulation.observables.audio import resample_signal, sonify_probe, sonify_scene, write_wav
from simulation.solvers.acoustics import (
    AcousticTerm,
    AcousticWave1D,
    AcousticWave2D,
    AcousticWave3D,
    VibroAcousticCouplingTerm,
)
from simulation.solvers.bridges import (
    ChargeMaxwellPICBridge,
    GasFluidBridge,
    LatticeFieldBridge,
    SpringWaveBridge,
)
from simulation.solvers.dirac import DiracWave1D, PauliSpinSolver
from simulation.solvers.eigen_solver import EigenSolver1D, helium_hartree_fock, radial_bound_states
from simulation.solvers.elasticity import ElasticSolid2D, ElasticSolidTerm
from simulation.solvers.fem2d import DelaunayMesh2D, FEMSolver2D
from simulation.solvers.field_equation import FieldEquations
from simulation.solvers.fluid_projection import FluidProjection2D
from simulation.solvers.geometry import (
    AirfoilSDF,
    BaffleSDF,
    BoxSDF,
    CircleSDF,
    IntersectSDF,
    ParabolicDishSDF,
    SDF,
    SphereSDF,
    SubtractSDF,
    UnionSDF,
    load_stl_triangles,
    parse_sdf_spec,
    sdf_normals_2d,
    voxelize_sdf_2d,
    voxelize_sdf_3d,
    voxelize_stl_2d,
)
from simulation.solvers.gauge_ensemble import GaugeEnsemble, GaugeHiggsEnsemble
from simulation.solvers.lindblad import LindbladSolver, LindbladTerm, qubit_lindblad
from simulation.solvers.maxwell_fdtd import MaxwellFDTD2D, MaxwellFDTD3D, MaxwellFDTDTerm
from simulation.solvers.plasma import MHD1D, PlasmaTerm, VlasovPoisson1D
from simulation.solvers.qft_rg import (
    casimir_vacuum_energy,
    integrate_cross_section,
    qcd_beta,
    qed_beta,
    run_rg_flow,
)
from simulation.solvers.quantum import (
    GrossPitaevskii1D,
    GrossPitaevskii2D,
    QuantumWave1D,
    QuantumWave2D,
    QuantumWave3D,
)
from simulation.solvers.spacetime_evolved import Evolved, EvolvedAMR, EvolvedMatter
from simulation.solvers.state import (
    ActionTerm,
    CouplingTerm,
    EnsembleTerm,
    FieldEquationTerm,
    FieldSlot,
    FluidProjectionTerm,
    SpacetimeTerm,
    WorldRunner,
    WorldState,
)

__version__ = "0.2.0"

export_vtk = export_vtk_structured_points

__all__ = [
    "__version__",
    "compile_scene",
    "compile_file",
    "emit_scene",
    "run_scene",
    "run_file",
    "phase_svg",
    "solve_and_bundle",
    "sweep_scene",
    "SweepPoint",
    "SweepReport",
    "fit_scene",
    "FitResult",
    "optimize_scene",
    "uq_scene",
    "certify_scene",
    "compile_to_binary",
    "compare_python_vs_c",
    "run_pde_c99_snapshots",
    "bundle_scene_app",
    "benchmark_solvers",
    "sensitivity_analysis",
    "generate_student_variant",
    "grade_submission",
    "grade_batch",
    "PhysicsGymEnv",
    "export_fmu_bundle",
    "MATERIALS",
    "get_material",
    "list_materials",
    "SDF",
    "BoxSDF",
    "CircleSDF",
    "ParabolicDishSDF",
    "SphereSDF",
    "BaffleSDF",
    "AirfoilSDF",
    "UnionSDF",
    "IntersectSDF",
    "SubtractSDF",
    "voxelize_sdf_2d",
    "voxelize_sdf_3d",
    "sdf_normals_2d",
    "load_stl_triangles",
    "parse_sdf_spec",
    "voxelize_stl_2d",
    "assumption_space_graph",
    "compare_universes",
    "CandidateScore",
    "score_scene_candidate",
    "inspect_principles",
    "infer_theory",
    "theory_tree",
    "list_assumptions",
    "get_assumption",
    "list_datasets",
    "get_dataset",
    "compare_with_dataset",
    "list_worlds",
    "export_csv",
    "export_npy",
    "export_obj_mesh",
    "export_usda_scene",
    "load_npy",
    "export_video_conditioning",
    "verify_video_physics",
    "stream_scene",
    "export_vtk",
    "export_vtk_structured_points",
    "AcousticTerm",
    "AcousticWave1D",
    "AcousticWave2D",
    "AcousticWave3D",
    "VibroAcousticCouplingTerm",
    "SpringWaveBridge",
    "GasFluidBridge",
    "LatticeFieldBridge",
    "ChargeMaxwellPICBridge",
    "MaxwellFDTD2D",
    "MaxwellFDTD3D",
    "MaxwellFDTDTerm",
    "LindbladSolver",
    "LindbladTerm",
    "qubit_lindblad",
    "ElasticSolid2D",
    "ElasticSolidTerm",
    "DelaunayMesh2D",
    "FEMSolver2D",
    "MHD1D",
    "VlasovPoisson1D",
    "PlasmaTerm",
    "DiracWave1D",
    "PauliSpinSolver",
    "EigenSolver1D",
    "radial_bound_states",
    "helium_hartree_fock",
    "qcd_beta",
    "qed_beta",
    "run_rg_flow",
    "casimir_vacuum_energy",
    "integrate_cross_section",
    "resample_signal",
    "sonify_probe",
    "sonify_scene",
    "write_wav",
    "FluidProjection2D",
    "ActionTerm",
    "CouplingTerm",
    "EnsembleTerm",
    "FieldEquationTerm",
    "FieldSlot",
    "FluidProjectionTerm",
    "SpacetimeTerm",
    "QuantumWave1D",
    "QuantumWave2D",
    "QuantumWave3D",
    "GrossPitaevskii1D",
    "GrossPitaevskii2D",
    "FieldEquations",
    "GaugeEnsemble",
    "GaugeHiggsEnsemble",
    "Evolved",
    "EvolvedAMR",
    "EvolvedMatter",
    "WorldState",
    "WorldRunner",
    "encode_pes1_stream",
    "decode_pes1_stream",
]
