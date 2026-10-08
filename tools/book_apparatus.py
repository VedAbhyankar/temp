"""The book's apparatus, read from docs/book/ and checked against its schemas in
docs/book/schemas/: the works cited (references.json), written out in the forms of The
Chicago Manual of Style, 17th edition, notes and bibliography; the terms (glossary.json);
the events and their dates (chronology.json); the experiments and data sets
(experiments.json).

Each file is checked against its JSON Schema by check(), which reads the part of JSON
Schema the book's schemas use. A reference is a CSL-JSON item (the form Zotero and Pandoc
read), of the types and fields its schema lists. From it the build writes three forms:

- the shortened note, Knuth, Art of Computer Programming, §4.2.2 (CMOS 14.29), for a
  citation [@knuth1997, §4.2.2] in the text, set as a footnote;
- the full note, Donald E. Knuth, The Art of Computer Programming, vol. 2, ..., for a
  citation in a list of further reading;
- the bibliography entry, Knuth, Donald E. The Art of Computer Programming. Vol. 2, ...,
  one per work, in the bibliography at the end of the book.

docs/book/README.md says how to write an entry. Standard library only.
"""

import html
import json
import re
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BOOK = ROOT / "docs" / "book"
SCHEMAS = BOOK / "schemas"


# --- the schemas ---------------------------------------------------------------------------------


def _is(value, kind):
    if isinstance(kind, list):
        return any(_is(value, one) for one in kind)
    if kind == "integer":
        return isinstance(value, int) and not isinstance(value, bool)
    if kind == "number":
        return isinstance(value, (int, float)) and not isinstance(value, bool)
    types = {"object": dict, "array": list, "string": str, "boolean": bool}
    return isinstance(value, types[kind])


def _named(item, index):
    """An array item's name in a message: its id or term, else its place."""
    if isinstance(item, dict):
        for field in ("id", "term"):
            if isinstance(item.get(field), str):
                return item[field]
    return str(index)


def check(value, schema, where="", root=None):
    """The ways `value` breaks `schema`, as messages; [] when it keeps it. The schema is
    JSON Schema, of the keywords the book's schemas use: type, enum, const, pattern,
    minLength, minimum, maximum, items, minItems, uniqueItems, properties, required,
    additionalProperties, anyOf and $ref to #/$defs/NAME."""
    root = root if root is not None else schema
    where = where or "the file"
    if "$ref" in schema:
        return check(value, root["$defs"][schema["$ref"].removeprefix("#/$defs/")], where, root)
    if "anyOf" in schema:
        if all(check(value, option, where, root) for option in schema["anyOf"]):
            return [f"{where}: {json.dumps(value, ensure_ascii=False)[:70]} has none of its forms"]
    if "type" in schema and not _is(value, schema["type"]):
        found = json.dumps(value, ensure_ascii=False)[:70]
        return [f"{where}: wants {schema['type']}, found {found}"]
    problems = []
    if "enum" in schema and value not in schema["enum"]:
        problems.append(f"{where}: {value!r} is none of {', '.join(map(str, schema['enum']))}")
    if "const" in schema and value != schema["const"]:
        problems.append(f"{where}: {value!r} should be {schema['const']!r}")
    if isinstance(value, str):
        if "pattern" in schema and not re.search(schema["pattern"], value):
            problems.append(f"{where}: {value!r} is not of the form {schema['pattern']}")
        if len(value) < schema.get("minLength", 0):
            problems.append(f"{where}: is empty")
    if _is(value, "number"):
        low, high = schema.get("minimum", value), schema.get("maximum", value)
        if not low <= value <= high:
            problems.append(f"{where}: {value} lies outside {low} to {high}")
    if isinstance(value, list):
        if len(value) < schema.get("minItems", 0):
            problems.append(f"{where}: needs at least {schema['minItems']} item(s)")
        if schema.get("uniqueItems"):
            seen = [json.dumps(item, sort_keys=True) for item in value]
            if len(seen) != len(set(seen)):
                problems.append(f"{where}: an item is given twice")
        if "items" in schema:
            for i, item in enumerate(value):
                problems += check(item, schema["items"], f"{where}[{_named(item, i)}]", root)
    if isinstance(value, dict):
        for name in schema.get("required", []):
            if name not in value:
                problems.append(f"{where}: {name!r} is missing")
        fields = schema.get("properties", {})
        extra = schema.get("additionalProperties", True)
        for name, item in value.items():
            if name in fields:
                problems += check(item, fields[name], f"{where}.{name}", root)
            elif extra is False:
                problems.append(f"{where}: no field {name!r} in this schema")
            elif isinstance(extra, dict):
                problems += check(item, extra, f"{where}.{name}", root)
    return problems


def load(name, path=None):
    """docs/book/NAME.json, read and checked against docs/book/schemas/NAME.schema.json.
    ValueError lists what breaks the schema."""
    path = Path(path) if path else BOOK / f"{name}.json"
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as error:
        raise ValueError(f"{path.name} is no JSON: {error}") from None
    schema = json.loads((SCHEMAS / f"{name}.schema.json").read_text(encoding="utf-8"))
    problems = check(data, schema)
    if problems:
        shown = "\n  ".join(problems[:20])
        raise ValueError(f"{path.name} breaks its schema, schemas/{name}.schema.json:\n  {shown}")
    return data


def in_order(items, field, what):
    """ValueError unless the items run in order of `field`, case aside, each once: entries
    kept in order merge cleanly when several authors add to one file at once."""
    names = [item[field] for item in items]
    folded = [name.casefold() for name in names]
    if len(set(folded)) != len(folded):
        twice = sorted({name for name in names if folded.count(name.casefold()) > 1})
        raise ValueError(f"{what}: {', '.join(twice)} given twice")
    for before, after in zip(names, names[1:]):
        if before.casefold() > after.casefold():
            raise ValueError(
                f"{what}: keep the entries in order of {field}: {after!r} before {before!r}"
            )


# --- writing Chicago's forms ----------------------------------------------------------------------

ITALIC_TITLE = {"book", "report", "standard", "dataset"}
MONTHS = ("January", "February", "March", "April", "May", "June", "July", "August",
          "September", "October", "November", "December")  # fmt: skip
ARTICLE = re.compile(r"^(?:A|An|The)\s+")


def _plain(words):
    return html.unescape(re.sub(r"<[^>]+>", "", words))


def _then(text, mark):
    """`text` followed by the mark "." or ",", as Chicago sets it: inside a closing
    quotation mark, and left out after a question or exclamation mark."""
    if not text:
        return text
    tags = re.search(r"(?:</[a-z]+>)+$", text)
    if tags and text[: tags.start()].endswith("”"):  # inside the quotation mark, in a link
        return _then(text[: tags.start()], mark) + tags.group(0)
    if _plain(text).rstrip("”’").endswith(("?", "!")):
        return text
    if text.endswith("”"):
        return text[:-1] + mark + "”"
    if _plain(text).endswith(mark):
        return text
    return text + mark


def _joined(pieces, mark):
    """The non-empty pieces, each followed by `mark` (". " or ", ") as _then sets it."""
    pieces = [piece for piece in pieces if piece]
    out = ""
    for piece in pieces:
        out = f"{_then(out, mark.strip())} {piece}" if out else piece
    return out


def closed(text):
    """The text closed with a period, as a note ends."""
    return _then(text, ".")


def sentence_case(text):
    """The text with its first letter a capital, as a note opens (see → See)."""
    return text[:1].upper() + text[1:] if text[:1].islower() else text


def _sentences(pieces):
    """The pieces as sentences, each closed with a period: a bibliography entry."""
    return _then(_joined(pieces, ". "), ".")


def _year(date):
    """A CSL date as Chicago gives a year, or a full date (October 6, 2026) with `full`."""
    if not date:
        return ""
    if "literal" in date:
        return html.escape(date["literal"])
    return str(date["date-parts"][0][0])


def _full_date(date):
    if not date or "literal" in date:
        return _year(date)
    parts = date["date-parts"][0]
    if len(parts) == 3:
        return f"{MONTHS[parts[1] - 1]} {parts[2]}, {parts[0]}"
    if len(parts) == 2:
        return f"{MONTHS[parts[1] - 1]} {parts[0]}"
    return str(parts[0])


def pages(text):
    """A range of pages, its second number shortened as Chicago does (CMOS 9.61):
    224–242 becomes 224–42, 101–108 becomes 101–8, 1496–1504 becomes 1496–504."""
    found = re.fullmatch(r"\s*(\d+)\s*[-–]+\s*(\d+)\s*", text or "")
    if not found:
        return html.escape(text or "")
    first, last = found.groups()
    start = int(first)
    if start < 100 or start % 100 == 0 or len(first) != len(last):
        return f"{first}–{last}"
    differ = next((i for i, (a, b) in enumerate(zip(first, last)) if a != b), len(last) - 1)
    kept = last[differ:]
    if start % 100 >= 10:
        kept = last[min(differ, len(last) - 2) :]
    return f"{first}–{kept}"


def _given_first(name):
    if "literal" in name:
        return html.escape(name["literal"])
    words = " ".join(part for part in (name.get("given", ""), name["family"]) if part)
    return html.escape(words + (f", {name['suffix']}" if name.get("suffix") else ""))


def _family_first(name):
    if "literal" in name:
        return html.escape(name["literal"])
    words = name["family"] + (f", {name['given']}" if name.get("given") else "")
    return html.escape(words + (f", {name['suffix']}" if name.get("suffix") else ""))


def _surname(name):
    return html.escape(name.get("literal") or name["family"])


def _series(names):
    """A, A and B, A, B, and C: Chicago's serial comma."""
    if len(names) == 1:
        return names[0]
    if len(names) == 2:
        return f"{names[0]} and {names[1]}"
    return ", ".join(names[:-1]) + ", and " + names[-1]


def _bibliography_names(names):
    """The first name inverted, the rest given first; past ten, seven and et al. (CMOS 14.76)."""
    shown = [_family_first(names[0])] + [_given_first(name) for name in names[1:]]
    if len(names) > 10:
        return ", ".join(shown[:7]) + ", et al."
    if len(shown) == 2:
        return f"{shown[0]}, and {shown[1]}"
    return _series(shown)


def _note_names(names, short=False):
    """In a note: every name given first, or surnames alone in a shortened note; four or
    more become the first and et al. (CMOS 14.76)."""
    shown = [_surname(name) if short else _given_first(name) for name in names]
    if len(shown) >= 4:
        return f"{shown[0]} et al."
    return _series(shown)


def _ordinal(number):
    n = int(number)
    suffix = "th" if 10 <= n % 100 <= 20 else {1: "st", 2: "nd", 3: "rd"}.get(n % 10, "th")
    return f"{n}{suffix}"


def _edition(entry):
    """3rd ed. for an edition given as a number; as written otherwise (Rev. ed.)."""
    edition = str(entry.get("edition", ""))
    return f"{_ordinal(edition)} ed." if edition.isdigit() else html.escape(edition)


def _published(entry, original=False):
    """Place: Publisher, Year."""
    prefix = "original-" if original else ""
    place = html.escape(entry.get(f"{prefix}publisher-place", ""))
    publisher = html.escape(entry.get(f"{prefix}publisher", ""))
    year = _year(entry.get(f"{prefix}date" if original else "issued"))
    maker = f"{place}: {publisher}" if place and publisher else place or publisher
    return ", ".join(part for part in (maker, year) if part)


def source_href(entry):
    """The work's own address, where a reader goes for the source: its DOI as
    https://doi.org/, else its URL; None for a work with neither."""
    if entry.get("DOI"):
        return f"https://doi.org/{entry['DOI']}"
    return entry.get("URL") or None


def _link(entry):
    href = source_href(entry)
    if not href:
        return ""
    return f'<a href="{html.escape(href)}">{html.escape(href)}</a>'


def _title(entry, short=False):
    words = html.escape(short_title(entry) if short else entry["title"])
    if entry["type"] in ITALIC_TITLE:
        return f"<i>{words}</i>"
    if entry["type"] == "manuscript":
        return words
    return f"“{words}”"


def short_title(entry):
    """The title a shortened note gives: title-short, or the main title, its subtitle and a
    leading article left off, when that is four words or fewer (CMOS 14.30)."""
    if entry.get("title-short"):
        return entry["title-short"]
    main = ARTICLE.sub("", entry["title"].split(":")[0]).strip()
    if len(main.split()) > 4:
        raise ValueError(
            f"references.json: {entry['id']}'s title is longer than four words; give it a "
            "title-short, four words or fewer (CMOS 14.30)"
        )
    return main


def _lead(entry, note=False):
    """The names an entry opens with: the authors, else the editors with ed. or eds."""
    if entry.get("author"):
        return _note_names(entry["author"]) if note else _bibliography_names(entry["author"])
    if entry.get("editor"):
        names = _note_names(entry["editor"]) if note else _bibliography_names(entry["editor"])
        return f"{names}, {'ed.' if len(entry['editor']) == 1 else 'eds.'}"
    return ""


def _contributors(entry, note=False):
    """Edited by and translated by, after the title (ed. and trans. in a note)."""
    out = []
    if entry.get("editor") and entry.get("author"):
        names = _note_names(entry["editor"])
        out.append(f"{'ed.' if note else 'Edited by'} {names}")
    if entry.get("translator"):
        names = _note_names(entry["translator"])
        out.append(f"{'trans.' if note else 'Translated by'} {names}")
    return out


def _volume(entry, note=False):
    if not entry.get("volume") or entry["type"] in ("article-journal",):
        return ""
    word = "vol." if note else "Vol."
    volume = f"{word} {html.escape(str(entry['volume']))}"
    if entry.get("volume-title"):
        volume += f", <i>{html.escape(entry['volume-title'])}</i>"
    return volume


def _journal(entry, locus=""):
    """Numerische Mathematik 18, no. 3 (1971): 224–42, the page cited in place of the range."""
    facts = f"<i>{html.escape(entry['container-title'])}</i>"
    if entry.get("volume"):
        facts += f" {html.escape(str(entry['volume']))}"
    if entry.get("issue"):
        facts += f", no. {html.escape(str(entry['issue']))}"
    facts += f" ({_year(entry.get('issued'))})"
    where = locus or pages(entry.get("page", ""))
    return f"{facts}: {where}" if where else facts


def _magazine(entry, locus=""):
    """SIAM News, July 1992, 11: a magazine is cited by its date, its volume and issue left out (CMOS 14.181)."""
    facts = [f"<i>{html.escape(entry['container-title'])}</i>", _full_date(entry.get("issued"))]
    return _joined(facts + [locus or pages(entry.get("page", ""))], ", ")


def _occasion(entry):
    """Lecture, 8.01 Physics I, Massachusetts Institute of Technology, Cambridge, MA, 1999:
    a talk by its kind, its occasion, its place and its date (CMOS 14.217)."""
    parts = [html.escape(entry.get("genre", "Lecture"))]
    parts += [html.escape(entry.get(field, "")) for field in ("container-title", "publisher",
              "publisher-place")]  # fmt: skip
    return _joined(parts + [_full_date(entry.get("issued"))], ", ")


def bibliography_entry(entry):
    """The entry as the bibliography gives it (CMOS 14, notes-bibliography style), in HTML."""
    kind = entry["type"]
    lead = _lead(entry)
    title = _title(entry)
    note = html.escape(entry.get("note", ""))
    if kind == "article-journal":
        return _sentences([lead, title, _journal(entry), _link(entry), note])
    if kind == "article-magazine":
        return _sentences([lead, title, _magazine(entry), _link(entry), note])
    if kind == "speech":
        return _sentences([lead, title, _occasion(entry), _link(entry), note])
    if kind in ("chapter", "paper-conference"):
        inside = f"In <i>{html.escape(entry['container-title'])}</i>"
        if entry.get("container-author"):
            inside += f", by {_note_names(entry['container-author'])}"
        if entry.get("editor"):
            inside += f", edited by {_note_names(entry['editor'])}"
        if entry.get("page"):
            inside += f", {pages(entry['page'])}"
        lead = _bibliography_names(entry["author"]) if entry.get("author") else ""
        return _sentences([lead, title, inside, _published(entry), _link(entry), note])
    if kind == "thesis":
        facts = ", ".join(
            part
            for part in (html.escape(entry.get("genre", "")), html.escape(entry.get("publisher", "")),
                         _year(entry.get("issued")))  # fmt: skip
            if part
        )
        return _sentences([lead, title, facts, _link(entry), note])
    if kind == "manuscript":
        held = ", ".join(
            html.escape(entry.get(field, ""))
            for field in ("archive", "archive-place")
            if entry.get(field)
        )
        return _sentences(
            [lead, title, _year(entry.get("issued")), html.escape(entry.get("archive_location", "")),
             held, _link(entry), note]
        )  # fmt: skip
    if kind == "webpage":
        accessed = f"Accessed {_full_date(entry['accessed'])}" if entry.get("accessed") else ""
        return _sentences(
            [lead, title, html.escape(entry.get("container-title", "")),
             _full_date(entry.get("issued")), accessed, _link(entry), note]
        )  # fmt: skip
    # a book, a report, a standard or a dataset: a work published on its own
    original = ""
    if entry.get("original-title"):
        made = _published(entry, original=True)
        original = f"Originally published as <i>{html.escape(entry['original-title'])}</i>"
        original += f" ({made})" if made else ""
    number = html.escape(str(entry.get("number", "")))
    version = f"Version {html.escape(str(entry['version']))}" if entry.get("version") else ""
    series = html.escape(entry.get("collection-title", ""))
    return _sentences(
        [lead, title, _volume(entry), *_contributors(entry), _edition(entry), version, series,
         number, _published(entry), original, _link(entry), note]
    )  # fmt: skip


def full_note(entry, locus=""):
    """The entry as a first, full note gives it (CMOS 14.20), the locus at its end, without
    the closing period: Donald E. Knuth, The Art of ..., 3rd ed. (Reading, MA: ..., 1997), 230."""
    kind = entry["type"]
    lead = _lead(entry, note=True)
    title = _title(entry)
    where = html.escape(locus)
    if kind == "article-journal":
        return _joined([lead, title, _journal(entry, where), _link(entry)], ", ")
    if kind == "article-magazine":
        return _joined([lead, title, _magazine(entry, where), _link(entry)], ", ")
    if kind == "speech":
        return _joined([_joined([lead, title], ", ") + f" ({_occasion(entry)})", where], ", ")
    if kind in ("chapter", "paper-conference"):
        inside = f"in <i>{html.escape(entry['container-title'])}</i>"
        if entry.get("editor"):
            inside += f", ed. {_note_names(entry['editor'])}"
        lead = _note_names(entry["author"]) if entry.get("author") else ""
        made = _published(entry)
        if made:
            inside += f" ({made})"
        return _joined(
            [lead, title, inside, where or pages(entry.get("page", "")), _link(entry)], ", "
        )
    if kind == "thesis":
        facts = ", ".join(
            part
            for part in (html.escape(entry.get("genre", "")), html.escape(entry.get("publisher", "")),
                         _year(entry.get("issued")))  # fmt: skip
            if part
        )
        return _joined([_joined([lead, title], ", ") + f" ({facts})", where], ", ")
    if kind == "manuscript":
        return _joined(
            [lead, title, html.escape(entry.get("archive_location", "")),
             html.escape(entry.get("archive", "")), where]
        , ", ")  # fmt: skip
    if kind == "webpage":
        return _joined(
            [lead, title, html.escape(entry.get("container-title", "")),
             _full_date(entry.get("issued")), where, _link(entry)]
        , ", ")  # fmt: skip
    facts = [html.escape(str(entry.get(field, ""))) for field in ("number", "collection-title")]
    head = _joined(
        [lead, title, _volume(entry, note=True), *_contributors(entry, note=True), *facts], ", "
    )
    body = _joined([head, _edition(entry)], ", ")
    made = _published(entry)
    body = f"{body} ({made})" if made else body
    return _joined([body, where, _link(entry)], ", ")


def short_note(entry, locus="", href=None):
    """The shortened note (CMOS 14.29): the surnames, the short title, the locus; without
    the closing period. With href, the short title is the link to it, and nothing else is."""
    names = entry.get("author") or entry.get("editor")
    lead = _note_names(names, short=True) if names else ""
    title = _title(entry, short=True)
    if href:
        title = f'<a class="cite" href="{html.escape(href)}">{title}</a>'
    return _joined([lead, title, html.escape(locus)], ", ")


FOLDED = str.maketrans({"ø": "o", "æ": "ae", "œ": "oe", "ß": "ss", "ł": "l", "đ": "d", "þ": "th"})


def folded(words):
    """Words as the bibliography and the indexes file them: letter by letter, case and
    diacritics aside (CMOS 16.60), Møller as Moller."""
    plain = unicodedata.normalize("NFKD", words.casefold().translate(FOLDED))
    return "".join(c for c in plain if not unicodedata.combining(c))


def sort_key(entry):
    """Where the entry stands in the bibliography: by its first name, family first, then
    its title and its year (CMOS 14.66, 14.67); `sort` in the entry overrides the name."""
    names = entry.get("author") or entry.get("editor") or []
    first = (names[0].get("literal") or names[0]["family"]) if names else ""
    title = ARTICLE.sub("", entry["title"])
    return (folded(entry.get("sort", first)), folded(title), _year(entry.get("issued")))


class References:
    """docs/book/references.json read: the works the book cites, by id."""

    def __init__(self, path=None):
        items = load("references", path)
        in_order(items, "id", "references.json")
        self.entries = {item["id"]: item for item in items}
        shortened = {}
        for item in items:
            form = _plain(short_note(item))  # a long title without a short form stops here
            if form in shortened:
                raise ValueError(
                    f"references.json: {shortened[form]} and {item['id']} have one shortened "
                    f"note, {form}; give one a title-short of its own"
                )
            shortened[form] = item["id"]
            if item["type"] == "article-journal" and not item.get("container-title"):
                raise ValueError(f"references.json: {item['id']} is an article; name its journal")
            if item["type"] in ("chapter", "paper-conference") and not item.get("container-title"):
                raise ValueError(f"references.json: {item['id']} is a chapter; name its book")

    def __contains__(self, key):
        return key in self.entries

    def ordered(self):
        """The entries in the bibliography's order."""
        return sorted(self.entries.values(), key=sort_key)

    def bibliography(self):
        """[(entry, its HTML)] in order; an entry by the names of the one before opens
        with a 3-em dash in their place (CMOS 14.67)."""
        out, before = [], None
        for entry in self.ordered():
            made = bibliography_entry(entry)
            lead = _lead(entry)
            if lead and lead == before:
                rest = made[len(lead) :]
                made = "———" + ("" if rest.startswith(".") else ".") + rest
            out.append((entry, made))
            before = lead
        return out

    def entry(self, key):
        if key not in self.entries:
            raise ValueError(f"no work {key!r} in docs/book/references.json")
        return self.entries[key]


# --- citations in the text ----------------------------------------------------------------------

KEY = r"[A-Za-z0-9_]+(?:[-:.][A-Za-z0-9_]+)*"
CITED = re.compile(rf"^(?P<prefix>[^@]*?)\s*@(?P<key>{KEY})\s*(?:,\s*(?P<locus>.*?))?\s*$", re.S)


def citations(raw):
    """[(prefix, key, locus)] for the text inside a citation's brackets,
    "see @knuth1997, §4.2.2; @dekker1971, 226"."""
    out = []
    for part in raw.split(";"):
        found = CITED.match(part.strip())
        if not found:
            raise ValueError(f"[{raw}] is no citation: write [@key, locus], several joined by ;")
        out.append((found["prefix"].strip(), found["key"], (found["locus"] or "").strip()))
    return out


# --- the terms, the events and the experiments --------------------------------------------------


def fold(words):
    """The key a list files words under: accents, case and a leading article set aside."""
    return folded(re.sub(r"^(?:a|an|the)\s+", "", words, flags=re.I))


def date_text(when):
    """A date as the chronology prints it: 1798; March 21, 1985; c. 1604; 1977–1985;
    240 BCE."""
    if "from" in when:
        return f"{date_text(when['from'])}–{date_text(when['to'])}"
    year = when["year"]
    shown = f"{-year + 1} BCE" if year <= 0 else str(year)
    if "month" in when:
        day = f" {when['day']}," if "day" in when else ""
        shown = f"{MONTHS[when['month'] - 1]}{day} {shown}"
    return f"c. {shown}" if when.get("circa") else shown


def date_key(when):
    """Where a date files in the chronology: by its start, year, month and day."""
    when = when.get("from", when)
    return (when["year"], when.get("month", 0), when.get("day", 0))


class Glossary:
    """docs/book/glossary.json read: the book's terms, by term."""

    def __init__(self, path=None):
        items = load("glossary", path)
        in_order(items, "term", "glossary.json")
        self.entries = {item["term"]: item for item in items}
        self.folded = {fold(term): term for term in self.entries}
        for item in items:
            for other in item.get("see", []):
                if other not in self.entries:
                    raise ValueError(f"glossary.json: {item['term']} sees {other!r}, no term of it")

    def find(self, words):
        """The glossary's term for `words`, case and accents aside, or None."""
        return self.folded.get(fold(words))


class Chronology:
    """docs/book/chronology.json read: the events, by id."""

    def __init__(self, references, path=None):
        items = load("chronology", path)
        in_order(items, "id", "chronology.json")
        self.entries = {item["id"]: item for item in items}
        for item in items:
            _sources(item, references, "chronology.json")

    def ordered(self):
        return sorted(self.entries.values(), key=lambda item: (date_key(item["date"]), item["id"]))


class Experiments:
    """docs/book/experiments.json read: the experiments and data sets, by id."""

    def __init__(self, references, path=None):
        items = load("experiments", path)
        in_order(items, "id", "experiments.json")
        self.entries = {item["id"]: item for item in items}
        for item in items:
            _sources(item, references, "experiments.json")

    def ordered(self):
        return sorted(self.entries.values(), key=lambda item: (fold(item["name"]), item["id"]))


CITATION_IN_WORDS = re.compile(r"\[([^\[\]^]*@[^\[\]]*)\]")


def _sources(item, references, what):
    """ValueError unless the entry's source, and the citations in its words, name works of
    references.json."""
    cited = [item["source"]]
    for field in ("event", "measured", "note", "result"):
        cited += CITATION_IN_WORDS.findall(item.get(field, ""))
    for raw in cited:
        for _, key, _ in citations(raw):
            if key not in references:
                raise ValueError(f"{what}: {item['id']} cites {key!r}, no work in references.json")
