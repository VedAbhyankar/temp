"""The intermediate form of the scene language, version 1 (language_spec.md section 6, I1 to I5): plain data with
no Scene in it, and its JSON.

A checked program lowers to one Form (I1). Its calls are Scene method calls with their arguments by parameter name
(I2), in six phases (I3, the order is the lowering's and is not made here). Every number is exact: a quantity holds its
three binary64 numbers, each written in the JSON as Python's repr writes it, so the JSON reads back to the same bits (I4).
The JSON has one object with keys in the order of I1; a call's keys are method, phase, word, span, args (I5, ruled
on origin/language/next). Two forms are equal when their parsed JSON is equal.

Rules of this module, stated where a reading of section 6 was needed:
- an argument's "cause" key is written when the argument has a cause or is a default, and is left out otherwise
  (I5's example writes no cause for the name of the body, a value the program states as the construct's word);
- a param's range is the lower and upper ends of its quantity (I4 holds them in the value), so no second field.
- a question (B25b, W6 to W10) is a Question: its kind, its span, its label and its operands, each an I4 value, a
  Question, or a tuple of Questions; the JSON writes the kind and the operands under their names, in the order given.

Standard library and mathematics/quantity only: this module imports no Scene and no physics.
"""

import json
import math
import re
from dataclasses import dataclass, field

from mathematics.quantity import Dimension, Quantity

VERSION = 1  # I1: the language version
PHASES = (1, 2, 3, 4, 5, 6)  # I3
_SPAN = re.compile(r"^(.+):(\d+):(\d+)-(\d+)$")  # E1 as text: FILE:LINE:FIRST-LAST (I5)
_SHA256 = re.compile(r"^[0-9a-f]{64}$")


def _is_int(n):
    return isinstance(n, int) and not isinstance(n, bool)


def _check_span(span):
    m = _SPAN.match(span)
    if m is None or int(m.group(2)) < 1 or int(m.group(3)) < 1 or int(m.group(4)) < int(m.group(3)):
        raise ValueError(f"a span is FILE:LINE:FIRST-LAST with the columns in order, not {span!r} (E1)")
    return span


def _check_sha(sha):
    if not _SHA256.match(sha):
        raise ValueError(f"a SHA-256 hash is 64 lower-case hex digits, not {sha!r} (D20)")
    return sha


# --- values (I4) -------------------------------------------------------------------------------------------------------


@dataclass(frozen=True)
class QuantityValue:
    """A quantity: its value and its two ends (binary64), its dimension's five exponents, and its angle exponent (S11).

    The ends are checked by Quantity.from_ends, the engine's own check (A0.8, A0.2)."""

    value: float
    lower: float
    upper: float
    dimension: tuple = (0, 0, 0, 0, 0)  # length, time, mass, temperature, current
    angle: int = 0

    def __post_init__(self):
        object.__setattr__(self, "dimension", tuple(self.dimension))
        if len(self.dimension) != 5 or not all(_is_int(e) for e in self.dimension):
            raise ValueError(f"a dimension is five whole exponents, not {self.dimension!r} (I4)")
        if not _is_int(self.angle):
            raise ValueError(f"an angle exponent is a whole number, not {self.angle!r} (S11)")
        self.to_quantity()  # the engine's check of the ends

    def to_quantity(self):
        """The engine quantity this value is: Quantity.from_ends, the same three numbers (I4)."""
        length, time, mass, temperature, current = self.dimension
        dimension = Dimension(length, time, mass=mass, temperature=temperature, current=current)
        return Quantity.from_ends(self.value, self.lower, self.upper, dimension)


@dataclass(frozen=True)
class Text:
    text: str


@dataclass(frozen=True)
class Count:
    n: int


@dataclass(frozen=True)
class Switch:
    on: bool


@dataclass(frozen=True)
class Word:
    word: str  # the Scene's string, through the table's engine column, e.g. "velocity verlet" (note 161)


@dataclass(frozen=True)
class Reference:
    kind: str  # the kind of the named thing, e.g. "body"
    name: str  # the program's name; the lowering turns it into the Scene's id when it makes the call


@dataclass(frozen=True)
class Vector:
    components: tuple  # QuantityValue each


@dataclass(frozen=True)
class Pair:
    """A range of two quantities (W3): a bend's `0 to 2`, its lower and upper ends in the bend's own unit."""

    low: QuantityValue
    high: QuantityValue


@dataclass(frozen=True)
class Build:
    """A builder and its arguments (K3, W1's `build` and `build_args`): the engine object a Scene call takes (a path) is
    made by the builder, named by its dotted path, from the arguments by parameter name, each an I4 value. The run
    calls the builder; the form holds the call's data only."""

    builder: str
    args: dict  # parameter name -> value (I4)


@dataclass(frozen=True)
class Anchor:
    """A joint's anchor (K11, section 2.8's `<anchor>`): a body and an offset from its centre. The run takes the body's
    place as it was made (its x) plus the offset, a place now (A8.15); offset None where the program states none."""

    reference: Reference
    offset: object = None  # a Vector, or None


@dataclass(frozen=True)
class Record:
    """A dataset's record as it enters a scene (D13): its key, its label, and the quantity it enters as."""

    key: str
    label: str
    quantity: QuantityValue


def _encode_quantity(q):
    return {
        "quantity": [repr(q.value), repr(q.lower), repr(q.upper)],
        "dimension": list(q.dimension),
        "angle": q.angle,
    }


def _decode_float(s):
    if not isinstance(s, str):
        raise ValueError(f"a binary64 number is written as a string (I5), not {s!r}")
    return float(s)


def _decode_quantity(obj):
    _keys(obj, ("quantity", "dimension", "angle"), "a quantity")
    ends = obj["quantity"]
    if not isinstance(ends, list) or len(ends) != 3:
        raise ValueError(f"a quantity holds its value, lower and upper ends, not {ends!r} (I4)")
    value, lower, upper = (_decode_float(s) for s in ends)
    return QuantityValue(value, lower, upper, tuple(obj["dimension"]), obj["angle"])


def encode_value(v):
    """The JSON object of a value (I4): one key naming its kind."""
    if isinstance(v, QuantityValue):
        return _encode_quantity(v)
    if isinstance(v, Text):
        return {"text": v.text}
    if isinstance(v, Count):
        return {"count": v.n}
    if isinstance(v, Switch):
        return {"switch": "on" if v.on else "off"}
    if isinstance(v, Word):
        return {"word": v.word}
    if isinstance(v, Reference):
        return {"reference": {"kind": v.kind, "name": v.name}}
    if isinstance(v, Vector):
        return {"vector": [_encode_quantity(c) for c in v.components]}
    if isinstance(v, Pair):
        return {"pair": {"low": _encode_quantity(v.low), "high": _encode_quantity(v.high)}}
    if isinstance(v, Record):
        return {"record": {"key": v.key, "label": v.label, "quantity": _encode_quantity(v.quantity)}}
    if isinstance(v, Build):
        return {"build": {"builder": v.builder, "args": {name: encode_value(x) for name, x in v.args.items()}}}
    if isinstance(v, Anchor):
        offset = None if v.offset is None else encode_value(v.offset)
        return {"anchor": {"reference": {"kind": v.reference.kind, "name": v.reference.name}, "offset": offset}}
    raise TypeError(f"not a value of I4: {v!r}")


def decode_value(obj):
    """A value read back from its JSON object (I4), refused with ValueError where the object is not one."""
    if not isinstance(obj, dict) or len(obj) == 0:
        raise ValueError(f"a value is a JSON object with its kind as a key, not {obj!r}")
    kind = next(iter(obj))
    if kind == "quantity":
        return _decode_quantity(obj)
    if kind == "text":
        _keys(obj, ("text",), "a text")
        return Text(obj["text"])
    if kind == "count":
        _keys(obj, ("count",), "a count")
        if not _is_int(obj["count"]):
            raise ValueError(f"a count is an integer, not {obj['count']!r}")
        return Count(obj["count"])
    if kind == "switch":
        _keys(obj, ("switch",), "a switch")
        if obj["switch"] not in ("on", "off"):
            raise ValueError(f"a switch is on or off, not {obj['switch']!r}")
        return Switch(obj["switch"] == "on")
    if kind == "word":
        _keys(obj, ("word",), "a word")
        return Word(obj["word"])
    if kind == "reference":
        _keys(obj, ("reference",), "a reference")
        _keys(obj["reference"], ("kind", "name"), "a reference")
        return Reference(obj["reference"]["kind"], obj["reference"]["name"])
    if kind == "vector":
        _keys(obj, ("vector",), "a vector")
        return Vector(tuple(_decode_quantity(c) for c in obj["vector"]))
    if kind == "pair":
        _keys(obj, ("pair",), "a pair")
        _keys(obj["pair"], ("low", "high"), "a pair")
        return Pair(_decode_quantity(obj["pair"]["low"]), _decode_quantity(obj["pair"]["high"]))
    if kind == "record":
        _keys(obj, ("record",), "a record")
        r = obj["record"]
        _keys(r, ("key", "label", "quantity"), "a record")
        return Record(r["key"], r["label"], _decode_quantity(r["quantity"]))
    if kind == "build":
        _keys(obj, ("build",), "a build")
        _keys(obj["build"], ("builder", "args"), "a build")
        return Build(obj["build"]["builder"], {name: decode_value(x) for name, x in obj["build"]["args"].items()})
    if kind == "anchor":
        _keys(obj, ("anchor",), "an anchor")
        _keys(obj["anchor"], ("reference", "offset"), "an anchor")
        ref = obj["anchor"]["reference"]
        _keys(ref, ("kind", "name"), "an anchor's reference")
        offset = obj["anchor"]["offset"]
        return Anchor(Reference(ref["kind"], ref["name"]), None if offset is None else decode_value(offset))
    raise ValueError(f"a value's kind is one of the I4 kinds, not {kind!r}")


def _keys(obj, expected, what):
    """The object's keys are exactly the expected ones (any other key is refused)."""
    if not isinstance(obj, dict) or set(obj) != set(expected):
        found = sorted(obj) if isinstance(obj, dict) else obj
        raise ValueError(f"{what} has the keys {sorted(expected)}, not {found!r}")


# --- calls (I2) and the form (I1) --------------------------------------------------------------------------------------


@dataclass(frozen=True)
class Argument:
    """One argument of a call (I2): its value, its written cause, its span, and the index of its default record."""

    value: object
    cause: str = None
    span: str = None
    default: int = None

    def __post_init__(self):
        if self.span is not None:
            _check_span(self.span)


@dataclass(frozen=True)
class Call:
    """A Scene method call (I2). Its keys in the JSON are method, phase, word, span, args (I5)."""

    method: str
    phase: int
    word: str
    span: str
    args: dict = field(default_factory=dict)  # parameter name -> Argument

    def __post_init__(self):
        if self.phase not in PHASES:
            raise ValueError(f"a call stands in phase 1 to 6 (I3), not {self.phase!r}")
        _check_span(self.span)


def _encode_arg(a):
    obj = {"value": encode_value(a.value)}
    if a.cause is not None or a.default is not None:
        obj["cause"] = a.cause
    if a.span is not None:
        obj["span"] = a.span
    if a.default is not None:
        obj["default"] = a.default
    return obj


def _decode_arg(obj):
    if not isinstance(obj, dict) or "value" not in obj or not set(obj) <= {"value", "cause", "span", "default"}:
        raise ValueError(f"an argument holds value, and cause, span or default, not {obj!r} (I2)")
    return Argument(
        decode_value(obj["value"]), obj.get("cause"), obj.get("span"), obj.get("default")
    )


def encode_call(c):
    return {
        "method": c.method,
        "phase": c.phase,
        "word": c.word,
        "span": c.span,
        "args": {name: _encode_arg(a) for name, a in c.args.items()},
    }


def decode_call(obj):
    _keys(obj, ("method", "phase", "word", "span", "args"), "a call")
    return Call(
        obj["method"],
        obj["phase"],
        obj["word"],
        obj["span"],
        {name: _decode_arg(a) for name, a in obj["args"].items()},
    )


@dataclass(frozen=True)
class Source:
    """The program's path and the hash of its text, and each part's path and hash (D20, I1)."""

    path: str
    sha256: str
    parts: tuple = ()  # Source each, with the part's own path and hash

    def __post_init__(self):
        _check_sha(self.sha256)
        for p in self.parts:
            _check_sha(p.sha256)


@dataclass(frozen=True)
class TierUse:
    """A construct that needs a tier above 0 (I1): its word, its span, its tier and its assumption. The tier is a label
    of the ladder (S30), `"5"` or `"11a"`."""

    word: str
    span: str
    tier: str
    assumption: str

    def __post_init__(self):
        _check_span(self.span)


@dataclass(frozen=True)
class Tier:
    """The tiers of a program (I1), each a label of the ladder (S30): the one stated, or None, and the one needed."""

    stated: str = None  # the tier the program states, or None
    needed: str = "0"  # the tier the program needs
    uses: tuple = ()  # TierUse each


@dataclass(frozen=True)
class Param:
    """A param (I1): its name, its value with its range (the quantity's ends), and its text after `as`."""

    name: str
    value: object
    text: str = None


@dataclass(frozen=True)
class Watch:
    label: str
    call: int  # the index of the call that made it (I1)


@dataclass(frozen=True)
class Default:
    """A default record (S35): the construct and slot it fills, its value, its assumption and its sentence."""

    construct: str
    slot: str
    value: object
    assumption: str
    sentence: str


@dataclass(frozen=True)
class Question:
    """One question's checked tree (W6 to W10, B25b): its kind ("window", "at", "at_each", "extreme", "compare"), its
    span (FILE:LINE:FIRST-LAST), its label (the `name =` of the ask, or None), and its operands by name, each an I4
    value, a Question, or a tuple of Questions (section 6.1's `questions`)."""

    kind: str
    span: str
    label: object = None
    args: dict = field(default_factory=dict)


@dataclass(frozen=True)
class Shot:
    """A shot of the film (S60, S61): its layout word, the scene's clock it runs from and to (quantities in seconds),
    and the seconds of film it lasts, as a float's `repr`."""

    layout: str
    start: QuantityValue
    end: QuantityValue
    seconds: str
    span: str


@dataclass(frozen=True)
class Caption:
    """A caption (S63): the film time it begins at (a quantity in seconds) and its text."""

    at: QuantityValue
    text: str
    span: str


@dataclass(frozen=True)
class Still:
    """A still (S63): the film time it is saved at (a quantity in seconds)."""

    at: QuantityValue
    span: str


@dataclass(frozen=True)
class Film:
    """The film section of a form (I1): presentation, no Scene call. `fps` and `size` are None where the program states
    none (the renderer's defaults stand); the shots, captions and stills are in the program's order."""

    fps: int = None
    size: tuple = None  # (width, height) in pixels
    shots: tuple = ()
    captions: tuple = ()
    stills: tuple = ()


def _encode_film(f):
    if f is None:
        return None
    return {
        "fps": f.fps,
        "size": list(f.size) if f.size is not None else None,
        "shots": [{"layout": s.layout, "from": encode_value(s.start), "to": encode_value(s.end),
                   "seconds": s.seconds, "span": _check_span(s.span)} for s in f.shots],
        "captions": [{"at": encode_value(c.at), "text": c.text, "span": _check_span(c.span)} for c in f.captions],
        "stills": [{"at": encode_value(s.at), "span": _check_span(s.span)} for s in f.stills],
    }


def _decode_film(obj):
    if obj is None:
        return None
    _keys(obj, ("fps", "size", "shots", "captions", "stills"), "a film")
    return Film(
        obj["fps"], tuple(obj["size"]) if obj["size"] is not None else None,
        tuple(Shot(s["layout"], decode_value(s["from"]), decode_value(s["to"]), s["seconds"], _check_span(s["span"]))
              for s in _each(obj["shots"], "shots")),
        tuple(Caption(decode_value(c["at"]), c["text"], _check_span(c["span"]))
              for c in _each(obj["captions"], "captions")),
        tuple(Still(decode_value(s["at"]), _check_span(s["span"])) for s in _each(obj["stills"], "stills")),
    )


@dataclass(frozen=True)
class Form:
    """The intermediate form of one program (I1), its questions included (B25b)."""

    source: Source
    header: dict = field(default_factory=dict)  # annotation name -> value, or a tuple of values
    tier: Tier = field(default_factory=Tier)
    axes: int = 1  # S34
    params: tuple = ()  # Param each
    member: dict = field(default_factory=dict)  # for a member of a sweep's family (W3): param name -> value
    calls: tuple = ()  # Call each, in the order made (I3)
    watches: tuple = ()  # Watch each
    questions: tuple = ()  # Question each, in the program's order (W6 to W10)
    defaults: tuple = ()  # Default each
    film: Film = None  # the film statements, presentation only; None where the program has none (S60 to S64)

    def __post_init__(self):
        if any(not isinstance(q, Question) for q in self.questions):
            raise ValueError("a form's questions are Question values (B25b), each checked by its lowering")
        if not _is_int(self.axes) or self.axes < 1:
            raise ValueError(f"a scene has one or more axes (S34), not {self.axes!r}")


def _encode_header_item(v):
    if isinstance(v, tuple):
        return [encode_value(x) for x in v]
    return encode_value(v)


def _decode_header_item(obj):
    if isinstance(obj, list):
        return tuple(decode_value(x) for x in obj)
    return decode_value(obj)


def encode_form(f):
    """The form as one JSON-ready object, its keys in the order of I1."""
    return {
        "version": VERSION,
        "source": _encode_source(f.source),
        "header": {name: _encode_header_item(v) for name, v in f.header.items()},
        "tier": {
            "stated": f.tier.stated,
            "needed": f.tier.needed,
            "uses": [
                {"word": u.word, "span": u.span, "tier": u.tier, "assumption": u.assumption} for u in f.tier.uses
            ],
        },
        "axes": f.axes,
        "params": [
            {"name": p.name, "value": encode_value(p.value), "text": p.text} for p in f.params
        ],
        "member": {name: encode_value(v) for name, v in f.member.items()},
        "calls": [encode_call(c) for c in f.calls],
        "watches": [{"label": w.label, "call": w.call} for w in f.watches],
        "questions": [encode_question(q) for q in f.questions],
        "defaults": [
            {
                "construct": d.construct,
                "slot": d.slot,
                "value": encode_value(d.value),
                "assumption": d.assumption,
                "sentence": d.sentence,
            }
            for d in f.defaults
        ],
        "film": _encode_film(f.film),
    }


def _encode_operand(v):
    """A question's operand (B25b): a Question, a tuple of them, or an I4 value."""
    if isinstance(v, Question):
        return {"question": encode_question(v)}
    if isinstance(v, tuple):
        return {"questions": [encode_question(q) for q in v]}
    return encode_value(v)


def _decode_operand(obj):
    if isinstance(obj, dict) and "question" in obj:
        return decode_question(obj["question"])
    if isinstance(obj, dict) and "questions" in obj:
        return tuple(decode_question(q) for q in _each(obj["questions"], "questions"))
    return decode_value(obj)


def encode_question(q):
    """One question's JSON object: its kind, span, label and operands, in that order (I5, B25b)."""
    return {
        "kind": q.kind,
        "span": _check_span(q.span),
        "label": q.label,
        "args": {name: _encode_operand(v) for name, v in q.args.items()},
    }


def decode_question(obj):
    """One question read back from its JSON object, every key checked (ValueError where it is not a question)."""
    _keys(obj, ("kind", "span", "label", "args"), "a question")
    if not isinstance(obj["kind"], str):
        raise ValueError(f"a question's kind is a word, not {obj['kind']!r}")
    return Question(obj["kind"], _check_span(obj["span"]), obj["label"],
                    {name: _decode_operand(v) for name, v in obj["args"].items()})


def _encode_source(s):
    obj = {"path": s.path, "sha256": s.sha256}
    obj["parts"] = [_encode_source(p) for p in s.parts]
    return obj


def _decode_source(obj):
    _keys(obj, ("path", "sha256", "parts"), "a source")
    return Source(obj["path"], obj["sha256"], tuple(_decode_source(p) for p in obj["parts"]))


def decode_form(obj):
    """The form read back from its JSON object, every key checked (ValueError where it is not a form)."""
    _keys(obj, ("version", "source", "header", "tier", "axes", "params", "member", "calls", "watches", "questions",
                "defaults", "film"), "a form")
    if obj["version"] != VERSION:
        raise ValueError(f"this reader reads version {VERSION} of the language, not {obj['version']!r}")
    t = obj["tier"]
    _keys(t, ("stated", "needed", "uses"), "a tier")
    tier = Tier(
        t["stated"],
        t["needed"],
        tuple(TierUse(u["word"], u["span"], u["tier"], u["assumption"]) for u in _each(t["uses"], "uses")),
    )
    return Form(
        source=_decode_source(obj["source"]),
        header={name: _decode_header_item(v) for name, v in obj["header"].items()},
        tier=tier,
        axes=obj["axes"],
        params=tuple(Param(p["name"], decode_value(p["value"]), p["text"]) for p in _each(obj["params"], "params")),
        member={name: decode_value(v) for name, v in obj["member"].items()},
        calls=tuple(decode_call(c) for c in _each(obj["calls"], "calls")),
        watches=tuple(Watch(w["label"], w["call"]) for w in _each(obj["watches"], "watches")),
        questions=tuple(decode_question(q) for q in _each(obj["questions"], "questions")),
        defaults=tuple(
            Default(d["construct"], d["slot"], decode_value(d["value"]), d["assumption"], d["sentence"])
            for d in _each(obj["defaults"], "defaults")
        ),
        film=_decode_film(obj["film"]),
    )


def _each(items, what):
    if not isinstance(items, list):
        raise ValueError(f"{what} is a list, not {items!r}")
    return items


def form_to_json(form, indent=None):
    """The form's JSON text (I5). `world.py lower` prints it with indent 2."""
    return json.dumps(encode_form(form), indent=indent, ensure_ascii=False)


def form_from_json(text):
    """The form read back from its JSON text."""
    return decode_form(json.loads(text))


def call_to_json(call, indent=None):
    """One call's JSON text, as I5 shows it in its example."""
    return json.dumps(encode_call(call), indent=indent, ensure_ascii=False)
