"""The compiler: a program's text to a Scene, by the Scene's own public calls (language.md, 5.3 and 5.4).

It checks the tree in order (names, dimensions, axes, tiers, the features the program uses), fills the
settings the program leaves unsaid with the Scene's own defaults, and reports each default it used. It
then makes the calls a preset's build function makes, in the program's order, and computes no physics:
every value is a Quantity or a Vector built by the engine's own arithmetic, and every law is the Scene's.

The semantic pass and the lowering are one module for sprint 1; language.md 5.3 and 5.4 name them as two,
and the sprint that adds the asks and the parameter search splits them.
"""

from dataclasses import dataclass, field
import math
from decimal import Decimal, localcontext
from fractions import Fraction

from mathematics.enforcement import DimensionError
from mathematics.quantity import (
    DIMENSIONLESS,
    METRE,
    METRE_PER_SECOND,
    METRE_PER_SECOND_SQUARED,
    Quantity,
    decimal,
    sqrt,
)
from mathematics import angles
from mathematics.vector import Vector
from physics.rotation import shapes
from physics.kinematics import curvilinear, helix as helix_module, polygon as polygon_module
from simulation import scene as scene_module
from simulation import tiers as ladder
from simulation import uniform_field
from simulation.language import syntax as S
from simulation.language.parser import parse
from simulation.language.units import UNITS, degree_power, dimension_and_scale


def _degree_factor(power):
    """(pi/180) to the power: the radians in one degree, raised to the total power of degrees in a unit (A1.9)."""
    one_degree = angles.degrees(decimal("1", DIMENSIONLESS))
    if power >= 0:
        return one_degree ** power
    return decimal("1", DIMENSIONLESS) / (one_degree ** -power)


def _outward(low, high):
    """The binary64 ends of an exact interval [low, high], rounded outward: the largest binary64 at or below
    low and the smallest at or above high (A0.8). A binary64 end stays as it is, so an interval whose ends are
    binary64 numbers is returned unchanged (P3)."""
    lower = float(low)
    if Fraction(lower) > low:
        lower = math.nextafter(lower, -math.inf)
    upper = float(high)
    if Fraction(upper) < high:
        upper = math.nextafter(upper, math.inf)
    return lower, upper


def _exact_range(node, kind, radius_text, radius_unit):
    """The range of "x unit +- r unit" or "x unit (quoted)" as its written ends, computed exactly and rounded
    outward once; None where an angle is written (its conversion is not exact, and keeps its own path)."""
    if degree_power(node.unit) or (kind != "quoted" and degree_power(radius_unit or node.unit)):
        return None
    dimension, scale = dimension_and_scale(node.unit)
    value = Fraction(Decimal(_exact(node.text, scale)))
    if kind == "quoted":  # half a unit in the last place, as the number is written
        exponent = Decimal(node.text).as_tuple().exponent
        radius = Fraction(10) ** exponent / 2 * Fraction(scale)
    else:
        radius_dimension, radius_scale = dimension_and_scale(radius_unit or node.unit)
        if radius_dimension != dimension:
            return None  # the mismatch is refused by the arithmetic of the general path
        radius = Fraction(Decimal(_exact(radius_text, radius_scale)))
    lower, upper = _outward(value - radius, value + radius)
    return Quantity.from_ends(float(value), lower, upper, dimension)


def _in_unit(text, unit):
    """A number written in a unit (a tuple of parts, possibly empty), as a Quantity in SI. A degree is a
    conversion to radians, counted by degree_power; every other unit of the same unit keeps its dimension
    and its exact scale (V6, V7)."""
    dimension, scale = dimension_and_scale(unit)
    power = degree_power(unit)
    if power == 0:
        return decimal(_exact(text, scale), dimension)
    number = decimal(_exact(text, scale), DIMENSIONLESS)
    angle = angles.degrees(number) if power == 1 else number * _degree_factor(power)
    return angle if dimension == DIMENSIONLESS else angle * decimal("1", dimension)

# The tier each feature needs, and the assumption that makes it so, as the plan's examples cite them.
FEATURE_TIERS = {
    "vector": (1, "vectors in two axes (A1.14)"),
    "mass": (2, "a mass (A2.2)"),
    "force": (2, "forces (A2.12)"),
    "radius": (4, "a radius, for collisions (A4.8)"),
    "elastic": (4, "elastic collisions (A4.8)"),
    "shape": (6, "a shape, for rigid bodies (A6.1)"),
    "verlet": (5, "the velocity Verlet integrator (A5.7)"),
    "planet": (0, "the planet's pull, the ground every tier stands on (A5.27)"),
    "gravitation": (5, "gravitation (A5.1)"),
    "contact": (7, "contacts (A7.1)"),
    "restitution": (7, "restitution (A7.9)"),
    "charge": ("11a", "a charge (A11.1)"),
    "gm": (5, "a gravitational parameter, G M (A5.43)"),
    "relativity": ("13b", "Einstein's mechanics (A13.19)"),
    "electrostatics": ("11a", "the Coulomb push between charges (A11.3)"),
}
INTEGRATORS = {"explicit euler": 0, "symplectic euler": 5, "velocity verlet": 5}
COLLISIONS = {"elastic": "elastic", "stick": "stick", "contact": "contact"}
PROPERTY_DIMENSION = {"mass": "kg", "x": "m", "v": "m/s", "a": "m/s^2", "radius": "m", "angle": "rad",
                      "omega": "rad/s", "rate": "rad/s", "charge": "C", "gm": "m^3/s^2"}
NOT_BUILT_PROPERTIES = ("lifetime", "colour")
AXES = {"x": 0, "y": 1, "z": 2}


@dataclass
class Compiled:
    """What compile_program gives: the Scene, the tier and axes it stands on, the defaults the program
    left unsaid (each a line for the caller to print), the notes on what the run will read, and the
    program's asks and comparisons, kept for the run (sprint 2)."""

    scene: object
    tier: int
    axes: int
    defaults: list = field(default_factory=list)
    notes: list = field(default_factory=list)
    questions: list = field(default_factory=list)
    title: str = ""


def compile(text, path="<program>"):
    """The Scene a program describes; its defaults and notes are in compile_program's result."""
    return compile_program(text, path).scene


def value_of(text, path="<expression>"):
    """The value (a Quantity or a Vector) of one expression of the language, by the compiler's own arithmetic."""
    tree = parse(f"let value = {text}\n", path)
    return _Lowering(tree, path).value(tree.statements[0].value)


def required_tier(text, path="<program>"):
    """The tier the program's statements need, the greatest over them; a program's tier line is not read."""
    tree = parse(_without_tier(text), path)
    return _Checker(tree, path, declared=None).check_tiers()


def compile_program(text, path="<program>"):
    """Check the program and build its Scene. Raises LanguageError at the line that is refused."""
    tree = parse(text, path)
    _refuse_repeats(tree, path)
    return _Lowering(tree, path).run()


def _refuse_repeats(tree, path):
    """A statement that names something already given (a second scene, tier, setting, stop, watch label, let, bend
    of the same assumption, or model error label) is refused at its line, naming the first occurrence. Each such
    line would otherwise replace the first one without a word (F5). Forces and accelerations superpose, so they
    are not keys."""
    first = {}
    for stmt in tree.statements:
        if isinstance(stmt, S.Header):
            key, what = ("header",), "the scene's header"
        elif isinstance(stmt, S.Setting):
            key, what = ("setting", stmt.name), f"the {stmt.name} setting"
        elif isinstance(stmt, S.Stop):
            key, what = ("stop",), "the stop"
        elif isinstance(stmt, S.Watch):
            key, what = ("watch", stmt.label), f"the watch {stmt.label}"
        elif isinstance(stmt, S.Let):
            key, what = ("let", stmt.name), f"the name {stmt.name}"
        elif isinstance(stmt, S.Bend):
            key, what = ("bend", stmt.assumption), f"the bend of {stmt.assumption}"
        elif isinstance(stmt, S.ModelError):
            key, what = ("model error", stmt.label), f"the model error {stmt.label}"
        else:
            continue
        if key in first:
            raise _line_error(path, stmt, f"{what} is already given at line {first[key]}.",
                              f"Remove this line, or the one at line {first[key]}.")
        first[key] = stmt.line


def _without_tier(text):
    return "\n".join(line for line in text.split("\n") if not line.strip().startswith("tier "))


def _line_error(path, node, message, fix):
    return S.LanguageError(path, node.line, node.col, message, fix)


# --- the checks that need the whole program -------------------------------------------------------

class _Checker:
    """The tier and axes checks of a tree: which statements need which tier, and the axes its vectors use."""

    def __init__(self, tree, path, declared):
        self.tree, self.path, self.declared = tree, path, declared
        # A scene on a planet stands on its real pull at every tier (A5.27, the owner's directive "near the ground
        # use the planet's real pull"): the bodies it pulls carry the mass and the axes the pull acts through, and
        # these are the environment; the scene's concept is what its tier names. A preset's tier is the tier of its concept.
        self.on_planet = any(isinstance(stmt, S.Setting) and stmt.name == "planet" and stmt.value != "none"
                             for stmt in tree.statements)

    def vector_lengths(self):
        lengths = set()
        for stmt in self.tree.statements:
            values = []
            if isinstance(stmt, S.Body):
                values = [prop.value for prop in stmt.props if isinstance(prop.value, S.Vector)]
            elif isinstance(stmt, S.Force):
                values = [stmt.value]
            elif isinstance(stmt, S.Accelerate):
                values = [stmt.value]
            elif isinstance(stmt, S.Path):
                values = [prop.value for prop in stmt.props]
            elif isinstance(stmt, S.Let):
                values = [stmt.value]
            for value in values:
                if isinstance(value, S.Vector):
                    lengths.add(len(value.items))
        return lengths

    def requirements(self, stmt):
        """The (tier, feature, node) each statement needs."""
        if isinstance(stmt, S.Setting):
            name, value = stmt.name, stmt.value
            if name == "restitution":
                return [("restitution", stmt)]
            if name == "integrator" and value == "velocity verlet":
                return [("verlet", stmt)]
            if name == "collisions":
                return [("elastic" if value == "elastic" else "contact", stmt)]
            if name == "relativity" and value:
                return [("relativity", stmt)]
            if name == "electrostatics":
                return [("electrostatics", stmt)]
            if name == "planet" and value != "none":
                return [("planet", stmt)]
            if name == "gravitation" and value:
                return [("gravitation", stmt)]
            return []
        if isinstance(stmt, S.Body):
            found = []
            for prop in stmt.props:
                if prop.name == "mass" and not self.on_planet:
                    found.append(("mass", prop))
                if prop.name == "radius":
                    found.append(("radius", prop))
                if prop.name == "shape":
                    found.append(("shape", prop))
                if prop.name in ("charge", "gm"):
                    found.append((prop.name, prop))
                if isinstance(prop.value, S.Vector) and not self.on_planet:
                    found.append(("vector", prop))
            if stmt.kind == "static":
                found.append(("shape", stmt))
            return found
        if isinstance(stmt, S.Force):
            return [("force", stmt)]
        if isinstance(stmt, S.Path):
            return [("vector", stmt)]  # a path is a curve of two or three axes (A1.25)
        return []

    def check_tiers(self):
        """The tier label the statements need: the latest by position in the ladder (simulation/tiers.py)."""
        required = "0"
        for stmt in self.tree.statements:
            for feature, node in self.requirements(stmt):
                tier, _ = FEATURE_TIERS[feature]
                required = ladder.later_of(required, str(tier))
        return required

    def check_declared(self):
        """Each statement against the tier the program declares, refused at its line."""
        for stmt in self.tree.statements:
            for feature, node in self.requirements(stmt):
                tier, why = FEATURE_TIERS[feature]
                if self.declared is not None and ladder.position(str(tier)) > ladder.position(self.declared):
                    raise _line_error(
                        self.path, node,
                        f"this scene stands on Tier {self.declared}, and {why} needs Tier {tier}.",
                        f'Write "tier {tier}", or leave {why.split(" (")[0]} out.')


# --- lowering: the tree to the Scene's calls -----------------------------------------------------

class _Lowering:
    def __init__(self, tree, path):
        self.tree, self.path = tree, path
        self.defaults, self.notes, self.questions = [], [], []
        self.bodies = {}  # name -> SceneObject
        self.watches = {}  # label -> Watch
        self.env = {}  # let names -> value
        self.declared = None
        self.axes = 1

    def run(self):
        checker = _Checker(self.tree, self.path, declared=None)
        lengths = checker.vector_lengths()
        if len(lengths) > 1:
            raise S.LanguageError(self.path, 1, 1,
                                  f"the program mixes vectors of {sorted(lengths)} components.",
                                  "Give every vector the same number of components: two, or three.")
        self.axes = min(lengths) if lengths else 1  # a stated axes line, below, says the same or refuses
        stated_axes = [stmt for stmt in self.tree.statements if isinstance(stmt, S.Setting) and stmt.name == "axes"]
        if stated_axes:
            if lengths and stated_axes[0].value not in lengths:
                raise _line_error(self.path, stated_axes[0],
                                  f"the program says {stated_axes[0].value} axes, and its vectors have {sorted(lengths)}.",
                                  "Write the axes the vectors have, or write the vectors with the axes stated.")
            self.axes = stated_axes[0].value
        stated = [stmt for stmt in self.tree.statements if isinstance(stmt, S.Setting) and stmt.name == "tier"]
        if stated:
            self.declared = stated[0].value
            try:
                ladder.position(self.declared)
            except ValueError as failure:
                raise _line_error(self.path, stated[0], str(failure), "Write a tier label of the ladder, such as 11a.")
        checker.declared = self.declared
        checker.check_declared()
        required = checker.check_tiers()
        tier = self.declared if self.declared is not None else required
        if self.declared is None:
            self.defaults.append(f"tier: not stated; the greatest the statements need, {tier}")
        self.tier = tier
        self.scene = scene_module.Scene()
        for stmt in self.tree.statements:  # a bent assumption is set before the scene's other calls (A0.43)
            if isinstance(stmt, S.Bend):
                self.statement(stmt)
        if self.axes != 1:
            self.scene.set_axes(self.axes)
        self.defaults_for_settings()
        for stmt in self.tree.statements:
            if not isinstance(stmt, S.Bend):  # the bends were lowered first, above
                self.statement(stmt)
        return Compiled(self.scene, tier, self.axes, self.defaults, self.notes, self.questions,
                        getattr(self, "title", ""))

    def defaults_for_settings(self):
        stated = {stmt.name for stmt in self.tree.statements if isinstance(stmt, S.Setting)}
        if "axes" not in stated:
            self.defaults.append(f"axes: not stated; {self.axes}, from the vectors the program writes")
        if "step" not in stated:
            self.defaults.append(f"step: not stated; the Scene's default {self.scene.step_size.value} s")
        if "integrator" not in stated:
            self.defaults.append("integrator: not stated; explicit euler (A5.7, the default)")
        if "gravitation" not in stated:
            self.defaults.append("gravitation: not stated; off")
        if "planet" not in stated:
            self.defaults.append("planet: not stated; none")
        if "collisions" not in stated:
            self.defaults.append("collisions: not stated; none")
        if "relativity" not in stated:
            self.defaults.append("relativity: not stated; Newton's mechanics (A13.19)")
        if "electrostatics" not in stated:
            shown = "on" if self.scene.electrostatics else "off"
            self.defaults.append(f"electrostatics: not stated; the Scene's default, {shown} (A11.3)")
        if "restitution" not in stated:
            self.defaults.append("restitution: not stated; the Scene's default")

    def statement(self, stmt):
        try:
            self.lower(stmt)
        except (DimensionError, TypeError, ValueError, ZeroDivisionError) as error:
            raise S.LanguageError(self.path, stmt.line, stmt.col,
                                  f"the engine refuses this line: {error}",
                                  "Check the units of its values, and the names of its bodies.") from error

    def lower(self, stmt):
        if isinstance(stmt, S.Header):
            self.title = stmt.title
        elif isinstance(stmt, S.Setting):
            self.setting(stmt)
        elif isinstance(stmt, S.Body):
            self.body(stmt)
        elif isinstance(stmt, S.Force):
            self.force(stmt)
        elif isinstance(stmt, S.Path):
            self.lower_path(stmt)
        elif isinstance(stmt, S.Accelerate):
            self.accelerate(stmt)
        elif isinstance(stmt, S.ClockRegister):
            self.scene.set_clock_register(self.value(stmt.tick), stmt.places)  # A0.44, A0.46
        elif isinstance(stmt, S.Watch):
            self.watch(stmt)
        elif isinstance(stmt, S.Stop):
            self.stop(stmt)
        elif isinstance(stmt, S.Bend):
            self.bend(stmt)  # called from run(), before the scene's other calls
        elif isinstance(stmt, S.ModelError):
            self.scene.carry_model_error(stmt.label, self.value(stmt.size), stmt.basis, stmt.source)
        elif isinstance(stmt, S.Laws):
            self.notes.append(f"laws {' '.join(stmt.names)}: the run watches them; not lowered in sprint 1")
        elif isinstance(stmt, S.Let):
            self.env[stmt.name] = self.value(stmt.value)
        elif isinstance(stmt, (S.Ask, S.Compare)):
            self.questions.append(stmt)
            self.notes.append(f"line {stmt.line}: a question, read by the run (sprint 2); kept in the program")
        elif isinstance(stmt, S.Param):
            raise _line_error(self.path, stmt, "a param is searched by the parameter search, which a later sprint builds.",
                              "Give the value as a number, until the search is built.")
        elif isinstance(stmt, S.Unbuilt):
            raise _line_error(self.path, stmt, f"{stmt.keyword} is in the grammar; its lowering is not built yet.",
                              "docs/project/plans/language.md names the sprint that builds it.")

    def bend(self, stmt):
        value = stmt.value
        if isinstance(value, S.Name) and value.name in ("on", "off"):
            setting = value.name == "on"
        elif isinstance(value, S.Name):
            setting = value.name
        elif isinstance(value, S.Number) and "." not in value.text and "e" not in value.text.lower():
            setting = int(value.text)  # a count, such as the axes A1.14 bends to: an integer, a count
        elif isinstance(value, S.Vector):  # a bent range, such as A7.6's restitution from 0 to 2: (0, 2)
            setting = tuple(self.value(item) for item in value.items)
        else:
            setting = self.value(value)
        self.scene.bend(stmt.assumption, setting)

    def setting(self, stmt):
        name, value = stmt.name, stmt.value
        if name == "tier":
            return
        if name == "axes":
            return
        if name == "step":
            self.scene.set_step_size(self.value(value))
        elif name == "restitution":
            self.scene.set_restitution(self.value(value))
        elif name == "integrator":
            if value not in INTEGRATORS:
                raise _line_error(self.path, stmt, f"integrator {value} is not built.",
                                  f"The integrators built are: {', '.join(INTEGRATORS)}.")
            self.scene.set_integrator(value)
        elif name == "collisions":
            if value not in COLLISIONS:
                raise _line_error(self.path, stmt, f"collisions {value} is not built.",
                                  "Write collisions elastic, or collisions contact.")
            self.scene.set_collisions(COLLISIONS[value])
        elif name == "planet":
            self.scene.set_planet(None if value == "none" else value)
        elif name == "gravitation":
            self.scene.set_gravitation(bool(value))
        elif name == "relativity":
            self.scene.set_relativity(value)
        elif name == "electrostatics":
            self.scene.set_electrostatics(value)  # A11.3: the Coulomb push between the charges, on or off
        elif name == "metric":
            raise _line_error(self.path, stmt, "a metric line is not lowered in sprint 1.",
                              "Leave the metric out: the Euclidean one is the default (A1.3).")

    def body(self, stmt):
        if stmt.name in self.bodies:
            raise _line_error(self.path, stmt, f"{stmt.name} is already a body.",
                              "Give each body one name.")
        if stmt.kind == "static":
            self.static(stmt)
            return
        props = {}
        for prop in stmt.props:
            if prop.name in NOT_BUILT_PROPERTIES:
                raise _line_error(self.path, prop, f"a {prop.name} is not lowered in sprint 1.",
                                  "Leave it out, until the sprint that builds it.")
            if prop.name in props:
                raise _line_error(self.path, prop, f"{stmt.name} has two {prop.name} lines.",
                                  "Keep one.")
            props[prop.name] = prop
        if ("angle" in props or "omega" in props) and "shape" not in props:
            raise _line_error(self.path, stmt, f"{stmt.name} turns, and only a rigid body, with a shape, turns.",
                              "Give it a shape, or leave the angle and omega out.")
        for name, prop in props.items():
            if name in PROPERTY_DIMENSION and name != "shape":
                self.check_dimension(stmt.name, prop, name)
        x = self.vector_or_default(stmt.name, props, "x", METRE, "zero position")
        v = self.vector_or_default(stmt.name, props, "v", METRE_PER_SECOND, "zero velocity")
        if "rate" in props:  # A0.45, A0.47: a body whose velocity is its rate times its place, on a line
            self.check_dimension(stmt.name, props["rate"], "rate")
            self.bodies[stmt.name] = self.scene.add_rate_object(stmt.name, x=x, rate=self.value(props["rate"].value))
            return
        mass = self.value(props["mass"].value) if "mass" in props else None
        gm = self.value(props["gm"].value) if "gm" in props else None
        if gm is not None and mass is not None:  # A5.43: a mass or a G M, one of the two
            raise _line_error(self.path, props["gm"],
                              f"{stmt.name} has a mass and a G M; a body is given by one of the two (A5.43).",
                              "Keep either the mass or the G M.")
        if gm is not None and "a" in props:
            raise _line_error(self.path, props["a"],
                              f"{stmt.name} has a G M, and a body with a G M is moved by its pull alone.",
                              "Leave the acceleration out.")
        if mass is not None and "a" in props:
            raise _line_error(self.path, props["a"],
                              f"{stmt.name} has a mass, and a body with a mass is moved by its forces and fields.",
                              "Leave the acceleration out, or write a force; a body without a mass takes an a.")
        if gm is not None:  # A5.43: the pull is G M itself, the inertia G M / G
            if "shape" in props:
                raise _line_error(self.path, stmt, f"{stmt.name} has a G M and a shape; a rigid body needs its mass.",
                                  "Write mass with its kilograms, or leave the shape out.")
            radius = self.value(props["radius"].value) if "radius" in props else None
            obj = self.scene.add_body(stmt.name, x=x, v=v, gm=gm, radius=radius)
        elif mass is None and "shape" not in props and "radius" not in props:
            obj = self.add_moved(stmt, props, x, v)
        elif "shape" in props:
            if mass is None:
                raise _line_error(self.path, stmt, f"{stmt.name} is a rigid body, and needs a mass.",
                                  "Write mass with its kilograms.")
            shape = self.shape(props["shape"].value)
            orientation = self.value(props["angle"].value) if "angle" in props else None
            omega = self.value(props["omega"].value) if "omega" in props else None
            obj = self.scene.add_rigid_body(stmt.name, x=x, v=v, mass=mass, shape=shape,
                                            orientation=orientation, omega=omega)
        else:
            if mass is None:
                raise _line_error(self.path, stmt, f"{stmt.name} has a radius but no mass.",
                                  "Write its mass, or leave the radius out.")
            radius = self.value(props["radius"].value) if "radius" in props else None
            obj = self.scene.add_body(stmt.name, x=x, v=v, mass=mass, radius=radius)
        if "charge" in props:  # A11.1: the body's charge, from the start of the run
            self.scene.set_charge(obj.id, self.value(props["charge"].value))
        self.bodies[stmt.name] = obj

    def add_moved(self, stmt, props, x, v):
        a = self.vector_or_default(stmt.name, props, "a", METRE_PER_SECOND_SQUARED, "zero acceleration")
        return self.scene.add_object(stmt.name, x=x, v=v, a=a)

    def static(self, stmt):
        props = {prop.name: prop for prop in stmt.props}
        if "shape" not in props:
            raise _line_error(self.path, stmt, f"static {stmt.name} has no shape.",
                              "Write shape box 4 m by 1 m, or another shape.")
        x = self.vector_or_default(stmt.name, props, "x", METRE, "zero position")
        shape = self.shape(props["shape"].value)
        self.bodies[stmt.name] = self.scene.add_static_body(stmt.name, x=x, shape=shape)

    def shape(self, node):
        kind = node.kind
        if kind == "disc":
            return shapes.Disc(self.value(node.dims[0]))
        if kind == "box":
            return shapes.Box(self.value(node.dims[0]), self.value(node.dims[1]))
        if kind == "dumbbell":
            return shapes.Dumbbell(self.value(node.dims[0]))
        return shapes.Ring(self.value(node.dims[0]))

    def vector_or_default(self, name, props, key, dimension, what):
        if key in props:
            value = self.value(props[key].value)
            self.check_dimension(name, props[key], key)
            return value
        self.defaults.append(f"{name}.{key}: not stated; a {what}")
        return Vector.zero(self.axes, dimension) if self.axes != 1 else decimal("0", dimension)

    def check_dimension(self, name, prop, key):
        if key == "shape":
            return
        expected = PROPERTY_DIMENSION[key]
        have = self.value(prop.value)
        want = _dimension_of(expected)
        if have.dimension != want:
            raise _line_error(self.path, prop,
                              f"a {key} is in {expected}, and {name}'s {key} is in {have.dimension}.",
                              f"Give the {key} in {expected}.")

    def force(self, stmt):
        obj = self.bodies.get(stmt.body)
        if obj is None:
            raise _line_error(self.path, stmt, f"{stmt.body} is not a body.", "Name a body given above.")
        value = self.value(stmt.value)
        start = self.value(stmt.start) if stmt.start is not None else None
        end = self.value(stmt.end) if stmt.end is not None else None
        if start is None or start.value == 0.0:
            self.scene.set_force(obj.id, stmt.name, value)
        else:
            self.scene.schedule_force(obj.id, start, stmt.name, value)
        if end is not None:
            self.scene.schedule_force(obj.id, end, stmt.name, None)

    def accelerate(self, stmt):
        obj = self.bodies.get(stmt.body)
        if obj is None:
            raise _line_error(self.path, stmt, f"{stmt.body} is not a body.", "Name a body given above.")
        end = self.value(stmt.end) if stmt.end is not None else None
        self.scene.schedule_acceleration(obj.id, self.value(stmt.start), self.value(stmt.value), until=end)

    # path kind -> (the Path's builder, its lines in the builder's order, the optional ones)
    PATHS = {
        "circle": (curvilinear.circle, ("centre", "radius", "phase", "rate", "rate_change"), ("rate_change",)),
        "constant_acceleration": (curvilinear.constant_acceleration, ("x", "v", "a"), ()),
        "cycloid": (curvilinear.cycloid, ("start", "radius", "rate"), ()),
        "sine": (curvilinear.sine, ("start", "speed", "amplitude", "wavenumber"), ()),
        "helix": (helix_module.helix, ("radius", "rate", "climb"), ()),
        "polygon": (polygon_module.polygon_path, ("centre", "radius", "period", "kicks"), ()),
    }

    def lower_path(self, stmt):
        props = {prop.name: prop for prop in stmt.props}
        if "kind" not in props:
            raise _line_error(self.path, stmt, f"path {stmt.name} has no kind.",
                              "Write kind circle, or another kind: " + ", ".join(self.PATHS))
        build, names, optional = self.PATHS[props["kind"].value.name]
        missing = [name for name in names if name not in props and name not in optional]
        if missing:
            raise _line_error(self.path, stmt, f"path {stmt.name} needs {', '.join(missing)}.",
                              f"A {props['kind'].value.name} path has the lines {', '.join(names)}.")
        values = [self.value(props[name].value) if name in props else None for name in names]
        if "kicks" in names:  # a count of kicks: a whole number
            values[-1] = int(round(values[-1].value))
        pole = self.value(props["pole"].value) if "pole" in props else None
        self.scene.add_path(stmt.name, build(*values), pole=pole)

    def watch(self, stmt):
        if stmt.op == "meets":
            first = self.bodies.get(stmt.reading.name)
            second = self.bodies.get(stmt.value.name)
            if first is None or second is None:
                raise _line_error(self.path, stmt, "a meeting watch names two bodies given above.",
                                  "Give both bodies, then watch them meet.")
            if stmt.axis is not None and AXES.get(stmt.axis, self.axes) >= self.axes:
                raise _line_error(self.path, stmt, f"{stmt.axis} is no axis of this scene of {self.axes} axes.",
                                  "Watch the meeting on x, y or z, an axis the scene has.")
            if stmt.axis is None:
                made = self.scene.watch_meeting(first.id, second.id)
            else:
                made = self.scene.watch_meeting(first.id, second.id, axis=AXES[stmt.axis])
        elif stmt.op == "reaches":
            parts = stmt.reading.parts
            obj = self.bodies.get(parts[0])
            if obj is None:
                raise _line_error(self.path, stmt, f"{parts[0]} is not a body.", "Name a body given above.")
            target = self.value(stmt.value)
            if len(parts) == 2 and parts[1] in AXES:
                made = self.scene.watch_position(obj.id, target, axis=AXES[parts[1]])
            elif len(parts) == 3 and parts[1] == "v" and parts[2] in AXES:
                made = self.scene.watch_velocity(obj.id, target, axis=AXES[parts[2]])
            else:
                raise _line_error(self.path, stmt, f"{'.'.join(parts)} is not a reading a watch takes.",
                                  "Write Ball.y, or Ball.v.y, as the watch reads.")
        else:
            raise _line_error(self.path, stmt, f"a watch with {stmt.op} is not built yet.",
                              "Write it with reaches, until the sprint that builds the extremes.")
        if stmt.label is not None:
            self.watches[stmt.label] = made

    def stop(self, stmt):
        if stmt.at is not None:
            self.scene.stop_at_time(self.value(stmt.at))
        else:
            if stmt.watch not in self.watches:
                raise _line_error(self.path, stmt, f"{stmt.watch} is not a watch given above.",
                                  "Name a watch with a label, such as watch landing: ...")
            self.scene.stop_when(self.watches[stmt.watch])

    # --- values -----------------------------------------------------------------------------

    def value(self, node):
        """A node's value: a Quantity, or a Vector of them, by the engine's arithmetic."""
        try:
            return self.evaluate(node)
        except (DimensionError, TypeError) as error:
            raise S.LanguageError(self.path, node.line, node.col,
                                  f"this expression adds or compares different dimensions: {error}",
                                  "Give both sides one dimension; a position is a length.") from error

    def evaluate(self, node):
        if isinstance(node, S.Number):
            return decimal(_exact(node.text, Decimal(1)), DIMENSIONLESS)
        if isinstance(node, S.Quantity):
            return self.quantity(node)
        if isinstance(node, S.Vector):
            return self.vector(node)
        if isinstance(node, S.Negate):
            return -self.evaluate(node.operand)
        if isinstance(node, S.Binary):
            left, right = self.evaluate(node.left), self.evaluate(node.right)
            if node.op == "+":
                return left + right
            if node.op == "-":
                return left - right
            if node.op == "*":
                return left * right
            return left / right
        if isinstance(node, S.Power):
            return self.evaluate(node.base) ** node.exponent
        if isinstance(node, S.Name):
            if node.name in self.env:
                return self.env[node.name]
            raise _line_error(self.path, node, f"{node.name} is not a name the program gives.",
                              "Give it a value with let, or write the number.")
        if isinstance(node, S.Call):
            return self.call(node)
        raise _line_error(self.path, node, "this is a reading, which a question asks; it has no value.",
                          "Use a question, or write the value as a number with its unit.")

    def quantity(self, node):
        dimension, _ = dimension_and_scale(node.unit)
        value = _in_unit(node.text, node.unit)
        if node.uncertainty is None:
            return value
        kind, radius_text, radius_unit = node.uncertainty
        exact = _exact_range(node, kind, radius_text, radius_unit)  # P3: the written ends, exact, rounded once
        if exact is not None:
            return exact
        if kind == "quoted":  # half a unit in the last place, as the number is written
            exponent = Decimal(node.text).as_tuple().exponent
            radius = _in_unit(format(Decimal(10) ** exponent / 2, "f"), node.unit)  # degrees converted too (V1)
        else:
            radius = self.quantity(S.Quantity(node.line, node.col, radius_text, radius_unit or node.unit, None))
        low, high = value - radius, value + radius
        return Quantity.from_ends(value.value, low.lower, high.upper, dimension)

    def vector(self, node):
        factor = _in_unit("1", node.unit) if node.unit else None  # the unit of a vector, one part at a time
        vector = Vector(*[self.evaluate(item) for item in node.items])
        return vector if factor is None else factor * vector

    def call(self, node):
        if node.name == "surface_pull":  # the planet's pull at its surface, g_R = G M / R^2 (A5.27); its name is no value
            planets = uniform_field.PLANETS
            if len(node.args) != 1 or not isinstance(node.args[0], S.Name) or node.args[0].name not in planets:
                raise _line_error(self.path, node, "surface_pull takes one planet of the record.",
                                  f"Write surface_pull(earth); the planets are {', '.join(sorted(planets))}.")
            return uniform_field.surface_pull(node.args[0].name)
        args = [self.evaluate(arg) for arg in node.args]
        if node.name == "polar":
            return angles.polar(args[0], args[1])
        if node.name in ("cos", "sin"):
            return getattr(angles, node.name)(args[0])
        if node.name == "sqrt":
            return sqrt(args[0])
        if node.name == "degrees":
            return angles.degrees(args[0])
        raise _line_error(self.path, node, f"{node.name} is not a function of the language.",
                          "The functions are polar, cos, sin, sqrt, degrees and surface_pull.")


def _exact(text, scale):
    """The decimal written, shifted to SI by an exact scale, as the text decimal() reads."""
    with localcontext() as context:
        context.prec = max(80, 2 * len(text) + 20)  # a long exact decimal (P3's fallback) keeps all its digits
        return format(Decimal(text) * scale, "f")


def _dimension_of(unit_text):
    """The dimension a unit text names: "m^3/s^2", "kg", "m/s^2"; the powers after ^ are integers."""
    numerator, _, denominator = unit_text.partition("/")
    dimension = DIMENSIONLESS
    for part in numerator.split():
        name, _, power = part.partition("^")
        dimension = dimension * UNITS[name][0] ** int(power or 1)
    for part in denominator.split():
        name, _, power = part.partition("^")
        dimension = dimension / UNITS[name][0] ** int(power or 1)
    return dimension
