"""A preset: a named scene, built by the calls the sandbox makes."""

from pathlib import Path

EXPLAINERS = Path(__file__).resolve().parent / "explainers"


class Preset:
    """A named, complete scene demonstrating a tier's physics.

    key: its name in code ("BALL_DROP"); name: its title; description: one
    line; explainer: its walkthrough, explainers/<key>.md; build: a function
    of a fresh Scene that builds it, calling only the Scene's public methods,
    the calls the sandbox's controls make one at a time.

    Hints for the sandbox, which change nothing in the scene: focus, the body
    the explainer follows; view, "vertical" or "horizontal", the way the line
    is drawn; strobe, the time between strobe marks, or None; compare, step
    sizes to run the scene at side by side; tier, the tier it belongs to.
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
    )

    def __init__(
        self, key, name, description, build, *, focus, view, strobe=None, compare=(), tier=0
    ):
        if view not in ("vertical", "horizontal"):
            raise ValueError(f"a view is vertical or horizontal, not {view!r}")
        self.key, self.name, self.description, self.build = key, name, description, build
        self.explainer = (EXPLAINERS / f"{key}.md").read_text(encoding="utf-8")
        self.focus, self.view, self.strobe, self.compare, self.tier = (
            focus,
            view,
            strobe,
            compare,
            tier,
        )

    def __repr__(self):
        return f"Preset({self.key!r})"
