"""The laws a person asks to be warned about (A5.22), watched in every scene the window shows.

A setting under which the environment does not promise a watched law pops up a warning, once;
so does the first step that breaks it, and the run pauses at that step. A broken promise is
flagged in the Assumptions panel with its moment (A5.16), and so is the step from which the
World's truncation estimate is no longer trustworthy (A5.6).
"""

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QMessageBox

from viz.chrome.formatting import figure_text


class LawWarnings:
    """The window's watched laws: `law_checks`, the warnings shown, and those already given."""

    def set_law_check(self, law, on):
        """Watch a conservation law, in this scene and every scene shown after it (A5.22)."""
        if not self._attempt("The check", lambda: self.scene.set_law_check(law, on)):
            return False
        (self.law_checks.add if on else self.law_checks.discard)(law)
        for each, item in self.law_check_actions.items():
            item.blockSignals(True)
            item.setChecked(each in self.law_checks)
            item.blockSignals(False)
        if on:  # warn afresh about what already goes against it
            self._warned = {key for key in self._warned if key[0] != law}
        self.refresh()
        return True

    def _watched_law_broken(self):
        """Whether a watched law broke at a step not yet warned of (A5.22)."""
        breaks = self.scene.law_breaks()
        return any(
            (law, "run", breaks[law].value) not in self._warned
            for law in self.scene.law_checks()
            if law in breaks
        )

    def _warn_laws(self, snapshot):
        """A5.22: each new warning about a watched law pops up, once. A run that breaks a
        watched law is paused."""
        for row in snapshot["law_warnings"]:
            detail = row["reason"] if row["kind"] == "setting" else row["moment"]["value"]
            key = (row["law"], row["kind"], detail)
            if key in self._warned:
                continue
            self._warned.add(key)
            if row["kind"] == "setting":
                title = f"{row['law'].capitalize()} will not be kept"
                text = (
                    f"You asked to be warned when {row['law']} is not kept. In this scene the "
                    f"environment does not promise it: {row['reason']}."
                )
            else:
                self.pause()
                title = f"{row['law'].capitalize()} was not kept"
                text = (
                    f"At t = {figure_text(row['moment'])} the system's {row['law']} stopped "
                    f"agreeing with its value when the stretch began, {row['reason']}. "
                    "The run is paused; see Environment, Laws."
                )
            self.law_warnings_shown.append((title, text))
            self.assumptions_panel.flag(["A5.22"], figure_text(snapshot["time"]), title)
            box = QMessageBox(
                QMessageBox.Icon.Warning, title, text, QMessageBox.StandardButton.Ok, self
            )
            box.setModal(False)
            box.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
            box.show()

    def _flag_broken_laws(self, snapshot):
        """A5.16: a broken promise is flagged once, with its moment, and said in the status bar."""
        broken = [law["law"] for law in snapshot["laws"] if law["verdict"] == "BROKEN"]
        for law in snapshot["laws"]:
            if law["verdict"] == "BROKEN":
                when = figure_text(law["broken_at"]) if law["broken_at"] else ""
                self.assumptions_panel.flag(
                    ["A5.16"],
                    when,
                    f"The environment promises {law['law']} kept; the run breaks it",
                )
        if broken and not self.last_error:
            self._fail(
                f"The environment promises {', '.join(broken)} kept, and the run breaks it: "
                "see Environment, Laws."
            )

    def _flag_untrusted_estimate(self, snapshot):
        """A5.6: once the World's truncation estimate loses its premise, the Assumptions panel
        flags A5.6 with the moment, once, and says from when its ranges are not trustworthy;
        a step whose turn passed its limit flags A5.32 beside it."""
        found = snapshot.get("world_estimate")
        if found is None or found["trusted"]:
            return
        when = figure_text(found["left_at"]) if found["left_at"] else ""
        named = ["A5.6", "A5.32"] if found["left_by"] == "turn" else ["A5.6"]  # A5.32
        self.assumptions_panel.flag(named, when, f"The World's error estimate: {found['text']}")
