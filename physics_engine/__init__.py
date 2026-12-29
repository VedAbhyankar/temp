"""Top-level public facade for physics-engine.

Exposes the verified `.scene` compiler, interval/C99/WASM execution engine, parameter sweeps,
general numerical solvers (2D Navier-Stokes Chorin projection, 1D/2D unitary Crank-Nicolson
quantum wavepackets, stiff Newton-GMRES PDEs, SU(3)/Gauge-Higgs lattice samplers, 3+1 BSSN
AMR/GRHD numerical relativity, and composite Lie-Trotter/Strang WorldRunner), scientific
exporters (CSV, NumPy .npy v1.0, VTK Structured Points), and the RLVR/MCP candidate verifier.
"""

from __future__ import annotations

from simulation.api.assumptions_explorer import assumption_space_graph, compare_universes
from simulation.api.exporters import export_csv, export_npy, export_vtk_structured_points, load_npy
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
    theory_tree,
)
from simulation.api.server import decode_pes1_stream, encode_pes1_stream
from simulation.api.sweep import SweepPoint, SweepReport, sweep_scene
from simulation.api.verifier import CandidateScore, score_scene_candidate
from simulation.observables.audio import resample_signal, sonify_probe, sonify_scene, write_wav
from simulation.solvers.acoustics_c99 import AcousticTerm, AcousticWave1D, AcousticWave2D
from simulation.solvers.field_equation import FieldEquations
from simulation.solvers.fluid_projection import FluidProjection2D
from simulation.solvers.gauge_ensemble import GaugeEnsemble, GaugeHiggsEnsemble
from simulation.solvers.quantum_c99 import QuantumWave1D, QuantumWave2D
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
    "sweep_scene",
    "SweepPoint",
    "SweepReport",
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
    "load_npy",
    "export_vtk",
    "export_vtk_structured_points",
    "AcousticTerm",
    "AcousticWave1D",
    "AcousticWave2D",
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
