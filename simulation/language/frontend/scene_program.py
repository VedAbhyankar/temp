"""A Scene's start state as a program (K3): the sandbox's Save as program...

`scene_program(scene, title)` builds the program of a Scene made by clicking, which has no record of calls: the
settings it holds, each body with its start (mass, radius, charge, x, v, a), the watches and the stop. Every value
is a value with no cause, so the printer writes it as K3 and K4 give it: the shortest decimal of its number, in the
coherent SI unit, with its ends. The text is read by the parser into a tree and the tree is printed by the printer
(printer.write_program), so the result is in the canonical form (K1 to K9) and reads back to the same tree.

A part of the Scene that the language has no construct for yet (gravitation, electrostatics, relativity, a charge,
a gm, a static body, a shape, a force, collisions) is written as a comment line `# not yet: ...`, the way the migration lists them, so
nothing is dropped without a trace. The sandbox's tree of edits with their causes (K9) is a later sprint of its own.
Standard library and the simulation's own modules only.
"""

from __future__ import annotations

import re
from types import SimpleNamespace

from simulation.language.frontend import parser, printer, tables

AXIS_LETTERS = "xyz"
NAME = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")


class SceneProgramError(ValueError):
    """The text built from a Scene does not parse or print: the Scene holds something the writer wrote wrongly."""


def _name(text):
    return text if NAME.fullmatch(text) else f'"{text}"'


def _value(quantity):
    """The value of a Quantity with no cause (K3), as the printer writes it."""
    return printer.value_text(SimpleNamespace(
        value=quantity.value, lower=quantity.lower, upper=quantity.upper, dimension=quantity.dimension, angle=0))


def _bare(quantity):
    """A quantity written bare, NUMBER UNIT, where the phrase takes no ends (a bend's value)."""
    from simulation.language.frontend import numbers

    unit = numbers.coherent_unit(quantity.dimension)
    return repr(quantity.value) + (" " + unit if unit else "")


def _vector(vector):
    return "(" + ", ".join(_value(component) for component in vector.components) + ")"


def _bend(value):
    if isinstance(value, bool):
        return "on" if value else "off"
    if isinstance(value, (str, int)):
        return str(value)
    if hasattr(value, "dimension"):
        return _bare(value)
    return None


def _shape_missing(obj):
    return obj.shape is not None or (obj.static and obj.particle.shape is not None)


def scene_program(scene, title="A scene of my own"):
    """The program of a Scene's start state, printed by the printer (K3)."""
    lines = []
    if scene.planet is not None:
        lines.append(f"planet {scene.planet}")
    integrator = scene.integrator.replace(" ", "_")
    if integrator != "explicit_euler":
        lines.append(f"integrator {integrator}")
    if scene.gravitation:
        lines.append("# not yet: gravitation on")
    if scene.charges() and not scene.electrostatics:
        lines.append("# not yet: electrostatics off")
    if scene.relativistic:
        lines.append("# not yet: relativity on")
    lines.append(f"step {_value(scene.step_size)}")
    for assumption, value in scene.bends().items():
        text = _bend(value)
        lines.append(f"bend {assumption} {text}" if text is not None else f"# not yet: bend {assumption} {value!r}")
    if scene.collision_kind is not None:
        lines.append(f"# not yet: collisions {scene.collision_kind}")
    for label, error in scene.model_errors().items():
        lines.append(f'model error "{label}" {_value(error.size)} by "{error.basis}" from "{error.source}"')
    lines.append("")
    names = {}
    for obj in scene.objects():
        names[obj.id] = obj.name
        x, v, a = obj.start
        if obj.static:
            lines.append(f"# not yet: static {_name(obj.name)} at {_vector(x)}")
            lines.append("")
            continue
        lines.append(f"body {_name(obj.name)}")
        if obj.gm is not None:
            lines.append(f"  # not yet: gm {_value(obj.gm)}")
        elif obj.mass is not None:
            lines.append(f"  mass {_value(obj.mass)}")
        if _shape_missing(obj):
            lines.append("  # not yet: shape")
        radius = scene.radius(obj.id)
        if radius is not None and obj.shape is None:
            lines.append(f"  radius {_value(radius)}")
        charge = scene.charge_of(obj.id)
        if charge is not None:
            lines.append(f"  # not yet: charge {_value(charge)}")
        lines.append(f"  place {_vector(x)}")
        lines.append(f"  velocity {_vector(v)}")
        if obj.mass is None and obj.gm is None:
            lines.append(f"  acceleration {_vector(a)}")
        lines.append("")
    for obj in scene.objects():
        for force_name in obj.start_forces:
            lines.append(f"# not yet: force {_name(force_name)} on {_name(obj.name)}")
    labels = {}
    for number, watch in enumerate(scene.watches(), 1):
        label, first = f"w{number}", _name(names.get(watch.object_ids[0], "?"))
        axis = AXIS_LETTERS[watch.axis or 0]
        if watch.kind == "position":
            clause = f"{first}.{axis} reaches {_value(watch.target)}"
        elif watch.kind == "velocity":
            clause = f"{first}.v.{axis} reaches {_value(watch.target)}"
        else:
            on = "" if watch.axis is None else f" on {axis}"
            clause = f"{first} meets {_name(names[watch.object_ids[1]])}{on}"
        labels[id(watch)] = label
        lines.append(f"watch {label}: {clause}")
    stop = scene.stop
    if hasattr(stop, "dimension"):
        lines.append(f"stop at {_value(stop)}")
    elif stop is not None and id(stop) in labels:
        lines.append(f"stop when {labels[id(stop)]}")
    head = [f'scene "{title}"', f"axes {scene.axes}", ""]
    text = "\n".join(head + lines) + "\n"
    parsed = parser.parse_program(text, path="scene.scene")
    if parsed.errors or parsed.tree is None:
        raise SceneProgramError(f"the scene's text does not parse: {parsed.errors[:1]}")
    try:
        return printer.write_program(parsed.tree, tables.load_constructs())
    except printer.PrinterError as failure:
        raise SceneProgramError(str(failure)) from failure
