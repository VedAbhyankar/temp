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
# A tier's package is tier<N>_, or tier<N><letter>_ for a tier split in sub-tiers (Tier 11 is
# four: 11a to 11d). A tier is the pair (N, letter), so that (11, "a") < (11, "b") < (11, "c")
# < (11, "d") < (12, "") < (13, "b"): an 11a module never imports an 11b one.
TIER_PACKAGE = re.compile(r"tier(\d+)([a-z]?)_")

# Each later tier's concepts as they would appear in a name, from the spec's
# tier list and its growth table. A name is split into lower-case words, and a
# word matching any pattern of a tier above the code's own is a leak.
LATER_TIER_WORDS = {
    (1, ""): r"vectors?|magnitude|relative",
    (2, ""): r"forces?|mass(es)?|weight|gravit\w*|newton\w*",
    (3, ""): r"dot|energ\w*|kinetic|potential",
    (4, ""): r"momentum|impulses?|collisions?|collid\w*|world|elastic|inelastic",
    (5, ""): r"verlet|symplectic|rk4|runge|kutta|kepler|orbit\w*",
    (6, ""): r"cross|torques?|rotat\w*|orientation|inertia|angular|quaternions?|rigid\w*|spin\w*",
    (7, ""): r"restitution|contacts?|manifolds?|aabb|penetration",
    (8, ""): r"friction|constraints?|joints?|revolute|pendulum\w*",
    (9, ""): r"springs?|oscillat\w*|waves?|hooke|damp\w*|resonan\w*",
    (10, ""): r"lagrang\w*|hamilton\w*",
    (11, "a"): r"charges?|coulomb|electr\w*|magnet\w*|lorentz",
    (11, "b"): r"induct\w*|flux|emf|lenz",
    (11, "c"): r"retarded|yee|poynting|radiat\w*",
    (11, "d"): r"refract\w*|permittivity|fresnel|snell|optic\w*",
    (12, ""): r"temperature|pressure|entropy|thermo\w*|ensembles?",
    (13, ""): r"navier|stokes|fluids?",
    # relativity, and "relative" stays Tier 1's; spacetime's own words are reserved with it
    (13, "b"): r"relativi\w*|minkowski|spacetime|rapidit\w*|lightlike|timelike|spacelike|juttner",
    # gravitational redshift and the Schwarzschild solution, Tier 15a's own words
    (15, "a"): r"schwarzschild|redshifts?",
    # Vector operations the spec holds back until a tier's own test needs them, tier not yet
    # named: whichever tier adds one changes this line, visibly, in its own commit.
    (99, ""): r"normali[sz]e\w*",
}
# The recorded exceptions: a later tier's word in an earlier tier's file, each a logged
# re-opening of that tier (its notes' "Re-openings"), made when the later tier opened.
REOPENED = {
    # The units algebra gained its third base dimension, mass, when Tier 2 opened.
    ("engine/tier0_kinematics_scalar/quantity.py", "mass"),
    # And its fifth, temperature, in kelvins, when Tier 12 opened (A0.42).
    ("engine/tier0_kinematics_scalar/quantity.py", "temperature"),
    # Tier 3's re-opening 1 names the kelvin for a bath's rise, Q/C (A3.12): the dimension
    # only; temperature as the motion of molecules stays Tier 12's.
    ("engine/tier3_energy/units.py", "temperature"),
    # Vectors gained the dot product when Tier 3's work needed it.
    ("engine/tier1_vectors/vector.py", "dot"),
    # Flat vectors gained the cross product when Tier 6's torque needed it.
    ("engine/tier1_vectors/vector.py", "cross"),
    # The metric of space became a choice; a Euclidean length is the root of a dot product.
    ("engine/tier1_vectors/metric.py", "dot"),
    # Curvilinear motion splits a along T and N: the tangential part a dot product, the
    # normal part and the curvature a cross product (Tier 1's re-opening 9).
    ("engine/tier1_vectors/curvilinear.py", "dot"),
    ("engine/tier1_vectors/curvilinear.py", "cross"),
    # A frame's handedness is the sign of a triple product, e1 · (e2 × e3), and its mirror
    # image a reflection: Tier 1's re-opening 12, which names the dot and cross products.
    ("engine/tier1_vectors/handedness.py", "dot"),
    ("engine/tier1_vectors/handedness.py", "cross"),
    # The records of measured figures hold kilograms and their CODATA masses: the mass exponent
    # of Tier 0's units algebra (re-opening 2) is named as a keyword of Dimension (re-opening 20).
    ("engine/tier0_kinematics_scalar/records.py", "mass"),
}
# Names that belong to a tier outright: a second or third axis enters at Tier 1; the angle
# between two vectors waits, like normalize, for a tier to need it.
LATER_TIER_NAMES = {(1, ""): {"y", "z", "vy", "vz", "ay", "az"}, (99, ""): {"angle_between"}}


def python_files(package):
    return sorted((ROOT / package).rglob("*.py"))


def module_name(path):
    parts = path.relative_to(ROOT).with_suffix("").parts
    return ".".join(parts[:-1] if parts[-1] == "__init__" else parts)


def top(name):
    return name.split(".")[0]


def tier_of(name):
    """The tier of a module under engine/, (number, sub-tier letter or ""), None for any
    other module."""
    parts = name.split(".")
    if len(parts) > 1 and parts[0] == "engine":
        found = TIER_PACKAGE.match(parts[1])
        return (int(found.group(1)), found.group(2)) if found else None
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


def test_sub_tiers_are_ordered_within_their_tier_and_before_the_next():
    order = ["tier10_x", "tier11a_charge", "tier11b_induction", "tier11c_fields_that_move",
             "tier11d_optics", "tier12_x", "tier13b_relativity"]  # fmt: skip
    tiers = [tier_of(f"engine.{package}.module") for package in order]
    assert tiers == sorted(tiers) and len(set(tiers)) == len(tiers)
    assert tier_of("engine.tier11a_charge.coulomb") < tier_of("engine.tier11b_induction.rings")
    assert tier_of("simulation.scene") is None


def test_no_tier_imports_a_later_tier():
    for path in python_files("engine"):
        own = tier_of(module_name(path))
        if own is None:
            continue
        later = sorted(name for name in imports_of(path) if (tier_of(name) or (-1, "")) > own)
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
    for package in ("engine", "simulation", "viz", "figures", "tests"):
        for path in python_files(package):
            banned = sorted(name for name in imports_of(path) if top(name) in {"numpy", "scipy"})
            assert not banned, f"{path.relative_to(ROOT)} imports {banned}"


def test_the_figures_draw_from_the_simulation_and_the_standard_library_alone():
    for path in python_files("figures"):
        outside = sorted(
            name
            for name in imports_of(path)
            if top(name) not in sys.stdlib_module_names and top(name) not in {"figures", "simulation"}
        )
        assert not outside, f"{path.relative_to(ROOT)} imports {outside}"


def test_the_figures_never_reach_into_the_engine_or_the_sandbox():
    for path in python_files("figures"):
        upward = sorted(name for name in imports_of(path) if top(name) in {"engine", "viz"})
        assert not upward, f"{path.relative_to(ROOT)} imports {upward}"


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


def test_no_module_imports_a_thread_or_process_library():
    """A0.49: the engine runs on one thread, so the enforcement regime (a module list) is read
    by the thread that pushed it. Nothing in engine/ or simulation/ starts another."""
    banned = {"threading", "concurrent", "asyncio", "multiprocessing"}
    # offline precomputation: no Scene runs there, so no regime is set, and each worker process
    # computes in our universe; a film's lattice, read in workers only for a scene that bends
    # nothing outside a lifting block (A0.49)
    offline = {"simulation/neptune.py", "simulation/film_readings.py"}
    for package in ("engine", "simulation"):
        for path in python_files(package):
            if str(path.relative_to(ROOT)) in offline:
                continue
            found = sorted(name for name in imports_of(path) if top(name) in banned)
            assert not found, f"{path.relative_to(ROOT)} imports {found}"
