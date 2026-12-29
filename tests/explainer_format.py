"""The one place that knows how an explainer is laid out (docs/guides/project-style.md, "The explainers").

Each section sits under a ### heading, in this order; Look holds the moments, each a
paragraph opening "At t = ...,". An explainer that cites sources ends on "### Sources";
the tiers that run no moment-by-moment look (counting, cycles, demon, fluids) have no "### Look".
"""

import re

SECTIONS = (
    "### The question",
    "### The calculator's answer",
    "### In the scene",
    "### Look",
    "### What it shows",
    "### Try",
    "### Build it yourself",
)
WITH_SOURCES = SECTIONS + ("### Sources",)
NO_LOOK = tuple(s for s in WITH_SOURCES if s != "### Look")
MOMENT = re.compile(r"^(?:At|From) t = [0-9.]+", re.MULTILINE)


def sections_in_order(text, sections=SECTIONS):
    """Whether every one of `sections` is in `text`, in the order given."""
    positions = [text.find(section) for section in sections]
    return all(p >= 0 for p in positions) and positions == sorted(positions)


def has_moment(text):
    """Whether a paragraph of `text` opens on a moment: "At t = 2.021 s, ..."."""
    return MOMENT.search(text) is not None


def shows_its_program(preset):
    """Whether the Guide's text for a cut-over preset holds its program, in the place the build recipe had, and no
    Python recipe (viz/controls/program_section.py)."""
    from pathlib import Path

    from viz.controls.program_section import explainer_with_program

    shown = explainer_with_program(preset)
    program = Path(preset.program).read_text(encoding="utf-8")
    return (
        "### Build it yourself" not in shown
        and "```python" not in shown
        and sections_in_order(shown, ("### Try", "### The program"))
        and program in shown
        and shown.index("### The program") < shown.index("### Sources" if "### Sources" in shown else "```")
    )
