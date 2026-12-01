"""`pin [PART ...] [--check]` (T7): writes worlds/scene.lock, the SHA-256 hash of each part's bytes (D20, E702).

A part is a .scene file under worlds/ whose first statement after the version line is `part`. `pin` writes every part's
entry; `pin PART ...` pins the parts named (a name or a path) and keeps the other entries. For each entry it changes,
it prints the old and the new hash and the programs of worlds/ and tests/language/corpus that include the part, so the
runs the change reaches are read again. `pin --check` writes nothing and exits 1 where the lock and the parts differ: an
entry with no part, a part with no entry, or a hash that differs. The compiler reads the lock; `pin` is its one writer.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

from simulation.language_next import expand, parser
from simulation.language_next import syntax as S

ROOT = Path(__file__).resolve().parents[2]
LOCK = Path("worlds") / "scene.lock"
HEADER = ("# worlds/scene.lock: the SHA-256 hash of each part's bytes, written by python tools/world_next.py pin "
          "(D20, E702).")
PROGRAM_ROOTS = ("worlds", "tests/language/corpus")


def parts(root: Path) -> dict:
    """Every part under worlds/: its path from the root to its hash."""
    found = {}
    worlds = root / "worlds"
    for path in sorted(worlds.rglob("*.scene")) if worlds.is_dir() else []:
        text = path.read_text(encoding="utf-8")
        tree = parser.parse_program(text, path=str(path)).tree
        if tree is not None and isinstance(tree.body, S.PartFile):
            found[path.relative_to(root).as_posix()] = expand.part_hash(path.read_bytes())
    return found


def read_entries(root: Path) -> dict:
    lock = root / LOCK
    return expand.read_lock(lock.read_text(encoding="utf-8")) if lock.is_file() else {}


def write_entries(root: Path, entries: dict) -> None:
    lines = [HEADER]
    lines += [f"{path} sha256:{entries[path]}" for path in sorted(entries)]
    (root / LOCK).write_text("\n".join(lines) + "\n", encoding="utf-8")


def includers(part_path: str, root: Path) -> list:
    """The programs that include the part (its file's name as the include line names it)."""
    stem = Path(part_path).stem
    pattern = re.compile(r"^\s*include\s+" + re.escape(stem) + r"(\s|$)", re.MULTILINE)
    found = []
    for folder in PROGRAM_ROOTS:
        base = root / folder
        for path in sorted(base.rglob("*.scene")) if base.is_dir() else []:
            if pattern.search(path.read_text(encoding="utf-8")):
                found.append(path.relative_to(root).as_posix())
    return found


def _chosen(names, current: dict) -> set:
    """The part paths the names choose: a name is a path or a file's stem."""
    chosen = set()
    for name in names:
        matches = [path for path in current if path == name or Path(path).stem == name or path.endswith("/" + name)]
        chosen.update(matches)
    return chosen


def pin(root: Path, names=(), check=False, out=print) -> int:
    """The lock of `root`: written with the named parts pinned (all parts when none is named), or checked (T7)."""
    current = parts(root)
    recorded = read_entries(root)
    if check:
        problems = []
        for path in sorted(set(current) | set(recorded)):
            if path not in current:
                problems.append(f"{path}: the lock has an entry, and no part is there")
            elif path not in recorded:
                problems.append(f"{path}: a part with no entry in the lock")
            elif current[path] != recorded[path]:
                problems.append(f"{path}: the hash differs: the lock pins {recorded[path][:12]}, "
                                f"the part hashes to {current[path][:12]}")
        for line in problems:
            out(line)
        if not problems:
            out("worlds/scene.lock agrees with the parts.")
        return 1 if problems else 0
    entries = dict(recorded)
    if names:
        chosen = _chosen(names, current)
        missing = [name for name in names if not any(
            path == name or Path(path).stem == name or path.endswith("/" + name) for path in current)]
        if missing:
            out(f"pin: no part named {', '.join(missing)} under worlds/.")
            return 2
    else:
        chosen = set(current)
    for path in sorted(chosen):
        new = current[path]
        old = entries.get(path)
        if old == new:
            continue
        entries[path] = new
        before = old[:12] if old else "no entry"
        out(f"{path}: {before} -> {new[:12]}")
        for program in includers(path, root):
            out(f"  reached by {program}")
    for path in list(entries):
        if path not in current:
            del entries[path]  # an entry with no part is dropped, the lock holding only parts
    write_entries(root, entries)
    return 0


def run(argv) -> int:
    parser_ = argparse.ArgumentParser(prog="world_next.py pin", description="Write worlds/scene.lock (T7).")
    parser_.add_argument("parts", nargs="*", metavar="PART")
    parser_.add_argument("--check", action="store_true", help="write nothing; exit 1 where the lock and the parts differ")
    args = parser_.parse_intermixed_args(argv)
    if args.check and args.parts:
        print("pin: --check takes no part names.", file=sys.stderr)
        return 2
    return pin(ROOT, args.parts, check=args.check)
