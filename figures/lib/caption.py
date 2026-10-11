"""A figure's caption: the one idea it shows, what to look at, what it shows, and a key naming
every mark not labelled on the page; Canvas.write refuses a figure whose caption lacks any.

The rules are figures/README.md's (owner notes 2026-10-09, items 32, 54 and 56).
"""

import html

from figures.lib import style


class Caption:
    """idea: the figure's one idea, a short phrase; look_at: a sentence beginning "Look at";
    shows: what the figure shows, with its numbers; key: {mark name: what it is} for every
    mark the caption names, when the page carries no label for it; source: the run and the data."""

    def __init__(self, idea, look_at, shows, source, key=None):
        if not look_at.startswith("Look at "):
            raise ValueError("a caption says what to look at: a sentence beginning 'Look at'")
        for part, words in (("idea", idea), ("shows", shows), ("source", source)):
            if not words.strip():
                raise ValueError(f"a caption needs its {part}")
        self.idea, self.look_at, self.shows = idea, look_at, shows
        self.source, self.key = source, dict(key or {})

    def check(self, canvas):
        """Refuse a figure with a mark named neither on the page nor in this key."""
        missing = [name for name in canvas.unlabelled if name not in self.key]
        if missing:
            raise ValueError(f"{canvas.title}: marks named nowhere: {missing}")

    def text(self):
        key = " ".join(f"{name}: {what}." for name, what in self.key.items())
        parts = (self.look_at, self.shows, key, self.source)
        return style.typeset(" ".join(part for part in parts if part))

    def figure_html(self, drawing):
        """The figure as the book and the guide embed it: the SVG and its caption."""
        key = "".join(
            f"<li><b>{html.escape(name)}</b>: {html.escape(what)}</li>" for name, what in self.key.items()
        )
        listed = f"<ul class=\"figure-key\">{key}</ul>" if key else ""
        return (
            f'<figure class="figure">{drawing}<figcaption>'
            f'<span class="figure-idea">{html.escape(self.idea)}.</span> '
            f"{html.escape(style.typeset(self.look_at))} {html.escape(style.typeset(self.shows))}{listed}"
            f'<span class="figure-source">{html.escape(style.typeset(self.source))}</span>'
            f"</figcaption></figure>\n"
        )
