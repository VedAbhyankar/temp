"""A preset: a named scene, built by the calls the sandbox makes."""

import re
from pathlib import Path

EXPLAINERS = Path(__file__).resolve().parent / "explainers"
VIEWS = ("vertical", "horizontal", "plane", "solid", "front", "systems")  # a line; 2 axes; 3; systems
SHOWS = (
    "position",
    "displacement",
    "gap",
    "relative velocity",
    "velocity",
    "acceleration",
    "forces",
    "components",
    "time graphs",
    "orbit",
    "handedness",
    "error graph",
    "compare steps",
    "contacts",
    "charges",
    "phase portrait",
    "section",
    "system",
)  # fmt: skip  what the vector views can be told to draw


def _listed(annotation):
    """The items of an annotation that lists several: a list of two or more is a tuple, and one item stands alone."""
    return annotation if isinstance(annotation, (tuple, list)) else (annotation,)


class SavedRun:
    """What a preset's saved run is: its stop, `stop` (s, a decimal string, as the explainers
    quote it), the moments its readings are kept at besides every frame, `moments` (s), and
    the seed set before it is built, `seed` (the orbits draw no random number, but the seed is
    set so that a run that did would be the same)."""

    __slots__ = ("stop", "moments", "seed")

    def __init__(self, stop, moments=(), seed=0):
        self.stop, self.moments, self.seed = stop, tuple(moments), seed

    def __repr__(self):
        return f"SavedRun(stop={self.stop!r}, moments={self.moments!r}, seed={self.seed})"


SAVED_RUNS = {}  # key -> SavedRun: the runs a program's `saved "KEY"` annotation names (section 2.7); none for Tier 0
_EVIDENCE_FINDER = None  # registered by simulation/presets/evidence_kept.py via simulation/presets/__init__.py


def register_evidence_finder(finder):
    """Register the kept-evidence lookup function without creating a preset-to-evidence import cycle."""
    global _EVIDENCE_FINDER
    _EVIDENCE_FINDER = finder


def _find_kept_evidence(key):
    if _EVIDENCE_FINDER is None:
        raise RuntimeError(f"{key}: kept-evidence lookup was requested before simulation.presets registered it")
    return _EVIDENCE_FINDER(key)


class Preset:
    """A named, complete scene demonstrating a tier's physics.

    key: its name in code ("BALL_DROP"); name: its title; description: one
    line; explainer: its walkthrough, explainers/<key>.md; build: a function
    of a fresh Scene that builds it, calling only the Scene's public methods,
    the calls the sandbox's controls make one at a time.

    Hints for the sandbox, which change nothing in the scene: focus, the body
    the explainer follows; view, the way the scene is drawn: a line
    "vertical" or "horizontal", two axes as a "plane", three as a "solid";
    stacked, whether a plane is drawn in three axes at first, x, y and time up, the stack of
    its places through time that shows a change of frame as a shear or a twist;
    strobe, the time between strobe marks, or None; shows, the vectors the views draw (any of
    SHOWS: the place r from the origin, the displacement from the start, the gap from the first body to the second and their relative
    velocity, the velocity, the
    acceleration, the forces, each arrow's components along the axes, and the x-t and y-t
    graphs beside the path, the orbit's eccentricity vector and angular momentum about the
    body of greatest G M), the frame's axes and the cross products it reads (A1.27), or () to
    leave the sandbox's settings as they are; compare, step sizes to run the scene at side by
    side; tier, the tier it belongs to;
    evidence, a function of the scene, run or not, giving the measurements the
    preset sets beside its theories, (theory, prediction, Measurement) each
    (simulation.data, A0.40), or None; no_evidence, the reason a preset with no
    evidence has none (a thought experiment, an alternate universe, a method case: a
    measurement does not belong to it), or None, which leaves the gap counted as lacking
    (decision 94, the coordinator's rule); saved, its full run where that takes
    longer than a preset may (decision 6 of docs/project/plans/decisions.md), a
    simulation.presets.saved_runs.SavedRun, played from its file, or None.
    """

    __slots__ = (
        "key",
        "name",
        "description",
        "explainer",
        "build",
        "focus",
        "view",
        "strobe",
        "compare",
        "tier",
        "evidence",
        "no_evidence",
        "saved",
        "stacked",
        "y_scale",
        "shows",
        "zoom",
        "links",
        "series",
        "stop",
        "program",
        "_explainers",
        "_lines",
    )

    def __init__(
        self,
        key,
        name,
        description,
        build,
        *,
        focus,
        view,
        strobe=None,
        compare=(),
        tier=0,
        evidence=None,
        no_evidence=None,
        saved=None,
        stacked=False,
        y_scale=1.0,
        shows=(),
        zoom=(),
        links=(),
        stop=None,
        program=None,
        explainers=None,
    ):
        if view not in VIEWS:
            raise ValueError(f"a view is one of {', '.join(VIEWS)}, not {view!r}")
        self.key, self.name, self.description, self.build = key, name, description, build
        self.explainer = ((explainers or EXPLAINERS) / f"{key}.md").read_text(encoding="utf-8")
        self.focus, self.view, self.strobe = focus, view, strobe
        self.compare, self.tier, self.evidence = compare, tier, evidence
        if evidence is not None and no_evidence is not None:
            raise ValueError(f"{key}: a preset with evidence states no reason for lacking it")
        self.no_evidence = no_evidence
        self.saved = saved
        self.stop = stop
        self.program = program  # the path of the program the preset is built from, or None: a build function's
        self.stacked = stacked
        self.y_scale = y_scale  # the header's `scale y K`: the plane view draws y K times taller than x
        unknown = [name for name in shows if name not in SHOWS]
        if unknown:
            raise ValueError(f"a preset shows any of {', '.join(SHOWS)}, not {unknown}")
        self.shows = tuple(shows)
        self.zoom, self.links = tuple(zoom), tuple(links)  # the header's `zoom` and `link`: names of bodies
        self.series = None  # (the series questions, the run's names) of a program opened (rule 6.6.8)

    @classmethod
    def from_program(cls, path):
        """The preset of a program, made lazily: its key, title, description and tier are read from the program's text
        at once (what the menu needs), and everything else, which needs the language's check, on the first use of any
        other attribute (__getattr__, from_program_checked). A program whose header the quick reading does not follow
        is checked at once."""
        path = Path(path)
        text = path.read_text(encoding="utf-8")
        head = re.search(r'^scene "((?:[^"\\\n]|\\.)*)"[ \t]*\n((?:[ \t]+.*\n|[ \t]*\n)*)', text, re.M)
        tier = re.search(r"^tier (\d+[a-z]?)[ \t]*$", text, re.M)
        if not head or not tier:
            return cls.from_program_checked(path)
        desc = re.search(r'^[ \t]+description "((?:[^"\\\n]|\\.)*)"[ \t]*$', head.group(2), re.M)
        if desc is None and "description" in head.group(2):
            return cls.from_program_checked(path)

        def unescape(item):
            return re.sub(r'\\(["\\])', r"\1", item)

        view = re.search(r"^[ \t]+view (\w+)[ \t]*$", head.group(2), re.M)
        if view is None or view.group(1) not in VIEWS:
            return cls.from_program_checked(path)
        made = cls.__new__(cls)
        made.view = view.group(1)
        made._lines = text
        made._explainers = EXPLAINERS  # the folder as it stood when the menu was made
        made.key = path.stem
        made.name = unescape(head.group(1))
        made.description = unescape(desc.group(1)) if desc else ""
        made.tier = int(tier.group(1)) if tier.group(1).isdigit() else tier.group(1)
        made.program = path
        return made

    @property
    def has_evidence(self):
        """Whether the preset sets measurements beside its theories (evidence is not None), without the check a
        lazily made preset would need: the program's `evidence` lines, or, with no `no_evidence` reason, the kept
        function of simulation.presets.evidence_kept."""
        text = getattr(self, "_lines", None)
        if text is None:
            return self.evidence is not None
        if re.search(r"^evidence ", text, re.M):
            return True
        if re.search(r"^[ \t]+no_evidence ", text, re.M):
            return False
        return _find_kept_evidence(self.key) is not None

    def __getattr__(self, attribute):
        # reached only for a slot not yet set: a lazily made preset is completed from its checked program
        if attribute in Preset.__slots__ and attribute not in ("program", "_lines", "_explainers") and getattr(self, "program", None) is not None:
            full = Preset.from_program_checked(self.program, explainers=getattr(self, "_explainers", None))
            for slot in Preset.__slots__:
                if slot not in ("key", "name", "description", "tier", "program", "view", "_lines", "_explainers"):
                    setattr(self, slot, getattr(full, slot))
            return getattr(self, attribute)
        raise AttributeError(attribute)

    @classmethod
    def from_program_checked(cls, path, explainers=None):
        """The preset of a tier cut over (language_spec.md 11.4, M14): built from its program, `worlds/tierT/KEY.scene`.

        The key is the file's name; the name is the header's title; the description, focus (`follow`), view, shows,
        strobe, stacked, compare (`steps`), saved and no_evidence are the header's annotations (section 2.7); the tier
        is the program's (S30); the evidence is the program's `evidence` lines (S25), or, for a preset whose evidence
        the lines cannot state, the Python function found by the key (simulation.presets.evidence_kept). `build`
        makes the program's calls on the scene it is given, in the form's order, as the sandbox's controls would.
        The explainer is found by the key, as for any preset."""
        from simulation.language.analysis import answers, run as language_run
        from simulation.language import pipeline

        path = Path(path)
        key, text = path.stem, path.read_text(encoding="utf-8")
        checked = pipeline.check(text, file=str(path), folder=path.parent)
        if checked.errors or checked.form is None:
            first = checked.errors[0].message if checked.errors else checked.lowering
            raise ValueError(f"{key}: the program does not lower: {first}")
        form = checked.form
        header = form.header

        def text_of(item):
            # a string's escapes \" and \\ (the lexer knows no other) stand for the quotation mark and the backslash
            return re.sub(r'\\(["\\])', r"\1", item.text) if hasattr(item, "text") else item.word

        tier = form.tier.stated if form.tier.stated is not None else form.tier.needed
        tier = int(tier) if str(tier).isdigit() else tier
        saved = None
        if "saved" in header:
            saved = SAVED_RUNS[text_of(header["saved"])]
        rows = [q for q in form.questions if q.kind == "evidence"]
        evidence = None
        if rows:

            def evidence(scene):
                names = {("body", obj.name): obj.id for obj in scene.objects()}
                made = language_run.Run(scene, names, (), bool(getattr(scene, "stopped", False)))
                return [answers.evidence_row(made, row) for row in rows]

        elif "no_evidence" not in header:
            evidence = _find_kept_evidence(key)

        def build(scene):
            made = language_run.make_calls(form, scene_factory=lambda: scene)
            if made.failed is not None:
                raise RuntimeError(f"{key}: the program's calls failed: {made.failed.errors[0].message}")

        made = cls(
            key,
            text_of(header["title"]),
            text_of(header["description"]) if "description" in header else "",
            build,
            focus=text_of(header["follow"]) if "follow" in header else None,
            view=text_of(header["view"]) if "view" in header else {1: "vertical", 2: "plane", 3: "solid"}[form.axes],
            strobe=header["strobe"].to_quantity() if "strobe" in header else None,
            compare=tuple(step.to_quantity() for step in _listed(header["steps"])) if "steps" in header else (),
            tier=tier,
            evidence=evidence,
            no_evidence=text_of(header["no_evidence"]) if "no_evidence" in header else None,
            saved=saved,
            stacked="stacked" in header,
            y_scale=_y_scale(header["scale"]) if "scale" in header else 1.0,
            shows=tuple(word.word.replace("_", " ") for word in _listed(header["show"])) if "show" in header else (),
            zoom=tuple(word.word for word in _listed(header["zoom"])) if "zoom" in header else (),
            links=tuple(word.word for word in _listed(header["link"])) if "link" in header else (),
            program=path,
            explainers=explainers,
        )
        return made

    @classmethod
    def from_record(cls, path, record, scene, text):
        """The preset a program of the new language stands as (tools/world.py's record, B24's build): the name
        from the record's scene, the tier, the axes' view and the stop; its walkthrough is the program."""
        return cls._program(path, record.name, scene, record.axes, record.tier, text, record.stop)

    @classmethod
    def _program(cls, path, name, scene, axes, tier, text, stop):
        made = cls.__new__(cls)
        bodies = [body for body in scene.objects() if not body.static]
        made.key = f"PROGRAM {Path(path).name}"
        made.name = name
        made.description = f"A program, opened from {Path(path).name}."
        made.explainer = f"The program, as the compiler read it:\n\n```\n{text}```\n"
        made.build = lambda scene: None
        made.focus = bodies[0].name if bodies else None
        made.view = {1: "vertical", 2: "plane", 3: "solid"}.get(axes, "plane")  # A1.14: four axes drawn in the plane of the first two
        made.strobe, made.compare, made.tier = None, (), tier
        made.evidence, made.no_evidence, made.saved, made.stacked, made.shows = None, None, None, False, ()
        made.y_scale = 1.0
        made.zoom, made.links, made.series = (), (), None
        made.stop = stop
        made.program = Path(path)
        return made

    def __repr__(self):
        return f"Preset({self.key!r})"


def _y_scale(items):
    """The factor of the header's `scale y K`: the y axis drawn K times taller than the x axis (an idealization of the
    picture only, as every annotation is: a 50 m fall beside ranges of kilometres would lie flat). Only y is scaled."""
    words = [item for item in _listed(items)]
    if len(words) != 2 or getattr(words[0], "word", None) != "y":
        raise ValueError("a header's scale is `scale y K`: only the y axis is drawn taller")
    factor = words[1]
    value = factor.n if hasattr(factor, "n") else factor.value
    if not value > 0.0:
        raise ValueError("a header's scale is above zero")
    return float(value)


def at_rest(scene, name, tick):
    """One body at rest with no acceleration, named for the object the explainer describes."""
    from mathematics.core.quantity import METRE, METRE_PER_SECOND, SECOND, decimal

    scene.set_step_size(tick)
    scene.add_object(name, decimal("0", METRE), decimal("0", METRE_PER_SECOND),
                     decimal("0", METRE_PER_SECOND / SECOND))  # fmt: skip
    scene.stop_at_time(decimal("1", SECOND))
