"""The audit of the dataset records: every registered record and every figure in it, checked.

    python3 tools/datasets_audit.py            writes docs/rigor/datasets_audit.md
    python3 tools/datasets_audit.py --stdout   prints the same text

For each registered record (simulation.datasets.DATASETS, walked as tests/test_simulation_data.py
walks it) and each figure in it (Dataset.measurements), the audit prints the value, its unit, its
uncertainty, the uncertainty's convention, and whether each of the following is present:

- uncertainty: a sigma, or a bound for an upper limit;
- convention: the kind of uncertainty the figure records (standard, probable, maximum, from scatter,
  upper limit, or none), read from the figure's basis;
- author, title, year, page or table: read from the figure's Source, by pattern, as DATA.md asks;
- none stated: for a figure with no uncertainty, a statement in its note or its record's note that
  the source gives none.

The source checks are heuristics on the citation text. They cannot read the source: a figure marked
present has a citation in the expected form, and a figure marked missing may still be right (an
organisation as author, a journal-only citation). The audit reads no physics and changes no record.
Standard library only.
"""

import ast
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "rigor" / "datasets_audit.md"

sys.path.insert(0, str(ROOT))

from simulation.datasets import DATASETS  # noqa: E402  (the registry, as the tests import it)

# The kinds of uncertainty, read from a figure's basis (DATA.md, the convention). A basis that
# names none of them, but is estimated (from a table's scatter, from counts), is classed "estimated".
CONVENTIONS = {
    "standard": "standard uncertainty",
    "stated": "standard uncertainty",
    "probable": "probable error",
    "maximum": "bound",
    "stated maximum": "bound",
    "upper limit": "bound",
    "unknown": "none",
}
ESTIMATED = re.compile(r"scatter|poisson|estimated|counting|sigma|standard deviation", re.IGNORECASE)


def classify(basis):
    """The convention a figure's basis gives, as a label, and whether the audit classes it."""
    if basis in CONVENTIONS:
        return CONVENTIONS[basis], True
    if isinstance(basis, str) and ESTIMATED.search(basis):
        return "estimated", True
    return None, False
AUTHOR = re.compile(
    r"\b[A-Z]\.\s*(?:-?[A-Z]\.\s*)*[A-Z][A-Za-z'\-]+|^[A-Z][A-Za-z'\-]+(?: [A-Z][A-Za-z'\-]+)*,"
)
QUOTED_TITLE = re.compile(r"(?:^|[\s(,])['\"\u201c\u2018]([^'\"\u201d\u2019]{4,}?)['\"\u201d\u2019]")
YEAR = re.compile(r"\b(1[5-9]\d\d|20\d\d)\b")
LOCATOR = re.compile(
    r"\d|[Tt]able|[Pp]age|\bpp?\.|[Ff]olio|[Ss]ection|[Ff]ig|[Aa]bstract|[Ee]quation|"
    r"[Ss]upplement|[Cc]hapter|[Ll]ecture|[Ff]ile|[Rr]ow|[Cc]olumn|[Ll]ine|\u00a7"
)
NONE_STATED = re.compile(
    r"no (?:printed |stated |given )?uncertaint|without (?:an |any )?uncertaint|"
    r"no (?:stated |printed )?precision|(?:does not|do not|not) (?:state|print|give) (?:an? |any )?"
    r"(?:uncertaint|precision|error)|gives no|states no|prints no|unstated|"
    r"no error (?:is )?(?:stated|given|printed)|precision is not|no (?:stated |printed )?error",
    re.IGNORECASE,
)


def registry_modules():
    """Each registered record's module: the module its name is imported from in the registry."""
    init = ROOT / "simulation" / "datasets" / "__init__.py"
    origin = {}
    for node in ast.walk(ast.parse(init.read_text(encoding="utf-8"))):
        if isinstance(node, ast.ImportFrom) and node.module:
            for alias in node.names:
                origin[alias.asname or alias.name] = node.module
    import simulation.datasets as package

    names = {}
    for name, module in origin.items():
        value = getattr(package, name, None)
        if value is not None:
            names[id(value)] = (name, module.rsplit(".", 1)[-1])
    return names


def figure_rows(dataset, dataset_note):
    """One dict per figure of a record: the value, unit, uncertainty and each check."""
    rows = []
    for label, figure in dataset.measurements.items():
        basis = getattr(figure, "basis", None)
        sigma = getattr(figure, "sigma", None)
        value = figure.value
        source = figure.source
        citation = getattr(source, "citation", "") or ""
        where = getattr(source, "where", "") or ""
        note = " ".join(filter(None, [getattr(figure, "note", ""), dataset_note]))
        is_bound = basis == "upper limit"
        if is_bound:
            uncertainty = f"bound {value.value!r}"
            present_uncertainty = True
            confidence = getattr(figure, "confidence", "") or "none stated"
            uncertainty += f", confidence {confidence}"
        elif sigma is not None:
            uncertainty = repr(sigma.value)
            present_uncertainty = True
        else:
            uncertainty = None
            present_uncertainty = False
        convention, classed = classify(basis)
        if convention == "estimated":
            convention = f"estimated: {basis}"
        author = bool(AUTHOR.search(citation))
        title = bool(QUOTED_TITLE.search(citation)) or any(
            re.search(r"[A-Za-z]{4,}", segment) for segment in citation.split(", ")[1:]
        )
        year = bool(YEAR.search(citation))
        page = bool(where) and bool(LOCATOR.search(where))
        if basis == "unknown":
            none_stated = bool(NONE_STATED.search(note))
        else:
            none_stated = None  # not applicable: the figure has an uncertainty
        rows.append(
            {
                "label": label,
                "value": repr(value.value),
                "unit": str(value.dimension),
                "uncertainty": uncertainty,
                "uncertainty_ok": present_uncertainty,
                "convention": convention or f"not classed: {basis!r}",
                "convention_ok": classed,
                "author": author,
                "title": title,
                "year": year,
                "page": page,
                "where": where,
                "source_present": bool(citation) and bool(where),
                "none_stated": none_stated,
                "basis": basis,
            }
        )
    return rows


def audit():
    """The records, grouped by their module, with every figure's checks."""
    modules = registry_modules()
    groups = {}
    for dataset in DATASETS:
        name, module = modules.get(id(dataset), ("?", "(unassigned)"))
        groups.setdefault(module, []).append((name, dataset))
    return groups


def gap_count(row):
    """The checks a figure fails: each missing check counts once."""
    gaps = 0
    gaps += not row["uncertainty_ok"]
    gaps += not row["convention_ok"]
    gaps += not row["author"]
    gaps += not row["title"]
    gaps += not row["year"]
    gaps += not row["page"]
    gaps += row["none_stated"] is False
    return gaps


def cell(text):
    return str(text).replace("|", "\\|").replace("\n", " ")


def render():
    groups = audit()
    records = 0
    figures = 0
    totals = {
        "uncertainty": 0, "convention": 0, "author": 0, "title": 0, "year": 0, "page": 0,
        "source": 0, "none": 0,
    }  # fmt: skip
    per_module = []
    body = []
    for module in sorted(groups):
        module_gaps = 0
        module_figures = 0
        module_rows = []
        for name, dataset in groups[module]:
            records += 1
            rows = figure_rows(dataset, dataset.note)
            module_rows.append((name, dataset, rows))
            for row in rows:
                figures += 1
                module_figures += 1
                module_gaps += gap_count(row)
                totals["uncertainty"] += not row["uncertainty_ok"]
                totals["convention"] += not row["convention_ok"]
                totals["author"] += not row["author"]
                totals["title"] += not row["title"]
                totals["year"] += not row["year"]
                totals["page"] += not row["page"]
                totals["source"] += not row["source_present"]
                totals["none"] += row["none_stated"] is False
        per_module.append((module, module_figures, module_gaps))
        body.append((module, module_rows))

    lines = [
        "# Audit of the dataset records",
        "",
        "Written by `tools/datasets_audit.py` (`python3 tools/datasets_audit.py`) from the registry",
        "`simulation/datasets/__init__.py`, the records of DATA.md (the convention and the provenance",
        "rules). It reads the records and changes none. Each figure is checked; a check reads",
        "present or missing.",
        "",
        "The source checks read the citation's text by pattern: author (initials and a surname, or a",
        "surname before a comma), title (a quoted title, or a comma-separated segment after the author",
        "with a word of four letters or more), year (a year in the citation), page or table (a locator",
        "in the Source's `where`). An organisation as author, or a journal-only citation, reads as",
        "missing although it may be correct. A check reads the text; it does not read the source.",
        "",
        "## Counts",
        "",
        f"- records (registered datasets): {records}",
        f"- figures: {figures}",
        f"- figures missing a source (no citation, or no where): {totals['source']}",
        f"- figures missing an author: {totals['author']}",
        f"- figures missing a title: {totals['title']}",
        f"- figures missing a year: {totals['year']}",
        f"- figures missing a page or table: {totals['page']}",
        f"- figures missing an uncertainty: {totals['uncertainty']}",
        f"- figures missing a convention: {totals['convention']}",
        f"- figures whose uncertainty is none without a statement that the source gives none: "
        f"{totals['none']}",
        "",
        "## Modules with the most gaps",
        "",
        "Gaps are the failed checks of a module's figures, each failed check counted once.",
        "",
        "| Module | Records | Figures | Gaps |",
        "|---|---:|---:|---:|",
    ]
    for module, module_figures, module_gaps in sorted(
        per_module, key=lambda item: (-item[2], item[0])
    ):
        records_here = len(groups[module])
        lines.append(f"| `{module}` | {records_here} | {module_figures} | {module_gaps} |")
    lines += ["", "## Figures by module", ""]
    headers = (
        "| Record | Figure | Value | Unit | Uncertainty | Convention | Author | Title | Year | "
        "Page or table | None stated |"
    )
    rule = "|---|---|---:|---|---|---|---|---|---|---|---|"
    mark = {True: "present", False: "missing"}
    for module, module_rows in body:
        lines += [f"### `{module}`", "", headers, rule]
        for name, dataset, rows in module_rows:
            for row in rows:
                none = "n/a" if row["none_stated"] is None else mark[row["none_stated"]]
                uncertainty = (
                    f"present: {row['uncertainty']}" if row["uncertainty_ok"] else "missing"
                )
                page = f"present: {row['where']}" if row["page"] else "missing"
                lines.append(
                    f"| {cell(dataset.key)} | {cell(row['label'])} | {row['value']} | "
                    f"{cell(row['unit'])} | {cell(uncertainty)} | {cell(row['convention'])} | "
                    f"{mark[row['author']]} | {mark[row['title']]} | {mark[row['year']]} | "
                    f"{cell(page)} | {none} |"
                )
        lines.append("")
    return "\n".join(lines) + "\n"


def main(argv):
    text = render()
    if "--stdout" in argv:
        sys.stdout.write(text)
        return 0
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(text, encoding="utf-8")
    print(f"wrote {OUT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
