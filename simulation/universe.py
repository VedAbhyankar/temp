"""A scene's universe: the assumptions it bends, and to what.

Each tier's module registers the assumptions a scene may bend with register_bend, as each
engine tier registers its telemetry (A1.12): the assumption's id, our universe's rule, the
parameter that bends it with its allowed range, and what the bend means. A Scene holds a
Universe as a component: scene.bend(id, value) chooses a value, and the code that enforces
the assumption reads the scene's rule on the line of its check (A0.41). The contract, how a
tier registers a bend, how a check reads it and how a preset shows it: docs/UNIVERSES.md.
"""

from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS, Quantity, decimal

BEFORE_A_RUN = "before a run"
AT_ANY_MOMENT = "at any moment"
KINDS = ("number", "range", "choice", "switch", "per axis")
LAWS = ("energy", "momentum", "angular momentum")


class Bend:
    """One assumption a scene may bend, as its tier registered it.

    kind: "number", "range" (lowest, highest), "choice" (one of `choices`), "switch" (True
    is ours) or "per axis" (one number per axis); unit: a number's dimension
    checked(value): the value as the scene keeps it, or ValueError naming the allowed range
    rule(value): this universe's rule, in words
    withholds(scene, value): {law: reason} for each conservation law the bend withdraws
    admits(scene, value): raises where the scene holds what the value would refuse
    changed(scene): what the scene does once the bend changes
    """

    __slots__ = (
        "assumption_id", "title", "tier", "ours", "parameter", "kind", "ours_value", "allowed",
        "meaning", "when", "unit", "choices", "checked", "rule", "withholds", "admits", "changed",
    )  # fmt: skip

    def __repr__(self):
        return f"Bend({self.assumption_id!r}, {self.title!r})"

    def shown(self, value):
        """The value in words."""
        if self.kind == "switch":
            return "on" if value else "off"
        if self.kind == "choice":
            return str(value)
        if self.kind == "range":
            return f"{_number(value[0])} to {_number(value[1])}"
        if self.kind == "per axis":
            return ", ".join(_number(part) for part in value)
        return _number(value)

    def parse(self, text):
        """The value a person typed or chose, as `checked` takes it."""
        if self.kind == "switch":
            if isinstance(text, bool):
                return text
            if text.strip().lower() not in ("on", "off"):
                raise ValueError(f"{self.parameter} is on or off, not {text!r}")
            return text.strip().lower() == "on"
        if self.kind == "choice":
            return text
        unit = self.unit or DIMENSIONLESS
        parts = [_decimal(part, unit) for part in text.replace(" to ", ",").split(",")]
        if self.kind == "number":
            if len(parts) != 1:
                raise ValueError(f"{self.parameter} is one number, not {text!r}")
            return parts[0]
        if self.kind == "range" and len(parts) != 2:
            raise ValueError(f"{self.parameter} is typed as 'lowest to highest', not {text!r}")
        return tuple(parts)


def _decimal(text, unit):
    cleaned = text.strip().replace("−", "-")
    float(cleaned)  # ValueError for text that is no number
    return decimal(cleaned, unit)


def _number(value):
    """A quantity's value as a short number, its unit after it when it has one."""
    if isinstance(value, Quantity):
        unit = "" if value.dimension == DIMENSIONLESS else f" {value.dimension}"
        return f"{value.value:g}{unit}"
    return str(value)


def same(a, b):
    """Whether two values are written alike: a quantity's value, radius and dimension, a
    tuple's parts, or anything else by ==. A quantity is never compared with == (A0.9)."""
    if isinstance(a, Quantity) or isinstance(b, Quantity):
        return (
            isinstance(a, Quantity) and isinstance(b, Quantity) and a.dimension == b.dimension
            and a.value == b.value and a.radius == b.radius
        )  # fmt: skip
    if isinstance(a, tuple) or isinstance(b, tuple):
        return (
            isinstance(a, tuple) and isinstance(b, tuple) and len(a) == len(b)
            and all(same(x, y) for x, y in zip(a, b))
        )  # fmt: skip
    return a == b


BENDS = {}  # assumption id -> Bend, in the order registered


def register_bend(
    assumption_id, title, *, tier, ours, parameter, kind, ours_value, allowed, meaning, checked,
    rule, when=BEFORE_A_RUN, unit=None, choices=(), withholds=None, admits=None, changed=None,
):  # fmt: skip
    """Register an assumption a scene may bend; one already registered is refused (A0.41)."""
    if assumption_id in BENDS:  # A0.41: the bends only grow, one per assumption
        raise ValueError(f"{assumption_id} is already bendable: {BENDS[assumption_id]!r}")
    if kind not in KINDS or when not in (BEFORE_A_RUN, AT_ANY_MOMENT):
        raise ValueError(f"a bend's kind is one of {KINDS}, and it is chosen {BEFORE_A_RUN} or "
                         f"{AT_ANY_MOMENT}")  # fmt: skip
    found = Bend()
    found.assumption_id, found.title, found.tier, found.ours = assumption_id, title, tier, ours
    found.parameter, found.kind, found.ours_value = parameter, kind, ours_value
    found.allowed, found.meaning, found.when, found.unit = allowed, meaning, when, unit
    found.choices, found.checked, found.rule = tuple(choices), checked, rule
    found.withholds = withholds or (lambda scene, value: {})
    found.admits = admits or (lambda scene, value: None)
    found.changed = changed or (lambda scene: None)
    BENDS[assumption_id] = found
    return found


def bend_of(assumption_id):
    """The registered bend of an assumption, or ValueError naming those that bend (A0.41)."""
    if assumption_id not in BENDS:  # A0.41: only a registered assumption bends
        raise ValueError(
            f"{assumption_id} is no assumption a scene may bend; those that bend are "
            f"{', '.join(BENDS)}"
        )
    return BENDS[assumption_id]


class Universe:
    """The bends a scene has chosen, {assumption id: value}; every other assumption is ours."""

    def __init__(self):
        self.bent = {}

    def value(self, assumption_id):
        """The parameter's value in this universe: its bend, or ours."""
        found = bend_of(assumption_id)
        return self.bent.get(assumption_id, found.ours_value)

    def is_bent(self, assumption_id):
        return assumption_id in self.bent

    def checked(self, assumption_id, value):
        """The value as the scene keeps it, refused outside the bend's allowed range (A0.41)."""
        found = bend_of(assumption_id)
        try:
            return found.checked(value)
        except (TypeError, ValueError) as reason:  # A0.41: a bend lies within its allowed range
            raise ValueError(
                f"{assumption_id} ({found.title}) bends to {found.allowed}: {reason} (A0.41)"
            ) from reason

    def choose(self, assumption_id, value):
        """Bend the assumption to a value already checked; ours is no bend."""
        if same(value, bend_of(assumption_id).ours_value):
            self.bent.pop(assumption_id, None)
        else:
            self.bent[assumption_id] = value

    def rule(self, assumption_id):
        """This universe's rule for the assumption, in words."""
        found = bend_of(assumption_id)
        if assumption_id not in self.bent:
            return found.ours
        return found.rule(self.bent[assumption_id])

    def named(self, assumption_id):
        """Words a refusal adds where the assumption is bent: '' in our universe."""
        if assumption_id not in self.bent:
            return ""
        return f" in this universe, which bends {assumption_id}: {self.rule(assumption_id)}"

    def withheld(self, scene):
        """{law: [(assumption id, reason)]}: what each bend withdraws (A0.41)."""
        found = {}
        for assumption_id, value in self.bent.items():
            for law, reason in bend_of(assumption_id).withholds(scene, value).items():
                found.setdefault(law, []).append((assumption_id, reason))
        return found


def rows(universe):
    """Every bendable assumption as a plain row: id, title, tier, our rule, the parameter, its
    kind, choices and allowed range, what a bend means, when it is chosen, its value here and
    ours in words, whether it is bent, and this universe's rule."""
    return [
        {
            "id": found.assumption_id,
            "title": found.title,
            "tier": found.tier,
            "ours": found.ours,
            "parameter": found.parameter,
            "kind": found.kind,
            "choices": list(found.choices),
            "allowed": found.allowed,
            "meaning": found.meaning,
            "when": found.when,
            "value": found.shown(universe.value(found.assumption_id)),
            "ours_value": found.shown(found.ours_value),
            "bent": universe.is_bent(found.assumption_id),
            "rule": universe.rule(found.assumption_id),
        }
        for found in BENDS.values()
    ]
