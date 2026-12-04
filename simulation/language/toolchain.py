"""The scene language's toolchain: compile, link and the artifact it makes (docs/language/tools/toolchain.md).

    FILE.scene  --compile-->  FILE.form.json  --link-->  FILE.world  --run | open | render-->  answers | sandbox | film

compile_text checks and lowers a program and writes its object (format 1): the form of form.py and the externals the form
leaves unresolved, each by name with the span of the line that names it: the parts it includes (path and the hash they
were compiled at), the dataset records it reads (key and label) and the functions of the function table it calls. A
program with an error has no object.

link resolves every external. A part is checked against the hash worlds/scene.lock pins (E706), a dataset record is
looked up in simulation/datasets and copied in whole (E715), a function is looked up in the function table (E707). The
result is the artifact (format 1): the form, the externals, the linked records and the stamp of the engine that linked it.
Its bytes are a function of the object and the engine alone: keys in a fixed order, numbers as Python's repr writes
them, no time and no machine in it.

The stamp is the git commit and a hash of the engine's packages (mathematics/, physics/ and simulation/ except
simulation/language/, which is the toolchain and not the engine). An artifact run on another engine is a stamp mismatch.

Standard library, simulation/language and the simulation's own datasets only.
"""

from __future__ import annotations

import hashlib
import json
import subprocess
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

from mathematics.quantity import Quantity
from simulation import datasets
from simulation.language import errors, expand, form as F, pipeline, tables
from physics.kinematics.records import Measurement, Source, UpperLimit

ROOT = Path(__file__).resolve().parents[2]
ENGINE_PACKAGES = ("mathematics", "physics", "simulation")
ENGINE_EXCLUDED = ("simulation/language",)


class ToolchainError(ValueError):
    """A file that is not an object or an artifact of this format, with the reason."""


# ---- the externals -------------------------------------------------------------------------------------------------


def externals(form: F.Form) -> dict:
    """The names a form leaves unresolved, each with the span that names it, in the order the form meets them:
    {"parts": [{path, sha256}], "records": [{key, label, span}], "functions": [{name, span}]}. A name met twice is
    listed once, at its first span."""
    records: dict = {}
    functions: dict = {}

    def question(q: F.Question) -> None:
        if q.kind == "evidence":
            key, label = q.args["key"].text, q.args["label"].text
            records.setdefault((key, label), q.span)
        if q.kind == "call":
            functions.setdefault(q.args["name"].word, q.span)
        for operand in q.args.values():
            if isinstance(operand, F.Question):
                question(operand)
            elif isinstance(operand, tuple):
                for part in operand:
                    question(part)

    def value(v, span: str) -> None:
        if isinstance(v, F.Record):
            records.setdefault((v.key, v.label), span)
        elif isinstance(v, F.Vector):
            for component in v.components:
                value(component, span)
        elif isinstance(v, F.Build):
            for part in v.args.values():
                value(part, span)

    for call in form.calls:
        for argument in call.args.values():
            value(argument.value, argument.span or call.span)
    for q in form.questions:
        question(q)
    return {
        "parts": [{"path": p.path, "sha256": p.sha256} for p in form.source.parts],
        "records": [{"key": k, "label": label, "span": span} for (k, label), span in records.items()],
        "functions": [{"name": n, "span": span} for n, span in functions.items()],
    }


# ---- compile -------------------------------------------------------------------------------------------------------


def compile_text(text: str, *, file: str, folder=None, root=pipeline.ROOT) -> tuple:
    """(Checked, object) of a program: the report of the checks and, where the program lowers to one form, its object
    (a dict, written by dumps), else None."""
    checked = pipeline.check(text, file=file, folder=folder, root=root)
    if checked.errors or checked.form is None:
        return checked, None
    return checked, {"kind": "object", "form": F.encode_form(checked.form),
                     "externals": externals(checked.form)}


def build_text(text: str, *, file: str, folder=None, root=pipeline.ROOT) -> tuple:
    """(Checked, artifact, link errors) of a program: lex to lower, then the externals resolved (link). The artifact
    is None where the program or the link holds an error."""
    checked, obj = compile_text(text, file=file, folder=folder, root=root)
    if obj is None:
        return checked, None, ()
    artifact, problems = link(obj, root=root)
    return checked, artifact, tuple(problems)


def dumps(document: dict) -> str:
    """The text of an object or an artifact: two spaces of indent, keys in the order they were built, one trailing
    newline. The same document gives the same text."""
    return json.dumps(document, indent=2, ensure_ascii=False) + "\n"


def loads(text: str, kind: str) -> dict:
    """The object or artifact `kind` ("object" or "artifact") of a text; ToolchainError where it is not one."""
    try:
        document = json.loads(text)
    except json.JSONDecodeError as refusal:
        raise ToolchainError(f"not JSON: {refusal}") from None
    if not isinstance(document, dict) or document.get("kind") != kind:
        raise ToolchainError(f"not a {kind} of the scene language's toolchain (its `kind` is "
                             f"{document.get('kind') if isinstance(document, dict) else document!r})")
    return document


# ---- the engine's stamp --------------------------------------------------------------------------------------------


def engine_files(root: Path = ROOT) -> list:
    """The files of the engine's packages, in the order of their paths from `root`, with simulation/language left out
    and the caches (__pycache__) too."""
    found = []
    for package in ENGINE_PACKAGES:
        for path in sorted((root / package).rglob("*")):
            relative = path.relative_to(root).as_posix()
            if not path.is_file() or "__pycache__" in path.parts or path.suffix == ".pyc":
                continue
            if any(relative == skip or relative.startswith(skip + "/") for skip in ENGINE_EXCLUDED):
                continue
            found.append((relative, path))
    return found


def engine_hash(root: Path = ROOT) -> str:
    """SHA-256 over the engine's files: for each, its path, a zero byte, its length, a zero byte and its bytes."""
    digest = hashlib.sha256()
    for relative, path in engine_files(root):
        data = path.read_bytes()
        digest.update(relative.encode("utf-8") + b"\0" + str(len(data)).encode() + b"\0" + data)
    return digest.hexdigest()


def git_commit(root: Path = ROOT) -> str:
    """The commit the tree stands on, or `unknown` where git cannot say."""
    try:
        done = subprocess.run(["git", "rev-parse", "HEAD"], cwd=root, capture_output=True, text=True, check=True)
    except (OSError, subprocess.CalledProcessError):
        return "unknown"
    return done.stdout.strip() or "unknown"


def stamp(root: Path = ROOT) -> dict:
    """The engine's identity: {"commit", "engine_sha256"}."""
    return {"commit": git_commit(root), "engine_sha256": engine_hash(root)}


# ---- the records ---------------------------------------------------------------------------------------------------


def _dims(dimension) -> tuple:
    return (dimension.length, dimension.time, dimension.mass, dimension.temperature, dimension.current)


def _quantity_json(q: Quantity) -> dict:
    return F.encode_value(F.QuantityValue(float(q.value), float(q.lower), float(q.upper), _dims(q.dimension), 0))


def _quantity_back(obj) -> Quantity:
    return F.decode_value(obj).to_quantity()


def record_json(key: str, label: str) -> dict:
    """A dataset record, in whole: its value, σ, kind, basis, source and note. KeyError where the dataset or the label
    is not in simulation/datasets."""
    dataset = datasets.find(key)
    measurement = dataset[label]
    upper = isinstance(measurement, UpperLimit)
    return {
        "key": key,
        "label": label,
        "title": dataset.title,
        "kind": "upper limit" if upper else "measurement",
        "value": _quantity_json(measurement.value),
        "sigma": None if measurement.sigma is None else _quantity_json(measurement.sigma),
        "basis": measurement.basis,
        "confidence": measurement.confidence if upper else None,
        "source": {"citation": measurement.source.citation, "where": measurement.source.where,
                   "url": measurement.source.url},
        "note": measurement.note,
    }


def measurement_back(record: dict):
    """The engine's Measurement (or UpperLimit) a linked record stands for: the same numbers the dataset holds."""
    source = Source(record["source"]["citation"], record["source"]["where"], record["source"]["url"])
    value = _quantity_back(record["value"])
    if record["kind"] == "upper limit":
        return UpperLimit(record["label"], value, record["confidence"], source, record["note"])
    sigma = None if record["sigma"] is None else _quantity_back(record["sigma"])
    return Measurement(record["label"], value, sigma, source, record["note"], record["basis"])


# ---- link ----------------------------------------------------------------------------------------------------------


def _span(text: str) -> errors.Span:
    """A span of the form, FILE:LINE:FIRST-LAST, as the errors module keeps it."""
    head, _, columns = text.rpartition(":")
    file, _, line = head.rpartition(":")
    first, _, last = columns.partition("-")
    return errors.Span(file, int(line), int(first), int(last))


def link(obj: dict, *, root: Path = ROOT, engine: Optional[dict] = None) -> tuple:
    """(artifact, errors) of an object. Each external that does not resolve is one error of its own code (E706, E707,
    E715); with any, the artifact is None. `root` holds worlds/scene.lock."""
    form = F.decode_form(obj["form"])
    found: list = []
    file = form.source.path
    here = errors.Span(file, 1, 1, 1)
    lock = _read_lock(root)
    parts = []
    for part in obj["externals"]["parts"]:
        pinned = lock.get(part["path"])
        if pinned != part["sha256"]:
            now = "no entry" if pinned is None else expand.abbreviate(pinned)
            found.append(errors.Error(
                "E706", here, f"the part {part['path']} was compiled at {expand.abbreviate(part['sha256'])}, and "
                f"worlds/scene.lock holds {now}.", errors.CODES["E706"]["help"]))
        else:
            parts.append(dict(part))
    records = []
    for need in obj["externals"]["records"]:
        try:
            records.append(record_json(need["key"], need["label"]))
        except KeyError:
            found.append(errors.Error(
                "E715", _span(need["span"]), f"the record dataset {need['key']} \"{need['label']}\" is not in "
                "simulation/datasets.", errors.CODES["E715"]["help"]))
    known = tables.load().functions
    for need in obj["externals"]["functions"]:
        if need["name"] not in known:
            found.append(errors.Error(
                "E707", _span(need["span"]), f"the function {need['name']} is not in the engine's function table.",
                errors.CODES["E707"]["help"]))
    if found:
        return None, sorted(found, key=errors.sort_key)
    return {"kind": "artifact", "engine": engine if engine is not None else stamp(),
            "form": obj["form"], "externals": obj["externals"], "parts": parts, "records": records}, []


def _read_lock(root: Path) -> dict:
    path = Path(root) / expand.LOCK
    return expand.read_lock(path.read_text(encoding="utf-8")) if path.is_file() else {}


# ---- the artifact, read back ---------------------------------------------------------------------------------------


@dataclass(frozen=True)
class Artifact:
    """A .world read back: its form, its linked records as the engine's measurements by (key, label), its stamp."""

    form: F.Form
    records: dict = field(default_factory=dict)
    stamp: dict = field(default_factory=dict)
    document: dict = field(default_factory=dict)


def read_artifact(text: str) -> Artifact:
    """The artifact of a text, every key of its form checked; ToolchainError where it is not one."""
    document = loads(text, "artifact")
    try:
        form = F.decode_form(document["form"])
        records = {(r["key"], r["label"]): measurement_back(r) for r in document["records"]}
        return Artifact(form, records, document["engine"], document)
    except (KeyError, TypeError, ValueError) as refusal:
        raise ToolchainError(f"the artifact is damaged: {type(refusal).__name__}: {refusal}") from None


def stamp_matches(artifact: Artifact, current: Optional[dict] = None) -> list:
    """The differences between the artifact's stamp and the running engine's, as sentences (empty when they agree).
    The hash of the engine's packages decides: the same packages at another commit (a commit of the docs, the tests or the
    language) are the same engine. Where the hash differs, the commits are named too."""
    current = stamp() if current is None else current
    if artifact.stamp.get("engine_sha256") == current["engine_sha256"]:
        return []
    return [f"the hash of the engine's packages is {artifact.stamp.get('engine_sha256')!r} in the artifact and "
            f"{current['engine_sha256']!r} here",
            f"the commit is {artifact.stamp.get('commit')!r} in the artifact and {current['commit']!r} here"]
