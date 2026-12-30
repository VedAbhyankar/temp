"""The film of a program (sections 3.9 and 6.1 of docs/project/plans/language_spec.md, rules S60 to S64, note 153).

A film is presentation: the program's `film`, `shot`, `caption` and `still` statements say how a run is shown, and they
change no Scene call. This module holds what the checker, the lowering and the renderers share, in the standard
library only:

- LAYOUTS: the words a shot's `layout` takes, each one identifier (viz/film/layouts.py names them in prose, with
  spaces; tests/test_language_film.py keeps the two lists one);
- DEFAULTS: the frame rate and the size of a film that states none;
- film_dict(form, end_clock): the dict viz/film/recorder.py takes, from a form's `film` section, or the default film
  where the form has none: one `plane` shot over the whole run, 10 s of film;
- read_view(block, value, name_of): the view lines of a `space` shot (camera, frame, split, table, plot), read from the
  shot's block into a plain dict, with the problems found; the checker and the lowering share it;
- caption_quotes(text): the live readings a caption quotes, `{Muon.F}`, and READINGS, the words a quote takes.

A `space` shot replays a run that is made once, before the film (the 3D back end, viz/film/space.py), so its clock
need not follow the shot before it (S61 holds for the other layouts). A shot drawn in the rest frame of a body has the
clock of that frame: each event (t, x) of the lab is drawn at t' = gamma (t - V (x - x0) / c^2), where V is the
body's velocity at its start and x0 its start place, so simultaneity follows the frame (A13.21).
"""

from __future__ import annotations

import re

LAYOUTS = ("plane", "clock", "field_cinema", "field3d", "heat_engine", "gas_blast", "light", "reversed_gas",
           "slinky", "slinky_weight", "space", "levels")
SPACE = "space"  # the 3D layout: its shots take view lines
LEVELS = "levels"  # the energy ladder of an atom as a constant of nature is swept (viz/film/levels.py): view lines too
FIELD3D = "field3d"  # the 3D OpenGL field-surface layout (viz/film/mesh_cinema.py): view lines supported
VIEW_LAYOUTS = (SPACE, LEVELS, FIELD3D)  # the layouts whose shots take view lines
DEFAULTS = {"fps": 60, "size": (1920, 1080)}
DEFAULT_SECONDS = 24.0


def layout_name(word: str) -> str:
    """The layout's name in viz/film/layouts.py: a word of LAYOUTS with its underscores as spaces."""
    return word.replace("_", " ")


def film_length(film) -> float:
    """The film's length in seconds (S63): the sum of its shots' seconds, or the default film's where it has no shot."""
    return sum(float(shot.seconds) for shot in film.shots) if film.shots else DEFAULT_SECONDS


def film_dict(form, end_clock: float) -> dict:
    """The film the recorder takes. `end_clock` is the scene's clock at the end of the run, in seconds, which the
    default shot runs to; a form with shots has its own clocks."""
    film = form.film
    fps, size = DEFAULTS["fps"], DEFAULTS["size"]
    captions, stills = [], []
    if film is not None:
        fps = film.fps if film.fps is not None else fps
        size = film.size if film.size is not None else size
        captions = [(c.at.value, c.text) for c in film.captions]
        stills = [s.at.value for s in film.stills]
    if film is None or not film.shots:
        shots = [{"layout": "plane", "clock": (0.0, float(end_clock)), "seconds": DEFAULT_SECONDS}]
    else:
        shots = [{"layout": layout_name(s.layout), "clock": (s.start.value, s.end.value), "seconds": float(s.seconds),
                  "view": getattr(s, "view", None)} for s in film.shots]
    return {"fps": fps, "size": tuple(size), "shots": shots, "captions": captions, "stills": stills}


# --- the view lines of a space shot ----------------------------------------------------------------------------------

VIEW_WORDS = ("camera", "frame", "split", "table", "plot", "seen", "box", "wheel", "dial", "shape", "pulse", "hbar",
              "alpha")
CAMERA_MOVES = ("orbit", "follow", "look_at", "ease", "ride")
SHAPES = ("box",)  # the kinds a `shape` line draws, fixed in the lab
MATERIALS = ("brick", "stone", "concrete", "glass", "steel", "red", "blue", "yellow", "green", "cream", "white", "dark",
             "brass", "asphalt", "pavement", "grass", "rail", "wood")  # surface colours (viz/film/shapes.py)
EASES = ("in", "out", "in_out")
_LINE_WORDS = ("radius", "from", "to", "elevation", "offset", "of", "lab", "rest", "frames", "centre", "by", "material",
               "windows", "lamps", "turn", "toward", "fov")  # not a body's name
READINGS = {
    "F": "the push on a test charge now, in the lab, N (binary64 estimate)",
    "F_lab": "the push on a test charge at its start in the lab, N, proven range",
    "F_rest": "the push on a test charge at its start in its rest frame, N, proven range",
    "ratio": "F_rest / (gamma F_lab) at the start, proven range",
    "gamma": "gamma of the test charge's start speed",
    "r": "the distance of a test charge from the wire's axis now, m",
    "net": "the net charge per metre of a wire in the shot's frame, C/m",
    "ion_spacing": "the spacing of a wire's ion rings in the shot's frame, m",
    "electron_spacing": "the spacing of a wire's electrons in the shot's frame, m",
    "contraction": "1 - 1/gamma of a wire's drift, the share a moving spacing shrinks by",
    # a particle of an action world (decision S4, viz/film/bodies.py), at the frame's clock
    "speed": "a particle's or a charge's speed now, m/s (a particle's from the run's logged places)",
    "distance": "a particle's distance now from the world's heaviest particle, m",
    "closest": "a particle's least distance from the heaviest particle over the whole run, m",
    "theory": "the theory a particle is stepped in now, with its margin (an adaptive world)",
    # a charge in fixed sources (viz/film/bodies_space.py, simulation/observables/gyration_readings.py), at the shot's clock
    "mu": "a charge's magnetic moment m v_perp^2 / (2 |B|) now, J/T",
    "v_parallel": "a charge's velocity along B now, m/s",
    "v_perp": "a charge's speed across B now, m/s",
    "pitch": "the angle between a charge's velocity and B now, deg",
    "B": "|B| at a charge now, T",
    "r_L": "a charge's gyroradius m v_perp / (|q| |B|) now, m",
    "turns": "the turning points a charge has passed (sign changes of v_parallel) by now",
    "mu_ratio": "a charge's mu now over its mu at the start",
    "mu_drift": "the spread of mu over a charge's turning points so far, over their mean",
    "loss_cone": "the loss cone's half-angle on a charge's line of force at its start, deg",
    "mirror_ratio": "B_m / B_0 on a charge's line of force at its start (the weaker mirror)",
    "fate": "held or lost: whether a charge's guiding centre lies past a mirror now",
    "L_swing": "the largest change of a charge's m r x v about a pole along the symmetry axis, kg m^2/s",
    "J_drift": "the largest change of m r x v plus the field's angular momentum along the axis, kg m^2/s",
}
PLOT_READINGS = ("t", "x", "y", "z", "v_parallel", "v_perp", "mu", "mu_ratio", "B", "pitch", "speed", "r_L")
_QUOTE = re.compile(r"\{(?:'([^'{}]+)'|([A-Za-z_][A-Za-z0-9_ ]*))\.([A-Za-z_][A-Za-z0-9_]*)\}")


def caption_quotes(text: str):
    """The quotes of a caption's text, [(name, reading)], in order: `{Muon.F}` gives ("Muon", "F"), and a name in
    single quotes, `{'Electron, 55°'.mu}`, gives ("Electron, 55°", "mu") (a caption is itself in double quotes)."""
    return [(m.group(1) or m.group(2), m.group(3)) for m in _QUOTE.finditer(text)]


def replace_quotes(text: str, value_of) -> str:
    """The caption's text with each quote replaced by value_of(name, reading), a string; None keeps the quote."""

    def one(m):
        found = value_of(m.group(1) or m.group(2), m.group(3))
        return m.group(0) if found is None else found

    return _QUOTE.sub(one, text)


def _items(construct):
    """A view line's items as (kind, text or expression, span): kind "w" a word, "c" a connective, "e" a value."""
    found = []
    for item in construct.phrase.items:
        if item.word is not None:
            found.append(("w", item.word.text, item.span))
        elif item.connective is not None:
            found.append(("c", item.connective.text, item.span))
        else:
            found.append(("e", item.expression, item.span))
    return found


class _Line:
    """A cursor over one view line's items; each reader returns None and records a problem where the line breaks."""

    def __init__(self, construct, value, name_of, problems):
        self.items, self.k = _items(construct), 0
        self.value, self.name_of, self.problems = value, name_of, problems
        self.span = construct.span

    def where(self):
        return self.items[self.k][2] if self.k < len(self.items) else self.span

    def fail(self, message):
        self.problems.append((self.where(), message))
        return None

    def word(self, *words):
        if self.k < len(self.items) and self.items[self.k][0] in "wc" and self.items[self.k][1] in words:
            self.k += 1
            return self.items[self.k - 1][1]
        return None

    def need(self, *words):
        found = self.word(*words)
        return found if found is not None else self.fail(f"expected {' or '.join(words)}")

    def quantity(self, kind, what):
        if self.k >= len(self.items) or self.items[self.k][0] != "e":
            return self.fail(f"expected {what}")
        expr = self.items[self.k][1]
        self.k += 1
        got = self.value(expr)
        if got is None:
            return None
        if got[0] != kind:
            return self.fail(f"{what} is {kind_words(kind)}; found {kind_words(got[0])}")
        return got[1]

    def target(self, what):
        """A body by its name (quoted, or bare as the printer writes it), or a point, a vector of lengths."""
        if self.k < len(self.items) and self.items[self.k][0] == "w" and self.items[self.k][1] not in _LINE_WORDS:
            self.k += 1
            return {"body": self.items[self.k - 1][1]}
        if self.k >= len(self.items) or self.items[self.k][0] != "e":
            return self.fail(f"expected {what}: a body's name or a point")
        expr = self.items[self.k][1]
        name = self.name_of(expr)
        if name is not None:
            self.k += 1
            return {"body": name}
        point = self.quantity("place", what)
        return None if point is None else {"point": list(point)}

    def name(self, what, among):
        """One word of `among`, else a problem naming them."""
        found = self.word(*among)
        return found if found is not None else self.fail(f"expected {what}: one of {', '.join(among)}")

    def finish(self, part):
        """The words that may close a box or a shape line: material WORD, windows, lamps."""
        while self.k < len(self.items):
            if self.word("material"):
                part["material"] = self.name("a material", MATERIALS)
            elif self.word("windows"):
                part["windows"] = True
            elif self.word("lamps"):
                part["lamps"] = True
            else:
                return
        return

    def frame(self):
        if self.word("lab"):
            return {"kind": "lab"}
        if self.word("rest"):
            if self.need("of") is None:
                return None
            body = self.target("the body whose rest frame it is")
            if body is None or "body" not in body:
                return self.fail("a rest frame is a body's") if body is not None else None
            return {"kind": "rest", "of": body["body"]}
        return self.fail("expected lab or rest of a body")

    def end(self):
        if self.k < len(self.items):
            self.fail("the line goes on past its form")


def kind_words(kind):
    """Human-readable noun phrase describing a film-shot value kind (length, angle, time, place, action, number)."""
    return {"length": "a length", "angle": "an angle", "time": "a time", "place": "a vector of lengths",
            "action": "an action (J s)", "number": "a number"}.get(kind, kind)


def read_view(block, value, name_of):
    """The view of a space shot from its block: (view, problems). `value(expr)` gives (kind, number or tuple) with
    kind "length", "angle", "time" or "place", numbers in SI units and angles in radians, or None where the value is
    not known; `name_of(expr)` gives a quoted name's text or None. problems: [(span, message)].

    The lines: camera orbit around TARGET radius LENGTH from ANGLE to ANGLE [elevation ANGLE to ANGLE];
    camera follow TARGET [offset PLACE]; camera look_at TARGET; camera ease in | out | in_out;
    frame lab | rest of BODY | lab to rest of BODY; split FRAME | FRAME; split world FILE | world FILE (two programs
    side by side, each in its half, at one clock; a later shot keeps the pair); table frames of BODY;
    plot READING over READING (PLOT_READINGS: an inset of each charge's first reading over the second, up to the
    clock); hbar ACTION (the shot's run made at this hbar, A14a.20); alpha from NUMBER to NUMBER (a levels shot's
    sweep of the fine-structure constant, A16b.4); seen from PLACE (an action world as light shows it at PLACE, beside the lab: each body where its light
    left it, its colour by the Doppler factor, its clock as read there); box BODY by PLACE (the body drawn as a box of
    those sides in its own frame, contracted in the lab and turned in the light, Terrell 1959).

    The scene lines: seen from TARGET [offset PLACE] [toward PLACE] [fov ANGLE] (a body as the observer rides it, the
    eye at the offset, facing `toward`); box BODY by PLACE [centre PLACE] [material WORD] [windows] [lamps] (one of the
    boxes a body carries, its centre at the offset); wheel BODY centre PLACE radius LENGTH [material WORD] (a spoked
    wheel across the body's y axis that rolls with it); dial BODY centre PLACE radius LENGTH turn TIME [material WORD]
    (a clock face toward -y whose hand turns once in TIME of the body's proper time); shape box centre PLACE by PLACE
    [material WORD] [windows] (a box fixed in the lab); camera ride (the left eye at the observer's)."""
    view = {"frame": {"from": {"kind": "lab"}, "to": None}, "split": None, "camera": [], "ease": None, "table": None,
            "plot": None, "seen": None, "boxes": {}, "parts": [], "shapes": [], "pulses": [],
            "hbar": None, "alpha": None, "worlds": None}
    problems: list = []
    for construct in block.constructs:
        word = construct.word.text
        line = _Line(construct, value, name_of, problems)
        if word not in VIEW_WORDS:
            problems.append((construct.word.span, f"a shot's view line is one of {', '.join(VIEW_WORDS)}; found {word}"))
            continue
        if word == "camera":
            move = line.need(*CAMERA_MOVES)
            if move == "orbit":
                if line.need("around") is None:
                    continue
                around = line.target("the place the camera orbits")
                if around is None or line.need("radius") is None:
                    continue
                radius = line.quantity("length", "an orbit's radius")
                if radius is None or line.need("from") is None:
                    continue
                a = line.quantity("angle", "an orbit's first bearing")
                if a is None or line.need("to") is None:
                    continue
                b = line.quantity("angle", "an orbit's last bearing")
                elevation = None
                if b is not None and line.word("elevation"):
                    e0 = line.quantity("angle", "an elevation")
                    if e0 is not None and line.need("to") is not None:
                        e1 = line.quantity("angle", "an elevation")
                        elevation = None if e1 is None else [e0, e1]
                if b is not None:
                    view["camera"].append({"move": "orbit", "around": around, "radius": radius, "from": a, "to": b,
                                           "elevation": elevation})
            elif move == "follow":
                body = line.target("the body the camera follows")
                offset = None
                if body is not None and line.word("offset", "from"):
                    offset = line.quantity("place", "the eye's place from the body")
                if body is not None:
                    view["camera"].append({"move": "follow", "target": body,
                                           "offset": None if offset is None else list(offset)})
            elif move == "look_at":
                at = line.target("the place the camera looks at")
                if at is not None:
                    view["camera"].append({"move": "look_at", "target": at})
            elif move == "ride":
                view["camera"].append({"move": "ride"})
            elif move == "ease":
                how = line.need(*EASES)
                if how is not None:
                    view["ease"] = how
        elif word == "frame":
            first = line.frame()
            second = None
            if first is not None and line.word("to"):
                second = line.frame()
            if first is not None:
                view["frame"] = {"from": first, "to": second}
        elif word == "split" and line.word("world"):  # two programs side by side at one clock (render.py)
            left = line.target("the left world: a program's file")
            if left is not None and "body" in left and line.need("|") is not None and line.need("world") is not None:
                right = line.target("the right world: a program's file")
                if right is not None and "body" in right:
                    view["worlds"] = [left["body"], right["body"]]
        elif word == "split":
            left = line.frame()
            if left is not None and line.need("|") is not None:
                right = line.frame()
                if right is not None:
                    view["split"] = [left, right]
        elif word == "seen":
            if line.need("from") is not None:
                at = line.target("the observer: a body or a place")
                if at is not None:
                    seen = {"at": at, "offset": None, "toward": None, "fov": None}
                    while line.k < len(line.items):
                        if line.word("offset"):
                            got = line.quantity("place", "the eye's place from the body")
                            seen["offset"] = None if got is None else list(got)
                        elif line.word("toward"):
                            got = line.quantity("place", "the direction the observer faces, a vector of lengths")
                            seen["toward"] = None if got is None else list(got)
                        elif line.word("fov"):
                            seen["fov"] = line.quantity("angle", "the observer's field of view")
                        else:
                            break
                    view["seen"] = seen
        elif word in ("box", "wheel", "dial"):
            body = line.target(f"the body that carries the {word}")
            if body is not None and "body" not in body:
                line.fail(f"a {word} line is a body's; a fixed box is a `shape box` line")
            elif body is not None:
                part = {"kind": word, "body": body["body"], "at": [0.0, 0.0, 0.0], "material": None,
                        "windows": False, "lamps": False}
                if word == "box":
                    if line.need("by") is None:
                        continue
                    part["sides"] = line.quantity("place", "the box's sides, a vector of lengths")
                    if part["sides"] is None:
                        continue
                    part["sides"] = list(part["sides"])
                    if line.word("centre"):
                        got = line.quantity("place", "the box's centre from the body, a vector of lengths")
                        part["at"] = [0.0, 0.0, 0.0] if got is None else list(got)
                    view["boxes"].setdefault(body["body"], part["sides"])
                else:
                    if line.need("centre") is None:
                        continue
                    got = line.quantity("place", f"the {word}'s centre from the body, a vector of lengths")
                    if got is None or line.need("radius") is None:
                        continue
                    part["at"] = list(got)
                    part["radius"] = line.quantity("length", f"the {word}'s radius")
                    if word == "dial":
                        if line.need("turn") is None:
                            continue
                        part["turn"] = line.quantity("time", "the time of one turn of the hand")
                line.finish(part)
                view["parts"].append(part)
        elif word == "shape":
            kind = line.name("a shape", SHAPES)
            if kind is not None and line.need("centre") is not None:
                at = line.quantity("place", "the shape's centre, a vector of lengths")
                if at is not None and line.need("by") is not None:
                    sides = line.quantity("place", "the box's sides, a vector of lengths")
                    if sides is not None:
                        part = {"kind": kind, "at": list(at), "sides": list(sides), "material": None,
                                "windows": False, "lamps": False}
                        line.finish(part)
                        view["shapes"].append(part)
        elif word == "pulse":  # a flash of light at an event of the lab: a shell of radius c (t - t0) about its place
            if line.need("from") is not None:
                at = line.quantity("place", "the flash's place, a vector of lengths")
                if at is not None and line.need("start") is not None:
                    when = line.quantity("time", "the flash's lab time")
                    if when is not None:
                        view["pulses"].append({"at": list(at), "t": when})
        elif word == "hbar":  # the shot's run is made in a world of this hbar (A14a.20)
            hbar = line.quantity("action", "hbar")
            if hbar is not None:
                view["hbar"] = hbar
        elif word == "alpha":  # a levels shot sweeps the fine-structure constant from one value to another (A16b.4)
            if line.need("from") is not None:
                a = line.quantity("number", "the first alpha")
                if a is not None and line.need("to") is not None:
                    b = line.quantity("number", "the last alpha")
                    if b is not None:
                        view["alpha"] = [a, b]
        elif word == "plot":
            y = line.need(*PLOT_READINGS)
            if y is not None and line.need("over") is not None:
                x = line.need(*PLOT_READINGS)
                if x is not None:
                    view["plot"] = {"x": x, "y": y}
        else:
            if line.need("frames") is not None and line.need("of") is not None:
                body = line.target("the test charge the table is of")
                if body is not None:
                    view["table"] = body.get("body")
        line.end()
    return view, problems


def outcome_value(out):
    """An evaluated outcome (its .type and .value) as read_view's (kind, value): a length, an angle, a time or a place,
    else (the type's words, None)."""
    from simulation.language.checker import types

    t = out.type
    key = lambda d: tuple(getattr(d, n) for n in ("mass", "length", "time", "current", "temperature"))  # noqa: E731
    if isinstance(t, types.QuantityType):
        number = out.value.value
        if t.angle == 1 and key(t.dimension) == (0, 0, 0, 0, 0):
            return "angle", number
        if t.angle == 0 and key(t.dimension) == (0, 1, 0, 0, 0):
            return "length", number
        if t.angle == 0 and key(t.dimension) == (0, 0, 1, 0, 0):
            return "time", number
        if t.angle == 0 and key(t.dimension) == (1, 2, -1, 0, 0):
            return "action", number
        if t.angle == 0 and key(t.dimension) == (0, 0, 0, 0, 0):
            return "number", number
        return "a quantity of another kind", None
    if isinstance(t, types.VectorType) and t.angle == 0 and key(t.dimension) == (0, 1, 0, 0, 0) and t.n == 3:
        return "place", tuple(component.value for component in out.value)
    return "a value of another kind", None


def quoted_name(expr):
    """The text of an expression that is one quoted (or bare) name with nothing after it, else None."""
    if getattr(expr, "rest", ()) or getattr(expr.first, "rest", ()):
        return None
    unary = expr.first.first
    if getattr(unary, "minus", None) is not None:
        return None
    power = unary.operand
    if getattr(power, "exponent", None) is not None or not hasattr(power, "base"):
        return None
    postfix = power.base
    if getattr(postfix, "sample", None) is not None or getattr(getattr(postfix, "reading", None), "steps", ()):
        return None
    primary = postfix.primary
    if primary.name is None or primary.arguments is not None or primary.number is not None or primary.items:
        return None
    return primary.name.text
