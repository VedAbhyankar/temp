"""The words of the language and the keys of the engine (specification, annex A; tables/spelling.toml).

The parser reads a word of the language and gives the key of its construct row to the later stages (rule A.2). A key
that is not a word of the language is refused where a program writes it (E226, rule A.3). `word_of` gives the word of a
key for the printer and the reference.

Standard library and simulation.language only.
"""

from __future__ import annotations

import dataclasses
import functools
import tomllib
from pathlib import Path

from simulation.language import errors
from simulation.language import syntax as S

TABLE = Path(__file__).with_name("tables") / "spelling.toml"


@dataclasses.dataclass(frozen=True)
class Spelling:
    rows: dict  # word -> key
    row_words: dict  # key -> word
    slots: dict  # (owner key, word, defines) -> key
    slot_words: dict  # (owner key, key) -> (word, defines)


@functools.lru_cache(maxsize=1)
def load(path: Path = TABLE) -> Spelling:
    data = tomllib.loads(Path(path).read_text())
    rows, row_words, slots, slot_words = {}, {}, {}, {}
    for row in data.get("row", []):
        rows[row["word"]] = row["key"]
        row_words.setdefault(row["key"], row["word"])  # a key of two words (kinetic, interaction) prints its first
    for slot in data.get("slot", []):
        defines = bool(slot.get("defines", False))
        slots[(slot["owner"], slot["word"], defines)] = slot["key"]
        slot_words[(slot["owner"], slot["key"])] = (slot["word"], defines)
    return Spelling(rows, row_words, slots, slot_words)


def word_of(key: str, owner: str | None = None) -> str:
    """The word of the language for a row key (owner None) or a slot key of the row `owner`."""
    table = load()
    if owner is None:
        return table.row_words.get(key, key)
    return table.slot_words.get((owner, key), (key, False))[0]


def defines(key: str, owner: str) -> bool:
    """Whether the slot is written `word = expr` (rule 6.4.2)."""
    return load().slot_words.get((owner, key), (key, False))[1]


def defines_key(key: str) -> bool:
    """Whether a slot key is written `word = expr` under some owner (rule 6.4.2)."""
    return any(k == key and d for (_o, _w, d), k in load().slots.items())


def _is_equals(item: S.Item) -> bool:
    return item.connective is not None and item.connective.text == "="


def _refuse(found, token: S.Token, word: str, what: str):
    found.append(errors.Error(
        "E226", errors.Span.of(_FILE[0], token.span), f"{token.text} is not a word of the language; {what} is spelled {word} (rule A.3).",
        errors.CODES["E226"]["help"].replace("W", word)))


def _construct(node: S.Construct, owner: str | None, found: list) -> S.Construct:
    table = load()
    word, phrase = node.word, node.phrase
    if owner is None:
        if word.text in table.rows:
            word = dataclasses.replace(word, text=table.rows[word.text], written=word.text)
        elif word.text in table.row_words:
            _refuse(found, word, table.row_words[word.text], "the construct")
        key_owner = word.text
    else:
        items = phrase.items
        defining = bool(items) and _is_equals(items[0])
        key = table.slots.get((owner, word.text, defining))
        if key is not None:
            word = dataclasses.replace(word, text=key, written=word.text)
            if defining:
                phrase = dataclasses.replace(phrase, items=items[1:])
        elif (owner, word.text) in table.slot_words:
            spelled, spelled_defines = table.slot_words[(owner, word.text)]
            _refuse(found, word, f"{spelled} =" if spelled_defines else spelled, f"this line of {word_of(owner)}")
        key_owner = word.text
    block = node.block
    if block is not None:
        block = dataclasses.replace(block, constructs=tuple(_construct(child, key_owner if owner is None else owner,
                                                                       found) for child in block.constructs))
    if word is node.word and phrase is node.phrase and block is node.block:
        return node
    return dataclasses.replace(node, word=word, phrase=phrase, block=block)


_FILE = ["program.scene"]


def apply(tree: S.File, file: str = "program.scene") -> tuple:
    """The tree with each word of the language replaced by its key, and the errors E226 of the keys written."""
    _FILE[0] = file
    found: list = []
    statements = []
    body = tree.body
    for statement in body.statements:
        alt = statement.alternative
        if isinstance(alt, S.Construct):
            new = _construct(alt, None, found)
            if new is not alt:
                statement = dataclasses.replace(statement, alternative=new)
        statements.append(statement)
    return dataclasses.replace(tree, body=dataclasses.replace(body, statements=tuple(statements))), tuple(found)
