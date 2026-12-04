"""A cut-over preset's explainer, with its program under it.

A preset of a tier in `presets.CUT_OVER` is its program, worlds/tierT/KEY.scene: the explainer no longer carries
a build recipe, so the Guide, and the lab pages, show the program itself under "The program", in the place the
recipe had, before "Sources". The program is read from its file, however the preset was opened. Standard library
and the simulation only, so the sandbox and tools/build_lab.py both use it.
"""

from pathlib import Path

from simulation import presets
from simulation.language import principles

SOURCES = "### Sources"


def principles_section(path):
    """The section "Principles" of a program: its principles report read from its action (section 3 of
    docs/project/plans/action_language.md), judged at the start; `python tools/world.py principles FILE` checks each
    verdict over the run. An empty text where the program has an error or the action does not hold it."""
    path = Path(path)
    try:
        world = principles.world_of(path.read_text(encoding="utf-8"), path)
        sections = None if world is None else principles.report(world)
    except Exception:  # noqa: BLE001 - the Guide shows what it can; a fault here leaves the section out
        return ""
    if not sections:
        return ""
    body = "\n\n".join(f"**{title}.** " + " ".join(f"{line}." if not line.endswith(".") else line
                                                    for line in lines) for title, lines in sections)
    return (f"### Principles\n\nRead from the world's action, each symmetry judged at the start "
            f"(`python tools/world.py principles {path.name}` checks it over the run).\n\n{body}\n\n")


def with_principles(text, path):
    """`text` with the section "Principles" before its sources (or at its end)."""
    section = principles_section(path)
    if not section or "### Principles" in text:
        return text
    at = text.find(SOURCES)
    if at < 0:
        return f"{text.rstrip()}\n\n{section.rstrip()}\n"
    return f"{text[:at]}{section}{text[at:]}"


def has_program(preset):
    """True for a preset of a cut-over tier (its program in worlds/tierT, T in CUT_OVER), built from its own program (not for a program opened as a file of
    its own, whose key begins "PROGRAM")."""
    program = getattr(preset, "program", None)
    return (
        program is not None
        and not str(preset.key).startswith("PROGRAM")
        and Path(program).parent.name in {f"tier{t}" for t in presets.CUT_OVER}  # the folder, as the preset's own tier may differ
        and Path(program).is_file()
    )


def explainer_with_program(preset):
    """The preset's explainer, and for a cut-over preset the section "The program" before its sources."""
    text = preset.explainer
    if not has_program(preset) or "### The program" in text:
        return text
    program = Path(preset.program)
    section = (
        f"### The program\n\nworlds/{program.parent.name}/{program.name}, "
        f"the program this scene is built from:\n\n```\n{program.read_text(encoding='utf-8')}```\n\n"
    )
    at = text.find(SOURCES)
    if at < 0:
        return f"{text.rstrip()}\n\n{section.rstrip()}\n"
    return f"{text[:at]}{section}{text[at:]}"
