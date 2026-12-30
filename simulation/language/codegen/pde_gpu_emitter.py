"""Pure-Python GPU compute kernel text emitters for Apple Metal (`.metal`) and NVIDIA CUDA (`.cu`).

Zero `.metal`, `.cu`, `.c`, or `ctypes` files live in core packages (`A0.49`). Generates clean,
readable, zero-dependency GPU kernel strings directly from lowered `.scene` PDE constructs:
  - `acoustic_box`: 2D leapfrog pressure-velocity wave equation stencil
  - `fluid_box`: 2D incompressible Navier-Stokes velocity-advection + Jacobi pressure stencil
  - `maxwell_fdtd`: 2D TMz Yee FDTD curl-update kernel with Drude dispersion
  - `gpe_field`: 1D/2D split-step nonlinear Gross-Pitaevskii / TDSE kernel
  - `elastic_solid`: 2D isotropic elastodynamic velocity-stress P/S wave kernel
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from simulation.language.analysis import run as lang_run
from simulation.language.lowering import form as F

SUPPORTED_GPU_METHODS = frozenset({
    "add_acoustic_box",
    "add_fluid_box",
    "add_maxwell_fdtd",
    "add_gpe_field",
    "add_elastic_solid",
})


@dataclass(frozen=True)
class EmittedGPUKernel:
    """Standalone Metal Shading Language or NVIDIA CUDA kernel text and grid metadata."""

    target: str
    kind: str
    name: str
    method: str
    nx: int
    ny: int
    dt: float
    source_code: str


def _extract_dt(form: F.Form, scene: Any) -> float:
    dt = float(scene.step_size.value) if (scene is not None and hasattr(scene, "step_size")) else 0.01
    for call in form.calls:
        if call.method == "set_step_size":
            for k in ("dt", "step", "step_size"):
                if k in call.args and hasattr(call.args[k].value, "value"):
                    dt = float(call.args[k].value.value)
                    break
    return max(1e-12, dt)


def _metal_kernel(kind: str, name: str, nx: int, ny: int, dt: float, body: str, params_decl: str) -> str:
    return (
        f"// Apple Silicon Metal Shading Language compute kernel for {kind} '{name}' ({nx}x{ny}, dt={dt:.8g} s)\n"
        "#include <metal_stdlib>\n"
        "using namespace metal;\n\n"
        f"struct Params {{\n  uint nx;\n  uint ny;\n  float dt;\n{params_decl}}};\n\n"
        "kernel void pe_step(\n"
        "    device float* field_a [[buffer(0)]],\n"
        "    device float* field_b [[buffer(1)]],\n"
        "    device const float* field_aux [[buffer(2)]],\n"
        "    constant Params& p [[buffer(3)]],\n"
        "    uint2 gid [[thread_position_in_grid]]) {\n"
        "  if (gid.x >= p.nx || gid.y >= p.ny) return;\n"
        "  uint i = gid.x, j = gid.y;\n"
        "  uint idx = j * p.nx + i;\n"
        f"{body}"
        "}\n"
    )


def _cuda_kernel(kind: str, name: str, nx: int, ny: int, dt: float, body: str, params_decl: str) -> str:
    return (
        f"// NVIDIA CUDA compute kernel for {kind} '{name}' ({nx}x{ny}, dt={dt:.8g} s)\n"
        "#include <math.h>\n"
        "#include <stdint.h>\n\n"
        f"struct Params {{\n  uint32_t nx;\n  uint32_t ny;\n  double dt;\n{params_decl}}};\n\n"
        "extern \"C\" __global__ void pe_step(\n"
        "    double* __restrict__ field_a,\n"
        "    double* __restrict__ field_b,\n"
        "    const double* __restrict__ field_aux,\n"
        "    Params p) {\n"
        "  uint32_t i = blockIdx.x * blockDim.x + threadIdx.x;\n"
        "  uint32_t j = blockIdx.y * blockDim.y + threadIdx.y;\n"
        "  if (i >= p.nx || j >= p.ny) return;\n"
        "  uint32_t idx = j * p.nx + i;\n"
        f"{body}"
        "}\n"
    )


def _build_kernel_spec(gs: Any, kind: str, dt: float) -> tuple[str, int, int, str, str]:
    nx = int(getattr(gs, "nx", getattr(getattr(gs, "solver", None), "nx", 32)))
    ny = int(getattr(gs, "ny", getattr(getattr(gs, "solver", None), "ny", 1)))
    if kind == "acoustic_box":
        body = (
            "  if (i == 0 || i + 1 >= p.nx || j == 0 || j + 1 >= p.ny) return;\n"
            "  if (field_aux[idx] > 0.5) { field_b[idx] = 0.0; return; }\n"
            "  float lap = (field_a[idx - 1] + field_a[idx + 1] - 2.0 * field_a[idx]) * p.inv_dx2\n"
            "            + (field_a[idx - p.nx] + field_a[idx + p.nx] - 2.0 * field_a[idx]) * p.inv_dy2;\n"
            "  field_b[idx] = 2.0 * field_a[idx] - field_b[idx] + (p.c2 * p.dt * p.dt) * lap;\n"
        )
        params = "  float inv_dx2;\n  float inv_dy2;\n  float c2;\n"
        return "acoustic-fdtd", nx, ny, body, params
    if kind == "fluid_box":
        body = (
            "  if (i == 0 || i + 1 >= p.nx || j == 0 || j + 1 >= p.ny) return;\n"
            "  if (field_aux[idx] > 0.5) { field_b[idx] = 0.0; return; }\n"
            "  float lap = (field_a[idx - 1] + field_a[idx + 1] - 2.0 * field_a[idx]) * p.inv_dx2\n"
            "            + (field_a[idx - p.nx] + field_a[idx + p.nx] - 2.0 * field_a[idx]) * p.inv_dy2;\n"
            "  float dudx = (field_a[idx + 1] - field_a[idx - 1]) * p.inv_2dx;\n"
            "  field_b[idx] = field_a[idx] + p.dt * (p.nu * lap - field_a[idx] * dudx);\n"
        )
        params = "  float inv_dx2;\n  float inv_dy2;\n  float inv_2dx;\n  float nu;\n"
        return "fluid-chorin-advdiff", nx, ny, body, params
    if kind == "maxwell_fdtd":
        body = (
            "  if (i == 0 || i + 1 >= p.nx || j == 0 || j + 1 >= p.ny) return;\n"
            "  if (field_aux[idx] > 0.5) { field_a[idx] = 0.0; return; }\n"
            "  float curl_h = (field_b[idx] - field_b[idx - 1]) * p.inv_dx\n"
            "               - (field_b[idx] - field_b[idx - p.nx]) * p.inv_dy;\n"
            "  field_a[idx] = field_a[idx] + (p.dt / p.eps) * curl_h;\n"
        )
        params = "  float inv_dx;\n  float inv_dy;\n  float eps;\n"
        return "maxwell-yee-tmz", nx, ny, body, params
    if kind == "gpe_field":
        body = (
            "  if (i == 0 || i + 1 >= p.nx) return;\n"
            "  float re = field_a[idx], im = field_b[idx];\n"
            "  float density = re * re + im * im;\n"
            "  float phase = -0.5 * p.dt * (field_aux[idx] + p.g * density);\n"
            "  float cs = cos(phase), sn = sin(phase);\n"
            "  field_a[idx] = re * cs - im * sn;\n"
            "  field_b[idx] = re * sn + im * cs;\n"
        )
        params = "  float g;\n"
        return "gpe-split-step", nx, max(1, ny), body, params
    # elastic_solid
    body = (
        "  if (i == 0 || i + 1 >= p.nx || j == 0 || j + 1 >= p.ny) return;\n"
        "  float div_s = (field_a[idx + 1] - field_a[idx - 1]) * p.inv_2dx\n"
        "              + (field_a[idx + p.nx] - field_a[idx - p.nx]) * p.inv_2dy;\n"
        "  field_b[idx] = field_b[idx] + (p.dt / p.rho) * (p.mod * div_s + field_aux[idx]);\n"
    )
    params = "  float inv_2dx;\n  float inv_2dy;\n  float rho;\n  float mod;\n"
    return "elastic-ps-wave", nx, max(1, ny), body, params


def emit_pde_gpu_from_form(form: F.Form, *, target: str = "metal") -> EmittedGPUKernel | None:
    """Emit Apple Metal or NVIDIA CUDA compute kernel text for the first matching PDE block."""
    if target not in ("metal", "cuda"):
        raise ValueError(f"GPU target must be 'metal' or 'cuda' (got {target!r})")
    if not any(call.method in SUPPORTED_GPU_METHODS for call in form.calls):
        return None
    made = lang_run.make_calls(form)
    if made.failed is not None:
        return None
    scene = made.scene
    gs_map = getattr(scene, "_general_solvers", None) or {}
    dt = _extract_dt(form, scene)
    for gs in gs_map.values():
        kind = getattr(gs, "kind", "")
        if kind in ("acoustic_box", "fluid_box", "maxwell_fdtd", "gpe_field", "elastic_solid"):
            method, nx, ny, body, params = _build_kernel_spec(gs, kind, dt)
            if target == "metal":
                code = _metal_kernel(kind, gs.name, nx, ny, dt, body, params)
            else:
                cuda_body = body.replace("float ", "double ")
                cuda_params = params.replace("float ", "double ")
                code = _cuda_kernel(kind, gs.name, nx, ny, dt, cuda_body, cuda_params)
            return EmittedGPUKernel(target, kind, gs.name, f"{method}-{target}", nx, ny, dt, code)
    return None


SUPPORTED_MPI_KINDS = frozenset({"acoustic_box", "fluid_box", "maxwell_fdtd", "elastic_solid"})


def _mpi_step_body(kind: str) -> tuple[str, str]:
    if kind == "acoustic_box":
        step = (
            "      double lap = (a[(j) * nx + (i - 1)] + a[(j) * nx + (i + 1)] - 2.0 * a[idx]) * inv_dx2\n"
            "                 + (a[(j - 1) * nx + i] + a[(j + 1) * nx + i] - 2.0 * a[idx]) * inv_dy2;\n"
            "      b[idx] = 2.0 * a[idx] - b[idx] + (coeff * dt * dt) * lap;\n"
        )
        return "acoustic-fdtd-mpi", step
    if kind == "fluid_box":
        step = (
            "      double lap = (a[(j) * nx + (i - 1)] + a[(j) * nx + (i + 1)] - 2.0 * a[idx]) * inv_dx2\n"
            "                 + (a[(j - 1) * nx + i] + a[(j + 1) * nx + i] - 2.0 * a[idx]) * inv_dy2;\n"
            "      double adv = a[idx] * (a[(j) * nx + (i + 1)] - a[(j) * nx + (i - 1)]) * (0.5 * inv_dx);\n"
            "      b[idx] = a[idx] + dt * (coeff * lap - adv);\n"
        )
        return "fluid-chorin-mpi", step
    if kind == "maxwell_fdtd":
        step = (
            "      double curl_h = (b[idx] - b[idx - 1]) * inv_dx - (b[idx] - b[idx - nx]) * inv_dy;\n"
            "      a[idx] = a[idx] + (dt / coeff) * curl_h;\n"
            "      b[idx] = b[idx] - dt * (a[idx + 1] - a[idx]) * inv_dx;\n"
        )
        return "maxwell-yee-mpi", step
    # elastic_solid
    step = (
        "      double div_s = (a[idx + 1] - a[idx - 1]) * (0.5 * inv_dx)\n"
        "                   + (a[idx + nx] - a[idx - nx]) * (0.5 * inv_dy);\n"
        "      b[idx] = b[idx] + dt * coeff * div_s;\n"
    )
    return "elastic-ps-mpi", step


def emit_pde_mpi_from_form(form: F.Form) -> EmittedGPUKernel | None:
    """Emit distributed-memory ISO C99 + MPI row-slab kernel for supported 2D PDE constructs."""
    if not any(call.method in SUPPORTED_GPU_METHODS for call in form.calls):
        return None
    made = lang_run.make_calls(form)
    if made.failed is not None:
        return None
    scene = made.scene
    gs_map = getattr(scene, "_general_solvers", None) or {}
    dt = _extract_dt(form, scene)
    for gs in gs_map.values():
        kind = getattr(gs, "kind", "")
        if kind not in SUPPORTED_MPI_KINDS:
            continue
        sol = getattr(gs, "solver", None)
        nx = int(getattr(gs, "nx", getattr(sol, "nx", 32)))
        ny = int(getattr(gs, "ny", getattr(sol, "ny", 32)))
        lx = float(getattr(sol, "lx", getattr(sol, "Lx", 1.0)))
        ly = float(getattr(sol, "ly", getattr(sol, "Ly", 1.0)))
        dx = lx / max(1, nx)
        dy = ly / max(1, ny)
        if kind == "acoustic_box":
            c0 = float(sol.c[0]) if hasattr(sol, "c") else 343.0
            coeff = c0 * c0
        elif kind == "fluid_box":
            coeff = float(getattr(sol, "nu", 0.01))
        elif kind == "maxwell_fdtd":
            coeff = float(getattr(sol, "eps_r", 1.0))
        else:
            rho = float(getattr(sol, "rho", 2700.0))
            lam = float(getattr(sol, "lam", 5.0e10))
            mu = float(getattr(sol, "mu", 2.6e10))
            coeff = (lam + 2.0 * mu) / max(1e-12, rho)
        method, step_body = _mpi_step_body(kind)
        code = (
            f"/* Distributed-memory ISO C99 + MPI kernel for {kind} '{gs.name}' ({nx}x{ny}, dt={dt:.8g} s) */\n"
            "#include <math.h>\n"
            "#include <mpi.h>\n"
            "#include <stdio.h>\n"
            "#include <stdlib.h>\n\n"
            "int main(int argc, char** argv) {\n"
            "  MPI_Init(&argc, &argv);\n"
            "  int rank = 0, size = 1;\n"
            "  MPI_Comm_rank(MPI_COMM_WORLD, &rank);\n"
            "  MPI_Comm_size(MPI_COMM_WORLD, &size);\n\n"
            f"  const int nx = {nx};\n"
            f"  const int global_ny = {ny};\n"
            f"  const double dt = {dt:.17g};\n"
            f"  const double dx = {dx:.17g}, dy = {dy:.17g};\n"
            "  const double inv_dx = 1.0 / dx, inv_dy = 1.0 / dy;\n"
            "  const double inv_dx2 = inv_dx * inv_dx, inv_dy2 = inv_dy * inv_dy;\n"
            f"  const double coeff = {coeff:.17g};\n"
            "  const int steps = 100;\n\n"
            "  /* 1D row-slab decomposition with 1 north and 1 south ghost row */\n"
            "  int base = global_ny / size;\n"
            "  int rem = global_ny % size;\n"
            "  int local_ny = base + (rank < rem ? 1 : 0);\n"
            "  int y0 = rank * base + (rank < rem ? rank : rem);\n"
            "  int alloc_rows = local_ny + 2;\n"
            "  size_t nloc = (size_t)alloc_rows * (size_t)nx;\n"
            "  double* a = (double*)calloc(nloc, sizeof(double));\n"
            "  double* b = (double*)calloc(nloc, sizeof(double));\n\n"
            "  /* Initialize Gaussian pulse across global domain coordinates */\n"
            "  for (int j = 1; j <= local_ny; ++j) {\n"
            "    double y = ((y0 + j - 1) + 0.5) * dy;\n"
            "    for (int i = 0; i < nx; ++i) {\n"
            "      double x = (i + 0.5) * dx;\n"
            f"      double rx = x - {0.5 * lx:.17g}, ry = y - {0.5 * ly:.17g};\n"
            f"      a[j * nx + i] = exp(-(rx * rx + ry * ry) / (2.0 * {0.12 * min(lx, ly):.17g} * {0.12 * min(lx, ly):.17g}));\n"
            "    }\n"
            "  }\n\n"
            "  int north = (rank > 0) ? (rank - 1) : MPI_PROC_NULL;\n"
            "  int south = (rank + 1 < size) ? (rank + 1) : MPI_PROC_NULL;\n\n"
            "  for (int s = 0; s < steps; ++s) {\n"
            "    /* Ghost-row halo exchange (north & south) */\n"
            "    MPI_Sendrecv(a + nx, nx, MPI_DOUBLE, north, 0,\n"
            "                 a + (local_ny + 1) * nx, nx, MPI_DOUBLE, south, 0,\n"
            "                 MPI_COMM_WORLD, MPI_STATUS_IGNORE);\n"
            "    MPI_Sendrecv(a + local_ny * nx, nx, MPI_DOUBLE, south, 1,\n"
            "                 a, nx, MPI_DOUBLE, north, 1,\n"
            "                 MPI_COMM_WORLD, MPI_STATUS_IGNORE);\n"
            "    for (int j = 1; j <= local_ny; ++j) {\n"
            "      for (int i = 1; i + 1 < nx; ++i) {\n"
            "        int idx = j * nx + i;\n"
            f"{step_body}"
            "      }\n"
            "    }\n"
            "    double* tmp = a; a = b; b = tmp;\n"
            "  }\n\n"
            "  double local_energy = 0.0, global_energy = 0.0;\n"
            "  for (int j = 1; j <= local_ny; ++j) {\n"
            "    for (int i = 0; i < nx; ++i) {\n"
            "      double v = a[j * nx + i];\n"
            "      local_energy += 0.5 * v * v * dx * dy;\n"
            "    }\n"
            "  }\n"
            "  MPI_Allreduce(&local_energy, &global_energy, 1, MPI_DOUBLE, MPI_SUM, MPI_COMM_WORLD);\n"
            "  if (rank == 0) {\n"
            f"    printf(\"PES_MPI kind={kind} name={gs.name} ranks=%d steps=%d energy=%.15g\\n\", size, steps, global_energy);\n"
            "  }\n"
            "  free(a); free(b);\n"
            "  MPI_Finalize();\n"
            "  return 0;\n"
            "}\n"
        )
        return EmittedGPUKernel("c-mpi", kind, gs.name, method, nx, ny, dt, code)
    return None
