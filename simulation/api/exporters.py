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
