"""The project's word style (docs/guides/project-style.md), as a scan.

    python3 tools/style.py scan      every tracked text file; exit 1 on a hit, each listed as file:line
    python3 tools/style.py ste [--summary] PATH...   Simplified Technical English breaks: file, line, rule, sentence
    python3 tools/style.py ste --raw PATH...         each break with the raw sentence as written
    python3 tools/style.py ste-apply PAIRS.json [BASEDIR]  apply {"FILE": [[OLD, NEW], ...]}; rewraps changed blocks
    python3 tools/style.py ste-split PATH...         mechanical pass: split at semicolons, split paragraphs over 6

The scan finds:

- "X, not Y", "not X, but Y", "no X but Y", "rather than" and "instead of";
- "not just", "not only" and "not merely";
- a foil, "X, never Y" or "and never";
- honestly, genuinely, genuine, actually, truly, really, simply and merely;
- bold in Markdown (**...** or __...__) outside a heading, a code span and a code block, tables
  included, and <strong> or <b> in a guide page's template or a book applet;
- a run-in label: a paragraph or a list item that opens on an italic phrase ending in ".", ":" or "?";
- italics around lowercase words outside a definition: a phrase in italics that starts lowercase,
  longer than a symbol, with no definition beside it ("a *range* is", "a *kick*, the", "called *x*");
- a callout word at the start of a line: "Note:", "Important:", "Key point", "Warning:", "Tip:".
- staged framing: "for exactly this reason", "answers this question", "one and only one", "this is exactly why";
- a closing back-reference: "says so", "does so", "does it so", "noted so", "now does it", in prose (code blocks
  and code spans are not read).

A never that is itself the fact (a rule, a refusal, a conserved quantity) stays, listed in
ALLOW with its reason, and so does a quotation. Line breaks are folded, so a phrase split
over two lines is found. The rule follows UniverseBuilder's tools/checks/style.py.
"""

import re
import subprocess
import sys
import textwrap
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RULE = re.compile(
    r"\b(honestly|genuinely|genuine|actually|truly|really|simply(?! connected)|merely)\b"  # "simply connected" is topology
    r"|, not [a-z]+[ ,.;:)]|\bnot [a-z]+, but\b|\brather than\b|\binstead of\b"
    r"|\bnot (?:just|only|merely)\b|\bno [a-z]+ but\b|(?:,|;|—| -) never\b|\band never\b"
    r"|\bfor (?:exactly|precisely) (?:this|that) reason\b|\banswers (?:exactly )?(?:this|that|one|the) question\b"
    r"|\bexactly one question\b|\bone and only one\b|\b(?:this|that) is (?:exactly|precisely) (?:why|what|how)\b"
    r"|\bis exactly what\b",
    re.IGNORECASE,
)
# A closing back-reference points back at a clause and leaves its content to the reader. Read in prose only:
# _backrefs leaves out a Markdown file's code blocks and code spans, as the emphasis rules do.
BACKREF = re.compile(r"\b(say|says|said|note|notes|noted|do|does|did) (it )?so\b|\bnow does it\b", re.IGNORECASE)
TEXT = (".py", ".md", ".txt", ".toml")
SKIP = (
    "docs/book/",  # graduate physics book prose uses natural scholarly voice (docs/book/STYLE.md)
    "Physics Engine From Scratch — Tiered Build Specification.md",  # the spec, quoted as written
    "docs/lab/guide/",  # built from the code and the registries, which are scanned at their source
    "tools/style.py",  # the rule itself, which names every phrase it bans
    "docs/project/reference/",  # the owner's reference style guides, quoted verbatim
    "docs/guides/agent-operations.md",  # the owner's general guide, kept as given (owner note 134)
    "docs/guides/agent-delegation.md",  # the owner's general guide, kept as given (owner note 134)
    "docs/guides/research-guide.md",  # the owner's general guide, kept as given (owner note 134)
    "docs/guides/style-guide.md",  # the owner's general guide, kept as given (owner note 134)
    "docs/project/plans/archive/",  # archived historical records keep their text as written (project-style.md)
    "docs/project/plans/owner_notes_",  # owner's historical notes keep their text as written (project-style.md)
)
# Bold stays inside its paragraph and its table row, and opens after a space or a mark, not a letter or a
# digit: "dt**2 a step" is a power.
_INNER = r"(?:(?!\n[ \t]*\n)(?!\n[ \t]*\|)[\s\S])+?"
BOLD = re.compile(
    r"(?<![\w)\]*\\])\*\*(?=\S)((?:(?!\*\*)(?!\n[ \t]*\n)(?!\n[ \t]*\|)[\s\S])+?)(?<=\S)\*\*(?![\w(*])"
    r"|(?<![\w\\])__(?=\S)(" + _INNER + r")(?<=\S)__(?!\w)"
)
HTML_BOLD = re.compile(r"<(?:strong|b)>", re.IGNORECASE)
CALLOUT = re.compile(
    r"^[\s#>*+-]*(?:\d+[.)]\s*)?(?:Note|Important|Warning|Tip|Caution)\s*:|^[\s#>*+-]*Key points?\b",
    re.IGNORECASE | re.MULTILINE,
)
FENCE = re.compile(r"^\s*(```|~~~)")
ITALIC = re.compile(
    r"(?<![*\w\\])\*(?=[^\s*])([^*\n]+?)(?<=[^\s*])\*(?![*\w])"
    r"|(?<![\w\\])_(?=[^\s_])([^_\n]+?)(?<=[^\s_])_(?!\w)"
)
RUN_IN = re.compile(
    r"^[ \t]*(?:[-*+][ \t]+|\d+[.)][ \t]+)?(?:\*[^*\n]+?[.?]\*(?=[ \t]+[A-Z\"“(])|\*[^*\n]+?:\*|\*[^*\n]+?\*[.:])"
    r"(?=[ \t]+\S)",
    re.M,
)
# The book sets a term in italics where its prose defines it, often with {{define:...}}; its
# sheet, docs/book/STYLE.md, holds that use, so its italics are left to its review.
BOOK = "docs/book/"
# Verbatim source files, quoted as their publishers wrote them: not prose, and never edited.
VERBATIM = "simulation/datasets/files/"
# A definition beside a term in italics: a verb or a gloss after it, a naming word before it.
DEFINED_AFTER = re.compile(
    r"(?:[ \t]+[^\s*.;:,]+){0,3}?[ \t]*(?:,|\(|:|—|–|;)"
    r"|(?:[ \t]+[^\s*.;:,]+){0,3}?[ \t]+(?:is|are|was|were|means|asks|holds|counts|when|if)\b"
    r"|[ \t]+or\b|\{\{(?:define|index):"
)
DEFINED_BEFORE = re.compile(
    r"(?:\b(?:is|are|called|calls|call|named|termed|labelled|labeled|known as|said to|defines)"
    r"(?:\s+of)?(?:\s+(?:the|a|an|be|its|it))?|\(|\[|\*[ \t]+or)\s*$"
)

# A phrase the rule finds that stays: (the snippet as it stands, folded to one line; why).
ALLOW = [
    ("`clearly`, `obviously`, `essentially`, `actually`", "the STE filler list names the words it bans"),
    ("`basically`, `simply`, `just`", "the STE filler list names the words it bans"),
    (
        'no "X, not Y", "not X but Y", "X — not Y", "not because X but because Y"',
        "the rule naming what it bans",
    ),
    ('no "rather than" and no "instead of"', "the rule naming what it bans"),
    ('no "not just", "not only", "not merely"', "the rule naming what it bans"),
    (
        '"actually", "genuinely", "genuine", "really", "simply", "truly", "honestly", "merely"',
        "the rule naming what it bans",
    ),
    ('"X, never Y", "its A, never B", "A and never B"', "the rule naming what it bans"),
    ('"it is for exactly this reason", "for precisely this reason", "it has one and only one purpose"', "the rule naming what it bans"),
    ('"this answers this question", "this answers exactly this question", "the range answers exactly one question", "this is exactly why"', "the rule naming what it bans"),
    ('"says so", "does so", "does it so", "noted so" and "now does it"', "the rule naming what it bans"),
    ('"Estimated, not proven" becomes', "the style sheet's example of a rewrite"),
    ("built  checked, not written ", "verbatim CLI build output quoted in tutorial console blocks"),
    ("h kept, not E ", "verbatim CLI principles output quoted in tutorial console blocks"),
    ('"A force, not a field" becomes', "the style sheet's example of a rewrite"),
    ('"Rather than accumulate, it computes" becomes', "the style sheet's example of a rewrite"),
    ("We simply utilize the rule.", "tests/test_style.py fixture testing STE filler detection"),
    ("simply utilize", "tests/test_style.py fixture testing STE fence/table skipping"),
    ("$$\nsimply\n$$", "tests/test_style.py fixture testing STE math skipping"),
    ('"The ball lands at 2.02 s, and the explainer says so"', "the style sheet's example of a closing back-reference"),
    (
        '"The step of 0.01 s keeps the error under 1 mm, and the lesson does it so for the drop too"',
        "the style sheet's example of a closing back-reference",
    ),
    ("once made, never changes", "a rule: a quantity and a vector are immutable"),
    ("and never replaced or removed", "a rule: the telemetry registry only grows (A1.12)"),
    ("chosen before a run and never changes", "a rule: a mass is fixed during a run (A2.1)"),
    ("setRowVisible(row, not vector)", "Python's not"),
    (
        "They are never the subject of a sentence and never stand in for the statement.",
        "the style sheet's own rule",
    ),
    (
        '"and the explainer and lesson now say so", "and this now does it", "noted so", "does it so"',
        "the owner's rule quoting its own banned examples (owner's notes 2026-10-08, item 15)",
    ),
    ("refused to do so, and instead started precessing", "a quotation: the source's words keep their form"),
    ("for some reason refused to do so", "a quotation: the source's words keep their form"),
    (
        "tier 0, not stated; the constructs need tier 0.",
        "the compiler's own output, quoted from a run in docs/language/tutorial/",
    ),
]


def _files():
    """Every tracked or new text file the scan reads, the guide pages' templates among them."""
    listed = subprocess.run(
        ["git", "ls-files", "--cached", "--others", "--exclude-standard"],
        cwd=ROOT, capture_output=True, text=True, check=True,
    ).stdout.splitlines()  # fmt: skip
    return [
        name for name in listed
        if (name.endswith(TEXT) and not any(name.startswith(s) for s in SKIP) or _guide_text(name))
        and (ROOT / name).exists()
    ]  # fmt: skip


def _guide_text(name):
    """A guide page's template or one of the book's applets, written by hand (the built
    pages are skipped)."""
    applet = name.startswith("docs/book/applets/") and name.endswith(".js")
    return applet or name.endswith(".html") and (
        name.startswith("docs/lab/guide/pages/") or name == "docs/lab/guide/index.template.html"
    )


def _folded(text):
    """(the folded text, the index in `text` each of its characters came from).

    Each line break, with the indentation and comment marks after it, folds to one space.
    A blank line stays a break.
    """
    out, origin, i = [], [], 0
    while i < len(text):
        if text[i] == "\n":
            j = i + 1
            while j < len(text) and text[j] in " \t#":
                j += 1
            out.append("\n" if j < len(text) and text[j] == "\n" else " ")
            origin.append(i)
            i = j
            continue
        out.append(text[i])
        origin.append(i)
        i += 1
    return "".join(out), origin


def hits():
    """Every phrase the rule finds that ALLOW does not keep, as (file, line, phrase, context)."""
    found = []
    for name in _files():
        if name.startswith(VERBATIM):
            continue  # verbatim source files, quoted as their publishers wrote them, are not prose
        text = (ROOT / name).read_text(encoding="utf-8")
        folded, origin = _folded(text)
        for match in RULE.finditer(folded):
            start, end = match.span()
            if _kept(folded, start, end, match.group(0)):
                continue
            context = folded[max(0, start - 50) : end + 30].replace("\n", " ")
            found.append((name, text.count("\n", 0, origin[start]) + 1, match.group(0), context))
        found += _emphasis(name, text)
        found += _backrefs(name, text)
    return found


def _kept(folded, start, end, phrase):
    """Whether ALLOW keeps the `phrase` found at folded[start:end]: a snippet that holds it lies beside it."""
    return any(
        snippet.find(phrase) >= 0 and folded.find(snippet, max(0, start - len(snippet)), end + len(snippet)) >= 0
        for snippet, _ in ALLOW
    )


def _backrefs(name, text):
    """Each closing back-reference in the prose, as (file, line, phrase, context): a Markdown file's code blocks
    and code spans are left out, and its headings are read."""
    prose = _prose(text, blank_headings=False) if name.endswith(".md") else text
    folded, origin = _folded(prose)
    found = []
    for match in BACKREF.finditer(folded):
        start, end = match.span()
        if _kept(folded, start, end, match.group(0)):
            continue
        context = folded[max(0, start - 50) : end + 30].replace("\n", " ")
        found.append((name, text.count("\n", 0, origin[start]) + 1, match.group(0), context))
    return found


def _emphasis(name, text):
    """Bold, run-in labels, italic emphasis and callouts, as (file, line, phrase, context)."""
    found = []
    if name.startswith(VERBATIM):
        return found  # verbatim source files are not prose
    if name.endswith(".md"):
        prose = _prose(text)
        for match in BOLD.finditer(prose):
            line = text.count("\n", 0, match.start()) + 1
            found.append((name, line, "bold", match.group(0)[:80].replace("\n", " ")))
        labels = []
        for match in RUN_IN.finditer(prose):
            labels.append(match.span())
            line = text.count("\n", 0, match.start()) + 1
            found.append((name, line, "run-in label", match.group(0).strip()[:80]))
        for match in ITALIC.finditer(prose) if not name.startswith(BOOK) else ():
            inner = match.group(1) or match.group(2)
            if any(start <= match.start() < end for start, end in labels):
                continue  # found as a run-in label
            if not inner[0].islower() or len(inner) <= 3:
                continue  # a title, a name or a symbol
            if DEFINED_AFTER.match(prose, match.end()) or DEFINED_BEFORE.search(prose, 0, match.start()):
                continue  # a term at its definition
            line = text.count("\n", 0, match.start()) + 1
            found.append((name, line, "italic emphasis", match.group(0)[:80]))
    elif name.endswith((".html", ".js")):
        for match in HTML_BOLD.finditer(text):
            found.append((name, text.count("\n", 0, match.start()) + 1, "bold", match.group(0)))
    checked = _prose(text) if name.endswith(".md") else text
    for match in CALLOUT.finditer(checked):
        line = text.count("\n", 0, match.start()) + 1
        found.append((name, line, "callout", text.splitlines()[line - 1].strip()[:80]))
    return found


def _prose(text, blank_headings=True):
    """`text` with its code blocks, code spans and escapes blanked, and its headings too unless `blank_headings`
    is false.

    Each blanked character becomes a space (an "x" in a code span), so a match keeps its place in `text`.
    """
    out, fence = [], None
    lines = text.split("\n")
    in_front = bool(lines and lines[0].strip() == "---")
    for idx, line in enumerate(lines):
        if in_front:
            out.append(" " * len(line))
            if idx > 0 and line.strip() == "---":
                in_front = False
            continue
        opened = FENCE.match(line)
        if fence or opened:
            if fence and line.strip().startswith(fence):
                fence = None
            elif not fence:
                fence = opened.group(1)
            out.append(" " * len(line))
        elif blank_headings and line.lstrip().startswith("#"):
            out.append(" " * len(line))
        else:
            out.append(line)
    prose = re.sub(r"(`+).+?\1", _blanked, "\n".join(out), flags=re.S)
    prose = re.sub(r"\$\$.*?\$\$|\$[^$\n]*\$", _blanked, prose, flags=re.S)  # math is not a marker
    return re.sub(r"\\[*_]", "  ", prose)


def _blanked(match):
    """A code span's text with every character but a line break made an "x": it keeps its place and its
    width, and a bold or italic phrase around code still has words in it."""
    return re.sub(r"[^\n]", "x", match.group(0))


# --- Simplified Technical English (ASD-STE100) mode: `python tools/style.py ste PATH...` ---

STE_WORDS = {
    "utilize": "use", "utilise": "use", "in order to": "to", "prior to": "before", "subsequently": "then",
    "commence": "start", "terminate": "stop", "approximately": "about", "additionally": "also",
    "however": "but", "therefore": "so", "numerous": "many", "sufficient": "enough", "require": "need",
    "requires": "needs", "obtain": "get", "demonstrate": "show", "indicate": "show", "regarding": "about",
    "whereas": "but", "in addition": "also", "a number of": "some", "due to the fact that": "because",
    "in the event that": "if", "with respect to": "about", "perform": "do", "assist": "help",
    "locate": "find", "modify": "change", "purchase": "buy", "attempt": "try", "ensure": "make sure",
}
STE_FILLER = ["basically", "simply", "note that", "it is important to", "in fact", "of course", "clearly",
              "obviously", "essentially", "actually", "just"]
STE_ADJ = {  # a participle that acts as an adjective or a name, not a passive verb
    "gone", "labelled", "unchanged", "undecided", "unverified", "unresolved", "unstated", "unmeasured", "unaffected", "unbroken",
    "based", "closed", "open", "given", "fixed", "bounded", "unbounded", "connected", "related", "supposed",
    "used", "named", "called", "scaled", "coupled", "damped", "driven", "isolated", "equal", "tired",
    "excited", "interested", "limited", "unlimited", "complete", "completed", "finished", "defined",
    "undefined", "bound", "conserved", "stated", "ordered", "unordered", "nested", "sorted", "mixed",
}
STE_IRREG = ("done|made|taken|given|shown|seen|known|held|kept|set|put|run|built|found|chosen|drawn|written|"
             "read|left|lost|sent|spent|thrown|broken|gone|got|led|met|paid|said|told|understood|won|worn")
STE_PASSIVE = re.compile(r"\b(?:is|are|was|were|be|been|being)\s+(?:not\s+)?(\w+)\b", re.I)
STE_STOP = set("""a an the this that these those of in on at to for from by with without and or but if then so as
is are was were be been being not no it its they them their we our you your he she his her i can could will
would shall should may might must do does did done has have had which who whom whose what when where why how
than into onto over under between through each every all any some more most less least very also only both
either neither such same other another about above below up down out off again once here there""".split())
STE_VERBISH = re.compile(r"(?:ed|ing|ly|es)$")
STE_WORD = re.compile(r"[^\W\d_][\w'-]*")
# Words that end a noun run: prepositions, numerals, adverbs and the common verbs in -s that the suffix test misses.
STE_NOT_NOUN = set("""after before per against along beside besides within since across near apart inside outside
past away forward still now alone toward towards around behind beyond until while because though although whether
upon via among onto unless one two three four five six seven eight nine ten first second third own cannot yet
already even just ever never always often too much many few reads holds keeps stays runs falls turns stops needs
returns adds sets shows ends gives takes makes puts gets moves acts starts pulls meets sits fits says tells calls
counts lists leaves keeps lets uses builds finds draws writes means grows drops hits rises lands spins works heads
points itself themselves et al free relative real exact new old full whole same main next last other use lie lies
move act last lasts lift lifts fall follow follows give take make keep hold run read stay need show set add turn
stop start pull meet sit fit tell call count list leave let build find draw write mean grow drop hit rise land spin
work point see go goes come comes put get pass agree agrees depend depends apply applies carry carries hang hung push
reach reaches cross crosses fix fixes match matches check checks load loads open opens lift wherever whenever
small large long short thin thick wide narrow high low lower upper steady ideal uniform generic positive negative
single double simple almost closer opposite nearly well de la le les des du der die das und van von si sur dans
ad per choose switch return press drag select click type compare plot nevertheless elsewhere otherwise struck
wound held found built kept left gave drew came went took rose fell grew threw knew saw wrote ran sat stood began
brought taught thought caught sought meant felt arrive arrives fuse""".split())
# Unit symbols and placeholders: not words of the sentence.
STE_UNITS = set("""m s kg km mm cm nm um g mg n j w k v a c pa hz rad sr mol ms ns us ps h min mpc kpc pc au ly ev
kev mev gev tev t x y z dx dt dv de ln log sin cos tan exp""".split())


def _ste_named_terms():
    """The named terms of the guide (physics terms and the project's own), as lower-case word tuples: the
    noun-cluster rule counts each as one word."""
    try:
        text = (ROOT / "docs" / "guides" / "project-style.md").read_text(encoding="utf-8")
    except OSError:
        return set()
    m = re.search(r"^Named terms[^:]*:(.*?)(?:\n\n|\Z)", text, re.M | re.S)
    terms = re.findall(r"`([^`]+)`", m.group(1)) if m else []
    return {tuple(STE_WORD.findall(x.lower())) for x in terms if STE_WORD.findall(x)}


STE_TERMS = _ste_named_terms()
STE_TERMS_SINGLE = {t[0] for t in STE_TERMS if len(t) == 1}
STE_TERMS_MULTI = sorted((t for t in STE_TERMS if len(t) > 1), key=len, reverse=True)


def _ste_units(words):
    """The words of a sentence as units for the noun-cluster rule: a named term of several words, or a run of
    capitalized words inside the sentence (a title or a proper name), is one unit."""
    low = [w.lower() for w in words]
    out, i = [], 0
    while i < len(words):
        for t in STE_TERMS_MULTI:
            if tuple(low[i:i + len(t)]) == t:
                out.append(" ".join(words[i:i + len(t)]))
                i += len(t)
                break
        else:
            j = i
            while i > 0 and j < len(words) and words[j][:1].isupper() and len(words[j]) > 1:
                j += 1
            if j - i > 1:
                out.append(" ".join(words[i:j]))
                i = j
            else:
                out.append(words[i])
                i += 1
    return out


def _ste_is_noun(w):
    """Whether a unit can be part of a noun run."""
    lw = w.lower()
    if " " in w:
        return True
    if lw in STE_STOP or lw in STE_NOT_NOUN or lw in STE_UNITS or len(lw) == 1 or lw.endswith(("'s", "'")):
        return False
    if lw in STE_TERMS_SINGLE:
        return True
    if re.fullmatch(STE_IRREG, lw) or re.search(r"(?:wards?|where|wise)$|-$|\d", lw):
        return False
    if len(lw) < 3 or re.search(r"[a-z][A-Z]", w):  # a symbol written in plain text: uA, rx
        return False
    if re.search(r"[^su]s$", lw):  # a word in -s can be a verb: it ends the run uncounted
        return False
    return not STE_VERBISH.search(lw)


def _ste_paragraphs(text):
    """(first line, procedural, paragraph text) for each prose paragraph of `text`: the front matter, the code,
    the display math, the tables, the quotations and the headings are left out; a list item is a paragraph."""
    lines = text.split("\n")
    i = 0
    if lines and lines[0].strip() == "---":
        for j in range(1, len(lines)):
            if lines[j].strip() == "---":
                i = j + 1
                break
    out, cur, fence, math = [], None, None, False

    def flush():
        nonlocal cur
        if cur:
            out.append((cur[0], cur[1], " ".join(cur[2])))
        cur = None

    for n in range(i, len(lines)):
        line = lines[n]
        st = line.strip()
        opened = FENCE.match(line)
        if fence or opened:
            flush()
            if fence and st.startswith(fence):
                fence = None
            elif not fence:
                fence = opened.group(1)
            continue
        if st.count("$$") % 2 == 1:
            flush()
            math = not math
            continue
        if math or not st or st.startswith(("#", ">", "|", "<", "---", "***", "![")):
            flush()
            continue
        item = re.match(r"([-*+]|\d+[.)])\s+(.*)", st)
        if item:
            flush()
            cur = (n + 1, item.group(1)[0].isdigit(), [item.group(2)])
        elif cur:
            cur[2].append(st)
        else:
            cur = (n + 1, False, [st])
    flush()
    return out


def _ste_clean(par):
    """A paragraph with its code spans, math and link targets removed."""
    par = re.sub(r"(`+).+?\1", " X ", par)
    par = re.sub(r"\$\$.*?\$\$|\$[^$]*\$", " X ", par)
    par = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", par)
    par = re.sub(r"https?://\S+|\S*/\S+|\b\w+\.(?:py|md|html|json|csv|txt|js|css)\b", " X ", par)
    return re.sub(r"[*_]{1,2}", "", par)


# Abbreviations whose full stop does not end a sentence: journals, citation words and reference marks.
STE_ABBR = set("""phys rev lett proc soc trans rep suppl vol vols pp p eq eqs fig figs tab sec ch cf vs approx dr prof ltd
inc al ed eds ca app ref refs nat ann astrophys astron geophys phil res mech celest nachr ges wiss math kl acad sci eng
mon inst stand technol mol e.g i.e""".split())
# A reference entry: author initials ("R. A. Hulse") or a name followed by a quoted title ("Emmy Noether, "..."),
# and a year in parentheses, a bare year or a journal in italics.
CITE_AUTHOR = re.compile(r"(?:[A-Z]\.\s?){1,3}[A-Z][\w'-]+|[A-Z][a-z]+(?: [A-Z][\w'-]+)+, [\"“*]")
CITE_MARK = re.compile(r"\((?:1[5-9]|20)\d\d[a-z]?\)|\*[^*]+\*|\b(?:1[5-9]|20)\d\d\b|\bpp?\. \d")


# A unit prefix (kilo, mega, milli, micro ...) written as its own word between a number and a unit symbol: "10 k N".
STE_PREFIX_WORDS = set("da h k M G T P E d c m µ μ u n p f".split())
STE_NUMBER = re.compile(r"^[+\-−]?\d[\d.,]*(?:[eE][+\-−]?\d+)?$")


def _ste_is_unit_symbol(words):
    """Whether a single capital that ends the words after them is a unit symbol: it follows a number ("a force of
    10 N."), or a unit prefix that follows a number ("10 k N."). A capital after a number is a unit, not an initial."""
    def number(w):
        return bool(STE_NUMBER.match(w.strip("([\"'“«*_")))
    if words and number(words[-1]):
        return True
    return len(words) >= 2 and words[-1] in STE_PREFIX_WORDS and number(words[-2])


def _ste_ends_abbrev(prefix):
    """Whether `prefix`, which ends in a full stop, ends in an abbreviation or an initial: 'Rev.', 'eq.', 'R.'.
    A single capital after a number or a unit prefix is a unit symbol ("10 N."), so it does not."""
    words = prefix.split()
    if not words:
        return False
    token = words[-1].rstrip(".").strip("([\"'“«*_")
    if token.lower() in STE_ABBR:
        return True
    if len(token) == 1 and token.isupper() and token.isalpha():  # an initial, as in "R. A. Hulse"
        return not _ste_is_unit_symbol(words[:-1])
    return False


def _ste_split(text, first=r"[A-Z\"($]"):
    """The sentences of `text`: a full stop, question or exclamation mark followed by a capital (or `first`) ends one,
    unless the full stop follows an abbreviation or an initial."""
    pieces, prev = [], 0
    for m in re.finditer(r"[.!?]\s+(?=" + first + ")", text):
        if m.group(0)[0] == "." and _ste_ends_abbrev(text[:m.start() + 1]):
            continue
        pieces.append(text[prev:m.start() + 1])
        prev = m.end()
    pieces.append(text[prev:])
    return [x.strip() for x in pieces if x.strip()]


def _ste_is_citation(par):
    """Whether a paragraph is a reference entry: its checks are the citation's, not the prose rules."""
    head = par.strip()
    return bool(CITE_AUTHOR.match(head) and CITE_MARK.search(head))


def _ste_sentences(par):
    return _ste_split(par)


def _ste_sentence_rules(sent, procedural):
    """The rule names a sentence breaks."""
    sent = re.sub(r'"[^"]*"|“[^”]*”|«[^»]*»', ",", sent)  # a quotation keeps its source's words: no rule counts them
    found, low = [], sent.lower()
    words = STE_WORD.findall(sent)
    if len(words) > (20 if procedural else 25):
        found.append("length")
    for m in STE_PASSIVE.finditer(sent):
        w = m.group(1).lower()
        if w not in STE_ADJ and (re.fullmatch(STE_IRREG, w) or (w.endswith("ed") and len(w) > 4)):
            found.append("passive")
            break
    for bad, good in STE_WORDS.items():
        if re.search(rf"\b{re.escape(bad)}\b", low):
            found.append(f"word:{bad}->{good}")
    for filler in STE_FILLER:
        if re.search(rf"\b{re.escape(filler)}\b", low):
            found.append(f"filler:{filler}")
    run, units = 0, []
    if re.search(r"\bet al\b|\bdoi\b|\b(?:1[5-9]|20)\d\d\b", sent):  # a citation names a work: its title is a name
        sent = ""
    if "=" in sent or "|" in sent:  # a formula or a table row in plain text
        sent = ""
    for k, part in enumerate(re.split(r"[,;:()\[\]—–→←]|\s-\s", sent)):  # punctuation ends a noun run
        units += _ste_units(STE_WORD.findall(part))[1 if k == 0 else 0:] + [""]
    for w in units:
        if w and _ste_is_noun(w):
            run += 1
            if run > 3:
                found.append("nouns")
                break
        else:
            run = 0
    return found


def ste_file(name, text):
    """Every STE break of one file as (line, rule, sentence)."""
    found = []
    for line, procedural, par in _ste_paragraphs(text):
        if _ste_is_citation(par):
            continue
        sents = _ste_sentences(_ste_clean(par))
        if len(sents) > 6:
            found.append((line, "paragraph", f"{len(sents)} sentences: {sents[0]}"))
        for sent in sents:
            for rule in _ste_sentence_rules(sent, procedural):
                found.append((line, rule, sent))
    return found


def _ste_paths(paths):
    for raw in paths:
        p = Path(raw)
        if p.is_dir():
            yield from sorted(p.rglob("*.md"))
        elif p.suffix == ".md":
            yield p


# Records kept with their text as written: the book has its own style, an archived file and the owner's notes are
# records, and the reference style guides are quoted verbatim.
STE_SKIP = ("docs/book/", "/archive/", "owner_notes_", "docs/project/reference/")


def ste_main(args):
    """Print each STE break as a table; with `--summary`, the counts per rule and per directory."""
    summary = "--summary" in args
    paths = [a for a in args if a != "--summary"]
    per_rule, per_dir, total = {}, {}, 0
    for p in _ste_paths(paths):
        if any(part in p.as_posix() for part in STE_SKIP):
            continue
        for line, rule, sent in ste_file(p.as_posix(), p.read_text(encoding="utf-8", errors="replace")):
            total += 1
            key = rule.split(":")[0]
            per_rule[key] = per_rule.get(key, 0) + 1
            d = "/".join(p.parts[:3]) if p.parts[:1] == ("docs",) and len(p.parts) > 3 else "/".join(p.parts[:2]) if len(p.parts) > 2 else "."
            per_dir[d] = per_dir.get(d, 0) + 1
            if not summary:
                print(f"{p}\t{line}\t{rule}\t{sent[:80]}")
    print(f"{total} breaks")
    if summary:
        for k, v in sorted(per_rule.items()):
            print(f"rule {k}\t{v}")
        for k, v in sorted(per_dir.items()):
            print(f"dir {k}\t{v}")
    return 1 if total else 0


# --- STE helpers for lanes: `ste --raw`, `ste-apply PAIRS.json`, `ste-split PATH...` ---
_FENCE = re.compile(r"^\s*(```|~~~)")


def blocks(lines):
    """(start, end, kind) of each prose paragraph, kind 'item' or 'para'; other lines untouched."""
    out, i, fence, math = [], 0, None, False
    if lines and lines[0].strip() == '---':
        for j in range(1, len(lines)):
            if lines[j].strip() == '---':
                i = j + 1
                break
    cur = None
    def flush(end):
        nonlocal cur
        if cur:
            out.append((cur[0], end, cur[1]))
        cur = None
    n = i
    while n < len(lines):
        line = lines[n]; st = line.strip()
        if fence or _FENCE.match(line):
            flush(n)
            if fence and st.startswith(fence):
                fence = None
            elif not fence:
                fence = _FENCE.match(line).group(1)
            n += 1; continue
        if st.count('$$') % 2 == 1:
            flush(n); math = not math; n += 1; continue
        if math or not st or st.startswith(('#', '>', '|', '<', '---', '***', '![', ':::')) or line.startswith('    ') and cur is None and not re.match(r"\s*([-*+]|\d+[.)])\s", line):
            flush(n); n += 1; continue
        if re.match(r"\s*([-*+]|\d+[.)])\s+", line):
            flush(n); cur = (n, 'item')
        elif cur is None:
            cur = (n, 'para')
        n += 1
    flush(n)
    return out


def protect_split(text):
    """Split at '; ' outside code, parens, brackets and quotes, where both sides are clauses of 4 words or more."""
    out, depth, code, quote, i, last = [], 0, False, False, 0, 0
    res = ''
    segs = []
    for k, ch in enumerate(text):
        if ch == '`':
            code = not code
        elif not code:
            if ch in '([':
                depth += 1
            elif ch in ')]':
                depth = max(0, depth - 1)
            elif ch == '"':
                quote = not quote
            elif ch == '$':
                code = code
        if ch == ';' and not code and depth == 0 and not quote and text[k + 1:k + 2] == ' ':
            segs.append(k)
    if not segs:
        return text
    pieces, prev = [], 0
    for k in segs:
        pieces.append(text[prev:k]); prev = k + 2
    pieces.append(text[prev:])
    res = pieces[0]
    for p in pieces[1:]:
        left = re.split(r"[.!?:]\s", res)[-1]
        right = re.split(r";\s|[.!?]\s", p)[0]
        if len(STE_WORD.findall(left)) >= 4 and len(STE_WORD.findall(right)) >= 4 and p[:1].isalpha():
            res += '. ' + p[0].upper() + p[1:]
        else:
            res += '; ' + p
    return res




def _wrap(text, width, initial, subsequent):
    """Wrap `text` at `width` without a break inside link text, a code span or math."""
    def keep(m):
        return m.group(0).replace(" ", "\x00")
    guarded = re.sub(r"\[[^\]\n]*\]|`[^`]*`|\$[^$]*\$", keep, text)
    lines = textwrap.wrap(guarded, width=width, initial_indent=initial, subsequent_indent=subsequent,
                          break_long_words=False, break_on_hyphens=False)
    return [l.replace("\x00", " ") for l in lines]


def _ste_rewrap(lines, width=120):
    """Rewrap each prose block of `lines` that has a line over `width` columns."""
    new = list(lines)
    for start, end, kind in reversed(blocks(lines)):
        chunk = lines[start:end]
        if all(len(l) <= width for l in chunk):
            continue
        m = re.match(r"(\s*)(([-*+]|\d+[.)])\s+)?", chunk[0])
        indent, marker = m.group(1), m.group(2) or ""
        body = " ".join(l.strip() for l in chunk)
        body = body[len(marker.strip()):].lstrip() if marker else body
        cont = indent + " " * len(marker)
        new[start:end] = _wrap(body, width, indent + marker, cont)
    return new


_SUBJECT_START = (
    "the", "a", "an", "it", "its", "this", "that", "these", "those", "each", "every", "no", "all", "both", "we",
    "they", "he", "she", "there", "one", "two", "three", "his", "her", "their", "our", "any", "some", "both", "only",
)


def clause_split(text):
    """Split a sentence at ', and|but|so ' when a subject starts the next clause and both sides are 6 words or more.
    Skips code spans, math, brackets and quotes."""
    out, depth, code, quote, math, last = [], 0, False, False, False, 0
    cuts = []
    for k, ch in enumerate(text):
        if ch == "`":
            code = not code
        elif ch == "$":
            math = not math
        elif code or math:
            continue
        elif ch in "([":
            depth += 1
        elif ch in ")]":
            depth = max(0, depth - 1)
        elif ch == '"':
            quote = not quote
        elif ch == "," and depth == 0 and not quote:
            m = re.match(r", (and|but|so) ([A-Za-z]+)", text[k:])
            if m and m.group(2).lower() in _SUBJECT_START:
                cuts.append((k, k + m.end(1), m.group(1)))
    res, prev, cap = "", 0, False
    for k, e, conj in cuts:
        left = text[prev:k]
        right_sent = re.split(r"[.!?]\s", text[e:])[0]
        left_sent = re.split(r"[.!?:]\s", text[:k])[-1]
        if len(STE_WORD.findall(left_sent)) >= 6 and len(STE_WORD.findall(right_sent)) >= 6:
            seg = text[prev:k]
            if cap:
                seg = seg[:1].upper() + seg[1:]
            res += seg + "."
            if conj == "and":
                res += " "
                cap = True
            else:
                res += " " + conj.capitalize() + " "
                cap = False
            prev = e + 1
    seg = text[prev:]
    if cap:
        seg = seg[:1].upper() + seg[1:]
    return res + seg


def ste_raw(paths):
    """Each break with the sentence as written (no markup cleaned): [rules] file:line sentence."""
    total = 0
    for p in _ste_paths(paths):
        if any(part in p.as_posix() for part in STE_SKIP):
            continue
        text = p.read_text(encoding="utf-8")
        for line, procedural, par in _ste_paragraphs(text):
            if _ste_is_citation(par):
                continue
            raws = _ste_split(par, r"[A-Z\"(`*_\[$]")
            sents = _ste_sentences(_ste_clean(par))
            if len(sents) > 6:
                print(f"{p}:{line} PARAGRAPH {len(sents)}")
                total += 1
            for r in raws:
                rules = _ste_sentence_rules(_ste_clean(r), procedural)
                if rules:
                    total += 1
                    print(f"[{','.join(x.split(':')[0] for x in rules)}] {p}:{line} {r}")
    print(f"{total} breaks")
    return 1 if total else 0


def ste_apply(pairs_file, base=""):
    """Apply {"FILE": [[OLD, NEW], ...]}: OLD matches with any run of whitespace; changed blocks are rewrapped.
    FILE is read under `base` when one is given."""
    pairs = json.loads(Path(pairs_file).read_text(encoding="utf-8"))
    done = missing = 0
    for name, items in pairs.items():
        name = str(Path(base) / name)
        text = Path(name).read_text(encoding="utf-8")
        for old, new in items:
            pat = r"\s+".join(re.escape(w) for w in old.split())
            text, k = re.subn(pat, lambda m: new, text)
            if k:
                done += 1
            else:
                missing += 1
                print(f"MISSING in {name}: {old[:80]}")
        Path(name).write_text("\n".join(_ste_rewrap(text.split("\n"))), encoding="utf-8")
    print(f"{done} applied, {missing} missing")
    return 1 if missing else 0


def ste_split(paths):
    """Mechanical pass: split sentences over the limit at semicolons (clauses of 4 words or more), split paragraphs of
    more than 6 sentences into groups of 5, rewrap at 120 columns."""
    for p in _ste_paths(paths):
        if any(part in p.as_posix() for part in STE_SKIP):
            continue
        lines = p.read_text(encoding="utf-8").split("\n")
        new = list(lines)
        for start, end, kind in reversed(blocks(lines)):
            chunk = lines[start:end]
            m = re.match(r"(\s*)(([-*+]|\d+[.)])\s+)?", chunk[0])
            indent, marker = m.group(1), m.group(2) or ""
            body = " ".join(l.strip() for l in chunk)
            if marker and body.startswith(marker.strip()):
                body = body[len(marker.strip()):].lstrip()
            sents = _ste_sentences(_ste_clean(body))
            procedural = kind == "item" and marker[:1].isdigit()
            long_ = any("length" in _ste_sentence_rules(x, procedural) for x in sents)
            body2 = clause_split(protect_split(body)) if long_ else body
            raw = [x for x in re.split(r"(?<=[.!?])\s+(?=[A-Z\"(])", body2) if x]
            if len(_ste_sentences(_ste_clean(body2))) > 6 and len(raw) > 6:
                paras = [" ".join(raw[j:j + 5]) for j in range(0, len(raw), 5)]
            else:
                paras = [body2]
            if body2 == body and len(paras) == 1:
                continue
            cont = indent + " " * len(marker)
            out = []
            for pi, ptext in enumerate(paras):
                if pi:
                    out.append("")
                out += _wrap(ptext, 120, (indent + marker) if pi == 0 else cont, cont)
            new[start:end] = out
        p.write_text("\n".join(new), encoding="utf-8")
    return 0


def main(argv):
    """Run the scan `argv` asks for, print each hit and their count; the exit code."""
    if argv[1:2] == ["ste"]:
        if "--raw" in argv:
            return ste_raw([a for a in argv[2:] if a != "--raw"])
        return ste_main(argv[2:])
    if argv[1:2] == ["ste-apply"] and len(argv) in (3, 4):
        return ste_apply(argv[2], argv[3] if len(argv) == 4 else "")
    if argv[1:2] == ["ste-split"]:
        return ste_split(argv[2:])
    if argv[1:] != ["scan"]:
        print(__doc__)
        return 2
    found = hits()
    for name, line, phrase, context in found:
        print(f"{name}:{line}: {phrase!r} in …{context}…")
    print(f"{len(found)} hits")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
