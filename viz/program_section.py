"""A cut-over preset's explainer, with its program under it.

A preset of a tier in `presets.CUT_OVER` is its program, worlds/tierT/KEY.scene: the explainer no longer carries
a build recipe, so the Guide, and the lab pages, show the program itself under "The program", in the place the
recipe had, before "Sources". The program is read from its file, however the preset was opened. Standard library
and the simulation only, so the sandbox and tools/build_lab.py both use it.
"""

from pathlib import Path

from simulation import presets

SOURCES = "### Sources"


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
