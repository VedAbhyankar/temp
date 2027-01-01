"""Build a 100% self-contained pure-Python wheel bundling `physics_engine`, `mathematics`,
`physics`, `simulation`, `viz`, ALL `worlds/`, and `web/workbench/index.html` without
duplicating data files inside git.

Usage:
    python3 tools/build_wheel.py [--outdir dist]
"""

from __future__ import annotations

import argparse
import base64
import hashlib
from pathlib import Path
import subprocess
import sys
import zipfile

ROOT = Path(__file__).resolve().parents[1]


def _append_data_tree(zf: zipfile.ZipFile, src_dir: Path, arc_prefix: str) -> int:
    count = 0
    for path in sorted(src_dir.rglob("*")):
        if not path.is_file():
            continue
        if "__pycache__" in path.parts or path.suffix == ".pyc" or path.name == ".DS_Store":
            continue
        rel = path.relative_to(src_dir).as_posix()
        arcname = f"{arc_prefix}/{rel}"
        zf.write(path, arcname)
        count += 1
    return count


def build_self_contained_wheel(outdir: Path) -> Path:
    """Build wheel via `pip wheel` and inject `physics_engine_data/{worlds,web}` cleanly."""
    outdir.mkdir(parents=True, exist_ok=True)
    for old in outdir.glob("physics_engine-*.whl"):
        old.unlink()
    subprocess.run(
        [
            sys.executable,
            "-m",
            "pip",
            "wheel",
            "--no-deps",
            "--no-build-isolation",
            "-w",
            str(outdir),
            str(ROOT),
        ],
        check=True,
    )
    wheels = sorted(outdir.glob("physics_engine-*.whl"))
    if not wheels:
        raise RuntimeError(f"no wheel produced in {outdir}")
    whl = wheels[-1]

    # Inject ALL worlds/ + web/workbench/ + viz/ assets under physics_engine_data/ and update RECORD.
    added_records: list[str] = []
    with zipfile.ZipFile(whl, "r") as zin:
        record_name = next((n for n in zin.namelist() if n.endswith(".dist-info/RECORD")), None)
        old_record = zin.read(record_name).decode("utf-8") if record_name else ""
        entries = [(info, zin.read(info.filename)) for info in zin.infolist() if info.filename != record_name]
        existing = {info.filename for info, _ in entries}

    extra: list[tuple[str, bytes]] = []

    def _stage(src: Path, arc: str) -> None:
        if arc in existing:
            return
        data = src.read_bytes()
        extra.append((arc, data))
        existing.add(arc)
        digest = base64.urlsafe_b64encode(hashlib.sha256(data).digest()).rstrip(b"=").decode("ascii")
        added_records.append(f"{arc},sha256={digest},{len(data)}")

    if (ROOT / "worlds").is_dir():
        for path in sorted((ROOT / "worlds").rglob("*")):
            if not path.is_file() or "__pycache__" in path.parts or path.suffix == ".pyc" or path.name == ".DS_Store":
                continue
            rel = path.relative_to(ROOT / "worlds").as_posix()
            _stage(path, f"physics_engine_data/worlds/{rel}")
    wb = ROOT / "web" / "workbench" / "index.html"
    if wb.is_file():
        _stage(wb, "physics_engine_data/web/workbench/index.html")
    for path in sorted((ROOT / "viz").rglob("*")):
        if path.is_file() and path.suffix in (".qml", ".vert", ".frag", ".json"):
            rel = path.relative_to(ROOT / "viz").as_posix()
            _stage(path, f"viz/{rel}")

    if extra and record_name:
        new_record = old_record.rstrip("\n") + "\n" + "\n".join(added_records) + "\n"
        tmp_whl = whl.with_suffix(".whl.tmp")
        with zipfile.ZipFile(tmp_whl, "w", compression=zipfile.ZIP_DEFLATED) as zout:
            for info, data in entries:
                zout.writestr(info, data)
            for arc, data in extra:
                zout.writestr(arc, data)
            zout.writestr(record_name, new_record.encode("utf-8"))
        tmp_whl.replace(whl)
    added = len(extra)

    print(f"built {whl} ({whl.stat().st_size:,} bytes, +{added} bundled data files)")
    return whl


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Build self-contained physics-engine wheel.")
    parser.add_argument("--outdir", default=str(ROOT / "dist"), help="Output directory for wheel")
    args = parser.parse_args(argv)
    build_self_contained_wheel(Path(args.outdir))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
