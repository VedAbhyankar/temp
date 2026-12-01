"""A preset: a named scene, built by the calls the sandbox makes."""

from pathlib import Path

EXPLAINERS = Path(__file__).resolve().parent / "explainers"
VIEWS = ("vertical", "horizontal", "plane", "solid", "systems")  # a line; 2 axes; 3; systems
SHOWS = (
    "position",
    "displacement",
    "velocity",
    "acceleration",
    "forces",
    "components",
    "time graphs",
    "orbit",
    "handedness",
)  # fmt: skip  what the vector views can be told to draw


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
    SHOWS: the place r from the origin, the displacement from the start, the velocity, the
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
        "shows",
        "stop",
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
        shows=(),
        stop=None,
    ):
        if view not in VIEWS:
            raise ValueError(f"a view is one of {', '.join(VIEWS)}, not {view!r}")
        self.key, self.name, self.description, self.build = key, name, description, build
        self.explainer = (EXPLAINERS / f"{key}.md").read_text(encoding="utf-8")
        self.focus, self.view, self.strobe = focus, view, strobe
        self.compare, self.tier, self.evidence = compare, tier, evidence
        if evidence is not None and no_evidence is not None:
            raise ValueError(f"{key}: a preset with evidence states no reason for lacking it")
        self.no_evidence = no_evidence
        self.saved = saved
        self.stop = stop
        self.stacked = stacked
        unknown = [name for name in shows if name not in SHOWS]
        if unknown:
            raise ValueError(f"a preset shows any of {', '.join(SHOWS)}, not {unknown}")
        self.shows = tuple(shows)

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
        made.view = {1: "vertical", 2: "plane", 3: "solid"}[axes]
        made.strobe, made.compare, made.tier = None, (), tier
        made.evidence, made.no_evidence, made.saved, made.stacked, made.shows = None, None, None, False, ()
        made.stop = stop
        return made

    def __repr__(self):
        return f"Preset({self.key!r})"
