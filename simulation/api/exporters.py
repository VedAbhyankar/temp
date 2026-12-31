"""Zero-dependency scientific data exporters: CSV, NumPy .npy (v1.0), and VTK Structured Points.

Writes standard interoperable binary and text formats from plain Python lists, grids, and SDK
records without requiring numpy, scipy, or vtk.
"""

from __future__ import annotations

from array import array
import ast
import csv
from pathlib import Path
import struct
import sys
from typing import Any, Iterable, Mapping, Sequence


def _infer_shape_and_flat(data: Any) -> tuple[tuple[int, ...], list[float]]:
    """Infer rectangular shape and flatten nested sequences of numbers into float64 values."""
    if isinstance(data, (int, float)):
        return (), [float(data)]
    seq = list(data)
    if not seq:
        return (0,), []
    if not isinstance(seq[0], (list, tuple, array)):
        return (len(seq),), [float(x) for x in seq]
    sub_shape, first_flat = _infer_shape_and_flat(seq[0])
    flat = list(first_flat)
    for row in seq[1:]:
        row_shape, row_flat = _infer_shape_and_flat(row)
        if row_shape != sub_shape:
            raise ValueError(f"ragged array: expected sub-shape {sub_shape}, got {row_shape}")
        flat.extend(row_flat)
    return (len(seq),) + sub_shape, flat


def export_csv(path: str | Path, headers: Sequence[str], rows: Iterable[Sequence[Any]]) -> Path:
    """Write tabular simulation trajectories or parameter sweep results to an RFC 4180 CSV file."""
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(list(headers))
        for row in rows:
            writer.writerow(list(row))
    return target


def export_npy(
    path: str | Path,
    values: Any,
    shape: tuple[int, ...] | None = None,
) -> Path:
    """Write a float64 array to standard NumPy .npy format (version 1.0, little-endian <f8).

    Readable directly by numpy.load(), Julia NPZ, and MATLAB without depending on numpy here.
    """
    inferred_shape, flat = _infer_shape_and_flat(values)
    out_shape = inferred_shape if shape is None else tuple(int(d) for d in shape)
    expected = 1
    for dim in out_shape:
        expected *= dim
    if len(flat) != expected:
        raise ValueError(f"cannot reshape {len(flat)} elements into shape {out_shape}")
    header_dict = f"{{'descr': '<f8', 'fortran_order': False, 'shape': {out_shape!r}, }}"
    header_bytes = header_dict.encode("latin-1")
    # Version 1.0 preamble is 10 bytes: 6 magic + 2 version + 2 header_len; pad to 64-byte alignment
    pad_len = (64 - ((10 + len(header_bytes) + 1) % 64)) % 64
    header_padded = header_bytes + (b" " * pad_len) + b"\n"
    buf = array("d", flat)
    if sys.byteorder != "little":
        buf.byteswap()
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open("wb") as handle:
        handle.write(b"\x93NUMPY\x01\x00")
        handle.write(struct.pack("<H", len(header_padded)))
        handle.write(header_padded)
        handle.write(buf.tobytes())
    return target


def load_npy(path: str | Path) -> tuple[tuple[int, ...], list[float]]:
    """Read a little-endian float64 NumPy .npy v1.0 file back into (shape, flat_floats)."""
    raw = Path(path).read_bytes()
    if len(raw) < 10 or raw[:6] != b"\x93NUMPY":
        raise ValueError("not a NumPy .npy file")
    major, minor = raw[6], raw[7]
    if major == 1:
        header_len = struct.unpack("<H", raw[8:10])[0]
        offset = 10
    elif major == 2:
        header_len = struct.unpack("<I", raw[8:12])[0]
        offset = 12
    else:
        raise ValueError(f"unsupported .npy version {major}.{minor}")
    meta = ast.literal_eval(raw[offset : offset + header_len].decode("latin-1").strip())
    if meta.get("descr") != "<f8":
        raise ValueError(f"expected '<f8' float64 dtype, got {meta.get('descr')!r}")
    payload = raw[offset + header_len :]
    buf = array("d")
    buf.frombytes(payload)
    if sys.byteorder != "little":
        buf.byteswap()
    return tuple(meta["shape"]), list(buf)


def export_vtk_structured_points(
    path: str | Path,
    fields: Mapping[str, Any],
    *,
    shape: tuple[int, ...] | None = None,
    origin: tuple[float, float, float] = (0.0, 0.0, 0.0),
    spacing: tuple[float, float, float] = (1.0, 1.0, 1.0),
    title: str = "physics-engine field snapshot",
) -> Path:
    """Write 1D, 2D, or 3D scalar grids to VTK Legacy STRUCTURED_POINTS (.vtk) for ParaView/VisIt.

    Pass nested grids or flat row-major arrays paired with `shape`:
      - 1D shape (nx,) -> dimensions (nx, 1, 1)
      - 2D shape (ny, nx) -> dimensions (nx, ny, 1) (row-major y-then-x matches VTK x-fastest order)
      - 3D shape (nz, ny, nx) -> dimensions (nx, ny, nz)
    """
    if not fields:
        raise ValueError("export_vtk_structured_points requires at least one named field")
    parsed: list[tuple[str, tuple[int, ...], list[float]]] = []
    common_shape: tuple[int, ...] | None = tuple(int(d) for d in shape) if shape is not None else None
    if common_shape is not None and len(common_shape) not in (1, 2, 3):
        raise ValueError(f"explicit shape {common_shape} must be 1D, 2D, or 3D")
    for name, grid in fields.items():
        inferred_shape, flat = _infer_shape_and_flat(grid)
        eff_shape = common_shape if shape is not None else inferred_shape
        if len(eff_shape) not in (1, 2, 3):
            raise ValueError(f"field {name!r} has rank {len(eff_shape)}; VTK supports 1D, 2D, or 3D grids")
        expected = 1
        for dim in eff_shape:
            expected *= dim
        if len(flat) != expected:
            raise ValueError(f"field {name!r} has {len(flat)} elements, expected {expected} for shape {eff_shape}")
        if common_shape is None:
            common_shape = eff_shape
        elif eff_shape != common_shape:
            raise ValueError(f"field {name!r} shape {eff_shape} differs from {common_shape}")
        parsed.append((name, eff_shape, flat))
    assert common_shape is not None
    if len(common_shape) == 1:
        nx, ny, nz = common_shape[0], 1, 1
    elif len(common_shape) == 2:
        ny, nx = common_shape
        nz = 1
    else:
        nz, ny, nx = common_shape
    n_points = nx * ny * nz
    lines = [
        "# vtk DataFile Version 3.0",
        title.replace("\n", " ")[:255],
        "ASCII",
        "DATASET STRUCTURED_POINTS",
        f"DIMENSIONS {nx} {ny} {nz}",
        f"ORIGIN {origin[0]:.17g} {origin[1]:.17g} {origin[2]:.17g}",
        f"SPACING {spacing[0]:.17g} {spacing[1]:.17g} {spacing[2]:.17g}",
        f"POINT_DATA {n_points}",
    ]
    for name, _, flat in parsed:
        safe_name = "".join(ch if (ch.isalnum() or ch == "_") else "_" for ch in name)
        lines.append(f"SCALARS {safe_name} double 1")
        lines.append("LOOKUP_TABLE default")
        lines.extend(f"{val:.17g}" for val in flat)
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return target


def _strip_c_main(source_code: str) -> tuple[str, str]:
    """Remove a top-level `int main(...) { ... }` definition and return `(body_without_main, main_text)`."""
    import re

    m = re.search(r"(?m)^[ \t]*int[ \t]+main[ \t]*\([^)]*\)[ \t]*\{", source_code)
    if not m:
        return source_code, ""
    start = m.start()
    brace_open = source_code.find("{", m.start())
    depth = 0
    end = len(source_code)
    for i in range(brace_open, len(source_code)):
        ch = source_code[i]
        if ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                end = i + 1
                break
    return source_code[:start] + source_code[end:], source_code[start:end]


def _fmi_xml_variables(variables: Sequence[dict[str, Any]]) -> tuple[str, str]:
    """Build `<ModelVariables>` and `<Outputs>` XML fragments for FMI 2.0 Co-Simulation."""
    var_lines = ["  <ModelVariables>"]
    out_indices: list[int] = []
    for idx, v in enumerate(variables, start=1):
        name = v["name"]
        vr = v["vr"]
        causality = v.get("causality", "output")
        variability = v.get("variability", "continuous")
        initial_attr = ""
        if causality == "output":
            initial_attr = ' initial="calculated"'
            start_attr = ""
        else:
            start_attr = (
                f' start="{float(v["start"]):.17g}"'
                if "start" in v and v["start"] is not None
                else ""
            )
        var_lines.append(
            f'    <ScalarVariable name="{name}" valueReference="{vr}" '
            f'causality="{causality}" variability="{variability}"{initial_attr}>'
        )
        var_lines.append(f"      <Real{start_attr}/>")
        var_lines.append("    </ScalarVariable>")
        if causality == "output":
            out_indices.append(idx)
    var_lines.append("  </ModelVariables>")
    out_lines = ["  <ModelStructure>", "    <Outputs>"]
    for oi in out_indices:
        out_lines.append(f'      <Unknown index="{oi}"/>')
    out_lines.append("    </Outputs>")
    if out_indices:
        out_lines.append("    <InitialUnknowns>")
        for oi in out_indices:
            out_lines.append(f'      <Unknown index="{oi}"/>')
        out_lines.append("    </InitialUnknowns>")
    out_lines.append("  </ModelStructure>")
    return "\n".join(var_lines), "\n".join(out_lines)


def _fmi_common_preamble(safe_name: str) -> str:
    return (
        f"/* FMI 2.0 Co-Simulation executable generated by physics-engine 0.2.0 ({safe_name}) */\n"
        "#include <math.h>\n"
        "#include <stddef.h>\n"
        "#include <stdint.h>\n"
        "#include <stdlib.h>\n"
        "#include <string.h>\n"
        "typedef void* fmi2Component;\n"
        "typedef void* fmi2ComponentEnvironment;\n"
        "typedef void* fmi2FMUstate;\n"
        "typedef double fmi2Real;\n"
        "typedef int fmi2Integer;\n"
        "typedef int fmi2Boolean;\n"
        "typedef unsigned char fmi2Byte;\n"
        "typedef const char* fmi2String;\n"
        "typedef unsigned int fmi2ValueReference;\n"
        "typedef int fmi2Status;\n"
        "typedef int fmi2StatusKind;\n"
        "enum { fmi2OK = 0, fmi2Warning = 1, fmi2Discard = 2, fmi2Error = 3, fmi2Fatal = 4 };\n"
        'fmi2String fmi2GetTypesPlatform(void) { return "default"; }\n'
        'fmi2String fmi2GetVersion(void) { return "2.0"; }\n'
    )


def _fmi_lifecycle_stubs() -> str:
    return (
        "fmi2Status fmi2SetDebugLogging(fmi2Component c, fmi2Boolean log_on, size_t n, const fmi2String cats[]) {\n"
        "  (void)c; (void)log_on; (void)n; (void)cats; return fmi2OK;\n"
        "}\n"
        "fmi2Status fmi2SetupExperiment(fmi2Component c, fmi2Boolean td, fmi2Real tol, "
        "fmi2Real t0, fmi2Boolean sd, fmi2Real t1) {\n"
        "  (void)c; (void)td; (void)tol; (void)t0; (void)sd; (void)t1; return fmi2OK;\n"
        "}\n"
        "fmi2Status fmi2EnterInitializationMode(fmi2Component c) { (void)c; return fmi2OK; }\n"
        "fmi2Status fmi2CancelStep(fmi2Component c) { (void)c; return fmi2OK; }\n"
        "fmi2Status fmi2Terminate(fmi2Component c) { (void)c; return fmi2OK; }\n"
        "fmi2Status fmi2GetInteger(fmi2Component c, const fmi2ValueReference vr[], size_t n, fmi2Integer v[]) {\n"
        "  (void)c; (void)vr; (void)n; (void)v; return fmi2OK;\n"
        "}\n"
        "fmi2Status fmi2GetBoolean(fmi2Component c, const fmi2ValueReference vr[], size_t n, fmi2Boolean v[]) {\n"
        "  (void)c; (void)vr; (void)n; (void)v; return fmi2OK;\n"
        "}\n"
        "fmi2Status fmi2GetString(fmi2Component c, const fmi2ValueReference vr[], size_t n, fmi2String v[]) {\n"
        "  (void)c; (void)vr; (void)n; (void)v; return fmi2OK;\n"
        "}\n"
        "fmi2Status fmi2SetInteger(fmi2Component c, const fmi2ValueReference vr[], size_t n, const fmi2Integer v[]) {\n"
        "  (void)c; (void)vr; (void)n; (void)v; return fmi2OK;\n"
        "}\n"
        "fmi2Status fmi2SetBoolean(fmi2Component c, const fmi2ValueReference vr[], size_t n, const fmi2Boolean v[]) {\n"
        "  (void)c; (void)vr; (void)n; (void)v; return fmi2OK;\n"
        "}\n"
        "fmi2Status fmi2SetString(fmi2Component c, const fmi2ValueReference vr[], size_t n, const fmi2String v[]) {\n"
        "  (void)c; (void)vr; (void)n; (void)v; return fmi2OK;\n"
        "}\n"
        "fmi2Status fmi2GetFMUstate(fmi2Component c, fmi2FMUstate* s) { (void)c; (void)s; return fmi2Error; }\n"
        "fmi2Status fmi2SetFMUstate(fmi2Component c, fmi2FMUstate s) { (void)c; (void)s; return fmi2Error; }\n"
        "fmi2Status fmi2FreeFMUstate(fmi2Component c, fmi2FMUstate* s) { (void)c; (void)s; return fmi2Error; }\n"
        "fmi2Status fmi2SerializedFMUstateSize(fmi2Component c, fmi2FMUstate s, size_t* sz) {\n"
        "  (void)c; (void)s; (void)sz; return fmi2Error;\n"
        "}\n"
        "fmi2Status fmi2SerializeFMUstate(fmi2Component c, fmi2FMUstate s, fmi2Byte buf[], size_t sz) {\n"
        "  (void)c; (void)s; (void)buf; (void)sz; return fmi2Error;\n"
        "}\n"
        "fmi2Status fmi2DeSerializeFMUstate(fmi2Component c, const fmi2Byte buf[], size_t sz, fmi2FMUstate* s) {\n"
        "  (void)c; (void)buf; (void)sz; (void)s; return fmi2Error;\n"
        "}\n"
        "fmi2Status fmi2GetDirectionalDerivative(fmi2Component c, const fmi2ValueReference vu[], size_t nu, "
        "const fmi2ValueReference vk[], size_t nk, const fmi2Real dk[], fmi2Real du[]) {\n"
        "  (void)c; (void)vu; (void)nu; (void)vk; (void)nk; (void)dk; (void)du; return fmi2Error;\n"
        "}\n"
        "fmi2Status fmi2SetRealInputDerivatives(fmi2Component c, const fmi2ValueReference vr[], size_t n, "
        "const fmi2Integer ord[], const fmi2Real val[]) {\n"
        "  (void)c; (void)vr; (void)n; (void)ord; (void)val; return fmi2Error;\n"
        "}\n"
        "fmi2Status fmi2GetRealOutputDerivatives(fmi2Component c, const fmi2ValueReference vr[], size_t n, "
        "const fmi2Integer ord[], fmi2Real val[]) {\n"
        "  (void)c; (void)vr; (void)n; (void)ord; (void)val; return fmi2Error;\n"
        "}\n"
        "fmi2Status fmi2GetStatus(fmi2Component c, const fmi2StatusKind k, fmi2Status* v) {\n"
        "  (void)c; (void)k; if (v) *v = fmi2OK; return fmi2OK;\n"
        "}\n"
        "fmi2Status fmi2GetRealStatus(fmi2Component c, const fmi2StatusKind k, fmi2Real* v) {\n"
        "  (void)c; (void)k; if (v) *v = 0.0; return fmi2OK;\n"
        "}\n"
        "fmi2Status fmi2GetIntegerStatus(fmi2Component c, const fmi2StatusKind k, fmi2Integer* v) {\n"
        "  (void)c; (void)k; if (v) *v = 0; return fmi2OK;\n"
        "}\n"
        "fmi2Status fmi2GetBooleanStatus(fmi2Component c, const fmi2StatusKind k, fmi2Boolean* v) {\n"
        "  (void)c; (void)k; if (v) *v = 0; return fmi2OK;\n"
        "}\n"
        "fmi2Status fmi2GetStringStatus(fmi2Component c, const fmi2StatusKind k, fmi2String* v) {\n"
        '  (void)c; (void)k; if (v) *v = ""; return fmi2OK;\n'
        "}\n"
    )


def _extract_c_for_loop_body(c_main: str, marker: str = "for (int s = 0; s < STEPS; ++s)") -> str:
    """Extract the balanced `{ ... }` body of a C `for` loop inside `c_main`."""
    pos = c_main.find(marker)
    if pos < 0:
        return ""
    brace_open = c_main.find("{", pos + len(marker))
    if brace_open < 0:
        return ""
    depth = 0
    for i in range(brace_open, len(c_main)):
        ch = c_main[i]
        if ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                return c_main[brace_open + 1 : i]
    return ""


def export_fmu_bundle(
    source: str,
    out_dir: str | Path,
    *,
    model_name: str = "PhysicsEngineModel",
    file: str = "<inline>.scene",
) -> dict[str, Any]:
    """Export an executable FMI 2.0 Co-Simulation FMU (`modelDescription.xml` + `sources/model.c`).

    Wires real emitted C99 stepping (`pe_step` for action/ODE worlds and `step_once` for
    `acoustic_box`, `maxwell_fdtd`, and `elastic_solid` PDE worlds) directly into `fmi2DoStep`,
    `fmi2GetReal`, `fmi2SetReal`, and `fmi2Reset`. Falls back cleanly for unemittable worlds.
    """
    import hashlib
    import re
    from xml.sax.saxutils import escape

    from simulation.api import sdk

    emitted = sdk.emit_scene(source, file=file, target="c")
    if not emitted.ok:
        return {"ok": False, "reason": emitted.reason}
    safe_name = (
        "".join(ch if (ch.isalnum() or ch == "_") else "_" for ch in model_name)
        or "PhysicsEngineModel"
    )
    guid = hashlib.sha256(f"{safe_name}:{source}".encode("utf-8")).hexdigest()[:32]
    out_p = Path(out_dir)
    src_dir = out_p / "sources"
    src_dir.mkdir(parents=True, exist_ok=True)

    c_body, c_main = _strip_c_main(emitted.source_code)
    has_ode_kernel = (
        "void pe_init(" in c_body and "void pe_step(" in c_body and "void pe_observe(" in c_body
    )
    method_name = str(emitted.method or "")
    dt_val = (
        float(emitted.step_size_s) if (emitted.step_size_s and emitted.step_size_s > 0.0) else 1e-3
    )

    executable_step = False
    variables: list[dict[str, Any]] = [
        {"name": "time", "vr": 0, "causality": "independent", "variability": "continuous"}
    ]
    wrapper_kind = "stub"

    if has_ode_kernel:
        executable_step = True
        wrapper_kind = "ode"
        state_names = list(emitted.state_names or [])
        obs_names = list(emitted.observable_names or [])
        n_state = max(1, len(state_names))
        n_state_out = max(1, n_state - 1) if (state_names and state_names[-1] == "t") else n_state
        n_obs = len(obs_names)
        start_vals = [0.0] * n_state
        for m_s in re.finditer(r"start\[(\d+)\]\s*=\s*([-+0-9.eE]+)\s*;", c_main):
            arr_idx = int(m_s.group(1))
            if arr_idx % 2 == 0 and (arr_idx // 2) < n_state:
                start_vals[arr_idx // 2] = float(m_s.group(2))
        for k in range(n_state_out):
            nm = escape(state_names[k] if k < len(state_names) else f"state{k}")
            variables.append(
                {"name": nm, "vr": k + 1, "causality": "output", "start": start_vals[k]}
            )
        for j, onm in enumerate(obs_names):
            variables.append(
                {"name": escape(onm), "vr": n_state_out + 1 + j, "causality": "output"}
            )
        start_init_lines = "\n".join(
            f"  inst->start[{2 * i}] = {start_vals[i]:.17g}; "
            f"inst->start[{2 * i + 1}] = {start_vals[i]:.17g};"
            for i in range(n_state)
        )
        n_state_d = max(2, 2 * n_state)
        n_obs_d = max(2, 2 * n_obs)
        t_idx_lo = 2 * (n_state - 1)
        wrapper = (
            _fmi_common_preamble(safe_name)
            + f"{c_body}\n"
            + f"#define PE_FMU_NSTATE {n_state}\n"
            + f"#define PE_FMU_NSTATE_OUT {n_state_out}\n"
            + f"#define PE_FMU_NOBS {n_obs}\n"
            + f"#define PE_FMU_H {dt_val:.17g}\n"
            + "typedef struct {\n"
            + "  double t;\n"
            + "  double h;\n"
            + "  long steps;\n"
            + f"  double start[{n_state_d}];\n"
            + f"  double state[{n_state_d}];\n"
            + f"  double next_s[{n_state_d}];\n"
            + f"  double obs[{n_obs_d}];\n"
            + "} pe_fmi_instance;\n"
            + "static void pe_fmi_refresh(pe_fmi_instance* inst) {\n"
            + "  pe_observe(inst->state, inst->obs);\n"
            + "}\n"
            + "fmi2Component fmi2Instantiate(fmi2String name, int type, fmi2String guid, fmi2String uri, "
            + "const void* cb, fmi2Boolean vis, fmi2Boolean log) {\n"
            + "  (void)name; (void)type; (void)guid; (void)uri; (void)cb; (void)vis; (void)log;\n"
            + "  pe_fmi_instance* inst = (pe_fmi_instance*)calloc(1, sizeof(pe_fmi_instance));\n"
            + "  if (!inst) return NULL;\n"
            + "  inst->h = PE_FMU_H;\n"
            + "  inst->t = 0.0;\n"
            + "  inst->steps = 0;\n"
            + f"{start_init_lines}\n"
            + "  pe_init(inst->start, inst->state);\n"
            + "  pe_fmi_refresh(inst);\n"
            + "  return inst;\n"
            + "}\n"
            + _fmi_lifecycle_stubs()
            + "fmi2Status fmi2ExitInitializationMode(fmi2Component c) {\n"
            + "  pe_fmi_instance* inst = (pe_fmi_instance*)c;\n"
            + "  if (!inst) return fmi2Error;\n"
            + "  pe_fmi_refresh(inst);\n"
            + "  return fmi2OK;\n"
            + "}\n"
            + "fmi2Status fmi2Reset(fmi2Component c) {\n"
            + "  pe_fmi_instance* inst = (pe_fmi_instance*)c;\n"
            + "  if (!inst) return fmi2Error;\n"
            + "  inst->t = 0.0;\n"
            + "  inst->steps = 0;\n"
            + "  pe_init(inst->start, inst->state);\n"
            + "  pe_fmi_refresh(inst);\n"
            + "  return fmi2OK;\n"
            + "}\n"
            + "fmi2Status fmi2DoStep(fmi2Component c, fmi2Real cur_t, fmi2Real h_comm, fmi2Boolean no_set) {\n"
            + "  (void)no_set;\n"
            + "  pe_fmi_instance* inst = (pe_fmi_instance*)c;\n"
            + "  if (!inst || h_comm < 0.0) return fmi2Error;\n"
            + "  if (h_comm == 0.0) return fmi2OK;\n"
            + "  double target_t = cur_t + h_comm;\n"
            + "  while (inst->t + 0.5 * inst->h < target_t) {\n"
            + "    pe_step(inst->state, inst->next_s);\n"
            + f"    for (int j = 0; j < {2 * n_state}; ++j) inst->state[j] = inst->next_s[j];\n"
            + "    inst->steps += 1;\n"
            + f"    inst->t = 0.5 * (inst->state[{t_idx_lo}] + inst->state[{t_idx_lo + 1}]);\n"
            + "  }\n"
            + "  pe_fmi_refresh(inst);\n"
            + "  return fmi2OK;\n"
            + "}\n"
            + "fmi2Status fmi2GetReal(fmi2Component c, const fmi2ValueReference vr[], size_t nvr, fmi2Real val[]) {\n"
            + "  pe_fmi_instance* inst = (pe_fmi_instance*)c;\n"
            + "  if (!inst) return fmi2Error;\n"
            + "  for (size_t i = 0; i < nvr; ++i) {\n"
            + "    fmi2ValueReference r = vr[i];\n"
            + "    if (r == 0) {\n"
            + "      val[i] = inst->t;\n"
            + "    } else if (r >= 1 && r <= PE_FMU_NSTATE_OUT) {\n"
            + "      size_t k = (size_t)(r - 1);\n"
            + "      val[i] = 0.5 * (inst->state[2 * k] + inst->state[2 * k + 1]);\n"
            + "    } else if (r > PE_FMU_NSTATE_OUT && r <= PE_FMU_NSTATE_OUT + PE_FMU_NOBS) {\n"
            + "      size_t k = (size_t)(r - 1 - PE_FMU_NSTATE_OUT);\n"
            + "      val[i] = 0.5 * (inst->obs[2 * k] + inst->obs[2 * k + 1]);\n"
            + "    } else {\n"
            + "      return fmi2Error;\n"
            + "    }\n"
            + "  }\n"
            + "  return fmi2OK;\n"
            + "}\n"
            + "fmi2Status fmi2SetReal(fmi2Component c, const fmi2ValueReference vr[], size_t nvr, const fmi2Real val[]) {\n"
            + "  pe_fmi_instance* inst = (pe_fmi_instance*)c;\n"
            + "  if (!inst) return fmi2Error;\n"
            + "  for (size_t i = 0; i < nvr; ++i) {\n"
            + "    fmi2ValueReference r = vr[i];\n"
            + "    if (r >= 1 && r <= PE_FMU_NSTATE_OUT) {\n"
            + "      size_t k = (size_t)(r - 1);\n"
            + "      inst->state[2 * k] = val[i];\n"
            + "      inst->state[2 * k + 1] = val[i];\n"
            + "    } else if (r == 0) {\n"
            + "      inst->t = val[i];\n"
            + f"      inst->state[{t_idx_lo}] = val[i]; inst->state[{t_idx_lo + 1}] = val[i];\n"
            + "    } else {\n"
            + "      return fmi2Error;\n"
            + "    }\n"
            + "  }\n"
            + "  pe_fmi_refresh(inst);\n"
            + "  return fmi2OK;\n"
            + "}\n"
            + "void fmi2FreeInstance(fmi2Component c) { free(c); }\n"
        )
    elif "static void step_once(" in c_body and "fdtd-leapfrog-c99" in method_name:
        executable_step = True
        wrapper_kind = "acoustic_box"
        variables.extend(
            [
                {"name": "energy", "vr": 1, "causality": "output", "start": 0.0},
                {"name": "probe_pressure", "vr": 2, "causality": "output", "start": 0.0},
                {"name": "center_pressure", "vr": 3, "causality": "output", "start": 0.0},
            ]
        )
        wrapper = (
            _fmi_common_preamble(safe_name)
            + f"{c_body}\n"
            + "typedef struct { double t; long steps; double *p, *vx, *vy; } pe_fmi_instance;\n"
            + "static void pe_fmi_reset_fields(pe_fmi_instance *inst) {\n"
            + "  memcpy(inst->p, P_INIT, (size_t)NCELLS * sizeof(double));\n"
            + "  memset(inst->vx, 0, (size_t)NCELLS * sizeof(double));\n"
            + "  memset(inst->vy, 0, (size_t)NCELLS * sizeof(double));\n"
            + "  inst->t = 0.0; inst->steps = 0;\n"
            + "}\n"
            + "fmi2Component fmi2Instantiate(fmi2String name, int type, fmi2String guid, fmi2String uri, "
            + "const void* cb, fmi2Boolean vis, fmi2Boolean log) {\n"
            + "  (void)name; (void)type; (void)guid; (void)uri; (void)cb; (void)vis; (void)log;\n"
            + "  pe_fmi_instance* inst = (pe_fmi_instance*)calloc(1, sizeof(pe_fmi_instance));\n"
            + "  if (!inst) return NULL;\n"
            + "  inst->p = (double*)calloc((size_t)NCELLS, sizeof(double));\n"
            + "  inst->vx = (double*)calloc((size_t)NCELLS, sizeof(double));\n"
            + "  inst->vy = (double*)calloc((size_t)NCELLS, sizeof(double));\n"
            + "  if (!inst->p || !inst->vx || !inst->vy) { free(inst->p); free(inst->vx); free(inst->vy); free(inst); return NULL; }\n"
            + "  pe_fmi_reset_fields(inst); return inst;\n"
            + "}\n"
            + _fmi_lifecycle_stubs()
            + "fmi2Status fmi2ExitInitializationMode(fmi2Component c) { (void)c; return fmi2OK; }\n"
            + "fmi2Status fmi2Reset(fmi2Component c) { pe_fmi_instance* inst = (pe_fmi_instance*)c; if (!inst) return fmi2Error; pe_fmi_reset_fields(inst); return fmi2OK; }\n"
            + "fmi2Status fmi2DoStep(fmi2Component c, fmi2Real cur_t, fmi2Real h_comm, fmi2Boolean no_set) {\n"
            + "  (void)no_set; pe_fmi_instance* inst = (pe_fmi_instance*)c;\n"
            + "  if (!inst || h_comm < 0.0) return fmi2Error;\n"
            + "  double target_t = cur_t + h_comm;\n"
            + "  while (inst->t + 0.5 * DT < target_t) {\n"
            + "    step_once(inst->p, inst->vx, inst->vy);\n"
            + "    inst->steps += 1; inst->t = inst->steps * DT;\n"
            + "  }\n"
            + "  return fmi2OK;\n"
            + "}\n"
            + "fmi2Status fmi2GetReal(fmi2Component c, const fmi2ValueReference vr[], size_t nvr, fmi2Real val[]) {\n"
            + "  pe_fmi_instance* inst = (pe_fmi_instance*)c; if (!inst) return fmi2Error;\n"
            + "  for (size_t i = 0; i < nvr; ++i) {\n"
            + "    if (vr[i] == 0) val[i] = inst->t;\n"
            + "    else if (vr[i] == 1) val[i] = compute_energy(inst->p, inst->vx, inst->vy);\n"
            + "    else if (vr[i] == 2) val[i] = inst->p[PROBE_IDX];\n"
            + "    else if (vr[i] == 3) val[i] = inst->p[NCELLS / 2];\n"
            + "    else return fmi2Error;\n"
            + "  }\n"
            + "  return fmi2OK;\n"
            + "}\n"
            + "fmi2Status fmi2SetReal(fmi2Component c, const fmi2ValueReference vr[], size_t nvr, const fmi2Real val[]) {\n"
            + "  pe_fmi_instance* inst = (pe_fmi_instance*)c; if (!inst) return fmi2Error;\n"
            + "  for (size_t i = 0; i < nvr; ++i) {\n"
            + "    if (vr[i] == 0) inst->t = val[i];\n"
            + "    else if (vr[i] == 2) inst->p[PROBE_IDX] = val[i];\n"
            + "    else if (vr[i] == 3) inst->p[NCELLS / 2] = val[i];\n"
            + "    else return fmi2Error;\n"
            + "  }\n"
            + "  return fmi2OK;\n"
            + "}\n"
            + "void fmi2FreeInstance(fmi2Component c) { pe_fmi_instance* inst = (pe_fmi_instance*)c; if (!inst) return; free(inst->p); free(inst->vx); free(inst->vy); free(inst); }\n"
        )
    elif "coupled-elastic-acoustic-c99" in method_name:
        coupled_loop = _extract_c_for_loop_body(c_main)
        if not coupled_loop:
            return {"ok": False, "reason": "failed to extract coupled elastic-acoustic step loop"}
        executable_step = True
        wrapper_kind = "acoustic_box"
        variables.extend(
            [
                {"name": "energy", "vr": 1, "causality": "output", "start": 0.0},
                {"name": "probe_pressure", "vr": 2, "causality": "output", "start": 0.0},
                {"name": "center_pressure", "vr": 3, "causality": "output", "start": 0.0},
                {"name": "coupling_back_pressure", "vr": 4, "causality": "output", "start": 0.0},
            ]
        )
        wrapper = (
            _fmi_common_preamble(safe_name)
            + f"{c_body}\n"
            + "typedef struct {\n"
            + "  double t;\n"
            + "  long steps;\n"
            + "  double max_back;\n"
            + "  double *evx, *evy, *sxx, *syy, *sxy, *ap, *avx, *avy;\n"
            + "} pe_fmi_instance;\n"
            + "static double pe_fmi_energy(const pe_fmi_instance *inst) {\n"
            + "  double ac_e = 0.0;\n"
            + "  for (int k = 0; k < ANCELLS; ++k)\n"
            + "    ac_e += (0.5 / AKAPPA) * inst->ap[k] * inst->ap[k]"
            + " + 0.5 * ARHO * (inst->avx[k] * inst->avx[k] + inst->avy[k] * inst->avy[k]);\n"
            + "  return ac_e * ADX * ADY;\n"
            + "}\n"
            + "static void pe_fmi_reset_fields(pe_fmi_instance *inst) {\n"
            + "  memset(inst->evx, 0, (size_t)ENCELLS * sizeof(double));\n"
            + "  memset(inst->evy, 0, (size_t)ENCELLS * sizeof(double));\n"
            + "  memcpy(inst->sxx, ESXX0, (size_t)ENCELLS * sizeof(double));\n"
            + "  memcpy(inst->syy, ESYY0, (size_t)ENCELLS * sizeof(double));\n"
            + "  memcpy(inst->sxy, ESXY0, (size_t)ENCELLS * sizeof(double));\n"
            + "  memcpy(inst->ap, AP0, (size_t)ANCELLS * sizeof(double));\n"
            + "  memset(inst->avx, 0, (size_t)ANCELLS * sizeof(double));\n"
            + "  memset(inst->avy, 0, (size_t)ANCELLS * sizeof(double));\n"
            + "  inst->t = 0.0; inst->steps = 0; inst->max_back = 0.0;\n"
            + "}\n"
            + "static void pe_fmi_step_once(pe_fmi_instance *inst) {\n"
            + "  double *evx = inst->evx;\n"
            + "  double *evy = inst->evy;\n"
            + "  double *sxx = inst->sxx;\n"
            + "  double *syy = inst->syy;\n"
            + "  double *sxy = inst->sxy;\n"
            + "  double *ap = inst->ap;\n"
            + "  double *avx = inst->avx;\n"
            + "  double *avy = inst->avy;\n"
            + "  const double c11 = ELAM + 2.0 * EMU;\n"
            + "  const double einv_dx = 1.0 / EDX, einv_dy = 1.0 / EDY, edt_rho = DT / ERHO;\n"
            + "  const double ainv_dx = 1.0 / ADX, ainv_dy = 1.0 / ADY, adt_rho = DT / ARHO;\n"
            + "  double max_back = inst->max_back;\n"
            + f"{coupled_loop}\n"
            + "  inst->max_back = max_back;\n"
            + "}\n"
            + "fmi2Component fmi2Instantiate(fmi2String name, int type, fmi2String guid, fmi2String uri, "
            + "const void* cb, fmi2Boolean vis, fmi2Boolean log) {\n"
            + "  (void)name; (void)type; (void)guid; (void)uri; (void)cb; (void)vis; (void)log;\n"
            + "  pe_fmi_instance* inst = (pe_fmi_instance*)calloc(1, sizeof(pe_fmi_instance));\n"
            + "  if (!inst) return NULL;\n"
            + "  inst->evx = (double*)calloc((size_t)ENCELLS, sizeof(double));\n"
            + "  inst->evy = (double*)calloc((size_t)ENCELLS, sizeof(double));\n"
            + "  inst->sxx = (double*)calloc((size_t)ENCELLS, sizeof(double));\n"
            + "  inst->syy = (double*)calloc((size_t)ENCELLS, sizeof(double));\n"
            + "  inst->sxy = (double*)calloc((size_t)ENCELLS, sizeof(double));\n"
            + "  inst->ap = (double*)calloc((size_t)ANCELLS, sizeof(double));\n"
            + "  inst->avx = (double*)calloc((size_t)ANCELLS, sizeof(double));\n"
            + "  inst->avy = (double*)calloc((size_t)ANCELLS, sizeof(double));\n"
            + "  if (!inst->evx || !inst->evy || !inst->sxx || !inst->syy || !inst->sxy || !inst->ap || !inst->avx || !inst->avy) {\n"
            + "    free(inst->evx); free(inst->evy); free(inst->sxx); free(inst->syy); free(inst->sxy);\n"
            + "    free(inst->ap); free(inst->avx); free(inst->avy); free(inst); return NULL;\n"
            + "  }\n"
            + "  pe_fmi_reset_fields(inst); return inst;\n"
            + "}\n"
            + _fmi_lifecycle_stubs()
            + "fmi2Status fmi2ExitInitializationMode(fmi2Component c) { (void)c; return fmi2OK; }\n"
            + "fmi2Status fmi2Reset(fmi2Component c) { pe_fmi_instance* inst = (pe_fmi_instance*)c; if (!inst) return fmi2Error; pe_fmi_reset_fields(inst); return fmi2OK; }\n"
            + "fmi2Status fmi2DoStep(fmi2Component c, fmi2Real cur_t, fmi2Real h_comm, fmi2Boolean no_set) {\n"
            + "  (void)no_set; pe_fmi_instance* inst = (pe_fmi_instance*)c;\n"
            + "  if (!inst || h_comm < 0.0) return fmi2Error;\n"
            + "  double target_t = cur_t + h_comm;\n"
            + "  while (inst->t + 0.5 * DT < target_t) {\n"
            + "    pe_fmi_step_once(inst);\n"
            + "    inst->steps += 1; inst->t = inst->steps * DT;\n"
            + "  }\n"
            + "  return fmi2OK;\n"
            + "}\n"
            + "fmi2Status fmi2GetReal(fmi2Component c, const fmi2ValueReference vr[], size_t nvr, fmi2Real val[]) {\n"
            + "  pe_fmi_instance* inst = (pe_fmi_instance*)c; if (!inst) return fmi2Error;\n"
            + "  for (size_t i = 0; i < nvr; ++i) {\n"
            + "    if (vr[i] == 0) val[i] = inst->t;\n"
            + "    else if (vr[i] == 1) val[i] = pe_fmi_energy(inst);\n"
            + "    else if (vr[i] == 2) val[i] = inst->ap[AC_MID];\n"
            + "    else if (vr[i] == 3) val[i] = inst->ap[ANCELLS / 2];\n"
            + "    else if (vr[i] == 4) val[i] = inst->max_back;\n"
            + "    else return fmi2Error;\n"
            + "  }\n"
            + "  return fmi2OK;\n"
            + "}\n"
            + "fmi2Status fmi2SetReal(fmi2Component c, const fmi2ValueReference vr[], size_t nvr, const fmi2Real val[]) {\n"
            + "  pe_fmi_instance* inst = (pe_fmi_instance*)c; if (!inst) return fmi2Error;\n"
            + "  for (size_t i = 0; i < nvr; ++i) {\n"
            + "    if (vr[i] == 0) inst->t = val[i];\n"
            + "    else if (vr[i] == 2) inst->ap[AC_MID] = val[i];\n"
            + "    else if (vr[i] == 3) inst->ap[ANCELLS / 2] = val[i];\n"
            + "    else if (vr[i] == 4) inst->max_back = val[i];\n"
            + "    else return fmi2Error;\n"
            + "  }\n"
            + "  return fmi2OK;\n"
            + "}\n"
            + "void fmi2FreeInstance(fmi2Component c) {\n"
            + "  pe_fmi_instance* inst = (pe_fmi_instance*)c; if (!inst) return;\n"
            + "  free(inst->evx); free(inst->evy); free(inst->sxx); free(inst->syy); free(inst->sxy);\n"
            + "  free(inst->ap); free(inst->avx); free(inst->avy); free(inst);\n"
            + "}\n"
        )
    elif "static void step_once(" in c_body and "yee-fdtd-c99" in method_name:
        executable_step = True
        wrapper_kind = "maxwell_fdtd"
        variables.extend(
            [
                {"name": "energy", "vr": 1, "causality": "output", "start": 0.0},
                {"name": "center_ez", "vr": 2, "causality": "output", "start": 0.0},
            ]
        )
        wrapper = (
            _fmi_common_preamble(safe_name)
            + f"{c_body}\n"
            + "typedef struct { double t; long steps; double *ez, *hx, *hy, *jp; } pe_fmi_instance;\n"
            + "static double pe_fmi_energy(const pe_fmi_instance *inst) {\n"
            + "  double e = 0.0;\n"
            + "  for (int k = 0; k < NCELLS; ++k) e += 0.5 * EPSV * inst->ez[k] * inst->ez[k] + 0.5 * MU0 * (inst->hx[k] * inst->hx[k] + inst->hy[k] * inst->hy[k]);\n"
            + "  return e * DX * DY;\n"
            + "}\n"
            + "static void pe_fmi_reset_fields(pe_fmi_instance *inst) {\n"
            + "  memcpy(inst->ez, EZ_INIT, (size_t)NCELLS * sizeof(double));\n"
            + "  memset(inst->hx, 0, (size_t)NCELLS * sizeof(double));\n"
            + "  memset(inst->hy, 0, (size_t)NCELLS * sizeof(double));\n"
            + "  memset(inst->jp, 0, (size_t)NCELLS * sizeof(double));\n"
            + "  inst->t = 0.0; inst->steps = 0;\n"
            + "}\n"
            + "fmi2Component fmi2Instantiate(fmi2String name, int type, fmi2String guid, fmi2String uri, "
            + "const void* cb, fmi2Boolean vis, fmi2Boolean log) {\n"
            + "  (void)name; (void)type; (void)guid; (void)uri; (void)cb; (void)vis; (void)log;\n"
            + "  pe_fmi_instance* inst = (pe_fmi_instance*)calloc(1, sizeof(pe_fmi_instance));\n"
            + "  if (!inst) return NULL;\n"
            + "  inst->ez = (double*)calloc((size_t)NCELLS, sizeof(double));\n"
            + "  inst->hx = (double*)calloc((size_t)NCELLS, sizeof(double));\n"
            + "  inst->hy = (double*)calloc((size_t)NCELLS, sizeof(double));\n"
            + "  inst->jp = (double*)calloc((size_t)NCELLS, sizeof(double));\n"
            + "  if (!inst->ez || !inst->hx || !inst->hy || !inst->jp) { free(inst->ez); free(inst->hx); free(inst->hy); free(inst->jp); free(inst); return NULL; }\n"
            + "  pe_fmi_reset_fields(inst); return inst;\n"
            + "}\n"
            + _fmi_lifecycle_stubs()
            + "fmi2Status fmi2ExitInitializationMode(fmi2Component c) { (void)c; return fmi2OK; }\n"
            + "fmi2Status fmi2Reset(fmi2Component c) { pe_fmi_instance* inst = (pe_fmi_instance*)c; if (!inst) return fmi2Error; pe_fmi_reset_fields(inst); return fmi2OK; }\n"
            + "fmi2Status fmi2DoStep(fmi2Component c, fmi2Real cur_t, fmi2Real h_comm, fmi2Boolean no_set) {\n"
            + "  (void)no_set; pe_fmi_instance* inst = (pe_fmi_instance*)c;\n"
            + "  if (!inst || h_comm < 0.0) return fmi2Error;\n"
            + "  double target_t = cur_t + h_comm;\n"
            + "  while (inst->t + 0.5 * DT < target_t) {\n"
            + "    step_once(inst->ez, inst->hx, inst->hy, inst->jp);\n"
            + "    inst->steps += 1; inst->t = inst->steps * DT;\n"
            + "  }\n"
            + "  return fmi2OK;\n"
            + "}\n"
            + "fmi2Status fmi2GetReal(fmi2Component c, const fmi2ValueReference vr[], size_t nvr, fmi2Real val[]) {\n"
            + "  pe_fmi_instance* inst = (pe_fmi_instance*)c; if (!inst) return fmi2Error;\n"
            + "  for (size_t i = 0; i < nvr; ++i) {\n"
            + "    if (vr[i] == 0) val[i] = inst->t;\n"
            + "    else if (vr[i] == 1) val[i] = pe_fmi_energy(inst);\n"
            + "    else if (vr[i] == 2) val[i] = inst->ez[NCELLS / 2];\n"
            + "    else return fmi2Error;\n"
            + "  }\n"
            + "  return fmi2OK;\n"
            + "}\n"
            + "fmi2Status fmi2SetReal(fmi2Component c, const fmi2ValueReference vr[], size_t nvr, const fmi2Real val[]) {\n"
            + "  pe_fmi_instance* inst = (pe_fmi_instance*)c; if (!inst) return fmi2Error;\n"
            + "  for (size_t i = 0; i < nvr; ++i) {\n"
            + "    if (vr[i] == 0) inst->t = val[i];\n"
            + "    else if (vr[i] == 2) inst->ez[NCELLS / 2] = val[i];\n"
            + "    else return fmi2Error;\n"
            + "  }\n"
            + "  return fmi2OK;\n"
            + "}\n"
            + "void fmi2FreeInstance(fmi2Component c) { pe_fmi_instance* inst = (pe_fmi_instance*)c; if (!inst) return; free(inst->ez); free(inst->hx); free(inst->hy); free(inst->jp); free(inst); }\n"
        )
    elif "static void step_once(" in c_body and "elastic-ps-c99" in method_name:
        executable_step = True
        wrapper_kind = "elastic_solid"
        variables.extend(
            [
                {"name": "energy", "vr": 1, "causality": "output", "start": 0.0},
                {"name": "center_sxx", "vr": 2, "causality": "output", "start": 0.0},
            ]
        )
        wrapper = (
            _fmi_common_preamble(safe_name)
            + f"{c_body}\n"
            + "typedef struct { double t; long steps; double *vx, *vy, *sxx, *syy, *sxy; } pe_fmi_instance;\n"
            + "static void pe_fmi_reset_fields(pe_fmi_instance *inst) {\n"
            + "  memset(inst->vx, 0, (size_t)NCELLS * sizeof(double));\n"
            + "  memset(inst->vy, 0, (size_t)NCELLS * sizeof(double));\n"
            + "  memcpy(inst->sxx, SXX_INIT, (size_t)NCELLS * sizeof(double));\n"
            + "  memcpy(inst->syy, SYY_INIT, (size_t)NCELLS * sizeof(double));\n"
            + "  memcpy(inst->sxy, SXY_INIT, (size_t)NCELLS * sizeof(double));\n"
            + "  inst->t = 0.0; inst->steps = 0;\n"
            + "}\n"
            + "fmi2Component fmi2Instantiate(fmi2String name, int type, fmi2String guid, fmi2String uri, "
            + "const void* cb, fmi2Boolean vis, fmi2Boolean log) {\n"
            + "  (void)name; (void)type; (void)guid; (void)uri; (void)cb; (void)vis; (void)log;\n"
            + "  pe_fmi_instance* inst = (pe_fmi_instance*)calloc(1, sizeof(pe_fmi_instance));\n"
            + "  if (!inst) return NULL;\n"
            + "  inst->vx = (double*)calloc((size_t)NCELLS, sizeof(double));\n"
            + "  inst->vy = (double*)calloc((size_t)NCELLS, sizeof(double));\n"
            + "  inst->sxx = (double*)calloc((size_t)NCELLS, sizeof(double));\n"
            + "  inst->syy = (double*)calloc((size_t)NCELLS, sizeof(double));\n"
            + "  inst->sxy = (double*)calloc((size_t)NCELLS, sizeof(double));\n"
            + "  if (!inst->vx || !inst->vy || !inst->sxx || !inst->syy || !inst->sxy) { free(inst->vx); free(inst->vy); free(inst->sxx); free(inst->syy); free(inst->sxy); free(inst); return NULL; }\n"
            + "  pe_fmi_reset_fields(inst); return inst;\n"
            + "}\n"
            + _fmi_lifecycle_stubs()
            + "fmi2Status fmi2ExitInitializationMode(fmi2Component c) { (void)c; return fmi2OK; }\n"
            + "fmi2Status fmi2Reset(fmi2Component c) { pe_fmi_instance* inst = (pe_fmi_instance*)c; if (!inst) return fmi2Error; pe_fmi_reset_fields(inst); return fmi2OK; }\n"
            + "fmi2Status fmi2DoStep(fmi2Component c, fmi2Real cur_t, fmi2Real h_comm, fmi2Boolean no_set) {\n"
            + "  (void)no_set; pe_fmi_instance* inst = (pe_fmi_instance*)c;\n"
            + "  if (!inst || h_comm < 0.0) return fmi2Error;\n"
            + "  double target_t = cur_t + h_comm;\n"
            + "  while (inst->t + 0.5 * DT < target_t) {\n"
            + "    step_once(inst->vx, inst->vy, inst->sxx, inst->syy, inst->sxy);\n"
            + "    inst->steps += 1; inst->t = inst->steps * DT;\n"
            + "  }\n"
            + "  return fmi2OK;\n"
            + "}\n"
            + "fmi2Status fmi2GetReal(fmi2Component c, const fmi2ValueReference vr[], size_t nvr, fmi2Real val[]) {\n"
            + "  pe_fmi_instance* inst = (pe_fmi_instance*)c; if (!inst) return fmi2Error;\n"
            + "  for (size_t i = 0; i < nvr; ++i) {\n"
            + "    if (vr[i] == 0) val[i] = inst->t;\n"
            + "    else if (vr[i] == 1) val[i] = compute_energy(inst->vx, inst->vy, inst->sxx, inst->syy, inst->sxy);\n"
            + "    else if (vr[i] == 2) val[i] = inst->sxx[NCELLS / 2];\n"
            + "    else return fmi2Error;\n"
            + "  }\n"
            + "  return fmi2OK;\n"
            + "}\n"
            + "fmi2Status fmi2SetReal(fmi2Component c, const fmi2ValueReference vr[], size_t nvr, const fmi2Real val[]) {\n"
            + "  pe_fmi_instance* inst = (pe_fmi_instance*)c; if (!inst) return fmi2Error;\n"
            + "  for (size_t i = 0; i < nvr; ++i) {\n"
            + "    if (vr[i] == 0) inst->t = val[i];\n"
            + "    else if (vr[i] == 2) inst->sxx[NCELLS / 2] = val[i];\n"
            + "    else return fmi2Error;\n"
            + "  }\n"
            + "  return fmi2OK;\n"
            + "}\n"
            + "void fmi2FreeInstance(fmi2Component c) { pe_fmi_instance* inst = (pe_fmi_instance*)c; if (!inst) return; free(inst->vx); free(inst->vy); free(inst->sxx); free(inst->syy); free(inst->sxy); free(inst); }\n"
        )
    else:
        variables.append({"name": "state0", "vr": 1, "causality": "output", "start": 0.0})
        wrapper = (
            _fmi_common_preamble(safe_name)
            + f"{c_body}\n"
            + "typedef struct { double t; double state[16]; } pe_fmi_instance;\n"
            + "fmi2Component fmi2Instantiate(fmi2String name, int type, fmi2String guid, fmi2String uri, "
            + "const void* cb, fmi2Boolean vis, fmi2Boolean log) {\n"
            + "  (void)name; (void)type; (void)guid; (void)uri; (void)cb; (void)vis; (void)log;\n"
            + "  return calloc(1, sizeof(pe_fmi_instance));\n"
            + "}\n"
            + _fmi_lifecycle_stubs()
            + "fmi2Status fmi2ExitInitializationMode(fmi2Component c) { (void)c; return fmi2OK; }\n"
            + "fmi2Status fmi2Reset(fmi2Component c) { pe_fmi_instance* inst = (pe_fmi_instance*)c; if (!inst) return fmi2Error; memset(inst, 0, sizeof(*inst)); return fmi2OK; }\n"
            + "fmi2Status fmi2DoStep(fmi2Component c, fmi2Real cur_t, fmi2Real h, fmi2Boolean no_set) { (void)cur_t; (void)no_set; pe_fmi_instance* inst = (pe_fmi_instance*)c; if (!inst) return fmi2Error; inst->t += h; return fmi2OK; }\n"
            + "fmi2Status fmi2GetReal(fmi2Component c, const fmi2ValueReference vr[], size_t nvr, fmi2Real val[]) { pe_fmi_instance* inst = (pe_fmi_instance*)c; if (!inst) return fmi2Error; for (size_t i = 0; i < nvr; ++i) { val[i] = (vr[i] == 0) ? inst->t : inst->state[0]; } return fmi2OK; }\n"
            + "fmi2Status fmi2SetReal(fmi2Component c, const fmi2ValueReference vr[], size_t nvr, const fmi2Real val[]) { pe_fmi_instance* inst = (pe_fmi_instance*)c; if (!inst) return fmi2Error; for (size_t i = 0; i < nvr; ++i) { if (vr[i] == 0) inst->t = val[i]; else inst->state[0] = val[i]; } return fmi2OK; }\n"
            + "void fmi2FreeInstance(fmi2Component c) { free(c); }\n"
        )

    mv_xml, ms_xml = _fmi_xml_variables(variables)
    xml = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        f'<fmiModelDescription fmiVersion="2.0" modelName="{escape(safe_name)}" '
        f'guid="{{{guid}}}" generationTool="physics-engine 0.2.0" numberOfEventIndicators="0">\n'
        f'  <CoSimulation modelIdentifier="{escape(safe_name)}" canHandleVariableCommunicationStepSize="true"/>\n'
        f"{mv_xml}\n"
        f"{ms_xml}\n"
        "</fmiModelDescription>\n"
    )
    xml_path = out_p / "modelDescription.xml"
    xml_path.write_text(xml, encoding="utf-8")

    c_path = src_dir / "model.c"
    c_path.write_text(wrapper, encoding="utf-8")
    return {
        "ok": True,
        "model_name": safe_name,
        "xml": str(xml_path),
        "c_source": str(c_path),
        "guid": guid,
        "kernel_kind": wrapper_kind,
        "executable_step": executable_step,
        "step_size_s": dt_val,
        "variables": variables,
    }


def export_obj_mesh(
    nodes: Sequence[tuple[float, ...]],
    triangles: Sequence[tuple[int, int, int]],
    out_path: str | Path,
    *,
    z_values: Sequence[float] | None = None,
    title: str = "physics-engine mesh",
) -> Path:
    """Write a 2D/2.5D/3D triangular mesh to Wavefront OBJ format (1-indexed faces, pure stdlib)."""
    target = Path(out_path)
    target.parent.mkdir(parents=True, exist_ok=True)
    if z_values is not None and len(z_values) != len(nodes):
        raise ValueError(f"z_values length {len(z_values)} does not match nodes length {len(nodes)}")
    lines = [f"# {title.replace(chr(10), ' ')}"]
    for idx, pt in enumerate(nodes):
        x = float(pt[0])
        y = float(pt[1])
        if z_values is not None:
            z = float(z_values[idx])
        elif len(pt) >= 3:
            z = float(pt[2])
        else:
            z = 0.0
        lines.append(f"v {x:.10g} {y:.10g} {z:.10g}")
    for a, b, c in triangles:
        lines.append(f"f {int(a) + 1} {int(b) + 1} {int(c) + 1}")
    target.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return target


def _stress_to_rgb(t: float) -> tuple[float, float, float]:
    """Map normalized stress in [0, 1] to a high-contrast Blender displayColor ramp."""
    x = max(0.0, min(1.0, float(t)))
    stops = (
        (0.00, (0.14, 0.32, 0.72)),
        (0.35, (0.06, 0.72, 0.84)),
        (0.70, (0.96, 0.62, 0.08)),
        (1.00, (0.94, 0.24, 0.22)),
    )
    for k in range(len(stops) - 1):
        t0, c0 = stops[k]
        t1, c1 = stops[k + 1]
        if x <= t1:
            u = (x - t0) / max(1e-9, t1 - t0)
            return (
                c0[0] + u * (c1[0] - c0[0]),
                c0[1] + u * (c1[1] - c0[1]),
                c0[2] + u * (c1[2] - c0[2]),
            )
    return stops[-1][1]


def _w_to_rgb(w_norm: float) -> tuple[float, float, float]:
    """Map normalized 4D `w`-coordinate in [-1, 1] to diverging cyan -> neutral -> gold displayColor."""
    x = max(-1.0, min(1.0, float(w_norm)))
    if x >= 0.0:
        return (0.45 + 0.55 * x, 0.52 + 0.22 * x, 0.62 - 0.52 * x)
    a = -x
    return (0.45 - 0.36 * a, 0.52 + 0.28 * a, 0.62 + 0.38 * a)


def _mesh_to_usd_spec(mesh_or_spec: Any, default_name: str) -> dict[str, Any]:
    """Normalize a Mesh2D/ClothMesh3D/TetMesh3D/Mesh4D instance or dict spec for USD export."""
    if isinstance(mesh_or_spec, Mapping):
        return dict(mesh_or_spec)
    cls_name = type(mesh_or_spec).__name__
    if cls_name == "Mesh4D" and hasattr(mesh_or_spec, "project_stereographic"):
        pts3, w_vals, _edges, tris = mesh_or_spec.project_stereographic()
        return {
            "name": default_name,
            "points": [(0, pts3)],
            "triangles": list(tris),
            "scalar_name": "w_coord",
            "scalars": [(0, w_vals)],
        }
    if cls_name == "TetMesh3D":
        return {
            "name": default_name,
            "points": [(0, mesh_or_spec.positions3())],
            "triangles": list(mesh_or_spec.surface_triangles),
            "scalar_name": "stress",
            "scalars": [(0, mesh_or_spec.vertex_stress())],
        }
    if cls_name == "ClothMesh3D":
        return {
            "name": default_name,
            "points": [(0, mesh_or_spec.positions3())],
            "triangles": list(mesh_or_spec.triangles),
            "scalar_name": "stress",
            "scalars": [(0, mesh_or_spec.vertex_stress())],
        }
    if cls_name == "Mesh2D":
        pts3 = [(float(p[0]), float(p[1]), 0.0) for p in mesh_or_spec.pos]
        return {
            "name": default_name,
            "points": [(0, pts3)],
            "triangles": list(mesh_or_spec.triangles),
            "scalar_name": "stress",
            "scalars": [(0, mesh_or_spec.vertex_stress())],
        }
    raise TypeError(f"unsupported mesh object for OpenUSD export: {cls_name}")


def export_mesh_dynamics_usda(
    path: str | Path,
    meshes: Any,
    *,
    fps: int = 30,
    start_frame: int = 0,
    title: str = "physics-engine mesh dynamics",
) -> Path:
    """Export 2D/3D/4D XPBD mesh trajectories directly to pure-ASCII OpenUSD (`#usda 1.0`).

    Writes animated `points.timeSamples`, `primvars:displayColor` vertex colors, and a named
    per-vertex scalar primvar (`primvars:stress` or `primvars:w_coord`) directly readable by
    Blender, Houdini, and Unreal Engine.
    """
    if isinstance(meshes, Mapping):
        entries = [(_safe_usd_name(k, "Mesh"), _mesh_to_usd_spec(v, str(k))) for k, v in meshes.items()]
    elif isinstance(meshes, (list, tuple)):
        entries = [
            (_safe_usd_name(f"{type(m).__name__}_{i}", f"Mesh{i}"), _mesh_to_usd_spec(m, f"Mesh{i}"))
            for i, m in enumerate(meshes)
        ]
    else:
        nm = _safe_usd_name(type(meshes).__name__, "Mesh")
        entries = [(nm, _mesh_to_usd_spec(meshes, nm))]

    if not entries:
        raise ValueError("export_mesh_dynamics_usda requires at least one mesh")

    end_frame = int(start_frame)
    for _nm, spec in entries:
        pts_frames = spec.get("points") or ()
        if pts_frames:
            end_frame = max(end_frame, max(int(f) for f, _ in pts_frames))
    if end_frame < int(start_frame):
        end_frame = int(start_frame)

    lines = [
        "#usda 1.0",
        "(",
        f'    doc = "{title.replace(chr(10), " ")}"',
        "    metersPerUnit = 1",
        '    upAxis = "Y"',
        f"    startTimeCode = {int(start_frame)}",
        f"    endTimeCode = {int(end_frame)}",
        f"    framesPerSecond = {int(fps)}",
        ")",
        "",
        'def Xform "World" (',
        '    kind = "assembly"',
        ")",
        "{",
    ]

    for prim_name, spec in entries:
        tris = list(spec.get("triangles") or ())
        pts_frames = list(spec.get("points") or ())
        if not pts_frames:
            raise ValueError(f"mesh {prim_name!r} has no vertex point frames")
        scalar_name = _safe_usd_name(str(spec.get("scalar_name") or "stress"), "stress")
        scalar_frames = list(spec.get("scalars") or ())
        color_frames = list(spec.get("colors") or ())
        is_w = scalar_name == "w_coord" or scalar_name == "w"

        if not color_frames and scalar_frames:
            peak = max(
                (max((abs(float(v)) for v in vals), default=0.0) for _, vals in scalar_frames),
                default=1.0,
            )
            peak = peak if peak > 1e-12 else 1.0
            for fidx, vals in scalar_frames:
                if is_w:
                    rgb_list = [_w_to_rgb(float(v) / peak) for v in vals]
                else:
                    rgb_list = [_stress_to_rgb(float(v) / peak) for v in vals]
                color_frames.append((fidx, rgb_list))

        fvc = "[" + ", ".join("3" for _ in tris) + "]"
        fvi = "[" + ", ".join(f"{int(a)}, {int(b)}, {int(c)}" for a, b, c in tris) + "]"
        base_pts = [
            (float(p[0]), float(p[1]), float(p[2]) if len(p) >= 3 else 0.0) for p in pts_frames[0][1]
        ]

        lines.extend(
            [
                f'    def Mesh "{prim_name}"',
                "    {",
                f"        int[] faceVertexCounts = {fvc}",
                f"        int[] faceVertexIndices = {fvi}",
                f"        point3f[] points = {_usd_points_tuple(base_pts)}",
                "        point3f[] points.timeSamples = {",
                ",\n".join(
                    f"            {int(fi)}: {_usd_points_tuple([(float(p[0]), float(p[1]), float(p[2]) if len(p) >= 3 else 0.0) for p in fpts])}"
                    for fi, fpts in pts_frames
                ),
                "        }",
            ]
        )
        if color_frames:
            base_cols = color_frames[0][1]
            lines.append(
                f'        color3f[] primvars:displayColor = {_usd_points_tuple(base_cols)} (\n            interpolation = "vertex"\n        )'
            )
            lines.append("        color3f[] primvars:displayColor.timeSamples = {")
            lines.append(
                ",\n".join(
                    f"            {int(fi)}: {_usd_points_tuple(cols)}" for fi, cols in color_frames
                )
            )
            lines.append("        }")
        if scalar_frames:
            base_sc = "[" + ", ".join(f"{float(v):.7g}" for v in scalar_frames[0][1]) + "]"
            lines.append(
                f'        float[] primvars:{scalar_name} = {base_sc} (\n            interpolation = "vertex"\n        )'
            )
            lines.append(f"        float[] primvars:{scalar_name}.timeSamples = {{")
            lines.append(
                ",\n".join(
                    f"            {int(fi)}: [" + ", ".join(f"{float(v):.7g}" for v in vals) + "]"
                    for fi, vals in scalar_frames
                )
            )
            lines.append("        }")
        lines.append("    }")

    lines.append("}")
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return target


def _safe_usd_name(name: str, fallback: str = "Item") -> str:
    cleaned = "".join(ch if (ch.isalnum() or ch == "_") else "_" for ch in str(name))
    if not cleaned:
        return fallback
    if cleaned[0].isdigit():
        return f"_{cleaned}"
    return cleaned


def _usd_points_tuple(pts: Sequence[tuple[float, float, float]]) -> str:
    return "[" + ", ".join(f"({x:.7g}, {y:.7g}, {z:.7g})" for x, y, z in pts) + "]"


def _downsample_indices(n_total: int, max_frames: int) -> list[int]:
    if n_total <= 0:
        return []
    cap = max(2, int(max_frames))
    if n_total <= cap:
        return list(range(n_total))
    step = (n_total - 1) / (cap - 1)
    indices = [int(round(i * step)) for i in range(cap)]
    indices[-1] = n_total - 1
    return indices


def _pad3(vals: Sequence[Any]) -> tuple[float, float, float]:
    out = [float(v.value if hasattr(v, "value") else v) for v in vals[:3]]
    while len(out) < 3:
        out.append(0.0)
    return (out[0], out[1], out[2])


def export_usda_scene(
    source: str,
    out_path: str | Path,
    *,
    max_frames: int = 120,
    file: str = "<inline>.scene",
    folder: str | Path | None = None,
) -> dict[str, Any]:
    """Export any `.scene` simulation to pure-ASCII OpenUSD (`#usda 1.0`) for Blender/Unreal/Houdini.

    Writes animated `Xform` `xformOp:translate.timeSamples` for bodies and animated `Mesh`
    (`points`, `faceVertexCounts`, `faceVertexIndices`, `points.timeSamples`) for FEM/PDE grids.
    """
    from simulation.epistemic import phase_diagram
    from simulation.language import pipeline as lang_pipeline
    from simulation.language.analysis import run as lang_run

    checked = lang_pipeline.check(source, file=file, folder=folder)
    if checked.errors or checked.form is None:
        return {
            "ok": False,
            "reason": "; ".join(str(e) for e in checked.errors) or checked.lowering or "compile failed",
        }
    ran = lang_run.run(checked.form, scene_factory=phase_diagram.figure_scene)
    if not ran.ok or getattr(ran, "scene", None) is None:
        return {
            "ok": False,
            "reason": "; ".join(str(e) for e in (ran.errors or ())) or "scene run failed",
        }

    scene = ran.scene
    cap = max(2, int(max_frames))
    gs_map = getattr(scene, "_general_solvers", None) or {}
    body_tracks: dict[str, list[tuple[float, tuple[float, float, float]]]] = {}

    # 1. Direct body traces on `Scene._traces`
    traces = getattr(scene, "_traces", None) or {}
    if traces:
        id_to_name: dict[str, str] = {}
        for (kind, label), obj in getattr(ran, "names", {}).items():
            if kind == "body" and isinstance(obj, str):
                id_to_name[obj] = label
        for obj_id, obj in getattr(scene, "_objects", {}).items():
            id_to_name.setdefault(obj_id, getattr(obj, "name", obj_id))
        first_trace = next(iter(traces.values()))
        indices = _downsample_indices(len(first_trace.time), cap)
        for oid, tr in traces.items():
            nm = _safe_usd_name(id_to_name.get(oid, oid), "Body")
            axes = int(tr.axes)
            track: list[tuple[float, tuple[float, float, float]]] = []
            for k in indices:
                if k >= len(tr.time):
                    continue
                t_val = float(tr.time[k])
                coords = [float(tr.column("x", a)[k]) for a in range(axes)]
                track.append((t_val, _pad3(coords)))
            if track:
                body_tracks[nm] = track

    # 2. Action / Lagrangian systems on `Scene._lagrangian.records`
    if not body_tracks:
        lagr = getattr(scene, "_lagrangian", None)
        records = getattr(lagr, "records", None) or {}
        for rname, rec in records.items():
            hist = getattr(rec, "history", ()) or ()
            if not hist:
                continue
            indices = _downsample_indices(len(hist), cap)
            sys_obj = rec.system
            if not hasattr(sys_obj, "places"):
                continue
            names_list = [
                p.name for p in getattr(getattr(sys_obj, "world", None), "particles", ())
            ]
            if not names_list:
                names_list = [
                    label
                    for (kind, label), obj in getattr(ran, "names", {}).items()
                    if kind == "body" and getattr(obj, "system", None) == rname
                ]
            for k in indices:
                t_i, phase, _energy = hist[k]
                try:
                    pts = sys_obj.places(phase.q, t_i)
                except Exception:  # noqa: BLE001
                    pts = ()
                t_val = float(t_i.value if hasattr(t_i, "value") else t_i)
                for p_idx, pt in enumerate(pts):
                    raw_nm = names_list[p_idx] if p_idx < len(names_list) else f"{rname}_p{p_idx}"
                    nm = _safe_usd_name(raw_nm, f"Body{p_idx}")
                    body_tracks.setdefault(nm, []).append((t_val, _pad3(pt)))

    max_gs_frames = max(
        (len(getattr(gs, "field_frames", None) or ()) for gs in gs_map.values()),
        default=0,
    )
    max_body_frames = max((len(tr) for tr in body_tracks.values()), default=0)
    end_frame = max(1, min(cap, max(max_body_frames, max_gs_frames)) - 1)
    lines = [
        "#usda 1.0",
        "(",
        f'    doc = "Exported by physics-engine 0.2.0 from {Path(file).name}"',
        "    metersPerUnit = 1",
        '    upAxis = "Y"',
        "    startTimeCode = 0",
        f"    endTimeCode = {end_frame}",
        "    framesPerSecond = 30",
        ")",
        "",
        'def Xform "World" (',
        '    kind = "assembly"',
        ")",
        "{",
    ]

    prim_count = 0
    for nm, track in body_tracks.items():
        prim_count += 1
        samples = ",\n".join(
            f"                {idx}: ({p[0]:.7g}, {p[1]:.7g}, {p[2]:.7g})" for idx, (_, p) in enumerate(track)
        )
        lines.extend([
            f'    def Xform "{nm}"',
            "    {",
            "        double3 xformOp:translate.timeSamples = {",
            samples,
            "        }",
            '        uniform token[] xformOpOrder = ["xformOp:translate"]',
            f'        def Sphere "Marker"',
            "        {",
            "            double radius = 0.08",
            "        }",
            "    }",
        ])

    for sname, gs in gs_map.items():
        kind = getattr(gs, "kind", "")
        safe_nm = _safe_usd_name(sname, "Field")
        if kind == "fem_domain":
            prim_count += 1
            mesh = gs.mesh
            nodes = mesh.nodes
            tris = mesh.triangles
            fvc = "[" + ", ".join("3" for _ in tris) + "]"
            fvi = "[" + ", ".join(f"{a}, {b}, {c}" for a, b, c in tris) + "]"
            frames = getattr(gs, "field_frames", None) or [(0.0, list(gs.u))]
            frames = frames[:cap]
            base_pts = [(x, float(frames[0][1][i]), y) for i, (x, y) in enumerate(nodes)]
            ts_lines = []
            for fi, (_, vals) in enumerate(frames):
                fpts = [(x, float(vals[i]), y) for i, (x, y) in enumerate(nodes)]
                ts_lines.append(f"            {fi}: {_usd_points_tuple(fpts)}")
            lines.extend([
                f'    def Mesh "{safe_nm}"',
                "    {",
                f"        int[] faceVertexCounts = {fvc}",
                f"        int[] faceVertexIndices = {fvi}",
                f"        point3f[] points = {_usd_points_tuple(base_pts)}",
                "        point3f[] points.timeSamples = {",
                ",\n".join(ts_lines),
                "        }",
                "    }",
            ])
        elif kind in ("acoustic_box", "fluid_box", "maxwell_fdtd", "elastic_solid"):
            sol = getattr(gs, "solver", None)
            if sol is None:
                continue
            gnx = int(getattr(sol, "nx", 0))
            gny = int(getattr(sol, "ny", 0))
            if gnx < 2 or gny < 2:
                continue
            prim_count += 1
            lx = float(getattr(sol, "lx", getattr(sol, "Lx", 1.0)))
            ly = float(getattr(sol, "ly", getattr(sol, "Ly", 1.0)))
            dx_g = lx / (gnx - 1)
            dy_g = ly / (gny - 1)
            # Downsample very large grids slightly so ASCII .usda remains crisp and portable
            step_i = max(1, gnx // 24)
            step_j = max(1, gny // 24)
            xs_idx = list(range(0, gnx, step_i))
            if xs_idx[-1] != gnx - 1:
                xs_idx.append(gnx - 1)
            ys_idx = list(range(0, gny, step_j))
            if ys_idx[-1] != gny - 1:
                ys_idx.append(gny - 1)
            snx, sny = len(xs_idx), len(ys_idx)
            quad_indices: list[int] = []
            quad_counts: list[int] = []
            for j in range(sny - 1):
                for i in range(snx - 1):
                    v0 = j * snx + i
                    quad_indices.extend((v0, v0 + 1, v0 + snx + 1, v0 + snx))
                    quad_counts.append(4)
            frames = getattr(gs, "field_frames", None) or [(0.0, [0.0] * (gnx * gny))]
            frames = frames[:cap]
            peak = max((max((abs(v) for v in fv), default=0.0) for _, fv in frames), default=1.0) or 1.0
            scale_h = 0.25 * min(lx, ly) / peak

            def _grid_pts(fvals: Sequence[float]) -> list[tuple[float, float, float]]:
                pts_out: list[tuple[float, float, float]] = []
                for jj in ys_idx:
                    yv = -0.5 * ly + jj * dy_g
                    for ii in xs_idx:
                        xv = -0.5 * lx + ii * dx_g
                        val = float(fvals[jj * gnx + ii]) if (jj * gnx + ii) < len(fvals) else 0.0
                        pts_out.append((xv, val * scale_h, yv))
                return pts_out

            base_pts = _grid_pts(frames[0][1])
            ts_lines = [f"            {fi}: {_usd_points_tuple(_grid_pts(fv))}" for fi, (_, fv) in enumerate(frames)]
            lines.extend([
                f'    def Mesh "{safe_nm}"',
                "    {",
                f"        int[] faceVertexCounts = [{', '.join(str(c) for c in quad_counts)}]",
                f"        int[] faceVertexIndices = [{', '.join(str(q) for q in quad_indices)}]",
                f"        point3f[] points = {_usd_points_tuple(base_pts)}",
                "        point3f[] points.timeSamples = {",
                ",\n".join(ts_lines),
                "        }",
                "    }",
            ])

    lines.append("}")
    target = Path(out_path)
    target.parent.mkdir(parents=True, exist_ok=True)
    text = "\n".join(lines) + "\n"
    target.write_text(text, encoding="utf-8")
    return {
        "ok": True,
        "out_path": str(target),
        "bytes": len(text.encode("utf-8")),
        "prims": prim_count,
        "bodies": len(body_tracks),
        "frames": end_frame + 1,
    }
