"""The rules that keep the tiers and the layers apart, checked by reading the
source; no check runs it.

From the spec's Engineering Conventions: a tier's module never imports a module
from a later tier; engine/ runs on the math module alone; viz/ is a spectator
the engine never imports. The simulation layer sits between them, and viz/
never reaches past it into engine/, so every number the sandbox shows is the
simulation's, computed by the engine. A concept the spec gives to a later tier
stays out of engine/ and simulation/ until that tier's package exists.
"""

import ast
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TIER_PACKAGE = re.compile(r"tier(\d+)_")

# Each later tier's concepts as they would appear in a name, from the spec's
# tier list and its growth table. A name is split into lower-case words, and a
# word matching any pattern of a tier above the code's own is a leak.
LATER_TIER_WORDS = {
    1: r"vectors?|magnitude|relative",
    2: r"forces?|mass(es)?|weight|gravit\w*|newton\w*",
    3: r"dot|energ\w*|kinetic|potential",
    4: r"momentum|impulses?|collisions?|collid\w*|world|elastic|inelastic",
    5: r"verlet|symplectic|rk4|runge|kutta|kepler|orbit\w*",
    6: r"cross|torques?|rotat\w*|orientation|inertia|angular|quaternions?|rigid\w*|spin\w*",
    7: r"restitution|contacts?|manifolds?|aabb|penetration",
    8: r"friction|constraints?|joints?|revolute|pendulum\w*",
    9: r"springs?|oscillat\w*|waves?|hooke|damp\w*|resonan\w*",
    10: r"lagrang\w*|hamilton\w*",
    11: r"charges?|coulomb|electr\w*|magnet\w*|lorentz",
    12: r"temperature|pressure|entropy|thermo\w*|ensembles?",
    13: r"relativi\w*|minkowski|navier|stokes|fluids?",  # relativity, not "relative" (Tier 1)
    # Vector operations the spec holds back until a tier's own test needs them, tier not yet
    # named: whichever tier adds one changes this line, visibly, in its own commit.
    99: r"normali[sz]e\w*",
}
# The recorded exceptions: a later tier's word in an earlier tier's file, each a logged
# re-opening of that tier (its notes' "Re-openings"), made when the later tier opened.
REOPENED = {
    # The units algebra gained its third base dimension, mass, when Tier 2 opened.
    ("engine/tier0_kinematics_scalar/quantity.py", "mass"),
    # Vectors gained the dot product when Tier 3's work needed it.
    ("engine/tier1_vectors/vector.py", "dot"),
    # Flat vectors gained the cross product when Tier 6's torque needed it.
    ("engine/tier1_vectors/vector.py", "cross"),
    # The metric of space became a choice; a Euclidean length is the root of a dot product.
    ("engine/tier1_vectors/metric.py", "dot"),
}
# Names that belong to a tier outright: a second or third axis enters at Tier 1; the angle
# between two vectors waits, like normalize, for a tier to need it.
LATER_TIER_NAMES = {1: {"y", "z", "vy", "vz", "ay", "az"}, 99: {"angle_between"}}


def python_files(package):
    return sorted((ROOT / package).rglob("*.py"))


def module_name(path):
    parts = path.relative_to(ROOT).with_suffix("").parts
    return ".".join(parts[:-1] if parts[-1] == "__init__" else parts)


def top(name):
    return name.split(".")[0]


def tier_of(name):
    """The tier number of a module under engine/, None for any other module."""
    parts = name.split(".")
    if len(parts) > 1 and parts[0] == "engine":
        found = TIER_PACKAGE.match(parts[1])
        return int(found.group(1)) if found else None
    return None


def imports_of(path):
    """Every module `path` imports, as absolute dotted names: for a from-import,
    the module and each imported name under it (a name may be a submodule)."""
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    own = module_name(path)
    package = own if path.name == "__init__.py" else own.rpartition(".")[0]
    found = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            found.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            if node.level:  # relative: resolved against this file's package
                parts = package.split(".")
                base = ".".join(parts[: len(parts) - node.level + 1])
                module = f"{base}.{node.module}" if node.module else base
            else:
                module = node.module
            found.add(module)
            found.update(f"{module}.{alias.name}" for alias in node.names)
    return found


def names_in(path):
    """Every identifier the code itself writes: names, attributes, arguments,
    keywords, functions and classes. Strings, docstrings and comments are prose
    and may speak of anything."""
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    for node in ast.walk(tree):
        if isinstance(node, ast.Name):
            yield node.id
        elif isinstance(node, ast.Attribute):
            yield node.attr
        elif isinstance(node, ast.arg):
            yield node.arg
        elif isinstance(node, ast.keyword) and node.arg:
            yield node.arg
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            yield node.name


def words_of(name):
    """drop_height_m -> drop, height, m; Particle1D -> particle1, d"""
    spaced = re.sub(r"(?<=[a-z0-9])(?=[A-Z])", "_", name)
    return [word.lower() for word in spaced.split("_") if word]


def leaks(path, allowed_up_to):
    """The names in `path` that belong to a tier above `allowed_up_to`."""
    found = set()
    reopened = {name for file, name in REOPENED if path == ROOT / file}
    for name in set(names_in(path)) - reopened:
        for tier, pattern in LATER_TIER_WORDS.items():
            if tier > allowed_up_to and any(re.fullmatch(pattern, word) for word in words_of(name)):
                found.add((tier, name))
        for tier, exact in LATER_TIER_NAMES.items():
            if tier > allowed_up_to and name in exact:
                found.add((tier, name))
    return sorted(found)


def highest_engine_tier():
    tiers = [tier_of(f"engine.{p.name}") for p in (ROOT / "engine").iterdir() if p.is_dir()]
    return max(t for t in tiers if t is not None)


def test_no_tier_imports_a_later_tier():
    for path in python_files("engine"):
        own = tier_of(module_name(path))
        if own is None:
            continue
        later = sorted(name for name in imports_of(path) if (tier_of(name) or -1) > own)
        assert (
            not later
        ), f"{path.relative_to(ROOT)} is tier {own} and imports a later tier: {later}"


def test_the_engine_runs_on_the_math_module_alone():
    for path in python_files("engine"):
        outside = sorted(name for name in imports_of(path) if top(name) not in {"engine", "math"})
        assert not outside, f"{path.relative_to(ROOT)} imports {outside}"


def test_the_engine_never_imports_the_simulation_or_the_sandbox():
    for path in python_files("engine"):
        upward = sorted(name for name in imports_of(path) if top(name) in {"simulation", "viz"})
        assert not upward, f"{path.relative_to(ROOT)} imports {upward}"


def test_the_simulation_runs_on_the_standard_library_and_the_engine():
    for path in python_files("simulation"):
        outside = sorted(
            name
            for name in imports_of(path)
            if top(name) not in sys.stdlib_module_names
            and top(name) not in {"engine", "simulation"}
        )
        assert not outside, f"{path.relative_to(ROOT)} imports {outside}"


def test_the_simulation_never_imports_the_sandbox():
    for path in python_files("simulation"):
        upward = sorted(name for name in imports_of(path) if top(name) == "viz")
        assert not upward, f"{path.relative_to(ROOT)} imports {upward}"


def test_the_sandbox_takes_every_number_from_the_simulation():
    for path in python_files("viz"):
        engine = sorted(name for name in imports_of(path) if top(name) == "engine")
        assert not engine, f"{path.relative_to(ROOT)} reaches into the engine: {engine}"
        assert "particle" not in set(names_in(path)), (
            f"{path.relative_to(ROOT)} reads a scene object's engine particle; "
            "the sandbox reads the simulation's readings"
        )


def test_nothing_imports_numpy_or_scipy():
    for package in ("engine", "simulation", "viz", "tests"):
        for path in python_files(package):
            banned = sorted(name for name in imports_of(path) if top(name) in {"numpy", "scipy"})
            assert not banned, f"{path.relative_to(ROOT)} imports {banned}"


def test_no_tier_names_a_concept_from_a_later_tier():
    for path in python_files("engine"):
        own = tier_of(module_name(path))
        if own is not None:
            assert not leaks(
                path, own
            ), f"{path.relative_to(ROOT)} (tier {own}) names {leaks(path, own)}"


def test_the_simulation_names_no_concept_beyond_the_engine_it_runs():
    allowed = highest_engine_tier()
    for path in python_files("simulation"):
        assert not leaks(
            path, allowed
        ), f"{path.relative_to(ROOT)} (engine up to tier {allowed}) names {leaks(path, allowed)}"
