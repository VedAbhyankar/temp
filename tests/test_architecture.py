"""The rules that keep the tiers and the layers apart, checked by reading the
source; no check runs it.

The layers (docs/project/plans/architecture.md, sections 2 and 5): mathematics/ imports math and itself;
physics/ imports math, mathematics/ and itself; simulation/ imports the standard library, both
engines and itself; viz/ never reaches past the simulation into either engine, so every number
the sandbox shows is the simulation's. The tiers: every module of mathematics/ and physics/
declares TIER = (number, "letter"), the tier that introduced it, and imports no module of a
later tier; a concept the spec gives to a later tier stays out of a module of an earlier one.
"""

import ast
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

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
    ("mathematics/core/quantity.py", "mass"),
    # And its fifth, temperature, in kelvins, when Tier 12 opened (A0.42).
    ("mathematics/core/quantity.py", "temperature"),
    # Tier 3's re-opening 1 names the kelvin for a bath's rise, Q/C (A3.12): the dimension
    # only; temperature as the motion of molecules stays Tier 12's.
    ("mathematics/core/units_energy.py", "temperature"),
    # Vectors gained the dot product when Tier 3's work needed it.
    ("mathematics/geometry/vector.py", "dot"),
    # Flat vectors gained the cross product when Tier 6's torque needed it.
    ("mathematics/geometry/vector.py", "cross"),
    # The metric of space became a choice; a Euclidean length is the root of a dot product.
    ("mathematics/geometry/metric.py", "dot"),
    # Curvilinear motion splits a along T and N: the tangential part a dot product, the
    # normal part and the curvature a cross product (Tier 1's re-opening 9).
    ("physics/kinematics/curvilinear.py", "dot"),
    ("physics/kinematics/curvilinear.py", "cross"),
    # A frame's handedness is the sign of a triple product, e1 · (e2 × e3), and its mirror
    # image a reflection: Tier 1's re-opening 12, which names the dot and cross products.
    ("mathematics/geometry/handedness.py", "dot"),
    ("mathematics/geometry/handedness.py", "cross"),
    # The records of measured figures hold kilograms and their CODATA masses: the mass exponent
    # of Tier 0's units algebra (re-opening 2) is named as a keyword of Dimension (re-opening 20).
    ("physics/kinematics/records.py", "mass"),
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


ENGINES = ("mathematics", "physics")  # the two engines whose modules carry TIER
NAME_TIER = re.compile(r"tier(\d+)([a-z]?)(?:_\w+)?$")  # physics/assumptions/tier11a.py: the registries


def declared_tier(path):
    """The tier a module declares: the `TIER = (number, "letter")` of its top level, read by `ast`, or
    for a registry (physics/assumptions/tierNN.py, whose own TIER is the registry's number) the tier its
    file name gives. None where a module declares none, a package's __init__ for one."""
    if path.name == "__init__.py":
        return None
    if path.parent.name == "assumptions" and path.parent.parent.name == "physics":
        found = NAME_TIER.match(path.stem)
        return (int(found.group(1)), found.group(2)) if found else None
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "TIER" for t in node.targets):
            value = ast.literal_eval(node.value)
            if isinstance(value, tuple) and len(value) == 2 and isinstance(value[0], int) and isinstance(value[1], str):
                return value
    return None


def tier_of(name):
    """The tier of a dotted module under mathematics/ or physics/, None for any other module (or a
    package, or a name that is not a module)."""
    if top(name) not in ENGINES:
        return None
    path = ROOT.joinpath(*name.split(".")).with_suffix(".py")
    return declared_tier(path) if path.exists() else None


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


def engine_files():
    return [path for package in ENGINES for path in python_files(package)]


def highest_engine_tier():
    return max(t for t in (declared_tier(p) for p in engine_files()) if t is not None)


def test_the_tiers_are_one_ordered_list():
    """physics/tiers.py is the one place the order lives: 11a before 11b before 12 before 13a before 13b."""
    sys.path.insert(0, str(ROOT))
    from physics import tiers

    labels = [label for label, _ in tiers.TIERS]
    assert labels == sorted(labels, key=tiers.tier_order) and len(set(labels)) == len(labels)
    assert labels.index("11a") < labels.index("11b") < labels.index("11d") < labels.index("12")
    assert labels.index("13a") < labels.index("13b") < labels.index("14a")
    assert tiers.tier_order("11a") < tiers.tier_order("11b") < tiers.tier_order("12")
    assert tier_of("simulation.scene") is None


def test_every_engine_module_declares_its_tier():
    """T1: TIER = (number, "letter") in every module of mathematics/ and physics/, in physics.tiers."""
    sys.path.insert(0, str(ROOT))
    from physics import tiers

    known = {tiers.tier_order(label) for label, _ in tiers.TIERS}
    for path in engine_files():
        if path.name == "__init__.py":
            continue
        tier = declared_tier(path)
        assert tier is not None, f"{path.relative_to(ROOT)} declares no TIER = (number, letter)"
        assert tier in known, f"{path.relative_to(ROOT)} declares {tier}, a tier physics/tiers.py does not list"


def test_no_module_imports_a_later_tier():
    """T1: a module never imports a module with a greater TIER, in either engine."""
    for path in engine_files():
        own = declared_tier(path)
        if own is None:
            continue
        later = sorted(name for name in imports_of(path) if (tier_of(name) or (-1, "")) > own)
        assert not later, f"{path.relative_to(ROOT)} is tier {own} and imports a later tier: {later}"


def test_the_mathematics_runs_on_the_math_module_alone():
    """P1: mathematics/ imports math and itself, so that nothing below it is a physics word's.
    One exemption: mathematics/core/enforcement.py imports stdlib contextvars for isolated
    per-context enforcement regime stacks (A0.49)."""
    for path in python_files("mathematics"):
        allowed = {"mathematics", "math"}
        if path.relative_to(ROOT).as_posix() == "mathematics/core/enforcement.py":
            allowed = allowed | {"contextvars"}
        outside = sorted(name for name in imports_of(path) if top(name) not in allowed)
        assert not outside, f"{path.relative_to(ROOT)} imports {outside}"


def test_the_physics_runs_on_the_mathematics_and_the_math_module():
    """P2: physics/ imports math, mathematics and itself."""
    for path in python_files("physics"):
        outside = sorted(name for name in imports_of(path) if top(name) not in {"mathematics", "physics", "math"})
        assert not outside, f"{path.relative_to(ROOT)} imports {outside}"


def test_the_engines_never_import_the_simulation_or_an_interface():
    """P6: nothing in mathematics/ or physics/ imports simulation, viz or tools."""
    for path in engine_files():
        upward = sorted(name for name in imports_of(path) if top(name) in {"simulation", "viz", "tools"})
        assert not upward, f"{path.relative_to(ROOT)} imports {upward}"


def test_the_simulation_runs_on_the_standard_library_and_the_engines():
    """P3."""
    for path in python_files("simulation"):
        outside = sorted(
            name
            for name in imports_of(path)
            if top(name) not in sys.stdlib_module_names
            and top(name) not in {"mathematics", "physics", "simulation"}
        )
        assert not outside, f"{path.relative_to(ROOT)} imports {outside}"


def test_the_simulation_never_imports_the_sandbox():
    for path in python_files("simulation"):
        upward = sorted(name for name in imports_of(path) if top(name) == "viz")
        assert not upward, f"{path.relative_to(ROOT)} imports {upward}"


def test_the_sandbox_takes_every_number_from_the_simulation():
    """P4: viz/ reaches into neither engine."""
    for path in python_files("viz"):
        engine = sorted(name for name in imports_of(path) if top(name) in ENGINES)
        assert not engine, f"{path.relative_to(ROOT)} reaches into the engines: {engine}"
        assert "particle" not in set(names_in(path)), (
            f"{path.relative_to(ROOT)} reads a scene object's engine particle; "
            "the sandbox reads the simulation's readings"
        )


def test_nothing_imports_numpy_or_scipy():
    """P5."""
    for package in (*ENGINES, "simulation", "viz", "figures", "tests"):
        for path in python_files(package):
            banned = sorted(name for name in imports_of(path) if top(name) in {"numpy", "scipy"})
            assert not banned, f"{path.relative_to(ROOT)} imports {banned}"


def test_core_packages_are_pure_python_without_ctypes_or_c_sources():
    """Core packages stay 100% pure Python stdlib: no ctypes bindings and no .c/.h solver sources."""
    for package in (*ENGINES, "simulation", "physics_engine"):
        for path in python_files(package):
            banned = sorted(name for name in imports_of(path) if top(name) == "ctypes")
            assert not banned, f"{path.relative_to(ROOT)} imports ctypes: {banned}"
        c_files = sorted(
            p.relative_to(ROOT).as_posix()
            for p in (ROOT / package).rglob("*")
            if p.suffix in {".c", ".h"}
        )
        assert not c_files, f"{package}/ still holds C source files: {c_files}"


def test_the_figures_draw_from_the_simulation_and_the_standard_library_alone():
    for path in python_files("figures"):
        outside = sorted(
            name
            for name in imports_of(path)
            if top(name) not in sys.stdlib_module_names and top(name) not in {"figures", "simulation"}
        )
        assert not outside, f"{path.relative_to(ROOT)} imports {outside}"


def test_the_figures_never_reach_into_the_engines_or_the_sandbox():
    for path in python_files("figures"):
        upward = sorted(name for name in imports_of(path) if top(name) in {*ENGINES, "viz"})
        assert not upward, f"{path.relative_to(ROOT)} imports {upward}"


def test_no_module_names_a_concept_from_a_later_tier():
    """T2."""
    for path in engine_files():
        own = declared_tier(path)
        if own is not None:
            assert not leaks(path, own), f"{path.relative_to(ROOT)} (tier {own}) names {leaks(path, own)}"


def test_the_simulation_names_no_concept_beyond_the_engine_it_runs():
    """T3."""
    allowed = highest_engine_tier()
    for path in python_files("simulation"):
        assert not leaks(
            path, allowed
        ), f"{path.relative_to(ROOT)} (engine up to tier {allowed}) names {leaks(path, allowed)}"


def test_no_module_imports_a_thread_or_process_library():
    """A0.49: the engine runs on one thread, so the enforcement regime (a module list) is read
    by the thread that pushed it. Nothing in mathematics/, physics/ or simulation/ starts another."""
    banned = {"threading", "concurrent", "asyncio", "multiprocessing"}
    # offline precomputation: no Scene runs there, so no regime is set, and each worker process
    # computes in our universe; a film's lattice, read in workers only for a scene that bends
    # nothing outside a lifting block (A0.49)
    offline = {"simulation/spacetime/neptune.py", "simulation/observables/film_readings.py"}
    for package in (*ENGINES, "simulation"):
        for path in python_files(package):
            if str(path.relative_to(ROOT)) in offline:
                continue
            found = sorted(name for name in imports_of(path) if top(name) in banned)
            assert not found, f"{path.relative_to(ROOT)} imports {found}"


def test_a_preset_of_a_tier_cut_over_has_no_python_build_function():
    """Language.md 13, item 3 (language_spec.md M14): a tier whose cutover has landed is in CUT_OVER
    (simulation/presets/__init__.py), and each of its presets is built from its program,
    worlds/tierT/KEY.scene, through Preset.from_program; none is made by a build function of Python."""
    sys.path.insert(0, str(ROOT))
    from simulation import presets

    assert presets.CUT_OVER, "no tier is cut over"
    for tier in presets.CUT_OVER:
        in_tier = [p for p in presets.ALL if str(p.tier) == tier]
        assert in_tier, f"Tier {tier} is cut over and holds no preset"
        for preset in in_tier:
            # the program stands in the folder of the tier it was written for (note 168: a program states the tier its
            # rows need, so a preset of Tier 5 may be written in the folder of Tier 2 or 4), a tier that is cut over
            homes = [ROOT / "worlds" / f"tier{t}" / f"{preset.key}.scene" for t in presets.CUT_OVER]
            assert preset.program in homes, f"{preset.key} (Tier {tier}, cut over) is built by a Python function"
            assert preset.program.exists(), f"{preset.key}: no program {preset.program.relative_to(ROOT)}"


def test_solvers_do_not_import_api_or_subprocess():
    """Modules under `simulation/solvers/` stay below `simulation.api` and run zero subprocesses."""
    for path in python_files("simulation/solvers"):
        found = sorted(
            name
            for name in imports_of(path)
            if name == "subprocess" or name.startswith("subprocess.") or name == "simulation.api" or name.startswith("simulation.api.")
        )
        assert not found, f"{path.relative_to(ROOT)} imports forbidden {found}"
