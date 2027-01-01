"""Auto-generate `editors/vscode-scene/syntaxes/scene.tmLanguage.json` from construct TOML tables."""

from __future__ import annotations

import json
from pathlib import Path
import re
import tomllib

ROOT = Path(__file__).resolve().parents[2]
CONSTRUCTS_DIR = ROOT / "simulation" / "language" / "tables" / "constructs"
OUT_PATH = ROOT / "editors" / "vscode-scene" / "syntaxes" / "scene.tmLanguage.json"


def collect_keywords() -> list[str]:
    words: set[str] = {
        "scene", "description", "tier", "axes", "step", "stop", "at", "when", "let", "param",
        "include", "with", "in", "and", "or", "not", "ask", "watch", "compare", "evidence",
        "no_evidence", "bend", "lift", "view", "film", "shot", "caption", "still", "start",
        "rate", "place", "mass", "velocity", "acceleration", "force", "reaches", "meets",
        "on", "off", "true", "false",
    }
    for toml_path in sorted(CONSTRUCTS_DIR.glob("*.toml")):
        data = tomllib.loads(toml_path.read_text(encoding="utf-8"))
        for row in data.get("construct", []):
            name = str(row.get("word") or row.get("name") or "").strip()
            if name and re.match(r"^[A-Za-z_][A-Za-z0-9_]*$", name):
                words.add(name)
            for slot in row.get("slots", []):
                sname = str(slot.get("name") if isinstance(slot, dict) else slot or "").strip()
                if sname and re.match(r"^[A-Za-z_][A-Za-z0-9_]*$", sname):
                    words.add(sname)
    return sorted(words)


def build_grammar(keywords: list[str]) -> dict:
    kw_pat = "\\b(" + "|".join(re.escape(w) for w in keywords) + ")\\b"
    return {
        "$schema": "https://raw.githubusercontent.com/martinring/tmlanguage/master/tmlanguage.json",
        "name": "Physics Scene",
        "scopeName": "source.scene",
        "patterns": [
            {"name": "comment.line.number-sign.scene", "match": "#.*$"},
            {"name": "string.quoted.double.scene", "begin": '"', "end": '"', "patterns": [{"name": "constant.character.escape.scene", "match": r"\\."}]},
            {"name": "constant.language.assumption.scene", "match": r"\bA\d+[a-z]?\.\d+\b"},
            {"name": "constant.numeric.scene", "match": r"\b[-+]?\d+(?:\.\d+)?(?:[eE][-+]?\d+)?\b"},
            {"name": "keyword.control.scene", "match": kw_pat},
            {"name": "support.function.builtin.scene", "match": r"\b(sin|cos|tan|atan|atan2|sinh|cosh|tanh|sqrt|exp|log|ln|abs|norm|dot|cross|integral|sum)\b"},
            {"name": "keyword.operator.scene", "match": r"[+\-*/^=<>!]+"},
            {"name": "entity.name.type.scene", "match": r"\b[A-Z][A-Za-z0-9_]*\b"},
        ],
    }


def main() -> int:
    kws = collect_keywords()
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(json.dumps(build_grammar(kws), indent=2) + "\n", encoding="utf-8")
    print(f"wrote {OUT_PATH.relative_to(ROOT)} with {len(kws)} keywords")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
