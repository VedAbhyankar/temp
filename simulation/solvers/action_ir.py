"""Pure-data Action IR for worlds lowered from the scene language.

This leaf module holds the immutable IR dataclasses (`Particle`, `Anchor`, `Part`, `ActionWorld`)
and their lossless binary64 JSON codecs (`encode`, `decode`). Placing them outside
`simulation/language/lowering/action.py` lets every general solver (`action_world`, `field_world`,
`field_equation`, `equation_world`, `field_ensemble`, `gauge_ensemble`) decode compiled worlds
without importing the language front end or `Scene`.

Standard library and `simulation.language.form` only.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field

from simulation.language.lowering import form as F


@dataclass(frozen=True)
class Particle:
    """A point with a mass (or per unit mass when mass is None): starting place and velocity
    as form values; `held` names what constrains it (`""` free, `"path"` prescribed path,
    `"rate"` rate law, `"rule"` coordinate-eliminated constraint, `"by"` expression place)."""

    name: str
    place: object
    velocity: object
    mass: object = None
    held: str = ""
    origin: int = -1
    data: dict = field(default_factory=dict)


@dataclass(frozen=True)
class Anchor:
    """A fixed spatial reference point (`F.Vector`)."""

    name: str
    place: object


@dataclass(frozen=True)
class Part:
    """A term of L, constraint, non-variational part, subsystem, or apparatus record."""

    kind: str
    label: str = ""
    bodies: tuple = ()
    data: dict = field(default_factory=dict)
    origin: int = -1


@dataclass(frozen=True)
class ActionWorld:
    """Declarative representation of a physical world before backend lowering."""

    theory: str
    axes: int
    particles: tuple = ()
    anchors: tuple = ()
    terms: tuple = ()
    constraints: tuple = ()
    nonvariational: tuple = ()
    apparatus: tuple = ()
    bends: tuple = ()
    form: object = None
    coordinates: tuple = ()
    constants: tuple = ()
    precision: object = None
    subsystems: tuple = ()
    integrator: object = None

    def particle(self, name: str) -> Particle:
        return next(p for p in self.particles if p.name == name)

    @property
    def free(self) -> tuple[Particle, ...]:
        """Particles carrying dynamical degrees of freedom."""
        return tuple(p for p in self.particles if p.held in ("", "rule"))


def encode(world: ActionWorld) -> str:
    """Serialize `ActionWorld` to JSON text preserving every quantity's three binary64 numbers."""

    def value(v):
        if isinstance(v, dict) and "tree" in v:
            return v
        return None if v is None else F.encode_value(v)

    def part(p: Part) -> dict:
        return {
            "kind": p.kind,
            "label": p.label,
            "bodies": list(p.bodies),
            "data": {k: value(v) for k, v in p.data.items()},
        }

    return json.dumps(
        {
            "theory": world.theory,
            "axes": world.axes,
            "bends": list(world.bends),
            "particles": [
                {
                    "name": p.name,
                    "place": value(p.place),
                    "velocity": value(p.velocity),
                    "mass": value(p.mass),
                    "held": p.held,
                    "data": dict(p.data),
                }
                for p in world.particles
            ],
            "coordinates": [
                {"name": n, "start": value(a), "rate": value(b)}
                for n, a, b in world.coordinates
            ],
            "constants": [value(c) for c in world.constants],
            "anchors": [{"name": a.name, "place": value(a.place)} for a in world.anchors],
            "terms": [part(p) for p in world.terms],
            "constraints": [part(p) for p in world.constraints],
            "nonvariational": [part(p) for p in world.nonvariational],
            "subsystems": [part(p) for p in world.subsystems],
            "precision": world.precision,
            "integrator": world.integrator,
        }
    )


def decode(text: str) -> ActionWorld:
    """Deserialize JSON produced by `encode` back into an `ActionWorld`."""
    obj = json.loads(text)

    def value(v):
        if v is None or (isinstance(v, dict) and "tree" in v):
            return v
        return F.decode_value(v)

    def part(p: dict) -> Part:
        return Part(
            p["kind"],
            p["label"],
            tuple(p["bodies"]),
            {k: value(v) for k, v in p["data"].items()},
        )

    return ActionWorld(
        obj["theory"],
        obj["axes"],
        tuple(
            Particle(
                p["name"],
                value(p["place"]),
                value(p["velocity"]),
                value(p["mass"]),
                p["held"],
                data=p.get("data", {}),
            )
            for p in obj["particles"]
        ),
        tuple(Anchor(a["name"], value(a["place"])) for a in obj["anchors"]),
        tuple(part(p) for p in obj["terms"]),
        tuple(part(p) for p in obj["constraints"]),
        tuple(part(p) for p in obj["nonvariational"]),
        (),
        tuple(obj["bends"]),
        None,
        tuple((c["name"], value(c["start"]), value(c["rate"])) for c in obj.get("coordinates", [])),
        tuple(value(c) for c in obj.get("constants", [])),
        obj.get("precision"),
        tuple(part(p) for p in obj.get("subsystems", [])),
        obj.get("integrator"),
    )
