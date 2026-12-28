"""The run of a form (W5): re-exports core execution from `run_core` plus `build()` from text."""

from __future__ import annotations

from simulation.language import pipeline
from simulation.language.run_core import (  # noqa: F401
    MAKERS,
    NAMED_BY_THEIR_NAME,
    NONE,
    Built,
    Made,
    Record,
    Run,
    _engine,
    _failed,
    _help,
    _parse,
    _span_of,
    _stop_text,
    build_form,
    make_calls,
    run,
)
from simulation.scene import Scene


def build(text: str, *, file: str, folder=None, scene_factory=Scene) -> Built:
    """Check, lower, and apply a program's calls onto a fresh Scene without running it."""
    checked = pipeline.check(text, file=file, folder=folder)
    if checked.errors or checked.form is None:
        reason = "" if checked.errors else checked.lowering
        return Built(errors=checked.errors, sources=checked.sources, reason=reason)
    return build_form(checked.form, sources=checked.sources, scene_factory=scene_factory)
