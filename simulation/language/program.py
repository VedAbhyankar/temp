"""The writer: a preset's build function, recorded, as a program in the language's text form (language.md, 2, item 9).

The Scene keeps no record of its public calls, so the writer builds the preset on a recording proxy:
each call is made on a real Scene, with its arguments and its result, and then written as a line of the
program. A call the language cannot say yet is written as a comment, "# not yet: name(...)", and
unlowered() lists those lines. A getter, a call that changes no state, is not written at all: the
writer keeps the mutating calls it knows, and the rest appear as "not yet" lines so none is lost quietly.
"""

import math
import re
from fractions import Fraction

from mathematics.quantity import (
    DIMENSIONLESS, METRE, METRE_PER_SECOND, METRE_PER_SECOND_SQUARED, SECOND, Quantity, decimal,
)
from simulation import tiers as ladder
from simulation import uniform_field
from simulation.language.compile import required_tier, value_of
from simulation.language.syntax import LanguageError
from simulation.presets import find_preset
from simulation.scene import Scene
from simulation.language.units import text_of
from simulation.language_next.printer import value_text
from simulation.language_next.syntax import ValueNoCause

NAME = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")
AXIS_LETTERS = "xyz"


class _Recorder:
    """A proxy around a Scene: each public call is made on the Scene, and recorded with its result."""

    def __init__(self, scene):
        self.scene = scene
        self.calls = []

    def __getattr__(self, name):
        attribute = getattr(self.scene, name)
        if not callable(attribute) or name.startswith("_"):
            return attribute

        def call(*args, **kwargs):
            clock = self.scene.time
            result = attribute(*args, **kwargs)
            self.calls.append((name, args, kwargs, result, clock))
            return result
        return call


def program_of(key):
    """The preset's program, in the language's text form: the tier it needs, its bodies, forces, watches
    and stop. The preset's own Scene is built the same way, on a fresh Scene."""
    preset = find_preset(key)
    recorder = _Recorder(Scene())
    preset.build(recorder)
    return _Writer(preset, recorder.calls).text()


def unlowered(text):
    """The "# not yet" lines of a program: the calls the language does not say yet."""
    return [line for line in text.split("\n") if line.startswith("# not yet:")]


class _Writer:
    def __init__(self, preset, calls):
        self.preset, self.calls = preset, calls
        self.names = {}  # object id -> body name
        self.watch_labels = {}  # id of a watch -> its label in the program
        self.force_lines = {}  # (object id, force name) -> the index of its force line
        self.body = []  # the statements, in the order the preset made their calls
        self.count = 0  # the watches written
        self.axes = 1  # the axes of the positions and velocities: 1 unless the preset sets more
        self.block_ends = {}  # id of a body -> the index of its block's closing blank line
        self.clock = None  # the Scene's time at the call being written

    def text(self):
        for name, args, kwargs, result, clock in self.calls:
            self.clock = clock
            getattr(self, f"_{name}", self._unlowered)(name, args, kwargs, result)
        for index, line in enumerate(self.body):  # the settings, a blank line, then the bodies
            if line.startswith(("body ", "static ")):
                if index and self.body[index - 1] != "":
                    self.body.insert(index, "")
                break
        required = required_tier(_without_ends("\n".join(self.body)))
        tier = ladder.later_of(self.preset.tier, required)
        head = [f'scene "{self.preset.name}"', f"axes {self.axes}"]
        if ladder.position(required) > ladder.position(self.preset.tier):
            head.append(f"# the preset is labelled Tier {self.preset.tier}; its calls need Tier {required}")
        head.append(f"tier {tier}")
        return "\n".join(head + self.body) + "\n"

    # --- settings ------------------------------------------------------------------------

    def _set_axes(self, name, args, kwargs, result):
        self.axes = args[0]  # written in the header, as the program's first settings

    def _set_step_size(self, name, args, kwargs, result):
        self.body.append(f"step {_quantity(args[0], SECOND)}")

    def _set_integrator(self, name, args, kwargs, result):
        self.body.append(f"integrator {args[0]}")

    def _set_collisions(self, name, args, kwargs, result):
        self.body.append(f"collisions {args[0]}")

    def _set_restitution(self, name, args, kwargs, result):
        self.body.append(f"restitution {_quantity(args[0], DIMENSIONLESS)}")

    def _set_planet(self, name, args, kwargs, result):
        planet = args[0] if args else kwargs.get("planet")
        self.body.append(f"planet {planet or 'none'}")

    def _set_electrostatics(self, name, args, kwargs, result):
        self.body.append(f"electrostatics {'on' if args[0] else 'off'}")

    def _set_gravitation(self, name, args, kwargs, result):
        self.body.append(f"gravitation {'on' if args[0] else 'off'}")

    # --- bodies, statics and their shapes ------------------------------------------------

    def _add_body(self, name, args, kwargs, result):
        bound = _bind(args, kwargs, ("name", "x", "v", "mass", "color", "radius", "gm"))
        if bound.get("gm") is not None:  # A5.43: the body is given by its G M alone
            lines = [f"  gm {_quantity(bound['gm'], None)}"]
        else:
            lines = [f"  mass {_quantity(bound['mass'], None)}"]
        if bound.get("radius") is not None:
            lines.append(f"  radius {_quantity(bound['radius'], None)}")
        self._body(result, bound, lines)

    def _add_object(self, name, args, kwargs, result):
        bound = _bind(args, kwargs, ("name", "x", "v", "a", "color"))
        self._body(result, bound, [])

    def _add_rate_object(self, name, args, kwargs, result):
        bound = _bind(args, kwargs, ("name", "x", "rate", "color"))
        self._body(result, bound, [f"  rate {_quantity(bound['rate'], None)}"])  # A0.45: v = k x

    def _add_rigid_body(self, name, args, kwargs, result):
        bound = _bind(args, kwargs, ("name", "x", "v", "mass", "shape", "orientation", "omega", "color"))
        lines = [f"  mass {_quantity(bound['mass'], None)}", f"  shape {_shape(bound['shape'])}"]
        if bound.get("orientation") is not None:
            lines.append(f"  angle {_radians(bound['orientation'], 'rad')}")
        if bound.get("omega") is not None:
            lines.append(f"  omega {_radians(bound['omega'], 'rad/s')}")
        self._body(result, bound, lines)

    def _add_static_body(self, name, args, kwargs, result):
        bound = _bind(args, kwargs, ("name", "x", "shape", "orientation", "color"))
        if bound.get("orientation") is not None:
            return self._not_yet(name, args, kwargs)
        self.names[result.id] = result.name
        self.body += [f"static {_name(result.name)}", f"  shape {_shape(bound['shape'])}",
                      f"  x {_vector(bound['x'])}", ""]

    def _body(self, result, bound, lines):
        self.names[result.id] = result.name
        velocity = bound.get("v")
        block = [f"body {_name(result.name)}"] + lines
        if bound.get("x") is not None:
            block.append(f"  x {_vector(bound['x'])}")
        if velocity is not None:
            block.append(f"  v {_vector(velocity)}")
        if bound.get("a") is not None:
            block.append(f"  a {_vector(bound['a'])}")
        self.block_ends[result.id] = len(self.body) + len(block)
        self.body += block + [""]

    # --- paths: a body moved along a curve of the engine's (A1.20, A1.25) ---------------------

    ANGULAR = {"rate": "rad/s", "rate_change": "rad/s^2", "wavenumber": "rad/m"}  # the parts that are angles' rates

    PATH_LINES = {  # kind -> the Path's parts, by the line that writes each, in the compiler's order
        "circle": (("centre", "centre"), ("radius", "radius"), ("phase", "phase"), ("rate", "rate"),
                   ("rate_change", "rate_change")),
        "constant acceleration": (("x0", "x"), ("v0", "v"), ("a", "a")),
        "cycloid": (("start", "start"), ("radius", "radius"), ("rate", "rate")),
        "sine": (("start", "start"), ("speed_along", "speed"), ("amplitude", "amplitude"),
                 ("wavenumber", "wavenumber")),
        "helix": (("radius", "radius"), ("rate", "rate"), ("climb", "climb")),
        "polygon": (("centre", "centre"), ("radius", "radius"), ("period", "period"), ("kicks", "kicks")),
    }

    def _add_path(self, name, args, kwargs, result):
        bound = _bind(args, kwargs, ("name", "path", "pole", "color"))
        path = bound["path"]
        if path.kind not in self.PATH_LINES or bound.get("color") is not None:
            return self._not_yet(name, args, kwargs)
        lines = [f"path {_name(bound['name'])}", f"  kind {path.kind.replace(' ', '_')}"]
        for part, line in self.PATH_LINES[path.kind]:
            value = path.parts.get(part)
            if value is None:
                continue
            if part == "kicks":
                text = str(value)
            elif isinstance(value, Quantity) and part in self.ANGULAR:  # an angle's rate: written in radians
                text = _radians(value, self.ANGULAR[part])
            elif isinstance(value, Quantity):
                text = _quantity(value, None)
            else:
                text = _vector(value)
            lines.append(f"  {line} {text}")
        if bound.get("pole") is not None:
            lines.append(f"  pole {_vector(bound['pole'])}")
        self.body += lines + [""]

    # --- scheduled accelerations and the clock's register -----------------------------------

    def _schedule_acceleration(self, name, args, kwargs, result):
        bound = _bind(args, kwargs, ("object_id", "time", "a", "until"))
        text = (f"accelerate {_name(self.names[bound['object_id']])} by {_vector(bound['a'])} "
                f"from {_quantity(bound['time'], SECOND)}")
        if bound.get("until") is not None:
            text += f" to {_quantity(bound['until'], SECOND)}"
        self.body.append(text)

    def _set_clock_register(self, name, args, kwargs, result):
        tick, places = args[0], args[1]
        if tick is None:
            return self._not_yet(name, args, kwargs)
        self.body.append(f"clock register {_quantity(tick, SECOND)} places {places}")  # A0.44, A0.46

    def _clock_register(self, name, args, kwargs, result):
        """Reads the register and changes nothing: there is no line to write."""

    # --- forces: a set_force at the start, a schedule to its end (the merged "from ... to") ----

    def _set_force(self, name, args, kwargs, result):
        object_id, force_name, force = args[0], args[1], args[2]
        if force is None:
            return self._not_yet(name, args, kwargs)
        self.force_lines[(object_id, force_name)] = len(self.body)
        self.body.append(f"force {_name(force_name)} on {_name(self.names[object_id])} = {_vector(force)}")

    def _schedule_force(self, name, args, kwargs, result):
        object_id, time, force_name, force = args[0], args[1], args[2], args[3]
        index = self.force_lines.get((object_id, force_name))
        if force is None:
            if index is None:
                return self._not_yet(name, args, kwargs)
            line = self.body[index]
            if " from " not in line:
                line += " from 0 s"
            self.body[index] = line + f" to {_quantity(time, SECOND)}"
            return
        self.force_lines[(object_id, force_name)] = len(self.body)
        self.body.append(f"force {_name(force_name)} on {_name(self.names[object_id])} = {_vector(force)} "
                         f"from {_quantity(time, SECOND)}")

    def _set_charge(self, name, args, kwargs, result):
        object_id, charge = args[0], args[1]
        if charge is None or object_id not in self.block_ends or not _at_start(self.clock):
            return self._not_yet(name, args, kwargs)  # a charge taken away, or set after the run began
        self._insert(self.block_ends[object_id], f"  charge {_quantity(charge, None)}")

    def _set_relativity(self, name, args, kwargs, result):
        self.body.append(f"relativity {'on' if args[0] else 'off'}")

    def _insert(self, index, line):
        """A line into the body at index; the indices kept for later lines and blocks move with it."""
        self.body.insert(index, line)
        for table in (self.force_lines, self.block_ends):
            for key, value in table.items():
                if value >= index:
                    table[key] = value + 1

    # --- watches and the stop ----------------------------------------------------------

    def _watch_position(self, name, args, kwargs, result):
        object_id, target = args[0], args[1]
        axis = kwargs.get("axis", args[2] if len(args) > 2 else None) or 0
        self._watch(result, f"{_name(self.names[object_id])}.{AXIS_LETTERS[axis]} reaches {_quantity(target, METRE)}")

    def _watch_velocity(self, name, args, kwargs, result):
        object_id, target = args[0], args[1]
        axis = kwargs.get("axis", args[2] if len(args) > 2 else None) or 0
        self._watch(result, f"{_name(self.names[object_id])}.v.{AXIS_LETTERS[axis]} reaches "
                            f"{_quantity(target, METRE_PER_SECOND)}")

    def _watch_meeting(self, name, args, kwargs, result):
        axis = kwargs.get("axis", args[2] if len(args) > 2 else None)
        on = "" if axis is None else f" on {AXIS_LETTERS[axis]}"
        self._watch(result, f"{_name(self.names[args[0]])} meets {_name(self.names[args[1]])}{on}")

    def _bend(self, name, args, kwargs, result):
        self.body.append(f"bend {args[0]} {_bend_text(args[1])}")

    def _carry_model_error(self, name, args, kwargs, result):
        self.body.append(_model_error_text(args[0], args[1], args[2], args[3]))

    def _watch(self, watch, clause):
        self.count += 1
        label = f"w{self.count}"
        self.watch_labels[id(watch)] = label
        self.body.append(f"watch {label}: {clause}")

    def _stop_at_time(self, name, args, kwargs, result):
        self.body += [f"stop at {_quantity(args[0], SECOND)}", ""]

    def _stop_when(self, name, args, kwargs, result):
        self.body += [f"stop when {self.watch_labels[id(args[0])]}", ""]

    # --- what the language does not say yet ----------------------------------------------

    def _unlowered(self, name, args, kwargs, result):
        self._not_yet(name, args, kwargs)

    def _not_yet(self, name, args, kwargs):
        shown = [repr(arg) for arg in args if isinstance(arg, str)]
        shown += [f"{key}=..." for key in kwargs]
        self.body.append(f"# not yet: {name}({', '.join(shown)})")


def _bend_text(value):
    """A bend's value as the program writes it: on or off, a name, a count, a number, or a range (A0.43)."""
    if isinstance(value, bool):
        return "on" if value else "off"
    if isinstance(value, str):
        return value
    if isinstance(value, Quantity):
        return _without_ends(_quantity(value, None))
    if isinstance(value, int):  # a count, such as the axes
        return str(value)
    if isinstance(value, tuple):  # a range, written as a vector of its two ends
        return "(" + ", ".join(_quantity(end, None) for end in value) + ")"
    return _number(value)


def _model_error_text(label, size, basis, source):
    """A truncated theory's model error as a program line (A0.40): the label, the size with its range, the basis, the source."""
    return f'model error "{label}" {_quantity(size, None)} by "{basis}" from "{source}"'


def _at_start(clock):
    """Whether the Scene's clock stands at zero: a charge set then is a property of the body."""
    return float(getattr(clock, "value", clock)) == 0.0


def _bind(args, kwargs, names):
    bound = dict(zip(names, args))
    bound.update(kwargs)
    return bound


def _name(text):
    return text if NAME.fullmatch(text) else f'"{text}"'


def _number(value):
    return repr(float(value))


def _quantity(quantity, fallback, angle=0):
    """A Quantity as a literal, its text from the new printer's value writer (language_next.printer.value_text,
    the B38 rule): `V UNIT`, then its ends `(LOW to HIGH)` or `(exactly)`. The ends are the quantity's own, so the
    migrated program starts from the preset's numbers bit for bit (parity cause B). The Quantity holds no angle
    exponent, so the caller gives it where the slot is an angle (`angle=1`, a phase in radians)."""
    dimension = quantity.dimension if fallback is None else fallback
    return value_text(ValueNoCause(quantity.lower, quantity.value, quantity.upper, dimension, angle))


def _ends_text(quantity, unit):
    """The shortest decimal ends that read back to the quantity's ends: the lower end a decimal in
    [lower, next binary64 above lower), the upper a decimal in (next binary64 below upper, upper], written as their
    midpoint and half-width. The reader takes the midpoint and half-width exactly, so these ends are the ends read."""
    low = _shortest_at_least(Fraction(quantity.lower), Fraction(math.nextafter(quantity.lower, math.inf)))
    high = _shortest_at_most(Fraction(quantity.upper), Fraction(math.nextafter(quantity.upper, -math.inf)))
    if high < low:
        return f"{_decimal_text((low + high) / 2)}{unit}"  # a point: its midpoint decides; ends checked by the caller
    text = f"{_decimal_text((low + high) / 2)}{unit}"
    if high != low:
        text += f" +- {_decimal_text((high - low) / 2)}{unit}"
    return text


def _shortest_at_least(low, bound):
    """The decimal with fewest places in [low, bound), for bound above low."""
    places = 0
    while True:
        scale = 10 ** places
        candidate = Fraction(math.ceil(low * scale), scale)
        if candidate < bound:
            return candidate
        places += 1


def _shortest_at_most(high, bound):
    """The decimal with fewest places in (bound, high], for bound below high."""
    places = 0
    while True:
        scale = 10 ** places
        candidate = Fraction(math.floor(high * scale), scale)
        if candidate > bound:
            return candidate
        places += 1


def _decimal_text(number):
    """An exact fraction whose denominator has only the factors 2 and 5, as the decimal text that is that number."""
    places = 0
    while (number * 10 ** places).denominator != 1:
        places += 1
    digits = str(abs((number * 10 ** places).numerator)).rjust(places + 1, "0")
    text = digits if places == 0 else f"{digits[:-places]}.{digits[-places:]}"
    return ("-" if number < 0 else "") + text


_ENDS_ANNOTATION = re.compile(r" \((?:exactly|[^()]*? to [^()]*?)\)")


def _without_ends(text):
    """The program's text with each value's ends or `(exactly)` taken out (B38). The present parser reads no such
    annotation, and the tier a program needs is a fact of its statements, not of the ends of its values. A bend's
    value is written this way too: version 1's bend phrase takes `NUMBER UNIT` alone (stance.py _QUANTITY, E504), so
    the ends of a bent value are a named cause of the cutover, not a text the checker reads."""
    return _ENDS_ANNOTATION.sub("", text)


def _ends_hold(text, quantity):
    """Whether the program's reading of `text` has the quantity's ends exactly."""
    try:
        made = value_of(text)
    except (LanguageError, ValueError, TypeError, ArithmeticError):
        return False
    return getattr(made, "lower", None) == quantity.lower and getattr(made, "upper", None) == quantity.upper


def _exact_text(number):
    """An exact fraction with a power-of-two denominator (a binary64 interval's midpoint or half-width), as the
    decimal text that is that number: its digits are the exact decimal, with as many places as the fraction needs."""
    places = number.denominator.bit_length() - 1
    digits = str(abs(number.numerator) * 5 ** places).rjust(places + 1, "0")
    text = digits if places == 0 else f"{digits[:-places]}.{digits[-places:]}"
    return ("-" if number < 0 else "") + text


def _ranged(quantity):
    """Whether a quantity's range is wider than the one the reader gives its decimal literal by itself."""
    return quantity.radius > decimal(_number(quantity.value), quantity.dimension).radius


def _same(first, second):
    """Whether two quantities are one: the same value and the same ends (what one computation gives twice)."""
    return (first.dimension == second.dimension and first.value == second.value
            and first.lower == second.lower and first.upper == second.upper)


def _pull_text(quantity):
    """`surface_pull(earth)` (or its negative) where the quantity is a planet's pull at its surface, else None.
    The preset computed it from the planet's record; the program names the planet."""
    if not isinstance(quantity, Quantity) or quantity.dimension != METRE_PER_SECOND_SQUARED:
        return None
    for planet in sorted(uniform_field.PLANETS):
        pull = uniform_field.surface_pull(planet)
        if _same(quantity, pull):
            return f"surface_pull({planet})"
        if _same(quantity, -pull):
            return f"-surface_pull({planet})"
    return None


def _polar_text(vector):
    """`polar(20 m/s, 45 degrees)` where a vector of two axes is the engine's polar of a short length and a short
    angle, found from its components and kept only if the compiler's own polar gives the same vector, to its ends."""
    if isinstance(vector, Quantity) or len(vector) != 2 or vector.dimension != METRE_PER_SECOND:
        return None
    x, y = (part.value for part in vector)
    if x == 0.0 or y == 0.0:
        return None
    length, angle = format(math.hypot(x, y), ".12g"), format(math.degrees(math.atan2(y, x)), ".12g")
    text = f"polar({length} m/s, {angle} degrees)"
    try:
        made = value_of(text)
    except (LanguageError, ValueError, TypeError, ArithmeticError):
        return None
    if all(_same(a, b) for a, b in zip(made, vector)):
        return text
    return None


def _vector(vector):
    if isinstance(vector, Quantity):  # a one-axis scene's position or velocity is a scalar, written as one
        return _pull_text(vector) or _quantity(vector, None)
    polar = _polar_text(vector)  # the cause the author set, where the components are its polar form
    if polar is not None:
        return polar
    if any(_pull_text(part) for part in vector):  # the pull of a planet: written as its name
        return f"({', '.join(_pull_text(part) or _quantity(part, None) for part in vector)})"
    # each component is written by the value writer with its own ends (B38), so a component's asymmetric ends survive
    return f"({', '.join(_quantity(part, None) for part in vector)})"


def _radians(value, unit):
    """An angle or an angular speed in radians, with its range where the preset's is wider than the literal's."""
    if not isinstance(value, Quantity):
        return f"{_number(value)} {unit}"
    text = f"{_number(value.value)} {unit}"
    if _ranged(value):
        text += f" +- {_number(value.radius)} {unit}"
    return text


def _shape(shape):
    kind = type(shape).__name__
    if kind == "Disc":
        return f"disc {_quantity(shape.radius, None)}"
    if kind == "Box":
        return f"box {_quantity(shape.width, None)} by {_quantity(shape.height, None)}"
    raise ValueError(f"the writer has no shape {kind} yet")


def scene_program(scene, title="A scene of my own"):
    """A Scene's state at its start, written as a program: for a scene built by clicking, which has no record of
    calls. The settings it holds, each body with its start (mass or G M, radius, shape, charge, x, v, a), the
    forces it starts with, the watches and the stop. The start is read as it was set, so a scene that has run
    writes the same program as before the run (the Scene keeps its start)."""
    body, names = [], {}
    if scene.planet is not None:
        body.append(f"planet {scene.planet}")
    if scene.integrator != "explicit euler":
        body.append(f"integrator {scene.integrator}")
    if scene.collision_kind is not None:
        body.append(f"collisions {scene.collision_kind}")
    if scene.gravitation:
        body.append("gravitation on")
    if scene.charges() and not scene.electrostatics:
        body.append("electrostatics off")
    body.append(f"step {_quantity(scene.step_size, SECOND)}")
    for assumption, value in scene.bends().items():  # the universe: bends are applied before the other calls (A0.43)
        body.append(f"bend {assumption} {_bend_text(value)}")
    if scene.relativistic:  # A13.19: Einstein's mechanics is the scene's choice; no default sets it
        body.append("relativity on")
    for label, error in scene.model_errors().items():  # A0.40: the declared truncated theories
        body.append(_model_error_text(label, error.size, error.basis, error.source))
    body.append("")
    for obj in scene.objects():
        names[obj.id] = obj.name
        x, v, a = obj.start
        lines = [f"{'static' if obj.static else 'body'} {_name(obj.name)}"]
        if obj.gm is not None:
            lines.append(f"  gm {_quantity(obj.gm, None)}")
        elif obj.mass is not None:
            lines.append(f"  mass {_quantity(obj.mass, None)}")
        shape = obj.particle.shape if obj.static else obj.shape  # a static body keeps its shape in its particle (P2)
        if shape is not None:
            lines.append(f"  shape {_shape(shape)}")
        radius = scene.radius(obj.id)
        if radius is not None and obj.shape is None and not obj.static:
            lines.append(f"  radius {_quantity(radius, None)}")
        if scene.charge_of(obj.id) is not None:
            lines.append(f"  charge {_quantity(scene.charge_of(obj.id), None)}")
        lines.append(f"  x {_vector(x)}")
        if not obj.static:
            lines.append(f"  v {_vector(v)}")
            if obj.mass is None and obj.gm is None:
                lines.append(f"  a {_vector(a)}")
        body += lines + [""]
    for obj in scene.objects():
        for force_name, force in obj.start_forces.items():
            body.append(f"force {_name(force_name)} on {_name(names[obj.id])} = {_vector(force)}")
    watch_labels = {}
    for number, watch in enumerate(scene.watches(), 1):
        label, first = f"w{number}", names.get(watch.object_ids[0], "?")
        axis = AXIS_LETTERS[watch.axis or 0]
        if watch.kind == "position":
            clause = f"{_name(first)}.{axis} reaches {_quantity(watch.target, METRE)}"
        elif watch.kind == "velocity":
            clause = f"{_name(first)}.v.{axis} reaches {_quantity(watch.target, METRE_PER_SECOND)}"
        else:
            on = "" if watch.axis is None else f" on {axis}"
            clause = f"{_name(first)} meets {_name(names[watch.object_ids[1]])}{on}"
        watch_labels[id(watch)] = label
        body.append(f"watch {label}: {clause}")
    stop = scene.stop
    if isinstance(stop, Quantity):
        body.append(f"stop at {_quantity(stop, SECOND)}")
    elif stop is not None and id(stop) in watch_labels:
        body.append(f"stop when {watch_labels[id(stop)]}")
    text = "\n".join(body) + "\n"
    required = required_tier(text)
    head = [f'scene "{title}"', f"axes {scene.axes}", f"tier {required}"]
    return "\n".join(head + [text])
