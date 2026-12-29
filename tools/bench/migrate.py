"""The migration of programs to the core language, and of a tier's presets to their programs.

    python tools/bench/migrate.py --core [PATH ...] [--check]   rewrite programs to the core spelling (specification, annex A)
    python tools/bench/migrate.py --tier T [--keys K ...] [--out DIR] [--check]

--core rewrites each program (.scene), each example of the construct table (.toml) and each program block of a
Markdown page (.md) to the words of the language: the keys of tables/spelling.toml become their words, a term row takes
its `=` (rule 6.3.1), and a definition line takes `word =` (rule 6.4.2). With no PATH it rewrites the repository's
programs, examples and language pages. --check writes nothing and lists the files that would change. The program's
form is unchanged: the old and the new text lower to the same Scene calls.

The preset migration (language_spec.md M2 to M5, sprint B38):

For each preset of tier T the build runs on the recording proxy (tools/figures_cli/scene_recorder.py), and each recorded call is
turned into its construct by the construct table (simulation/language/tables/constructs/*.toml). The table's rows hold
the calls: a template's method, args and conditions are read from the rows, so the inverse map is never written here.
A call that no row makes is written as `# not yet: <call>`, and a program holding one counts as waiting (M5). The
program is printed by the new printer (simulation/language/frontend/printer.py) in its canonical form; its values are written
in their exact form (K3, K4): `V UNIT (LOW to HIGH)`, or `V UNIT +- H` for a symmetric range that crosses zero.

The header holds the language line, the title, `axes` and `step` as the Scene stands at the end of the build (the
writer's header), and `tier`. The migration writes no stop (D31) and no annotation (M11). The keys HAND_WRITTEN keep
their hand-written programs (M1), and are listed as skipped.

--check compares each program with the file of its key in the destination (the corpus folder by default), prints the
first differing line of each, and exits 1 on any difference or missing file. It writes nothing.

The record printed at the end, per tier: the states of M5 with their counts, the missing calls of the waiting programs
counted by method, and the refusals by code. Standard library and the simulation's own modules only (tools/ reads
simulation/); the recording proxy and the parity run's default-state test are imported from tools/.
"""

from __future__ import annotations

import argparse
import difflib
import functools
import importlib
import inspect
import json
import math
import os
import re
import sys
from collections import Counter
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from simulation import presets  # noqa: E402
from simulation.scene import Scene  # noqa: E402
from simulation.language.frontend import numbers, parser, printer, spelling, tables  # noqa: E402
from simulation.language import pipeline
from tools.language.language_parity import _bind, _freeze, _leaves_fresh_state, _norm  # noqa: E402
from tools.figures_cli.scene_recorder import Recorder  # noqa: E402
from simulation.scene import SaturatingRepose  # noqa: E402  (tools/ reads simulation/)
from simulation.mechanics.surfaces import Coefficient  # noqa: E402
from simulation.scene import DIMENSIONLESS, METRE, Quantity  # noqa: E402  (decision A10.4: a place in metres)

CORPUS = ROOT / "tests" / "language" / "corpus"
HAND_WRITTEN = ("LAUNCH_45", "PROJECTILE_IN_COMPONENTS", "BALL_DROP")  # M1: the programs written by hand keep their text
HEADER_CALLS = ("set_axes", "set_step_size")  # the header writes axes and step from the Scene's state
STATES = ("migrated", "no stop", "waiting", "by hand", "refused", "not written", "skipped")
NAME = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")
OWNER_KEY = "__owner__"  # in a property row's own slots: the id of the body the property is set on
PROPS_KEY = "__properties__"  # in a body's own slots: the property rows set on it, as (row, own) in the calls' order
FORM_KEY = "__form__"  # in a row's own slots: the kind of the form its template names (`if = { form = ... }`, K11)
BARE = {"objects": {}, "ids": {}}  # _norm's context with no references
PLACES = {}  # object id -> the place it was made at, for the anchors of the joints (decision A8.5); set by _program
MEMBERS = {}  # object id -> (chain's name, number from 1), for a strike (decision A11.15); set by _program
HOLE = re.compile(r"<([a-z_]+)>")
OPTIONAL = re.compile(r"\[([^\[\]]*)\]")
CONSTRUCTS = tables.load_constructs()
INDEX = None  # built on first use: method -> [(row, template)] over every row of the construct table


class Unwritten(Exception):
    """A preset's program the migration cannot write without a person: a rule of M3 lists it (state `by hand`)."""


def _index():
    """The construct table's templates by method, read from the rows of the table."""
    global INDEX
    if INDEX is None:
        index = {}
        for row in CONSTRUCTS.rows:
            for template in row.calls:
                index.setdefault(template["method"], []).append((row, template))
        INDEX = index
    return INDEX


def _word(value):
    """A slot's value as the word a template's condition names (`if`, `not_if`): a count or a switch as text."""
    if value is None:
        return None
    if isinstance(value, bool):
        return "on" if value else "off"
    if isinstance(value, int):
        return str(value)
    return value if isinstance(value, str) else None


def _holds(template, slots):
    """The template's conditions (W1: when, unless, if, not_if, unless_any) on the slots' values."""
    if "when" in template and slots.get(template["when"]) is None:
        return False
    if "unless" in template and slots.get(template["unless"]) is not None:
        return False
    # the key `form` is the kind of the row's form (K11, the joint's distance and hinge): the call's method decides it
    if any(_word(slots.get(slot)) != value for slot, value in template.get("if", {}).items() if slot != "form"):
        return False
    if any(_word(slots.get(slot)) == value for slot, value in template.get("not_if", {}).items() if slot != "form"):
        return False
    return not any(slots.get(slot) is not None for slot in template.get("unless_any", ()))


def _anchors(template, full, own):
    """The anchors of a template (K11, `first at first_offset`): the body's slot takes the call's body, and the offset
    slot the anchor's place less the body's place as it was made (decision A8.5). An anchor at the body's own place
    writes no offset, so the run's anchor is the body's place bit for bit."""
    for param, src in template.get("args", {}).items():
        if " at " not in src:
            continue
        body, _, offset = (part.strip() for part in src.partition(" at "))
        place = full.get(param)
        body_id = own.get(body)
        made = PLACES.get(body_id)
        if place is None or made is None:
            continue
        same = _norm(place, None, BARE) == _norm(made, None, BARE)  # bit for bit, value and ends
        own[offset] = None if same else place - made


def _match(method, full, explicit=None):
    """The construct a call makes: (row, template, own) where own holds the slots the template names, or None.

    A slot's value for a condition is the call's argument of the parameter that any template of the row maps to it
    (the `end` of the accelerate row is the call's `until`, named by its second template only)."""
    special = _special(method, full)
    if special is not None:
        return special
    candidates = _index().get(method, ())
    owners = []
    for row, _ in candidates:
        if not any(row is seen for seen in owners):
            owners.append(row)
    for row in owners:
        templates = [template for owner, template in candidates if owner is row]
        param_of = {}
        for template in templates:
            for param, src in template.get("args", {}).items():
                if src in row.slots:
                    param_of.setdefault(src, param)
        slots = {src: full.get(param) for src, param in param_of.items()}
        for template in templates:
            built = _built_properties(row, template, full)
            if built is None:
                continue
            # an argument the call gives and the template names nowhere would be lost in the program: no match
            named = set(template.get("args", {})) | {template.get("build_param")}
            defaults = {name: item.default for name, item in inspect.signature(getattr(Scene, method)).parameters.items()}
            if any(param not in named and not _is_default(explicit[param], defaults.get(param)) for param in (explicit or ())):
                continue
            if _holds(_without_built(template), slots):
                own = {src: full.get(param) for param, src in template.get("args", {}).items() if src in row.slots}
                if built:
                    own[PROPS_KEY] = built
                for param, src in template.get("args", {}).items():
                    if src == "owner":  # a property row: the call's object is the owning body, set aside under a key no slot has
                        own[OWNER_KEY] = full.get(param)
                _anchors(template, full, own)
                if "form" in template.get("if", {}):  # the form of the row's kind (K11): a hinge is written as a hinge
                    own[FORM_KEY] = template["if"]["form"]
                return row, template, own
    return None


def _row(word):
    return next(r for r in CONSTRUCTS.rows if r.word == word)


def _tilt_of(orientation):
    """A quaternion about one of the scene's axes as the body_in_space slots `tilt_axis` and `tilt` (A6.17): the axis whose
    component of the vector part is the largest, the angle twice the angle of the vector part and the scalar part."""
    from mathematics.core.quantity import Quantity

    parts = list(orientation.u.components)
    place = max(range(3), key=lambda k: abs(parts[k].value))
    return f"{'xyz'[place]}_axis", Quantity(2.0 * math.atan2(parts[place].value, orientation.s.value))


def _special(method, full):
    """The two calls whose arguments are objects the table's `builds` make (and `_match` cannot read back): a body in
    space (its ellipsoid, orientation and orbiters), and a restitution law (a SpeedLaw). Returns (row, template, own)."""
    if method == "add_body_in_space":
        row = _row("body_in_space")
        own = {key: full.get(key) for key in ("name", "mass", "omega", "sub_step", "watch")}
        if full.get("moments") is not None:
            own["moments"] = tuple(full["moments"])
        if full.get("shape") is not None:
            own["semi_axes"] = tuple(full["shape"].semi_axes)
        if full.get("orientation") is not None:
            own["tilt_axis"], own["tilt"] = _tilt_of(full["orientation"])
        for prefix, orbiter in zip(("first", "second"), full.get("orbiters") or ()):
            own.update({f"{prefix}_name": orbiter.name, f"{prefix}_gm": orbiter.gm,
                        f"{prefix}_radius": orbiter.radius, f"{prefix}_rate": orbiter.rate})
        return row, row.calls[0], own
    if method == "set_friction":  # decision A8.5: a dataset's figure enters as the quantity the Scene's table takes
        row, repose = _row("friction"), full.get("repose")
        own = {"first": full["first"], "second": full["second"],
               "static": Coefficient(full["static"]).value, "kinetic": Coefficient(full["kinetic"]).value}
        if repose is None:
            return row, row.calls[0], own
        if not isinstance(repose, SaturatingRepose):
            raise Unwritten("friction: Dieterich's law of repose has no slots yet (A8.24)")
        own.update(repose_from=repose.mu0, repose_to=repose.mu_inf, repose_time=repose.tau)
        return row, row.calls[1], own
    if method == "add_field_grid":  # decisions A10.4, A11.6: the cells, the polarization and the origin
        row = _row("field_grid")
        own = {"name": full["name"], "cells": tuple(int(n) for n in full["cells"]), "cell": full["cell"],
               "courant": float(full.get("courant", 0.5)), "boundary": full.get("boundary") or "periodic"}
        if full.get("polarization") not in (None, "in plane"):
            own["polarization"] = full["polarization"]
        if full.get("origin") is not None:
            origin = tuple(_metres(x) for x in full["origin"])
            own["origin"] = origin[0] if len(origin) == 1 else origin
        return row, row.calls[0], own
    if method in ("add_field_source", "add_probe"):  # decisions A10.4, A11.6: `at` is a tuple of floats or quantities
        place = tuple(_metres(x) for x in full["at"])
        row = _row("field_source" if method == "add_field_source" else "probe")
        own = {"name": full["name"], "grid": full["grid"], "place": place[0] if len(place) == 1 else place}
        if method == "add_field_source":
            amplitude = full["amplitude"]
            slot = {1: "amplitude", 2: "current", 3: "moment"}[len(place)]  # A/m on a line, A on a plane, A m in space
            own.update(kind=full["kind"], component=int(full["component"]), **{slot: amplitude},
                       angular_frequency=full.get("angular_frequency"), width=full.get("width"),
                       delay=full.get("delay"))
            if full.get("phase"):
                own["phase"] = float(full["phase"])
            template = next(t for t in row.calls if t.get("when") == slot) if slot != "amplitude" else row.calls[0]
            return row, template, own
        return row, row.calls[0], own
    if method == "paint_field":  # decision A11.6: a painted field, initial data of the field's action
        row = _row("paint_field")
        own = {"grid": full["name"], "field": full["field"], "component": int(full["component"]),
               "centre": tuple(_metres(x) for x in full["centre"]), "width": _metres(full["width"]),
               "amplitude": full["amplitude"], "swirl": bool(full.get("swirl", False))}
        if len(own["centre"]) == 1:
            own["centre"] = own["centre"][0]
        return row, row.calls[0], own
    if method in _BY_INDEX:  # decision A11.9: a medium by its word or by its index (a figure)
        row = _row(_BY_INDEX[method][0])
        by_index = not isinstance(full.get(_BY_INDEX[method][1]), str) and full.get(_BY_INDEX[method][1]) is not None
        template = next(t for t in row.calls if ("when" in t) == by_index)
        own = {src: full.get(param) for param, src in template["args"].items() if src in row.slots}
        return row, template, own
    if method == "add_driven_charge" and not isinstance(full.get("path"), str):  # decision A11.4: a retarded path
        return _driven_charge(full)
    if method == "set_velocity" and full.get("object_id") in MEMBERS:  # decision A11.15: a strike on a chain's mass
        row = _row("strike")
        chain, number = MEMBERS[full["object_id"]]
        return row, row.calls[0], {"chain": chain, "number": number, "velocity": full["v"]}
    if method == "add_field":  # decision A11.19: a dye grid whose start is a point release
        return _dye_grid(full)
    if method == "add_van_der_waals" and full.get("critical") is not None:  # decision A11.14: T_c and P_c
        from simulation.language.checker.units import Dimension
        from simulation.scene import NEWTON
        row = _row("van_der_waals")
        own = {src: full.get(param) for param, src in row.calls[1]["args"].items()}
        temperature, pressure = full["critical"]
        own.update(critical_temperature=Quantity(float(temperature), Dimension(temperature=1)),
                   critical_pressure=Quantity(float(pressure), NEWTON / METRE**2))
        return row, row.calls[1], own
    if method == "set_restitution" and hasattr(full.get("e"), "coefficient"):
        row, law = _row("restitution"), full["e"]
        own = {slot: getattr(law, slot) for slot in ("coefficient", "exponent", "unit", "lowest", "highest")}
        return row, row.calls[2], own
    return None


_BY_INDEX = {"add_slab": ("slab", "medium_"), "add_coating": ("coating", "coating"), "add_charge": ("wake_charge", "medium_")}
_MOTIONS = {"Rest": "rest", "Uniform": "uniform", "Oscillating": "oscillating", "Starting": "starting",
            "Stopping": "stopping"}


def _driven_charge(full):
    """A driven charge whose path is one of the retarded paths (decision A11.4): the row's motion and its slots."""
    from simulation.scene import SECOND
    path = full["path"]
    motion = _MOTIONS.get(type(path).__name__)
    if motion is None:
        raise Unwritten(f"moving_charge: the path {type(path).__name__} has no motion of the row yet")

    def vec(parts, unit):
        parts = tuple(parts)
        if len(parts) == 3 and parts[2] == 0.0:
            parts = parts[:2]
        return tuple(Quantity(float(c), unit) for c in parts)

    row = _row("moving_charge")
    own = {"name": full["name"], "charge": full["charge"], "motion": motion}
    if motion == "oscillating":
        own.update(place=vec(path.centre, METRE), amplitude=vec(path.amplitude, METRE),
                   angular_frequency=Quantity(float(path.omega), DIMENSIONLESS / SECOND))
        if path.phase:
            own["phase"] = float(path.phase)
    else:
        own["place"] = vec(path.place, METRE)
    if motion in ("uniform", "starting", "stopping"):
        own["velocity"] = vec(path.v, METRE / SECOND)
    if motion in ("starting", "stopping"):
        own["duration"] = Quantity(float(path.duration), SECOND)
    if motion == "uniform" and path.t0:
        own["since"] = Quantity(float(path.t0), SECOND)
    return row, row.calls[0], own


def _dye_grid(full):
    """A dye grid (decision A11.19): the profile read back as a point release. The release's D t comes from the peak,
    c_max = 1 / sqrt(4 pi D t); D is the grid's |D|, and t the shortest decimal that gives the profile bit for bit."""
    from simulation.language.lowering import engine_values
    from simulation.scene import SECOND

    row = _row("dye_grid")
    profile, dx, diffusivity = full["profile"], full["dx"], full["diffusivity"]
    spread = Quantity(abs(diffusivity.value), diffusivity.dimension)
    top = max(range(len(profile)), key=lambda i: profile[i].value)
    other = top + 2 if top + 2 < len(profile) else top - 2  # two places from the peak: never its mirror image
    shift = 0.0 if full.get("centre") is None else full["centre"].value
    x1, x2 = (shift + (i - (len(profile) - 1) / 2.0) * dx.value for i in (top, other))
    # c = exp(-x^2 / v) / sqrt(pi v), v = 4 D t: two places give v = (x2^2 - x1^2) / ln(c1 / c2)
    variance = (x2 * x2 - x1 * x1) / math.log(profile[top].value / profile[other].value)
    guess = variance / (4.0 * spread.value)
    for places in range(1, 18):
        released = Quantity(float(f"{guess:.{places}g}"), SECOND)
        made = engine_values.point_release(len(profile), dx, spread, released, full.get("centre"))
        if all(a.value == b.value and a.dimension == b.dimension for a, b in zip(made, profile)):
            own = {"name": full["name"], "cells": len(profile), "cell": dx, "tick": full["dt"],
                   "diffusivity": diffusivity, "released": released, "release_diffusivity": spread,
                   "speed": full.get("speed"), "centre": full.get("centre"), "scheme": full.get("scheme")}
            return row, row.calls[0], own
    raise Unwritten("dye_grid: the profile is no point release of the grid's |D| (decision A11.19: by hand)")


def _metres(x):
    """A place's coordinate as a quantity of metres: the Scene takes plain floats as metres (A11.42)."""
    return x if hasattr(x, "dimension") else Quantity(float(x), METRE)


def _is_default(value, default):
    """A call's argument is the method's default (a word, a number, a switch or nothing, equal as such), so the call says nothing the program omits."""
    return value is default or (isinstance(value, (str, int, bool)) and type(value) is type(default) and value == default)


def _without_built(template):
    """A template with no `when` or `if` on the property its `build` makes: that test is the class of the built object
    (`_built_properties`)."""
    if "build" not in template:
        return template
    return {key: value for key, value in template.items() if key not in ("if", "when")}


def _built_properties(row, template, full):
    """The property rows a call's built argument and its owned slots write as lines of the body's block (S31, S32): the
    template's `build` class (physics.rotation.shapes.Disc), its `build_args` read off the object (`radius` as the shape's
    `disc_radius`), and the angle and omega, whose slots belong to property rows of the owner. None where the template
    builds a class the argument is not (a Ball is no Disc here); the empty list where the template builds nothing and no
    owned slot has a value."""
    properties = []
    if "build" in template:
        module, _, name = template["build"].rpartition(".")
        built = full.get(template["build_param"])
        if type(built) is not getattr(importlib.import_module(module), name):
            return None
        shape_row = next(r for r in CONSTRUCTS.rows if r.owner == row.word and set(template["build_args"].values()) & set(r.slots))
        properties.append((shape_row, {slot: getattr(built, attr) for attr, slot in template["build_args"].items()}))
    holders = (row.word, row.declares)  # a static body's block holds the properties of a body (`declares = "body"`)
    for param, src in template.get("args", {}).items():
        if src in row.slots or src == "owner" or full.get(param) is None or param == template.get("build_param"):
            continue
        owned = next((r for r in CONSTRUCTS.rows if r.owner in holders and src in r.slots), None)
        if owned is not None:
            properties.append((owned, {src: full[param]}))
        elif any(r.word == src and r.owner in holders for r in CONSTRUCTS.rows):  # a built argument given to a body with no `build`
            properties.append(_shape_of(full[param], row))
    return properties


def _shape_of(shape, row):
    """The shape property of a body whose call takes the shape object itself (`add_static_body`): the property row and its
    slots, found from the `build` templates of the body row (the shape's class, its `build_args` read off the object)."""
    body = next(r for r in CONSTRUCTS.rows if r.word == row.declares)
    for template in body.calls:
        if "build" not in template:
            continue
        module, _, name = template["build"].rpartition(".")
        if type(shape) is getattr(importlib.import_module(module), name):
            shape_row = next(r for r in CONSTRUCTS.rows if r.owner == body.word and set(template["build_args"].values()) & set(r.slots))
            return shape_row, {slot: getattr(shape, attr) for attr, slot in template["build_args"].items()}
    raise Unwritten(f"{row.word}: the shape {shape!r} has no property row")


def _angle_of(kind):
    """The angle exponent of a slot type's unit (`quantity rad/s`: 1; `vector rad/s^2`: 1; `quantity m`: 0), as the
    program writes the unit: the engine's quantity carries no angle, the language's carries k (S10)."""
    unit = kind.split(" ", 1)[1] if " " in kind else ""
    if unit == "angle":
        return 1
    top, _, bottom = unit.partition("/")
    exponent = 0
    for part, sign in ((top, 1), (bottom, -1)):
        for token in part.replace("(", " ").replace(")", " ").split():
            if token == "rad" or token.startswith("rad^"):
                exponent += sign * (int(token[4:]) if "^" in token else 1)
    return exponent


@functools.lru_cache(maxsize=None)
def _reserved():
    """The words a bare name may not be (S2): the keywords, the units and the functions of version 1."""
    loaded = tables.load()
    return frozenset(loaded.keywords) | frozenset(loaded.units) | frozenset(loaded.functions)


def _name(text):
    """A name as the program writes it (S2, M3.6): bare where it is an identifier no word of version 1 holds,
    quoted otherwise, as the body `A` is quoted (the ampere's symbol is a unit)."""
    plain = NAME.fullmatch(text) is not None and text not in _reserved()
    return text if plain else '"' + text.replace("\\", "\\\\").replace('"', '\\"') + '"'


def _radius(half):
    """The fewest places of the radius H of `V +- H` whose decimal reads to the half-width: a decimal literal reads
    as its nearest binary64 number with one ulp of widening above (the enclosure of parity cause B), so H = 0.01
    reads to 0.010000000000000002 (B40a's RANGE_IN_MOTION)."""
    for places in range(1, 18):
        text = f"{half:.{places}g}"
        nearest = float(text)
        if half in (nearest, math.nextafter(nearest, math.inf)):
            return text
    raise Unwritten(f"no decimal of at most 17 places reads to the radius {half!r} (B40a: by hand)")


def _quantity(q, angle=None):
    """A quantity with no cause as the program writes it (K3, K4): the number, its unit, its ends or `+- H`. `angle` is
    the angle exponent of the slot's type, where the slot is an angle's (`rad/s`): the engine's quantity carries none."""
    angle = getattr(q, "angle", 0) if not angle else angle
    unit = numbers.coherent_unit(q.dimension, angle=angle)
    suffix = " " + unit if unit else ""
    if q.lower < 0.0 < q.upper:
        half = q.upper - q.value
        if q.value - half != q.lower or q.value + half != q.upper:
            raise Unwritten(f"a range {q.lower!r} to {q.upper!r} crosses zero and is not symmetric (B40a: by hand)")
        return f"{q.value!r}{suffix} +- {_radius(half)}{suffix}"
    view = SimpleNamespace(value=q.value, lower=q.lower, upper=q.upper, dimension=q.dimension, angle=angle)
    return printer.value_text(view)


def _vector(v, angle=None):
    """A vector as its components, each with its own unit and ends, as the corpus writes them: `(0.0 m/s^2, 2.0 m/s^2)`."""
    return "(" + ", ".join(_quantity(c, angle) for c in getattr(v, "components", v)) + ")"


def _text(row, slot, value, names):
    """A slot's value as the program writes it, by the slot's type in the table."""
    spec = row.slots.get(slot, {})
    kind = str(spec.get("type", ""))
    if value is None and kind.startswith("word"):  # the Scene's None is the word whose engine name is "none" (collisions)
        for word, info in spec.get("words", {}).items():
            if info.get("engine") == "none":
                return word
    if value is None:
        raise Unwritten(f"{row.word}: the slot {slot} has no value")
    if kind.startswith("ref"):
        if value not in names:
            raise Unwritten(f"{row.word}: the object {value!r} is made by no recorded call")
        return _name(names[value])
    if kind.startswith("text") or kind == "name" or kind.startswith("name "):
        return _name(value)
    if kind.startswith("word"):
        if not isinstance(value, str):  # a figure where the slot takes a word (an index for a medium): by hand
            raise Unwritten(f"{row.word}: the slot {slot} takes a word, and the call gives {type(value).__name__}")
        for word, info in spec.get("words", {}).items():
            if value == word or value == info.get("engine"):
                return word
        return str(value)
    if isinstance(value, bool):
        return "on" if value else "off"
    if kind == "number" and isinstance(value, float):  # a plain number (K13; A8.24's repose law)
        return repr(value)
    if isinstance(value, int):
        return str(value)
    if isinstance(value, str):
        return value
    if row.word == "thrust_turning":  # the Scene takes the angle and its rate as bare numbers; the language writes radians
        text = _quantity(value)
        return text + " rad" if slot == "angle" else text.replace(" 1/s", " rad/s")
    angle = _angle_of(kind)
    if kind == "counts":  # decision A11.6: whole numbers, one each side of `and`
        return " and ".join(str(int(n)) for n in value)
    if kind.startswith("floats "):  # decision A11.14: plain numbers in SI units, each with the unit of its member
        units = [u.strip() for u in kind[len("floats "):].split(",")]
        return " and ".join("(" + ", ".join(repr(float(x)) + ("" if u == "1" else " " + u) for x, u in zip(row, units))
                            + ")" for row in value)
    if kind.startswith("tuples "):  # K23: a list of tuples, `(1.0 s, 20.0 m/s) and (2.0 s, 0 m/s)` (decision A11.12)
        return " and ".join("(" + ", ".join(_quantity(x) for x in row) + ")" for row in value)
    if kind.startswith("pair "):  # K17: two quantities, one each side of `and` (decision A11.8: a tube's extent)
        return " and ".join(_quantity(q, angle) for q in value)
    if kind.startswith(("list ", "components ")):  # decisions A11.1, A11.12: a list of quantities, one each side of `and`
        return " and ".join(_quantity(q, angle) for q in getattr(value, "components", value))
    if hasattr(value, "components") or isinstance(value, tuple):  # a tuple of quantities is a vector's components
        text = _vector(value, angle)
    else:
        text = _quantity(value, angle)
    if kind == "quantity N m":  # the torque's unit: the coherent unit of its dimension is the joule
        text = re.sub(r"\bJ\b", "N m", text)
    return text


def _chosen(row, own):
    """The form of the row the call's values fill: the first whose holes outside an optional part all hold a value
    (a spring between two bodies, or between a body and an anchor)."""
    holes_anywhere = {hole for text in row.forms for hole in HOLE.findall(text)}
    kind = own.get(FORM_KEY)
    forms = [text for text in row.forms if kind is None or re.match(rf"\S+ <name> {kind}\b", text)] or row.forms
    for text in forms:
        required = OPTIONAL.sub("", text)
        holes = HOLE.findall(required)
        if holes == [] and any(own.get(hole) is not None for hole in holes_anywhere):
            continue  # a form with no hole is the word's (`restitution law`) only where no other form's value is given
        if all(own.get(hole) is not None for hole in holes):
            return text
    return forms[0]


def _form(row, own, names):
    """The row's form with its holes filled: an optional part `[ ... ]` stays when all its holes hold values."""
    text = _chosen(row, own)
    while (match := OPTIONAL.search(text)) is not None:
        inner = _fill(match.group(1), row, own, names)
        before, after = text[: match.start()].rstrip(), text[match.end():]
        text = before + (" " + inner.strip() if inner is not None else "") + after
    filled = _fill(text, row, own, names)
    if filled is None:
        raise Unwritten(f"{row.word}: a hole of {_chosen(row, own)!r} has no value")
    if row.owner is None and filled.split(" ", 1)[0] == row.word:  # the construct's word of the language (annex A)
        filled = spelling.word_of(row.word) + filled[len(row.word):]
    return filled


def _fill(segment, row, own, names):
    holes = HOLE.findall(segment)
    if any(own.get(hole) is None for hole in holes):
        return None
    return HOLE.sub(lambda found: _text(row, found.group(1), own[found.group(1)], names), segment)


def _short(value):
    """A call's argument on its `# not yet:` line: a quantity or a vector as the program would write it, else its repr."""
    try:
        if hasattr(value, "components"):
            return _vector(value)
        if hasattr(value, "dimension") and hasattr(value, "lower"):
            return _quantity(value)
    except Unwritten:
        pass
    text = repr(value)
    return text if len(text) <= 60 else text[:57] + "..."


def _body_lines(row, own, names, form_text):
    """The statement's lines: the form, then one property a line for each slot the form does not hold."""
    holes = set(HOLE.findall(_chosen(row, own)))
    lines = [form_text]
    for slot, value in own.items():
        if slot in holes or value is None or slot in (OWNER_KEY, PROPS_KEY, FORM_KEY):
            continue
        if value is False and not row.slots.get(slot, {}).get("required", True) \
                and row.slots.get(slot, {}).get("default") != "on":  # an optional switch left off is no line (A11.12: unless on by default)
            continue
        word = spelling.word_of(slot, row.word) + (" =" if spelling.defines(slot, row.word) else "")
        lines.append(f"  {word} {_text(row, slot, value, names)}")
    for property_row, property_own in own.get(PROPS_KEY, ()):  # the properties set on the body after it was made
        nested = _body_lines(property_row, property_own, names, _form(property_row, property_own, names))
        lines.extend("  " + line for line in nested)  # a stage's own quantities are lines of its block
    return lines


def _quoted(text):
    return '"' + str(text).replace("\\", "\\\\").replace('"', '\\"') + '"'


def _annotations(preset):
    """The header's annotations (section 2.7) from the preset's fields: its description, the body it follows, its
    view, and the reason it has no evidence (M11)."""
    out = []
    if getattr(preset, "description", None):
        out.append(f"  description {_quoted(preset.description)}")
    focus = getattr(preset, "focus", None)
    if isinstance(focus, str) and focus:
        out.append(f"  follow {_quoted(focus)}")  # quoted as the corpus writes it; one name either way (S2)
    view = getattr(preset, "view", None)
    if isinstance(view, str) and view:
        out.append(f"  view {view}")
    shows = getattr(preset, "shows", ())
    if shows:
        out.append("  show " + ", ".join(word.replace(" ", "_") for word in shows))
    if getattr(preset, "strobe", None) is not None:
        out.append(f"  strobe {_short_bend(preset.strobe)}")
    if getattr(preset, "stacked", False):
        out.append("  stacked")
    if getattr(preset, "saved", None) is not None:  # the key of the saved run in simulation.presets.saved_runs
        from simulation.presets.saved_runs import SAVED_RUNS

        key = next((name for name, run in SAVED_RUNS.items() if run is preset.saved), None)
        if key is not None:
            out.append(f"  saved {_quoted(key)}")
    if getattr(preset, "compare", ()):
        out.append("  steps " + ", ".join(_short_bend(step) for step in preset.compare))
    if getattr(preset, "no_evidence", None):
        out.append(f"  no_evidence {_quoted(preset.no_evidence)}")
    return out


def _short_bend(q):
    """A bend's quantity: its value and unit plainly (a bend's phrase takes no ends, version 1's grammar, B38)."""
    unit = numbers.coherent_unit(q.dimension, angle=getattr(q, "angle", 0))
    return f"{q.value!r}" + (" " + unit if unit else "")


class _Statements:
    """The watches and the stop, statements of the language and no rows of the construct table (section 2.3): a
    watch on a body's place, velocity or meeting with another, labelled w1, w2, ... in the order they are made, and
    a stop at a time or when a watch fires."""

    AXES = ("x", "y", "z")

    def __init__(self, axes, names):
        self.axes, self.names, self.labels = axes, names, {}

    def _component(self, axis):
        return self.AXES[0 if axis is None else axis]

    def _body(self, object_id):
        return _name(self.names.get(object_id, object_id))

    def _label(self, result):
        label = f"w{len(self.labels) + 1}"
        self.labels[id(result)] = label
        return label

    def line(self, method, full, result):
        if method == "watch_position":
            body, where = self._body(full["object_id"]), self._component(full.get("axis"))
            reading = f"{body}.{where}"
            return f"watch {self._label(result)}: {reading} reaches {_quantity(full['x'])}"
        if method == "watch_velocity":
            body, where = self._body(full["object_id"]), self._component(full.get("axis"))
            return f"watch {self._label(result)}: {body}.v.{where} reaches {_quantity(full['v'])}"
        if method == "watch_arrival":  # A9.22: the reading `displacement` (decision A10.1)
            body, where = self._body(full["object_id"]), self._component(full.get("axis"))
            return f"watch {self._label(result)}: {body}.displacement.{where} reaches {_quantity(full['displacement'])}"
        if method == "watch_proper_time":  # A13.20: when the body's own clock reads tau (decision A11.10)
            return f"watch {self._label(result)}: {self._body(full['object_id'])}.proper_time reaches {_quantity(full['tau'])}"
        if method == "watch_meeting":
            on = "" if full.get("axis") is None else f" on {self._component(full['axis'])}"
            first, second = self._body(full["first_id"]), self._body(full["second_id"])
            return f"watch {self._label(result)}: {first} meets {second}{on}"
        if method == "bend":  # A0.43: a bent assumption, its value as the bend's phrase writes it (S33)
            value = full["value"]
            if isinstance(value, bool):
                text = "on" if value else "off"
            elif isinstance(value, tuple) and len(value) == 2:  # a bent range (A7.6): `L to U`, each end plainly
                text = " to ".join(_short_bend(end) for end in value)
            elif hasattr(value, "dimension"):
                text = _short_bend(value)
            else:  # a choice of several words (A8.3's "friction that pushes") joins them by `_` (decision A8.5)
                text = str(value).replace(" ", "_")
            return f"bend {full['assumption_id']} {text}"
        if method == "carry_model_error":  # a truncated theory's error, its size, basis and source (item 72)
            return (f"model error {_quoted(full['label'])} {_quantity(full['size'])} by {_quoted(full['basis'])} "
                    f"from {_quoted(full['source'])}")
        if method == "stop_at_time":
            return f"stop at {_quantity(full['time'])}"
        if method == "stop_when" and id(full["watch"]) in self.labels:
            return f"stop when {self.labels[id(full['watch'])]}"
        return None


def _ends_earlier(row, template, own, entries):
    """A call that ends a force (`force=none`) is the `to` of the statement that began it: where an earlier statement
    of the row holds the same body and name with no end, the call's time becomes its end and the call writes no line
    (the row's third template, `end`). A force set at once has no start: the form takes a `to` without a `from`."""
    if "end" not in row.slots or "start" not in row.slots or own.get("value") is not None:
        return False
    when = own.get("start")
    if when is None:
        return False
    owners = [slot for slot in row.slots if slot in ("body", "first", "owner")]
    if not owners:  # a row with no body slot (a field's schedule) ends nothing of a body's
        return False
    owner = owners[0]
    for entry in reversed(entries):
        earlier = entry[1]
        if entry[0] is row and earlier.get(owner) == own.get(owner) and earlier.get("name") == own.get("name") \
                and earlier.get("end") is None:
            earlier["end"] = when
            return True
    return False


def _program(preset, scene, calls):
    """The program's text before the printer, and the list of the calls the table makes no row of."""
    names = {}
    kept = []
    PLACES.clear()
    MEMBERS.clear()
    for method, args, kwargs, result, _clock in calls:
        explicit, full = _bind(method, args, kwargs)
        if not _leaves_fresh_state(method, explicit):
            kept.append((method, explicit, full, result))
        if method in ("add_field_grid", "add_optical_table", "add_wave_bench", "carry_magnet", "add_ring",
                      "add_gas", "add_kac_ring", "add_spin_lattice", "add_chain",
                      "add_wave_function"):  # A10.4, A10.5, A11.8, A11.14, A11.21
            names[full["name"]] = full["name"]
        if method == "add_light_clock":  # decision A11.16: a light clock is named as a body by its first mirror
            names[scene.light_clocks()[full["name"]][0]] = full["name"]
        if method == "add_chain":  # decision A11.15: each mass of a chain by its chain and its number
            for number, member in enumerate(result, start=1):
                MEMBERS[member] = (full["name"], number)
        if getattr(result, "id", None) is not None and isinstance(getattr(result, "name", None), str):
            names[result.id] = result.name
            if full.get("x") is not None:  # the place the body was made at: a joint's anchor is read against it
                PLACES[result.id] = full["x"]
    title = preset.name.replace("\\", "\\\\").replace('"', '\\"')
    axes = scene.axes  # decision A10.5: a scene of an optical table or a bench alone has the table's axes
    lines = [f'scene "{title}"'] + _annotations(preset) + [
        f"axes {axes}", f"tier {preset.tier}", f"step {_quantity(scene.step_size)}"]
    missing, pending, body, entries = [], [], [], []
    statements = _Statements(scene.axes, names)
    for method, explicit, full, result in kept:
        if method in HEADER_CALLS:
            continue
        line = statements.line(method, full, result)
        if line is not None:
            if line.startswith("stop "):  # the Scene keeps the last stop made (a helper's stop is replaced by the preset's)
                body[:] = [item for item in body if not (isinstance(item, str) and item.startswith("stop "))]
            body.extend([line, ""])
            continue
        if method == "set_collisions" and full.get("kind") is None:  # the Scene's None is the word `none`; the call is an edit
            full = {**full, "kind": "none"}
        made = _match(method, full, explicit)
        if made is None:
            missing.append(method)
            shown = ", ".join(f"{key}={_short(names.get(value, value) if isinstance(value, str) else value)}"
                              for key, value in explicit.items())
            pending.append(f"# not yet: {method}({shown})")
            continue
        row, template, own = made
        if _ends_earlier(row, template, own, entries):
            continue
        if row.word == "planet" and own.get("planet") is None:  # set_oblateness: a line of the planet's block set earlier
            earlier = [entry for entry in entries if entry[0] is row]
            if earlier:
                earlier[-1][1].update({slot: value for slot, value in own.items() if value is not None})
                continue
        if row.owner is not None:  # a property of a body (set_charge, set_drag): a line of the body's block (I6)
            holder = names.get(own.pop(OWNER_KEY, None) or own.pop("name", None))  # a stage or a turning names its rocket by its `name` slot
            own.pop("name", None)
            owners = {r.owner: r for r in CONSTRUCTS.rows if r.word == row.word and r.owner is not None}
            owned = [e for e in entries if e[0].word in owners and e[1].get("name") == holder]
            if owned:  # the property row of the holder's own word (a static floor's surface, decision A8.5)
                row = owners[owned[-1][0].word]
            if not owned:
                missing.append(method)
                pending.append(f"# not yet: {method}({holder!r}: its owner is made by no recorded call)")
                continue
            owned[-1][1].setdefault(PROPS_KEY, []).append((row, own))
            continue
        entry = [row, own]
        entries.append(entry)
        body.append(entry)
    # the lines of calls no row makes stand after the header: a comment placed after a statement is moved by the
    # printer into the block before it, and a comment at the end of a program is not stable on a second print (B22)
    text = []
    for item in body:  # a construct is written once all its calls are known: a force's end joins its statement
        if isinstance(item, list):
            row, own = item
            text.extend(_body_lines(row, own, names, _form(row, own, names)))
            text.append("")
        else:
            text.append(item)
    return "\n".join(lines + pending + [""] + text) + "\n", missing


def _canonical(text, path):
    """The program in the canonical form of the printer, or the codes of its parse errors."""
    parsed = parser.parse_program(text, path=path)
    if parsed.errors or parsed.tree is None:
        return None, sorted({error.code for error in parsed.errors}) or ["E000"]
    try:
        return printer.write_program(parsed.tree, CONSTRUCTS), []
    except printer.PrinterError as failure:
        return None, [f"printer: {failure}"[:120]]


class _Changes(Recorder):
    """The recording proxy of tools/figures_cli/scene_recorder.py, keeping only the calls that change the Scene: a reading (a
    getter the build makes to read a value, `clock_register()`) changes nothing and writes no line."""

    def __getattr__(self, name):
        attribute = getattr(self.scene, name)
        if not callable(attribute) or name.startswith("_"):
            return attribute

        def call(*args, **kwargs):
            before = _freeze(vars(self.scene))
            result = attribute(*args, **kwargs)
            if _freeze(vars(self.scene)) != before:
                self.calls.append((name, args, kwargs, result, self.scene.time))
            return result

        return call


def migrate_preset(preset, target):
    """One preset's record: (state, text or None, detail, missing calls)."""
    scene = Scene()
    try:
        recorder = _Changes(scene)
        preset.build(recorder)
    except Exception as failure:  # noqa: BLE001 - the writer failed on the preset (M2): listed, no file
        return "not written", None, f"{type(failure).__name__}: {str(failure)[:100]}", []
    try:
        text, missing = _program(preset, scene, recorder.calls)
    except Unwritten as reason:
        return "by hand", None, str(reason)[:160], []
    except AttributeError as failure:  # a call's argument no slot type writes (a tuple, a law object): by hand
        return "by hand", None, f"no written form for an argument: {str(failure)[:120]}", []
    canonical, codes = _canonical(text, str(target))
    if canonical is None:
        return "refused", None, ", ".join(codes), []
    if missing:
        return "waiting", canonical, f"{len(missing)} calls with no row", missing
    checked = pipeline.check(canonical, file=str(target))
    needed = [int(m.group(1)) for error in checked.errors if error.code == "E502"
              for m in [re.search(r"needs Tier (\d+)", error.message)] if m]
    if needed and max(needed) > int(re.match(r"\d+", str(preset.tier)).group()):  # note 168: the program states the tier its rows need
        text = re.sub(r"^tier \S+$", f"tier {max(needed)}", text, count=1, flags=re.M)
        canonical, codes = _canonical(text, str(target))
        if canonical is None:
            return "refused", None, ", ".join(codes), []
        checked = pipeline.check(canonical, file=str(target))
    found = sorted({error.code for error in checked.errors})
    if found == ["E502"]:  # note 168: a program states the tier its rows need (the preset's tier follows the program)
        needed = {m.group(1) for error in checked.errors if (m := re.search(r"needs Tier (\w+)", error.message))}
        if len(needed) == 1:
            restated = re.sub(r"^tier \w+$", f"tier {needed.pop()}", canonical, count=1, flags=re.M)
            checked = pipeline.check(restated, file=str(target))
            found = sorted({error.code for error in checked.errors})
            canonical = restated if not found or found == ["E604"] else canonical
    if not found:
        return "migrated", canonical, "", []
    if found == ["E604"]:
        return "no stop", canonical, "E604 alone (D31)", []
    return "refused", canonical, ", ".join(found), []


def _select(tier, keys):
    chosen = [preset for preset in presets.ALL if str(preset.tier) == str(tier)]
    if keys:
        unknown = sorted(set(keys) - {preset.key for preset in chosen})
        if unknown:
            print(f"no preset of tier {tier} named {', '.join(unknown)}", file=sys.stderr)
        chosen = [preset for preset in chosen if preset.key in keys]
    return chosen


def run(tier, keys, folder, check):
    """Migrate (or check) the tier's presets into the folder; returns (records, differences)."""
    records, differences = [], []
    for preset in _select(tier, keys):
        target = folder / f"{preset.key}.scene"
        if preset.key in HAND_WRITTEN:
            records.append((preset.key, "skipped", "hand-written (M1)", None, []))
            continue
        state, text, detail, missing = migrate_preset(preset, target)
        records.append((preset.key, state, detail, text, missing))
        if text is None:
            continue
        if check:
            existing = target.read_text(encoding="utf-8") if target.exists() else None
            if existing != text:
                first = next(iter(difflib.unified_diff((existing or "").splitlines(), text.splitlines(),
                                                       lineterm="", n=0)), "(no file)")
                differences.append((preset.key, first))
        else:
            folder.mkdir(parents=True, exist_ok=True)
            target.write_text(text, encoding="utf-8")
    return records, differences


def _record(tier, records):
    counts = Counter(state for _, state, _, _, _ in records)
    lines = [f"tier {tier}: {len(records)} presets: " + ", ".join(f"{s} {counts.get(s, 0)}" for s in STATES)]
    missing = Counter(method for _, state, _, _, calls in records if state == "waiting" for method in calls)
    if missing:
        lines.append("  missing calls by method: " + ", ".join(f"{m} {n}" for m, n in missing.most_common()))
    codes = Counter(detail for _, state, detail, _, _ in records if state in ("refused", "no stop"))
    for detail, count in codes.most_common():
        lines.append(f"  refused {count}: {detail}")
    for key, state, detail, _, _ in records:
        if state in ("by hand", "not written", "refused"):
            lines.append(f"  {state}: {key}: {detail}")
    return "\n".join(lines)


# ---- the core spelling (specification, annex A) ---------------------------------------------------------------------

TERM_ROWS = ("potential", "lagrangian", "hamiltonian", "dissipation")
_LINE = re.compile(r"^( *)([A-Za-z_][A-Za-z0-9_]*)(.*)$")
_TERM = re.compile(r"^(\S+)( +)(?!= )(.*)$")


def to_core(text: str) -> str:
    """A program in the core spelling: row keys to words, `=` after a term's name, `word =` for a definition."""
    from simulation.language.frontend import spelling
    table = spelling.load()
    out, owner = [], None
    for line in text.split("\n"):
        m = _LINE.match(line)
        if m is None:
            out.append(line)
            continue
        indent, word, rest = m.groups()
        if not indent:
            owner = word
            if word in TERM_ROWS:
                t = _TERM.match(rest.lstrip())
                if t is not None:
                    rest = f" {t.group(1)} = {t.group(3)}"
            if word in table.row_words:
                word = table.row_words[word]
            out.append(f"{word}{rest}")
            if owner == "test_charge":  # design review D12: the one-way limit is a line of the body
                out.append("  sources off")
            continue
        if len(indent) == 2 and owner is not None and (owner, word) in table.slot_words:
            spelled, defines = table.slot_words[(owner, word)]
            word = f"{spelled} =" if defines else spelled
        out.append(f"{indent}{word}{rest}")
    return "\n".join(out)


_TRIPLE = "'" * 3


def _toml_examples(text: str) -> str:
    def basic(m):
        return m.group(1) + json.dumps(to_core(json.loads(m.group(2))), ensure_ascii=False)

    text = re.sub(r'^(example = )("(?:[^"\\]|\\.)*")$', basic, text, flags=re.M)
    pattern = re.compile("(example = " + _TRIPLE + ")(.*?)(" + _TRIPLE + ")", re.S)
    return pattern.sub(lambda m: m.group(1) + to_core(m.group(2)) + m.group(3), text)


def _markdown_blocks(text: str) -> str:
    """Each fenced block with no language or the language `scene` rewritten; the prose and other blocks kept."""
    out, block, fence = [], None, None
    for line in text.split("\n"):
        if line.startswith("```"):
            if block is None:
                fence, block = line, []
                out.append(line)
                continue
            out.append(to_core("\n".join(block)) if fence in ("```", "```scene") else "\n".join(block)) if block \
                else None
            if out and out[-1] is None:
                out.pop()
            out.append(line)
            block = None
            continue
        (out if block is None else block).append(line)
    if block is not None:
        out.extend(block)
    return "\n".join(out)


_FREE = {"x": "place", "v": "velocity", "a": "acceleration", "place_by": "place ="}  # the same word under each owner
_SCENEISH = re.compile(r"(^|\n)\s*(scene |part |body |particle |path |rocket |static |potential |lagrangian |"
                       r"hamiltonian |dissipation |charged_wire |wave_plane |plane_packet |plane_wall |"
                       r"wave_function |body_in_space |curve |test_charge |point_charge |moving_charge |wake_charge |"
                       r"speed_of_light |hbar |fine_structure_constant |  x |  v |  a |  place_by )")


def _core_fragment(text: str) -> str:
    """A program or a fragment of one, at any indent: its common indent kept, a line whose owner is outside the
    fragment read by the words that are the same under each owner."""
    lines = text.split("\n")
    widths = [len(l) - len(l.lstrip(" ")) for l in lines if l.strip()]
    base = min(widths) if len(widths) > 1 else 0  # a one-line piece of a concatenation keeps its indent
    body = "\n".join(l[base:] if l.strip() else l for l in lines)
    new = to_core(body)
    out = []
    for line in new.split("\n"):
        m = re.match(r"^(  )(x|v|a|place_by)( .*)$", line)
        if m and not text.lstrip().startswith(("watch", "ask")):
            line = f"{m.group(1)}{_FREE[m.group(2)]}{m.group(3)}"
        out.append(line)
    return "\n".join((" " * base + l) if l.strip() else l for l in out)


def _python_strings(text: str) -> str:
    """The scene programs in a Python file's string literals, each rewritten by _core_fragment."""
    import ast
    import io
    import tokenize
    try:
        tokens = list(tokenize.generate_tokens(io.StringIO(text).readline))
    except (tokenize.TokenError, IndentationError):
        return text
    lines = text.splitlines(keepends=True)
    starts = [0]
    for line in lines:
        starts.append(starts[-1] + len(line))
    edits = []
    for tok in tokens:
        if tok.type != tokenize.STRING:
            continue
        src = tok.string
        prefix = re.match(r"^[A-Za-z]*", src).group(0)
        if "f" in prefix.lower() or "b" in prefix.lower():
            continue
        try:
            value = ast.literal_eval(src)
        except (ValueError, SyntaxError):
            continue
        if not isinstance(value, str) or not _SCENEISH.search(value):
            continue
        new = _core_fragment(value)
        if new == value:
            continue
        body = src[len(prefix):]
        quote = body[:3] if body[:3] in ('"""', "'''") else body[0]
        inner = body[len(quote):-len(quote)]
        if "r" in prefix.lower() or (len(quote) == 3 and "\\" not in inner):
            if len(quote) == 3 or "\n" not in new:
                rebuilt = prefix + quote + new + quote
            else:
                continue
        else:
            encoded = new.replace("\\", "\\\\").replace("\n", "\\n").replace(quote, "\\" + quote)
            if len(quote) == 3:
                encoded = new.replace("\\", "\\\\")
            rebuilt = prefix + quote + encoded + quote
        try:
            if ast.literal_eval(rebuilt) != new:
                continue
        except (ValueError, SyntaxError):
            continue
        a = starts[tok.start[0] - 1] + tok.start[1]
        b = starts[tok.end[0] - 1] + tok.end[1]
        edits.append((a, b, rebuilt))
    for a, b, rebuilt in reversed(edits):
        text = text[:a] + rebuilt + text[b:]
    return text


def core_paths():
    found = []
    for pattern in ("worlds/**/*.scene", "tests/language/**/*.scene", "docs/**/*.scene",
                    "simulation/language/tables/constructs/*.toml", "docs/language/**/*.md", "tests/**/*.py"):
        found.extend(sorted(ROOT.glob(pattern)))
    return found


def migrate_core(paths, check=False) -> int:
    changed = 0
    for path in paths:
        path = Path(path)
        text = path.read_text()
        new = (_toml_examples(text) if path.suffix == ".toml" else _markdown_blocks(text) if path.suffix == ".md"
               else _python_strings(text) if path.suffix == ".py" else to_core(text))
        if new != text:
            changed += 1
            if check:
                print(f"would change: {path}")
            else:
                path.write_text(new)
    print(f"{'would change' if check else 'changed'}: {changed} of {len(paths)} files")
    return 1 if (check and changed) else 0


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if "--core" in argv:
        rest = [a for a in argv if a not in ("--core", "--check")]
        return migrate_core([Path(a) for a in rest] or core_paths(), check="--check" in argv)
    parser_ = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser_.add_argument("--tier", required=True, help="the tier whose presets migrate: 0, 1, 2, ... 11a")
    parser_.add_argument("--keys", nargs="*", help="only these presets")
    parser_.add_argument("--out", help="the folder of the programs (default tests/language/corpus/tierT)")
    parser_.add_argument("--check", action="store_true", help="compare with the files; exit 1 on a difference")
    args = parser_.parse_args(argv)
    folder = Path(args.out) if args.out else CORPUS / f"tier{args.tier}"
    records, differences = run(args.tier, set(args.keys) if args.keys else None, folder, args.check)
    print(_record(args.tier, records))
    if args.check:
        for key, first in differences:
            print(f"differs: {key}: {first}")
        print(f"check: {len(differences)} differences in {folder}")
        return 1 if differences else 0
    print(f"wrote {sum(1 for r in records if r[3] is not None)} programs to {folder}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
