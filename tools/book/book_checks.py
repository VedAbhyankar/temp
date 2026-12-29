"""A cache of the language's check of a program, for the book's build.

Importing simulation.presets checks every preset's program (simulation.language.pipeline.check, about
a quarter of a second each, a minute in all), and any figure that loads a preset pays it. Here the
report of each check is kept in .cache/book/checks/, keyed by the program's text, its folder's files
(the parts it may include), worlds/parts, the lock, and every source file of the language and the
packages it reads, so that a changed input checks again and nothing else does. Installed by
build_book (`install`); the report read back is equal to the one made (frozen dataclasses)."""

import hashlib
import os
import pickle
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DIR = ROOT / ".cache" / "book" / "checks"
CODE = ("mathematics", "physics", "simulation")  # simulation/presets and viz excepted below
_stamp = {}


def _digest(paths):
    digest = hashlib.sha256()
    for path in sorted(paths):
        label = path.relative_to(ROOT).as_posix() if path.is_relative_to(ROOT) else path.as_posix()
        digest.update(label.encode())
        digest.update(hashlib.sha256(path.read_bytes()).digest())
    return digest.hexdigest()


def _code():
    if "code" not in _stamp:
        paths = [p for top in CODE for p in (ROOT / top).rglob("*")
                 if p.is_file() and "__pycache__" not in p.parts and "presets" not in p.parts]  # fmt: skip
        _stamp["code"] = _digest(paths + [ROOT / "worlds" / "scene.lock"])
    return _stamp["code"]


def _folder(folder):
    key = str(folder)
    if key not in _stamp:
        _stamp[key] = _digest(p for p in Path(folder).glob("*.scene")) if Path(folder).is_dir() else ""
    return _stamp[key]


def _parts():
    if "parts" not in _stamp:
        _stamp["parts"] = _digest((ROOT / "worlds" / "parts").rglob("*.scene"))
    return _stamp["parts"]


def install():
    """Replace pipeline.check by the cached one, once."""
    from simulation.language import pipeline

    if os.environ.get("BOOK_CHECKS") == "0" or getattr(pipeline.check, "cached", False):  # 0: every check made again
        return
    made = pipeline.check
    stamp = DIR / "stamp"
    if not stamp.exists() or stamp.read_text() != _code():  # reports of other inputs are of no more use
        for old in DIR.glob("*.pickle"):
            old.unlink()
        DIR.mkdir(parents=True, exist_ok=True)
        stamp.write_text(_code())

    def check(text, *, file, folder=None, root=ROOT, fragment=False, declare=()):
        if root != ROOT or fragment or declare:
            return made(text, file=file, folder=folder, root=root, fragment=fragment, declare=declare)
        where = Path(file).parent if folder is None else Path(folder)
        key = hashlib.sha256(
            "\0".join((text, str(file), _code(), _folder(where), _parts(), str(where))).encode()
        ).hexdigest()[:24]
        path = DIR / f"{key}.pickle"
        try:
            return pickle.loads(path.read_bytes())
        except Exception:
            pass
        report = made(text, file=file, folder=folder, root=root)
        try:
            DIR.mkdir(parents=True, exist_ok=True)
            temporary = path.with_suffix(f".{id(report)}.tmp")
            temporary.write_bytes(pickle.dumps(report))
            temporary.replace(path)
        except Exception:
            pass  # a report that does not pickle is made again each build
        return report

    check.cached = True
    pipeline.check = check
