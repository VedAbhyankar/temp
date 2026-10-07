"""A preset: a named scene, built by the calls the sandbox makes."""

from pathlib import Path

EXPLAINERS = Path(__file__).resolve().parent / "explainers"
VIEWS = ("vertical", "horizontal", "plane", "solid", "systems")  # a line; 2 axes; 3; systems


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
    strobe, the time between strobe marks, or None; compare, step
    sizes to run the scene at side by side; tier, the tier it belongs to;
    evidence, a function of the scene, run or not, giving the measurements the
    preset sets beside its theories, (theory, prediction, Measurement) each
    (simulation.data, A0.40), or None.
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
        "stacked",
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
        stacked=False,
    ):
        if view not in VIEWS:
            raise ValueError(f"a view is one of {', '.join(VIEWS)}, not {view!r}")
        self.key, self.name, self.description, self.build = key, name, description, build
        self.explainer = (EXPLAINERS / f"{key}.md").read_text(encoding="utf-8")
        self.focus, self.view, self.strobe = focus, view, strobe
        self.compare, self.tier, self.evidence = compare, tier, evidence
        self.stacked = stacked

    def __repr__(self):
        return f"Preset({self.key!r})"
