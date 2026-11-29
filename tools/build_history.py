#!/usr/bin/env python3
"""The road-tree of physics: the builder of docs/book/history/ (the schema is docs/book/history/README.md).

    python3 tools/build_history.py                 validate every node, then write the outputs
    python3 tools/build_history.py --check         validate, and exit 1 if an output is missing or stale; writes nothing
    python3 tools/build_history.py --nodes DIR --out DIR   read the nodes from DIR and write to DIR (the tests use fixtures)

Each node is a file DIR/<lane-number>-<lane-slug>/<id>.md: a front matter block between --- lines in one fixed simple
form, then the survey in Markdown. The outputs are docs/book/history/index.html (the graph), all.html (every survey in time
order) and roadtree.json (front matter and survey text). Nothing in them carries a date or a random value, so a
rebuild with no change writes the same bytes. The standard library alone.
"""

import argparse
import html
import json
import re
import sys
import textwrap
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
NODES = ROOT / "docs" / "book" / "history" / "nodes"
OUT = ROOT / "docs" / "book" / "history"

# The lanes: number -> (name from docs/project/plans/history_roadtree.md, slug used in the folder name).
LANES = {
    1: ("the heavens", "heavens"),
    2: ("motion", "motion"),
    3: ("matter", "matter"),
    4: ("light", "light"),
    5: ("heat", "heat"),
    6: ("electricity and magnetism", "electromagnetism"),
    7: ("continua", "continua"),
    8: ("spacetime", "spacetime"),
    9: ("quanta", "quanta"),
    10: ("fields and particles", "fields-particles"),
    11: ("condensed matter", "condensed-matter"),
    12: ("stars", "stars"),
    13: ("mathematics", "mathematics"),
    14: ("method and measurement", "method"),
}

# The regions: id, display name, colour of a box (dark text on it). The colour is the box's first region's.
REGIONS = {
    "mesopotamia": ("Mesopotamia", "#eeb5b5"),
    "egypt": ("Egypt", "#b5eec8"),
    "greece": ("Greece and the Hellenistic world", "#dbb5ee"),
    "rome": ("Rome", "#eeeeb5"),
    "india": ("India", "#b5dbee"),
    "china": ("China", "#eeb5c8"),
    "korea": ("Korea", "#b5eeb5"),
    "japan": ("Japan", "#c8b5ee"),
    "islamic": ("The Islamic world", "#eedbb5"),
    "byzantium": ("Byzantium", "#b5eeee"),
    "latin-europe": ("Latin Europe", "#eeb5db"),
    "europe": ("Europe", "#c8eeb5"),
    "mesoamerica": ("Mesoamerica", "#b5b5ee"),
    "andes": ("The Andes", "#eec8b5"),
    "africa": ("Sub-Saharan Africa", "#b5eedb"),
    "russia": ("Russia and the USSR", "#eeb5ee"),
    "americas": ("The Americas", "#dbeeb5"),
    "international": ("International collaborations", "#b5c8ee"),
}

KINDS = {
    "paradigm": "paradigm",
    "school": "school",
    "research-programme": "research programme",
    "worldview": "worldview",
    "theory": "theory",
    "method": "method",
    "tradition": "tradition",
}
STATUSES = ("skeleton", "survey", "verified", "reviewed")

# Edge type -> (name, colour, dash pattern, stroke width, drawn double). A dash pattern of "" is solid.
EDGE_TYPES = {
    "builds-on": ("builds on", "#222222", "", 1.6, False),
    "generalises": ("generalises", "#1f5fa8", "10 3 2 3", 1.6, False),
    "contains-as-limit": ("contains as a limit", "#6b2d8f", "", 1.6, True),
    "refutes": ("refutes", "#b3261e", "", 1.4, False),
    "transmitted-to": ("transmitted to", "#2a7f4f", "7 4", 1.6, False),
    "analogy": ("by analogy with", "#8a6d00", "2 3", 1.8, False),
    "parallel": ("parallel to", "#4a5566", "2 3", 1.4, False),
}

# The eras: id, first year, last year (exclusive, except the last), and the minimum height in pixels of an era's
# years. The ancient eras are compressed and the modern ones expanded: the scale runs from SCALE_MIN to SCALE_MAX,
# piecewise-linear per era. An era grows past its minimum when its boxes need the room (see build_scale).
SCALE_MIN, SCALE_MAX = -3000, 2030
ERAS = [
    ("E0", -3000, -600, 70),
    ("E1", -600, 200, 110),
    ("E2", 200, 750, 70),
    ("E3", 750, 1450, 120),
    ("E4", 1450, 1600, 84),
    ("E5", 1600, 1700, 90),
    ("E6", 1700, 1800, 90),
    ("E7", 1800, 1860, 110),
    ("E8", 1860, 1900, 110),
    ("E9", 1900, 1930, 150),
    ("E10", 1930, 1960, 150),
    ("E11", 1960, 1990, 170),
    ("E12", 1990, 2030, 240),
]

# Layout, in pixels: the era gutter, the lane headers, a box's slot in a lane, the padding, the gap between boxes.
GUTTER = 210
HEADER = 74
SLOT = 124
PAD = 6
GAP = 6
CHARS = 19  # characters per line of a box's title
MAX_LINES = 4

FRONT_KEYS = (
    "id", "title", "lanes", "regions", "start", "start_uncertainty", "end", "end_uncertainty",
    "kind", "worldview", "edges", "tiers", "chapters", "status",
)
ID = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
INT = re.compile(r"-?\d+")
TOKEN = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]*")
KEY_LINE = re.compile(r"([a-z_]+):(?:\s+(.*?))?\s*")
EDGE_LINE = re.compile(r"-\s+([a-z-]+):\s+(\S+)\s*")
URL = re.compile(r"https?://[^\s)\]>\"'<]+")
MD_LINK = re.compile(r"\[([^\]]+)\]\((https?://[^)\s]+)\)")


class ParseError(Exception):
    """A line of a node file the front matter form does not allow."""

    def __init__(self, path, line, message):
        super().__init__(f"{path}:{line}: {message}")
        self.path = path
        self.line = line
        self.message = message


@dataclass
class Node:
    path: str  # "<lane>-<slug>/<id>.md", relative to the nodes folder
    id: str = ""
    title: str = ""
    lanes: list = field(default_factory=list)
    regions: list = field(default_factory=list)
    start: int = 0
    start_uncertainty: int = 0
    end: int = 0
    end_uncertainty: int = 0
    kind: str = ""
    worldview: bool = False
    edges: list = field(default_factory=list)  # (type, target id)
    tiers: list = field(default_factory=list)
    chapters: list = field(default_factory=list)
    status: str = ""
    survey: str = ""


# ---------------------------------------------------------------- parsing


def parse_node(path, text):
    """The node in one file: its front matter (the fixed form of docs/book/history/README.md) and its survey."""
    lines = text.replace("\r\n", "\n").split("\n")
    if not lines or lines[0].strip() != "---":
        raise ParseError(path, 1, "the file must open with a --- line")
    close = next((i for i in range(1, len(lines)) if lines[i].strip() == "---"), None)
    if close is None:
        raise ParseError(path, 1, "the front matter has no closing --- line")
    values = {}
    edges = []
    in_edges = False
    for number, raw in enumerate(lines[1:close], start=2):
        line = raw.rstrip()
        if not line.strip():
            continue
        if line.startswith("- "):
            if not in_edges:
                raise ParseError(path, number, "a list item must follow an 'edges:' line")
            found = EDGE_LINE.fullmatch(line)
            if not found:
                raise ParseError(path, number, f"an edge is written '- <type>: <id>', got {line!r}")
            edges.append((found.group(1), found.group(2)))
            continue
        in_edges = False
        found = KEY_LINE.fullmatch(line)
        if not found or found.group(1) not in FRONT_KEYS:
            raise ParseError(path, number, f"unknown key or malformed line {line!r}")
        key, value = found.group(1), (found.group(2) or "").strip()
        if key in values:
            raise ParseError(path, number, f"duplicate key '{key}'")
        values[key] = (number, value)
        if key == "edges":
            if value not in ("", "[]"):
                raise ParseError(path, number, "'edges' takes its items on the lines below, or []")
            in_edges = value == ""
    missing = [key for key in FRONT_KEYS if key not in values]
    if missing:
        raise ParseError(path, 1, "missing key(s): " + ", ".join(missing))

    def as_int(key):
        number, value = values[key]
        if not INT.fullmatch(value):
            raise ParseError(path, number, f"'{key}' must be a whole number, got {value!r}")
        return int(value)

    def as_text(key):
        number, value = values[key]
        if not value:
            raise ParseError(path, number, f"'{key}' must not be empty")
        return value

    def as_list(key, item):
        number, value = values[key]
        if not (value.startswith("[") and value.endswith("]")):
            raise ParseError(path, number, f"'{key}' must be a list in square brackets, got {value!r}")
        inner = value[1:-1].strip()
        parts = [] if not inner else [part.strip() for part in inner.split(",")]
        if any(not part for part in parts):
            raise ParseError(path, number, f"'{key}' has an empty item")
        return [item(part, number, key) for part in parts]

    def as_int_item(part, number, key):
        if not INT.fullmatch(part):
            raise ParseError(path, number, f"'{key}' takes whole numbers, got {part!r}")
        return int(part)

    def as_token_item(part, number, key):
        if not TOKEN.fullmatch(part):
            raise ParseError(path, number, f"'{key}' takes names of letters, digits and hyphens, got {part!r}")
        return part

    worldview_number, worldview = values["worldview"]
    if worldview not in ("yes", "no"):
        raise ParseError(path, worldview_number, f"'worldview' is yes or no, got {worldview!r}")
    body = "\n".join(lines[close + 1 :]).strip()
    return Node(
        path=path,
        id=as_text("id"),
        title=as_text("title"),
        lanes=as_list("lanes", as_int_item),
        regions=as_list("regions", as_token_item),
        start=as_int("start"),
        start_uncertainty=as_int("start_uncertainty"),
        end=as_int("end"),
        end_uncertainty=as_int("end_uncertainty"),
        kind=as_text("kind"),
        worldview=worldview == "yes",
        edges=edges,
        tiers=as_list("tiers", as_token_item),
        chapters=as_list("chapters", as_token_item),
        status=as_text("status"),
        survey=body + "\n" if body else "",
    )


def load_nodes(nodes_dir):
    """Every node under nodes_dir, and the parse errors. A file outside a lane folder is an error."""
    nodes, errors = [], []
    if not nodes_dir.is_dir():
        return nodes, errors
    for stray in sorted(nodes_dir.glob("*.md")):
        errors.append(f"{stray.name}: a node belongs in a lane folder, <lane-number>-<lane-slug>/")
    for folder in sorted(p for p in nodes_dir.iterdir() if p.is_dir()):
        for file in sorted(folder.glob("*.md")):
            rel = f"{folder.name}/{file.name}"
            try:
                nodes.append(parse_node(rel, file.read_text(encoding="utf-8")))
            except ParseError as error:
                errors.append(str(error))
    return nodes, errors


# ---------------------------------------------------------------- validation


def sources_links(survey):
    """The links and bare URLs under the level-two heading '## Sources', or None when there is no such section."""
    found = None
    inside = False
    for line in survey.split("\n"):
        heading = re.match(r"(#{1,6})\s+(.*)$", line)
        if heading and len(heading.group(1)) <= 2:
            inside = len(heading.group(1)) == 2 and heading.group(2).strip() == "Sources"
            if inside:
                found = []
            continue
        if inside:
            found.append(line)
    if found is None:
        return None
    text = "\n".join(found)
    return MD_LINK.findall(text) + [(None, url) for url in URL.findall(text)]


def validate(nodes):
    """Every error in the parsed nodes, as text naming the file. An empty list is a valid set."""
    errors = []
    seen = {}
    pending = []
    for node in nodes:
        where = node.path
        folder, name = where.split("/", 1)

        def problem(message, where=where):
            errors.append(f"{where}: {message}")

        if name[:-3] != node.id:
            problem(f"filename '{name}' does not match id '{node.id}'")
        if not ID.fullmatch(node.id):
            problem(f"id '{node.id}' must be lower-case words joined by hyphens")
        if node.id in seen:
            problem(f"duplicate id '{node.id}' (also in {seen[node.id]})")
        seen.setdefault(node.id, where)
        if not node.lanes:
            problem("lanes must name at least one lane")
        for lane in node.lanes:
            if not 1 <= lane <= 14:
                problem(f"lane {lane} is outside 1 to 14")
        if len(set(node.lanes)) != len(node.lanes):
            problem("a lane is listed twice")
        if node.lanes and 1 <= node.lanes[0] <= 14:
            expected = f"{node.lanes[0]}-{LANES[node.lanes[0]][1]}"
            if folder != expected:
                problem(f"folder '{folder}' should be '{expected}', the folder of its first lane")
        if not node.regions:
            problem("regions must name at least one region")
        for region in node.regions:
            if region not in REGIONS:
                problem(f"unknown region '{region}'")
        if node.start > node.end:
            problem(f"start {node.start} is after end {node.end}")
        for year in (node.start, node.end):
            if not SCALE_MIN <= year <= SCALE_MAX:
                problem(f"date {year} is outside the scale {SCALE_MIN} to {SCALE_MAX}")
        if node.start_uncertainty < 0 or node.end_uncertainty < 0:
            problem("an uncertainty is negative")
        if node.kind not in KINDS:
            problem(f"unknown kind '{node.kind}'")
        if node.status not in STATUSES:
            problem(f"unknown status '{node.status}'")
        for kind, target in node.edges:
            if kind not in EDGE_TYPES:
                problem(f"unknown edge type '{kind}'")
            if target == node.id:
                problem(f"edge {kind} names its own node")
            pending.append((where, kind, target))
        links = sources_links(node.survey)
        if node.status != "skeleton":
            if links is None:
                problem("a survey needs a '## Sources' section")
            elif not links:
                problem("the '## Sources' section has no link")
        for url in URL.findall(node.survey):
            host = (urlsplit(url).hostname or "").lower()
            if "wiki" in host:
                problem(f"links to {host}: no Wikipedia or wiki mirror is cited (docs/book/history/README.md)")
    for where, kind, target in pending:
        if target not in seen:
            errors.append(f"{where}: edge {kind} -> {target}: no node has the id '{target}'")
    return errors


# ---------------------------------------------------------------- scale and layout


# An era grows until no lane stacks more than SIDE_TARGET boxes side by side in it, or until its years reach SCALE_CAP.
SIDE_TARGET = 2
SCALE_CAP = 1400
GROWTH = 1.08


def era_of(year):
    """The index of the era a year falls in; the last era holds its own last year."""
    year = min(max(year, SCALE_MIN), SCALE_MAX)
    for index, (_, first, last, _) in enumerate(ERAS):
        if year < last or index == len(ERAS) - 1:
            return index
    return len(ERAS) - 1


@dataclass
class Era:
    index: int
    top: float
    scale: float  # the height of the era's years, first to last
    tail: float  # the height below the years, where a box that starts late in the era hangs

    @property
    def bottom(self):
        return self.top + self.scale + self.tail


@dataclass
class Scale:
    eras: list

    @property
    def bottom(self):
        return self.eras[-1].bottom


def y_of(scale, year):
    """The height of a year on the page: piecewise-linear within its era, increasing down the page."""
    year = min(max(year, SCALE_MIN), SCALE_MAX)
    era = scale.eras[era_of(year)]
    _, first, last, _ = ERAS[era.index]
    return era.top + (year - first) / (last - first) * era.scale


def fmt_year(year):
    return f"{-year} BCE" if year < 0 else str(year)


def fmt_date(year, uncertainty):
    return fmt_year(year) + (f" ± {uncertainty}" if uncertainty else "")


def era_label(index):
    eid, first, last, _ = ERAS[index]
    if first == SCALE_MIN:
        return f"before {fmt_year(last)}"
    if index == len(ERAS) - 1:
        return f"{fmt_year(first)} to today"
    return f"{fmt_year(first)} to {fmt_year(last)}"


def box_lines(title, chars=CHARS):
    wrapper = textwrap.TextWrapper(width=chars, max_lines=MAX_LINES, placeholder="…", break_long_words=True)
    return wrapper.wrap(title) or ["?"]


def box_height(lines):
    return max(40, 25 + 13 * len(lines))


@dataclass
class Box:
    id: str
    lanes: tuple  # the one lane whose column holds the box: its first lane
    span: tuple  # every lane the node names, sorted; more than one draws a line to each
    slot: int
    x0: float
    x1: float
    y0: float
    y1: float
    lines: list
    date: str
    colour: str
    kind: str
    text_x: float
    era: int


@dataclass
class Band:
    id: str
    lanes: tuple
    x0: float
    x1: float
    y0: float
    y1: float
    lines: list
    date: str


@dataclass
class Layout:
    boxes: list
    bands: list
    colx: dict
    colw: dict
    width: float
    height: float
    anchors: dict
    edges: list  # (source id, target id, type)
    scale: object


def free(spans, y0, y1):
    """Whether no span of the list overlaps [y0, y1), with the gap that keeps boxes apart."""
    return all(not (a < y1 + GAP and y0 < b + GAP) for a, b in spans)


def stack_era(members, era, measured):
    """The sideways slot of each box in one era, and how many slots each lane needs there. The boxes are placed in
    order of start, each in the first slot of its first lane that is free over its span, so no two boxes of a lane
    overlap. A box's top is its start year, on the era's scale."""
    _, first, last, _ = ERAS[era.index]
    spans, chosen = {}, {}
    for node in sorted(members, key=lambda n: (n.start, n.id)):
        lane = node.lanes[0]
        y0 = era.top + (node.start - first) / (last - first) * era.scale
        y1 = y0 + measured[node.id][1]
        lane_slots = spans.setdefault(lane, [])
        slot = 0
        while slot < len(lane_slots) and not free(lane_slots[slot], y0, y1):
            slot += 1
        if slot == len(lane_slots):
            lane_slots.append([])
        lane_slots[slot].append((y0, y1))
        chosen[node.id] = (slot, y0, y1)
    return chosen, {lane: len(slots) for lane, slots in spans.items()}


def build_scale(nodes, measured):
    """The eras stacked down the page. Each era starts at its minimum height and grows while a lane would stack more
    than SIDE_TARGET boxes side by side in it, so a crowded era is taller and its boxes spread out. Its tail is the
    tallest box of the era, so every box lies inside its era's band."""
    members = {index: [] for index in range(len(ERAS))}
    for node in nodes:
        if not node.worldview:
            members[era_of(node.start)].append(node)
    eras, top = [], HEADER
    for index, (_, _, _, minimum) in enumerate(ERAS):
        group = members[index]
        tail = max((measured[n.id][1] for n in group), default=0)
        height = minimum
        era = Era(index, top, height, tail)
        while True:
            era = Era(index, top, height, tail)
            _, counts = stack_era(group, era, measured)
            if max(counts.values(), default=0) <= SIDE_TARGET or height >= SCALE_CAP:
                break
            height = height * GROWTH
        eras.append(era)
        top = era.bottom
    return Scale(eras)


def compute_layout(nodes):
    """Place every node: one box in its first lane's column, at its start year, in its era's band. A lane's column is
    as wide as the most boxes it stacks side by side in any era (at least one). A node that spans several lanes is
    joined to each lane it names by a line at mid-height, so no box crosses another lane's boxes. A worldview is a band
    across its lanes from its start to its end."""
    measured = {}
    for node in nodes:
        if not node.worldview:
            lines = box_lines(node.title)
            measured[node.id] = (lines, box_height(lines))
    scale = build_scale(nodes, measured)
    placed, widest = {}, {lane: 1 for lane in range(1, 15)}
    for era in scale.eras:
        group = [n for n in nodes if not n.worldview and era_of(n.start) == era.index]
        chosen, counts = stack_era(group, era, measured)
        for node_id, (slot, y0, y1) in chosen.items():
            placed[node_id] = (era.index, slot, y0, y1)
        for lane, count in counts.items():
            widest[lane] = max(widest[lane], count)
    colw = {lane: widest[lane] * SLOT + 2 * PAD for lane in widest}
    colx, x = {}, GUTTER
    for lane in range(1, 15):
        colx[lane] = x
        x += colw[lane]

    boxes, anchors = [], {}
    for node in sorted(nodes, key=lambda n: (n.start, n.id)):
        if node.worldview:
            continue
        era_index, slot, y0, y1 = placed[node.id]
        first = node.lanes[0]
        lines, _ = measured[node.id]
        left = colx[first] + PAD + slot * SLOT
        boxes.append(Box(
            id=node.id, lanes=(first,), span=tuple(sorted(set(node.lanes))), slot=slot,
            x0=left + 3, x1=left + SLOT - 3, y0=y0, y1=y1, lines=lines,
            date=fmt_date(node.start, node.start_uncertainty), colour=REGIONS[node.regions[0]][1],
            kind=node.kind, text_x=left + 6, era=era_index,
        ))
        anchors[node.id] = (left + SLOT / 2, (y0 + y1) / 2)
    bands = []
    for node in sorted(nodes, key=lambda n: (n.start, n.id)):
        if not node.worldview:
            continue
        lo, hi = min(node.lanes), max(node.lanes)
        y0 = y_of(scale, node.start)
        y1 = max(y_of(scale, node.end), y0 + 26)
        x0, x1 = colx[lo] + 2, colx[hi] + colw[hi] - 2
        lines = box_lines(node.title, chars=max(19, int((x1 - x0 - 16) / 6.4)))
        bands.append(Band(
            id=node.id, lanes=tuple(range(lo, hi + 1)), x0=x0, x1=x1, y0=y0, y1=y1, lines=lines,
            date=f"{fmt_date(node.start, node.start_uncertainty)} to {fmt_date(node.end, node.end_uncertainty)}",
        ))
        anchors[node.id] = (x0 + 12, y0 + 12)
    edges = [(node.id, target, kind) for node in sorted(nodes, key=lambda n: (n.start, n.id))
             for kind, target in node.edges]
    return Layout(
        boxes=boxes, bands=bands, colx=colx, colw=colw, width=x + 16, height=scale.bottom + 24,
        anchors=anchors, edges=edges, scale=scale,
    )


# ---------------------------------------------------------------- Markdown


def inline(text):
    """A line's inline Markdown: code spans and links; the text itself escaped."""
    parts = re.split(r"(`[^`]+`)", text)
    out = []
    for part in parts:
        if part.startswith("`") and part.endswith("`") and len(part) > 2:
            out.append("<code>" + html.escape(part[1:-1]) + "</code>")
            continue
        escaped = html.escape(part, quote=True)
        escaped = MD_LINK.sub(
            lambda m: f'<a href="{m.group(2)}" rel="noopener">{m.group(1)}</a>', escaped
        )
        out.append(escaped)
    return "".join(out)


def render_markdown(text):
    """A survey as HTML: headings, paragraphs, bulleted and numbered lists, code blocks, links. No emphasis."""
    out, paragraph, items, kind, code = [], [], [], None, None

    def flush():
        nonlocal kind
        if paragraph:
            out.append("<p>" + inline(" ".join(paragraph)) + "</p>")
            paragraph.clear()
        if items:
            out.append(f"<{kind}>" + "".join(f"<li>{inline(item)}</li>" for item in items) + f"</{kind}>")
            items.clear()
        kind = None

    for line in text.split("\n"):
        if code is not None:
            if line.strip().startswith("```"):
                out.append("<pre><code>" + html.escape("\n".join(code)) + "</code></pre>")
                code = None
            else:
                code.append(line)
            continue
        if line.strip().startswith("```"):
            flush()
            code = []
            continue
        if not line.strip():
            flush()
            continue
        heading = re.match(r"(#{1,6})\s+(.*)$", line)
        bullet = re.match(r"\s*[-*]\s+(.*)$", line)
        number = re.match(r"\s*\d+[.)]\s+(.*)$", line)
        if heading:
            flush()
            level = len(heading.group(1))
            out.append(f"<h{level}>{inline(heading.group(2).strip())}</h{level}>")
        elif bullet or number:
            if paragraph:
                flush()
            wanted = "ul" if bullet else "ol"
            if kind not in (None, wanted):
                flush()
            kind = wanted
            items.append((bullet or number).group(1).strip())
        else:
            if items:
                flush()
            paragraph.append(line.strip())
    flush()
    return "\n".join(out)


def plain(text):
    """The survey's text without its Markdown marks, for the search box."""
    return re.sub(r"[`#\[\]()*]", " ", text)


# ---------------------------------------------------------------- the pages


def node_view(node):
    """What the page needs of one node, as JSON-ready data (the survey as HTML, its search text, its labels)."""
    return {
        "id": node.id,
        "title": node.title,
        "lanes": node.lanes,
        "regions": node.regions,
        "region_names": [REGIONS[r][0] for r in node.regions],
        "lane_names": [f"{lane} {LANES[lane][0]}" for lane in node.lanes],
        "start": node.start,
        "end": node.end,
        "dates": (
            fmt_date(node.start, node.start_uncertainty)
            + ("" if node.start == node.end else " to " + fmt_date(node.end, node.end_uncertainty))
        ),
        "era": era_of(node.start),
        "kind": node.kind,
        "kind_label": KINDS[node.kind],
        "status": node.status,
        "worldview": node.worldview,
        "edges": [{"type": kind, "to": target, "label": EDGE_TYPES[kind][0]} for kind, target in node.edges],
        "html": render_markdown(node.survey),
        "search": (node.id + " " + node.title + " " + plain(node.survey)).lower(),
    }


def esc(value):
    return html.escape(str(value), quote=True)


def graph_svg(layout):
    width, height = layout.width, layout.height
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" id="graph" width="{width:.0f}" height="{height:.0f}" '
        f'viewBox="0 0 {width:.0f} {height:.0f}" role="img" '
        'aria-label="The road-tree of physics: time runs down, one column per lane">',
        "<defs>",
    ]
    for number, (kind, (name, colour, _, _, _)) in enumerate(EDGE_TYPES.items()):
        parts.append(
            f'<marker id="arrow-{number}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" '
            f'markerHeight="7" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="{colour}"/></marker>'
        )
    parts.append("</defs>")
    for era in layout.scale.eras:
        eid = ERAS[era.index][0]
        fill = "#ffffff" if era.index % 2 == 0 else "#f2f4f7"
        parts.append(
            f'<rect x="0" y="{era.top:.1f}" width="{width:.0f}" height="{era.bottom - era.top:.1f}" fill="{fill}"/>'
            f'<line x1="0" x2="{width:.0f}" y1="{era.top:.1f}" y2="{era.top:.1f}" stroke="#aeb5c0"/>'
            f'<text x="10" y="{era.top + 18:.1f}" font-size="12" font-weight="bold" fill="#111">{eid}</text>'
            f'<text x="10" y="{era.top + 33:.1f}" font-size="11" fill="#222">{esc(era_label(era.index))}</text>'
        )
    parts.append(f'<line x1="{GUTTER}" x2="{GUTTER}" y1="0" y2="{height:.0f}" stroke="#aeb5c0"/>')
    for lane in range(1, 15):
        x = layout.colx[lane]
        name, _ = LANES[lane]
        parts.append(
            f'<rect x="{x:.1f}" y="0" width="{layout.colw[lane]:.1f}" height="{HEADER}" fill="#e9edf2"/>'
            f'<line x1="{x:.1f}" x2="{x:.1f}" y1="{HEADER}" y2="{height:.0f}" stroke="#d3d9e1"/>'
            f'<text x="{x + PAD + 4:.1f}" y="18" font-size="12" font-weight="bold" fill="#111">{lane}</text>'
        )
        for row, line in enumerate(textwrap.wrap(name, width=20)[:3]):
            parts.append(
                f'<text x="{x + PAD + 4:.1f}" y="{33 + row * 13}" font-size="11" fill="#111">{esc(line)}</text>'
            )
    for band in layout.bands:
        parts.append(
            f'<g class="band" data-id="{esc(band.id)}" tabindex="0" role="button" aria-label="{esc(band.id)}">'
            f'<rect x="{band.x0:.1f}" y="{band.y0:.1f}" width="{band.x1 - band.x0:.1f}" '
            f'height="{band.y1 - band.y0:.1f}" rx="6" fill="#6d5bd0" fill-opacity="0.12" '
            'stroke="#6d5bd0" stroke-dasharray="5 3" stroke-width="1"/></g>'
        )
    for source, target, kind in layout.edges:
        if source not in layout.anchors or target not in layout.anchors:
            continue
        (x1, y1), (x2, y2) = layout.anchors[source], layout.anchors[target]
        mid = (y1 + y2) / 2
        path = f"M{x1:.1f},{y1:.1f} C{x1:.1f},{mid:.1f} {x2:.1f},{mid:.1f} {x2:.1f},{y2:.1f}"
        name, colour, dash, stroke, double = EDGE_TYPES[kind]
        number = list(EDGE_TYPES).index(kind)
        dash_attr = f' stroke-dasharray="{dash}"' if dash else ""
        group = f'<g class="edge" data-from="{esc(source)}" data-to="{esc(target)}" data-type="{esc(kind)}">'
        if double:
            parts.append(
                group + f'<path d="{path}" fill="none" stroke="{colour}" stroke-width="{stroke + 3:.1f}" '
                f'marker-end="url(#arrow-{number})"/><path d="{path}" fill="none" stroke="#ffffff" '
                f'stroke-width="{stroke - 0.4:.1f}"/></g>'
            )
        else:
            parts.append(
                group + f'<path d="{path}" fill="none" stroke="{colour}" stroke-width="{stroke}"{dash_attr} '
                f'marker-end="url(#arrow-{number})"/></g>'
            )
    for box in layout.boxes:
        if len(box.span) < 2:
            continue
        mid = (box.y0 + box.y1) / 2
        xs = [layout.colx[lane] + layout.colw[lane] / 2 for lane in box.span]
        parts.append(f'<g class="span" data-id="{esc(box.id)}">'
                     f'<line x1="{min(xs):.1f}" x2="{max(xs):.1f}" y1="{mid:.1f}" y2="{mid:.1f}" '
                     'stroke="#3b3f47" stroke-width="1.2" stroke-dasharray="2 3"/>')
        for x in xs:
            parts.append(f'<line x1="{x:.1f}" x2="{x:.1f}" y1="{mid - 5:.1f}" y2="{mid + 5:.1f}" stroke="#3b3f47"/>')
        parts.append("</g>")
    for box in layout.boxes:
        parts.append(
            f'<g class="node" data-id="{esc(box.id)}" data-kind="{esc(box.kind)}" tabindex="0" role="button" '
            f'aria-label="{esc(box.id)}">'
            f'<rect x="{box.x0:.1f}" y="{box.y0:.1f}" width="{box.x1 - box.x0:.1f}" '
            f'height="{box.y1 - box.y0:.1f}" rx="8" fill="{box.colour}" stroke="#3b3f47" stroke-width="0.8"/>'
            f'<text x="{box.x0 + 6:.1f}" y="{box.y0 + 14:.1f}" font-size="10" fill="#333">{esc(box.date)}</text>'
        )
        for row, line in enumerate(box.lines):
            parts.append(
                f'<text x="{box.text_x:.1f}" y="{box.y0 + 27 + row * 13:.1f}" font-size="11" fill="#111">'
                f"{esc(line)}</text>"
            )
        parts.append("</g>")
    for band in layout.bands:
        for row, line in enumerate(band.lines):
            parts.append(
                f'<text x="{band.x0 + 8:.1f}" y="{band.y0 + 15 + row * 13:.1f}" font-size="11" font-weight="bold" '
                f'fill="#2d2470" pointer-events="none" data-id="{esc(band.id)}">{esc(line)}</text>'
            )
    parts.append("</svg>")
    return "\n".join(parts)


def sidebar():
    lanes = "".join(
        f'<label><input type="checkbox" data-group="lane" value="{lane}" checked> {lane} {esc(name)}</label>'
        for lane, (name, _) in LANES.items()
    )
    regions = "".join(
        f'<label><input type="checkbox" data-group="region" value="{rid}" checked>'
        f'<span class="swatch" style="background:{colour}"></span>{esc(name)}</label>'
        for rid, (name, colour) in REGIONS.items()
    )
    eras = "".join(
        f'<label><input type="checkbox" data-group="era" value="{index}" checked>{eid} {esc(era_label(index))}</label>'
        for index, (eid, _, _, _) in enumerate(ERAS)
    )
    kinds = "".join(
        f'<label><input type="checkbox" data-group="kind" value="{kid}" checked>{esc(name)}</label>'
        for kid, name in KINDS.items()
    )
    edges = []
    for kind, (name, colour, dash, stroke, double) in EDGE_TYPES.items():
        dash_attr = f' stroke-dasharray="{dash}"' if dash else ""
        line = f'<line x1="0" y1="6" x2="44" y2="6" stroke="{colour}" stroke-width="{stroke}"{dash_attr}/>'
        if double:
            line = (f'<line x1="0" y1="6" x2="44" y2="6" stroke="{colour}" stroke-width="4"/>'
                    '<line x1="0" y1="6" x2="44" y2="6" stroke="#ffffff" stroke-width="1.2"/>')
        edges.append(
            f'<div class="edge-key"><svg width="44" height="12" aria-hidden="true">{line}</svg>{esc(name)}'
            f" <span class=\"kind-id\">({esc(kind)})</span></div>"
        )
    return (
        '<input id="search" type="search" placeholder="Search titles and surveys" aria-label="Search">'
        '<p class="count-line" id="count"></p>'
        f"<details open><summary><h2>Lanes</h2></summary>{lanes}</details>"
        f"<details open><summary><h2>Regions</h2></summary>{regions}</details>"
        f"<details><summary><h2>Eras</h2></summary>{eras}</details>"
        f"<details><summary><h2>Kinds</h2></summary>{kinds}</details>"
        "<details open><summary><h2>Edges</h2></summary>"
        "<p>An arrow runs from a box to the box it names. A dashed band is a worldview, drawn across its lanes "
        "from its start to its end.</p>" + "".join(edges) + "</details>"
    )


PAGE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>The road-tree of physics</title>
<style>
:root { --ink: #111; --muted: #4a5160; --line: #c9ced6; --paper: #fff; }
* { box-sizing: border-box; }
html, body { height: 100%; margin: 0; }
body { color: var(--ink); background: var(--paper); font: 14px/1.45 system-ui, -apple-system, "Segoe UI", sans-serif;
  display: flex; flex-direction: column; }
header { padding: 8px 14px; border-bottom: 1px solid var(--line); display: flex; align-items: baseline; gap: 18px;
  flex-wrap: wrap; }
header h1 { font-size: 18px; margin: 0; }
header .hint { color: var(--muted); }
main { flex: 1; display: flex; min-height: 0; position: relative; }
aside.filters { width: 252px; flex: none; border-right: 1px solid var(--line); overflow-y: auto; padding: 8px 12px 30px;
  font-size: 12.5px; }
aside.filters summary { cursor: pointer; }
aside.filters summary h2 { display: inline; font-size: 13px; margin: 0; }
aside.filters details { margin: 8px 0; }
aside.filters label { display: flex; gap: 6px; align-items: center; padding: 1px 0; }
aside.filters p { margin: 6px 0; }
#search { width: 100%; padding: 5px 7px; border: 1px solid var(--line); border-radius: 4px; font: inherit; }
.count-line { color: var(--muted); margin: 6px 0; }
.swatch { display: inline-block; width: 12px; height: 12px; border: 1px solid #3b3f47; border-radius: 3px; flex: none; }
.edge-key { display: flex; align-items: center; gap: 6px; padding: 2px 0; }
.edge-key svg { flex: none; }
.kind-id { color: var(--muted); }
.graph { flex: 1; overflow: auto; min-width: 0; }
.graph svg { display: block; }
.node { cursor: pointer; }
.node:focus, .band:focus { outline: none; }
.node:hover rect, .node:focus rect, .node.sel rect { stroke: #000; stroke-width: 2.2; }
.band:hover rect, .band:focus rect, .band.sel rect { stroke-width: 2.2; fill-opacity: 0.22; }
.node.off, .band.off, .edge.off, text.off { display: none; }
.edge.dim { opacity: 0.12; }
#panel { position: absolute; top: 0; right: 0; bottom: 0; width: min(480px, 94vw); background: var(--paper);
  border-left: 1px solid var(--line); box-shadow: -6px 0 18px rgba(0, 0, 0, 0.12); overflow-y: auto;
  padding: 14px 18px 40px; z-index: 5; }
#panel[hidden] { display: none; }
#panel .close { float: right; font: inherit; padding: 2px 10px; border: 1px solid var(--line); background: #fff;
  border-radius: 4px; cursor: pointer; color: var(--ink); }
#panel h2 { font-size: 18px; margin: 0 0 6px; padding-right: 70px; }
#panel .meta { color: var(--muted); font-size: 12.5px; margin-bottom: 10px; }
#panel h3 { font-size: 14px; margin: 16px 0 4px; }
#panel ul { padding-left: 18px; margin: 4px 0; }
#panel a { color: #0b4f9c; }
.survey p, .survey li { font-size: 13.5px; }
.survey h1 { font-size: 17px; margin: 16px 0 6px; }
.survey h2 { font-size: 15px; margin: 16px 0 6px; }
.survey h3 { font-size: 14px; margin: 14px 0 4px; }
.survey pre { white-space: pre-wrap; font-size: 12.5px; background: #f4f5f7; padding: 8px; }
code { font-size: 12.5px; }
@media (max-width: 800px) {
  main { flex-direction: column; }
  aside.filters { width: auto; max-height: 34vh; border-right: 0; border-bottom: 1px solid var(--line); }
}
</style>
</head>
<body>
<header><h1>The road-tree of physics</h1><span class="hint">Time runs down. Click a box for its survey.</span></header>
<main>
<aside class="filters">FILTERS</aside>
<div class="graph" id="graph-wrap">GRAPH</div>
<aside id="panel" hidden aria-live="polite"></aside>
</main>
<script type="application/json" id="data">DATA</script>
<script>
SCRIPT
</script>
</body>
</html>
"""

SCRIPT = """(function () {
  "use strict";
  var D = JSON.parse(document.getElementById("data").textContent);
  var byId = {};
  D.nodes.forEach(function (n) { byId[n.id] = n; });
  var graph = document.getElementById("graph-wrap");
  var panel = document.getElementById("panel");
  var count = document.getElementById("count");
  var search = document.getElementById("search");

  function esc(s) {
    return String(s).replace(/[&<>"']/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
    });
  }
  function checked(group) {
    var out = {};
    document.querySelectorAll('input[data-group="' + group + '"]').forEach(function (box) {
      if (box.checked) { out[box.value] = true; }
    });
    return out;
  }
  function apply() {
    var lanes = checked("lane"), regions = checked("region"), eras = checked("era"), kinds = checked("kind");
    var q = search.value.trim().toLowerCase();
    var shown = {}, total = 0;
    D.nodes.forEach(function (n) {
      var ok = n.lanes.some(function (l) { return lanes[l]; })
        && n.regions.some(function (r) { return regions[r]; })
        && eras[n.era] && kinds[n.kind] && (q === "" || n.search.indexOf(q) >= 0);
      shown[n.id] = !!ok;
      if (ok) { total += 1; }
    });
    graph.querySelectorAll("[data-id]").forEach(function (el) {
      el.classList.toggle("off", !shown[el.getAttribute("data-id")]);
    });
    graph.querySelectorAll("g.edge").forEach(function (el) {
      el.classList.toggle("off", !(shown[el.getAttribute("data-from")] && shown[el.getAttribute("data-to")]));
    });
    count.textContent = total + " of " + D.nodes.length + " nodes shown";
  }
  function highlight(id) {
    graph.querySelectorAll("g.edge").forEach(function (el) {
      var on = !!id && (el.getAttribute("data-from") === id || el.getAttribute("data-to") === id);
      el.classList.toggle("dim", !!id && !on);
    });
    graph.querySelectorAll(".sel").forEach(function (el) { el.classList.remove("sel"); });
    if (id) {
      graph.querySelectorAll('[data-id="' + id + '"]').forEach(function (el) { el.classList.add("sel"); });
    }
  }
  function open(id) {
    var n = byId[id];
    if (!n) { return; }
    highlight(id);
    var out = '<button class="close" type="button">Close</button>';
    out += "<h2>" + esc(n.title) + "</h2>";
    out += '<div class="meta">' + esc(n.dates) + " · " + esc(n.kind_label) + " · " + esc(n.status)
      + "<br>Lanes: " + esc(n.lane_names.join("; ")) + "<br>Regions: " + esc(n.region_names.join("; ")) + "</div>";
    out += '<div class="survey">' + n.html + "</div>";
    var outgoing = n.edges.map(function (e) {
      return "<li>" + esc(e.label) + " " + linkTo(e.to) + "</li>";
    });
    var incoming = [];
    D.nodes.forEach(function (m) {
      m.edges.forEach(function (e) {
        if (e.to === id) { incoming.push("<li>" + linkTo(m.id) + " " + esc(e.label) + " this node</li>"); }
      });
    });
    out += "<h3>Edges from this node</h3>" + (outgoing.length ? "<ul>" + outgoing.join("") + "</ul>" : "<p>None.</p>");
    out += "<h3>Edges into this node</h3>" + (incoming.length ? "<ul>" + incoming.join("") + "</ul>" : "<p>None.</p>");
    panel.innerHTML = out;
    panel.hidden = false;
    panel.scrollTop = 0;
  }
  function linkTo(id) {
    var n = byId[id];
    return '<a href="#' + esc(id) + '" data-goto="' + esc(id) + '">' + esc(n ? n.title : id) + "</a>";
  }
  function close() {
    panel.hidden = true;
    highlight(null);
    history.replaceState(null, "", location.pathname + location.search);
  }

  graph.addEventListener("click", function (e) {
    var el = e.target.closest("[data-id]");
    if (el && !el.classList.contains("off") && el.tagName.toLowerCase() !== "text") {
      open(el.getAttribute("data-id"));
    }
  });
  graph.addEventListener("keydown", function (e) {
    var el = e.target.closest("[data-id]");
    if (el && (e.key === "Enter" || e.key === " ")) { e.preventDefault(); open(el.getAttribute("data-id")); }
  });
  panel.addEventListener("click", function (e) {
    if (e.target.closest(".close")) { close(); return; }
    var link = e.target.closest("a[data-goto]");
    if (link) { e.preventDefault(); open(link.getAttribute("data-goto")); }
  });
  document.querySelectorAll("aside.filters input").forEach(function (input) {
    input.addEventListener(input.type === "search" ? "input" : "change", apply);
  });
  window.addEventListener("hashchange", function () {
    var id = location.hash.slice(1);
    if (byId[id]) { open(id); }
  });
  apply();
  var start = location.hash.slice(1);
  if (byId[start]) { open(start); }
})();
"""


def index_page(nodes, layout):
    data = {"nodes": [node_view(node) for node in nodes]}
    blob = json.dumps(data, ensure_ascii=False, indent=1, sort_keys=True).replace("</", "<\\/")
    page = PAGE.replace("FILTERS", sidebar())
    page = page.replace("GRAPH", graph_svg(layout))
    page = page.replace("DATA", blob)
    return page.replace("SCRIPT", SCRIPT)


def all_page(nodes):
    ordered = sorted(nodes, key=lambda n: (n.start, n.id))
    toc = "".join(
        f'<li><a href="#{esc(n.id)}">{esc(n.title)}</a> ({esc(fmt_date(n.start, n.start_uncertainty))})</li>'
        for n in ordered
    )
    articles = []
    for node in ordered:
        view = node_view(node)
        edges = "".join(f"<li>{esc(e['label'])} <a href=\"#{esc(e['to'])}\">{esc(e['to'])}</a></li>" for e in view["edges"])
        articles.append(
            f'<article id="{esc(node.id)}"><h2>{esc(node.title)}</h2>'
            f'<p class="meta">{esc(view["dates"])} · {esc(view["kind_label"])} · lanes '
            f'{esc("; ".join(view["lane_names"]))} · regions {esc("; ".join(view["region_names"]))} · '
            f'{esc(node.status)}</p>'
            f'<div class="survey">{view["html"]}</div>'
            + (f"<h3>Edges</h3><ul>{edges}</ul>" if edges else "")
            + "</article>"
        )
    return (
        '<!doctype html>\n<html lang="en"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width, initial-scale=1">'
        "<title>The road-tree of physics: every survey</title><style>"
        "body { color: #111; background: #fff; max-width: 46em; margin: 0 auto; padding: 24px 16px 60px;"
        ' font: 16px/1.55 Georgia, "Times New Roman", serif; }'
        "h1 { font-size: 26px; } h2 { font-size: 21px; margin: 2.2em 0 .3em; }"
        ".meta { color: #4a5160; font-size: 14px; } .survey h2 { font-size: 17px; margin: 1.2em 0 .3em; }"
        ".survey h3 { font-size: 16px; } a { color: #0b4f9c; } code { font-size: 14px; }"
        "pre { white-space: pre-wrap; font-size: 14px; } nav li { margin: 2px 0; font-size: 14px; }"
        "@media print { a { color: #111; text-decoration: none; } article { break-inside: auto; }"
        " h2 { break-after: avoid; } nav { font-size: 11px; } }"
        "</style></head><body>"
        "<h1>The road-tree of physics: every survey</h1>"
        f'<p class="meta">{len(ordered)} nodes in time order. The graph is in <a href="index.html">index.html</a>.</p>'
        f"<nav><h2>Contents</h2><ol>{toc}</ol></nav>"
        + "".join(articles)
        + "</body></html>\n"
    )


def roadtree_json(nodes):
    ordered = sorted(nodes, key=lambda n: (n.start, n.id))
    data = {
        "about": "The road-tree of physics: every node's front matter and survey (docs/book/history/README.md).",
        "eras": [
            {"id": eid, "first": first, "last": last, "label": era_label(i)}
            for i, (eid, first, last, _) in enumerate(ERAS)
        ],
        "lanes": [{"number": lane, "name": name, "slug": slug} for lane, (name, slug) in LANES.items()],
        "regions": [{"id": rid, "name": name, "colour": colour} for rid, (name, colour) in REGIONS.items()],
        "kinds": KINDS,
        "edge_types": {kind: name for kind, (name, *_rest) in EDGE_TYPES.items()},
        "nodes": [
            {
                "id": n.id,
                "title": n.title,
                "lanes": n.lanes,
                "regions": n.regions,
                "start": n.start,
                "start_uncertainty": n.start_uncertainty,
                "end": n.end,
                "end_uncertainty": n.end_uncertainty,
                "kind": n.kind,
                "worldview": n.worldview,
                "edges": [{"type": kind, "to": target} for kind, target in n.edges],
                "tiers": n.tiers,
                "chapters": n.chapters,
                "status": n.status,
                "file": n.path,
                "survey": n.survey,
            }
            for n in ordered
        ],
    }
    return json.dumps(data, ensure_ascii=False, indent=2) + "\n"


def build(nodes_dir):
    """The outputs as text by name, or the errors. Nothing is written here."""
    nodes, errors = load_nodes(nodes_dir)
    errors = errors + validate(nodes)
    if errors:
        return None, errors
    layout = compute_layout(nodes)
    outputs = {
        "index.html": index_page(nodes, layout),
        "all.html": all_page(nodes),
        "roadtree.json": roadtree_json(nodes),
    }
    return outputs, []


def main(argv):
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--check", action="store_true", help="exit 1 if an output is missing or stale")
    parser.add_argument("--nodes", type=Path, default=NODES, help="the folder of lane folders of nodes")
    parser.add_argument("--out", type=Path, default=OUT, help="the folder the outputs are written to")
    args = parser.parse_args(argv)
    outputs, errors = build(args.nodes)
    if errors:
        for error in errors:
            print(error, file=sys.stderr)
        print(f"{len(errors)} error(s); nothing written", file=sys.stderr)
        return 1
    if args.check:
        stale = []
        for name, text in outputs.items():
            target = args.out / name
            if not target.is_file() or target.read_text(encoding="utf-8") != text:
                stale.append(name)
        if stale:
            print("stale: " + ", ".join(stale) + " (run tools/build_history.py)", file=sys.stderr)
            return 1
        print("the outputs are current")
        return 0
    args.out.mkdir(parents=True, exist_ok=True)
    for name, text in outputs.items():
        with open(args.out / name, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(text)
        print(f"wrote {args.out / name}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
