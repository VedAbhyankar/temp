"""Pages for figures: `responsive` draws a figure twice, at desktop width and at phone width, and the
page's CSS shows the one that fits. A figure scaled down with its page would carry 11 px words at 7 px
at a phone's width; drawn again in a 340-wide view box, whose words are laid out by their own geometry,
it keeps them near their size (the view box scales by about one at 390 px)."""

import html

WIDE, NARROW = 560, 340
BREAK = 620  # px: below this page width the narrow drawing is shown

TOKENS = """
:root { --paper:#fff; --sheet:#fbfcfd; --ink:#132130; --ink-2:#44566a; --ink-3:#66788a; --rule:#d4dde5;
  --range:#1d5fc8; --truth:#c2185b; --pass:#17734a; --refuse:#8a5a00; --fail:#b3261e; --code-bg:#edf2f5;
  --font-mono:"IBM Plex Mono","SFMono-Regular","Menlo","Consolas",monospace;
  --font-body:"STIX Two Text","Cambria","Georgia",serif; }
"""

FIG_CSS = f"""
.fig-pair {{ margin: 1rem 0; }}
.fig-narrow {{ display: none; }}
.fig-pair svg {{ display: block; width: 100%; height: auto; margin: 0 auto; }}
svg text {{ fill: var(--ink-2); font-family: var(--font-mono); }}
.axis {{ stroke: var(--ink-3); stroke-width: 1; }}
.grid {{ stroke: var(--rule); stroke-width: 1; }}
@media (max-width: {BREAK}px) {{ .fig-wide {{ display: none; }} .fig-narrow {{ display: block; }} }}
"""


def responsive(fn, *args, **kw):
    """The figure made by `fn(*args, width=..., **kw)` at both widths, the page choosing between them."""
    wide = fn(*args, width=WIDE, **kw)
    narrow = fn(*args, width=NARROW, **kw)
    return f'<div class="fig-pair"><div class="fig-wide">{wide}</div><div class="fig-narrow">{narrow}</div></div>'


def figure(fn, caption, *args, **kw):
    """A <figure> holding the responsive drawing and its caption (every mark named there)."""
    return f"<figure>{responsive(fn, *args, **kw)}<figcaption>{caption}</figcaption></figure>"


def shell(title, body, extra_css=""):
    """A whole page: light, dark text on white, the figure CSS, a viewport that fits a phone."""
    return (
        f'<!doctype html><html lang="en"><head><meta charset="utf-8">'
        f'<meta name="viewport" content="width=device-width, initial-scale=1">'
        f"<title>{html.escape(title)}</title><style>{TOKENS}{FIG_CSS}"
        "body{margin:0;background:#fff;color:var(--ink);font:17px/1.5 var(--font-body)}"
        "main{max-width:760px;margin:0 auto;padding:1rem 16px 3rem}"
        "h1,h2,h3{font-family:var(--font-mono);font-weight:500;line-height:1.25}"
        "h1{font-size:1.5rem}h2{font-size:1.15rem;margin-top:2.2rem}h3{font-size:1rem}"
        "figure{margin:1.4rem 0}figcaption{font-size:.9rem;color:var(--ink-2)}"
        "code{font-family:var(--font-mono);font-size:.86em}"
        "table{border-collapse:collapse;width:100%;font-size:.88rem;display:block;overflow-x:auto}"
        "td,th{border:1px solid var(--rule);padding:.25rem .5rem;text-align:left}"
        f"{extra_css}</style></head><body><main>{body}</main></body></html>"
    )
