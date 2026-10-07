"""The one place that knows how an explainer is laid out (docs/STYLE.md, "The explainers").

Each section sits under a ### heading, in this order; Look holds the moments, each a
paragraph opening "At t = ...,".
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
MOMENT = re.compile(r"^At t = [0-9.]+", re.MULTILINE)


def sections_in_order(text):
    positions = [text.find(section) for section in SECTIONS]
    return all(p >= 0 for p in positions) and positions == sorted(positions)


def has_moment(text):
    return MOMENT.search(text) is not None
