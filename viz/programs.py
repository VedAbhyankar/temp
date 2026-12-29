"""Programs in the sandbox: open a scene-language program and run it here, write the scene shown as one.

A program is compiled by simulation.language. The compiler makes the Scene's own public calls, and the Scene is
installed as a preset's is: its title, the body the readings follow, the watches and the stop it carries.
A refusal is shown in the message area at its line and column. The viz package only reads and shows; the
compiler and the writer are the simulation's.
"""

import logging
from pathlib import Path

from PySide6.QtWidgets import QFileDialog

from simulation.language.frontend import errors
from simulation.language.analysis import run as language_run
from simulation.language.lowering import toolchain
from simulation import presets
from simulation.observables import readings
from simulation.language.frontend.scene_program import scene_program
from simulation.presets.preset import Preset
from viz.controls.program_section import explainer_with_program, with_principles

FILTER = "Scene programs (*.scene);;All files (*)"


def _preset_of_program(path):
    """The preset whose program is the file at `path` (worlds/tierN/KEY.scene), or None for any other program."""
    try:
        preset = presets.find_preset(Path(path).stem)
    except KeyError:
        return None
    program = getattr(preset, "program", None)
    if program is None or Path(program).resolve() != Path(path).resolve():
        return None
    return preset


def _explain_as_its_preset(made, path):
    """A preset's own program opens with that preset's explainer in the guide and its description under the title;
    it shows the program under "The program" (viz.program_section); any other program keeps the compiler's
    text alone."""
    preset = _preset_of_program(path)
    if preset is None or not preset.explainer:
        return
    made.description = preset.description
    made.explainer = explainer_with_program(preset)
    # the header's annotations, as the Presets menu opens them: the body followed, the view, the strobe, the shows
    for name in ("focus", "view", "strobe", "compare", "stacked", "y_scale", "shows", "zoom", "links", "evidence", "no_evidence", "saved"):
        setattr(made, name, getattr(preset, name))


def _read_header(preset, text, path):
    """The header's view lines of a program that is no preset, set on its preset (rule 6.7.2): `show`, `zoom`,
    `link`, `view` and `follow`, each as Preset holds it."""
    from simulation.language import pipeline
    header = getattr(pipeline.check(text, file=str(path)).form, "header", None) or {}

    def words(name):
        items = header.get(name, ())
        items = items if isinstance(items, (tuple, list)) else (items,)
        return tuple(item.word for item in items if hasattr(item, "word"))

    preset.shows = tuple(word.replace("_", " ") for word in words("show"))
    preset.zoom, preset.links = words("zoom"), words("link")
    if words("view"):
        preset.view = words("view")[0]
    if words("follow"):
        preset.focus = words("follow")[0]


def failure_line(path, text, failure):
    """FILE:LINE: the program's line a failure of its run belongs to: the first line that names a body, a field or
    another name the failure's message names (the declaration), else the stop's line, else the first line."""
    message = str(failure)
    lines = text.split("\n")
    for number, line in enumerate(lines, 1):
        words = line.split()
        if len(words) >= 2 and words[0] in ("body", "object", "spring", "field", "electric_field", "magnetic_field",
                                            "wall", "rocket", "gas", "watch") and words[1] in message:
            return f"{Path(path).name}:{number}: {line.strip()}"
    for number, line in enumerate(lines, 1):
        if line.strip().startswith("stop "):
            return f"{Path(path).name}:{number}: {line.strip()}"
    return f"{Path(path).name}:1"


class Programs:
    """The window's File > Open program and Save as program."""

    program_path = None  # the program shown, and its text: a failure of its run names its line
    program_text_shown = ""

    def program_failed(self, failure, stage):
        """A program that raised while it was opened or run: the error in red in the status bar and in a box over the
        window, with the program's line (failure_line); the run is paused. The Python error is logged in full."""
        from PySide6.QtCore import Qt
        from PySide6.QtWidgets import QMessageBox

        logging.getLogger(__name__).exception("the program failed while %s", stage)
        where = failure_line(self.program_path, self.program_text_shown, failure) if self.program_path else ""
        message = f"The program failed while {stage}: {type(failure).__name__}: {failure}" + (f" (at {where})" if where else "")
        self._fail(message)
        box = QMessageBox(QMessageBox.Icon.Critical, "The program failed", message, QMessageBox.StandardButton.Ok, self)
        box.setModal(False)
        box.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        box.show()
        self.program_failures = getattr(self, "program_failures", []) + [message]

    def open_program(self, path):
        """Compile the program at `path` and show its Scene. On a refusal nothing changes and the message area says
        where: file, line, column, what is wrong and the fix."""
        path = Path(path)
        try:
            text = path.read_text(encoding="utf-8")
        except OSError as failure:
            self._fail(f"Open program refused: {failure}")
            return False
        return self._open_compiled_program(path, text)

    def open_world(self, path):
        """Show the scene of a linked artifact (tools/world.py build): its form's calls made, the scene installed as a
        program's is. The artifact's own words stand for the program's text in the guide."""
        path = Path(path)
        try:
            artifact = toolchain.read_artifact(path.read_text(encoding="utf-8"))
        except (OSError, toolchain.ToolchainError) as failure:
            self._fail(f"Open artifact refused: {failure}")
            return False
        for difference in toolchain.stamp_matches(artifact):
            logging.getLogger(__name__).warning("%s: built by another engine: %s", path.name, difference)
        built = language_run.build_form(artifact.form)
        if not built.ok:
            first = errors.format_error(built.errors[0], built.sources) if built.errors else built.reason
            self._fail(" ".join(line.strip() for line in first.split("\n")))
            return False
        self.pause()
        text = (f"{path.name}, an artifact of the toolchain, built from {artifact.form.source.path} "
                f"(sha256 {artifact.form.source.sha256}) by the engine at commit {artifact.stamp['commit']}.\n"
                f"Its {len(artifact.form.calls)} calls, in the order they are made:\n"
                + "".join(f"  {call.method}\n" for call in artifact.form.calls))
        preset = Preset.from_record(path, built.record, built.scene, text)
        self.program_names = built.names  # the watches' labels, for the phase diagram's marks
        return self._install_program(path, built.scene, preset, text)

    def _open_compiled_program(self, path, text):
        """Build the program (its calls made, with no run yet) and show it; a refusal is the checker's
        first error, one line, as the checker prints it with its help; a failure of the compiler or of the window
        while it opens is shown with the program's line (program_failed)."""
        try:
            return self._open_built_program(path, text)
        except Exception as failure:  # noqa: BLE001 - display compiler failures in the UI
            self.program_path, self.program_text_shown = path, text
            self.program_failed(failure, "it was opened")
            return False

    def _open_built_program(self, path, text):
        built = language_run.build(text, file=str(path), folder=path.parent)
        if not built.ok:
            if not built.errors:
                self._fail(f"{path.name}: not lowered yet: {built.reason}.")
                return False
            first = errors.format_error(built.errors[0], built.sources)
            more = f" and {len(built.errors) - 1} errors more" if len(built.errors) > 1 else ""
            self._fail(" ".join(line.strip() for line in first.split("\n")) + more)
            return False
        self.pause()
        preset = Preset.from_record(path, built.record, built.scene, text)
        _explain_as_its_preset(preset, path)
        if _preset_of_program(path) is None:
            _read_header(preset, text, path)
        asked = [question for question in built.record.asks if question.kind == "series"]
        preset.series = (asked, built.names) if asked else None
        preset.explainer = with_principles(preset.explainer or "", path)  # read from the world's action
        self.program_names = built.names  # the watches' labels, for the phase diagram's marks
        return self._install_program(path, built.scene, preset, text)

    def _install_program(self, path, scene, preset, text):
        """Show a program's Scene with its preset: the body the readings follow, the guide, the view."""
        self._show_scene(scene, preset)
        self.program_path, self.program_text_shown = path, text
        bodies = [body for body in self.scene.objects() if not body.static]
        focus = [body.id for body in bodies if body.name == preset.focus]
        self.selected = focus[0] if focus else (bodies[0].id if bodies else None)
        # the header's annotations, applied as load_preset applies a preset's: strobe, a line's orientation, shows
        self.strobe = None if preset.strobe is None else readings.figure(preset.strobe)["value"]
        if preset.view == "front":  # three axes seen face on: the x-y plane, such as the ecliptic (rule 6.7.2)
            self.solid.turn_to(0.0, 0.0)
            self.solid.set_side_views(False)
        if preset.view in ("vertical", "horizontal"):
            self.track.set_vertical(preset.view == "vertical")
            self.vertical_action.setChecked(preset.view == "vertical")
        self.stack_mode = bool(preset.stacked)
        self.stack.reset()
        self.apply_shows(preset.shows or ())
        self.explainer.show_preset(preset)
        self._raise_panel("Guide")
        self.show_gallery(False)
        self._retitle()
        self._preview()
        self._say(f"Opened the program {path.name}.")
        self.refresh()
        return True

    def program_text(self):
        """The scene shown, written as a program from its start state (K3): a preset's scene and a scene built by
        clicking alike."""
        preset = self.preset
        title = preset.name if preset is not None else "A scene of my own"
        return scene_program(self.scene, title)

    def save_program(self, path):
        """Write the scene shown to `path` as a program."""
        try:
            text = self.program_text()
            Path(path).write_text(text, encoding="utf-8")
        except (OSError, ValueError, TypeError, ArithmeticError, KeyError) as failure:
            self._fail(f"Save as program refused: {failure}")
            return False
        self._say(f"Wrote the scene to {path} as a program.")
        return True

    def _open_program_dialog(self):
        path, _ = QFileDialog.getOpenFileName(self, "Open program", "worlds", FILTER)
        if path:
            self.open_program(path)

    def _save_program_dialog(self):
        path, _ = QFileDialog.getSaveFileName(self, "Save as program", "scene.scene", FILTER)
        if path:
            self.save_program(path)
