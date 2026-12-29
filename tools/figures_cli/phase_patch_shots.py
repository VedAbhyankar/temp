"""Draw the phase-patch pictures of docs/lab/guide/phase_patch/ from the sandbox itself.

    python tools/figures_cli/phase_patch_shots.py

Each picture is the sandbox's patch view (viz.patch_view) with a preset of
simulation/presets/tier5_phase.py loaded and run a number of the scene's steps, grabbed
offscreen; one is the whole window. The guide page tier5_phase_space and the lesson's
section "Phase space: a step as a map of the plane" show them.
"""

import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
OUT = ROOT / "docs" / "lab" / "guide" / "phase_patch"

# (preset, the scene's steps of 1 ms before the picture, file, the whole window or the view)
SHOTS = (
    ("PHASE_PATCH_EULER", 0, "euler_step_1.png", False),
    ("PHASE_PATCH_EULER", 625, "euler_25_steps.png", False),
    ("PHASE_PATCH_SYMPLECTIC_EULER", 0, "symplectic_euler_step_1.png", False),
    ("PHASE_PATCH_LEAPFROG", 0, "leapfrog_step_1.png", False),
    ("PHASE_PATCH_LEAPFROG", 625, "leapfrog_25_steps.png", False),
    ("PHASE_PATCH_LEAPFROG", 130, "leapfrog_sandbox.png", True),
    ("PHASE_PATCH_RK4", 625, "rk4_25_steps.png", False),
    ("PHASE_PATCH_STIFFENING_SPRING", 300, "stiffening_12_steps.png", False),
)


def main():
    from PySide6 import QtWidgets

    app = QtWidgets.QApplication.instance() or QtWidgets.QApplication([])
    from viz.app import SandboxWindow

    OUT.mkdir(parents=True, exist_ok=True)
    for key, steps, name, whole in SHOTS:
        window = SandboxWindow()
        window.resize(1600, 980)
        window.show()
        window.load_preset(key)
        for _ in range(steps):
            window.scene.step()
        window.refresh()
        app.processEvents()
        if not whole:
            window.patch_view.resize(900, 640)
            window.patch_view.canvas.resize(900, 600)
        picture = window.grab() if whole else window.patch_view.canvas.grab()
        picture.save(str(OUT / name))
        print(OUT / name)
        window.close()


if __name__ == "__main__":
    main()
