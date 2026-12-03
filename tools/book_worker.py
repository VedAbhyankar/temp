"""A worker process of tools/build_book.py --jobs: the plan, the assumption rows and the apparatus read
once, then one document rendered a call, returned as its state (build_book.document_state) and its body."""

import build_book

_HELD = {}


def start():
    _HELD.update(plan=build_book.Plan(), rows=build_book.assumption_rows(), apparatus=build_book.Apparatus())


def render(key):
    entry = next(entry for entry in _HELD["plan"].written() if entry.key == key)
    document, made = build_book.render_document(entry, _HELD["rows"], _HELD["apparatus"])
    return build_book.document_state(document), made
