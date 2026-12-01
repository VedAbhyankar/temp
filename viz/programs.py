"""Programs in the sandbox: open a scene-language program and run it here, write the scene shown as one.

A program is compiled by simulation.language, or by simulation.language_next when its first line is
`language 1`. The compiler makes the Scene's own public calls, and the Scene is installed as a preset's is: its
title, the body the readings follow, the watches and the stop it carries.
A refusal is shown in the message area at its line and column. The viz package only reads and shows; the
compiler and the writer are the simulation's.
"""

from pathlib import Path

from PySide6.QtWidgets import QFileDialog

from simulation.language.compile import compile_program
from simulation.language.program import program_of, scene_program
from simulation.language.syntax import LanguageError
from simulation.language_next import errors, pipeline
from simulation.language_next import run as run_next
from simulation.presets import ALL
from simulation.presets.preset import Preset

FILTER = "Scene programs (*.scene);;All files (*)"


class Programs:
    """The window's File > Open program and Save as program."""

    def open_program(self, path):
        """Compile the program at `path` and show its Scene. A file whose first line is `language 1` goes through the
        new compiler; any other goes through the present one until the switch (B39). On a refusal nothing changes and
        the message area says where: file, line, column, what is wrong and the fix."""
        path = Path(path)
        try:
            text = path.read_text(encoding="utf-8")
        except OSError as failure:
            self._fail(f"Open program refused: {failure}")
            return False
        if pipeline.is_language_1(text):
            return self._open_new_program(path, text)
        try:
            compiled = compile_program(text, path=str(path))
        except LanguageError as refusal:
            self._fail(f"{refusal.path}:{refusal.line}:{refusal.col}: {refusal.message} {refusal.fix}")
            return False
        self.pause()
        preset = Preset.from_program(path, compiled, text)
        return self._install_program(path, compiled.scene, preset, text)

    def _open_new_program(self, path, text):
        """Build the program of the new language (its calls made, with no run yet) and show it; a refusal is the checker's
        first error, one line, as the checker prints it with its help."""
        built = run_next.build(text, file=str(path), folder=path.parent)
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
        return self._install_program(path, built.scene, preset, text)

    def _install_program(self, path, scene, preset, text):
        """Show a program's Scene with its preset: the body the readings follow, the guide, the view."""
        self._show_scene(scene, preset)
        bodies = [body for body in self.scene.objects() if not body.static]
        self.selected = bodies[0].id if bodies else None
        self.strobe = None
        self.explainer.show_preset(preset)
        self._raise_panel("Guide")
        self.show_gallery(False)
        self._retitle()
        self._preview()
        self._say(f"Opened the program {path.name}.")
        self.refresh()
        return True

    def program_text(self):
        """The scene shown, written as a program: a preset by its recorded calls, any other scene by its state."""
        preset = self.preset
        if preset is not None and preset.key in {made.key for made in ALL}:
            return program_of(preset.key)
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
