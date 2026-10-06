"""Pictures of the sandbox and of the guide pages, to look at what they draw.

    python tools/screenshot.py sandbox KEY [STEPS] [OUT.png]   the window with a preset, after STEPS
    python tools/screenshot.py guide NAME [OUT.png]            a guide page (docs/guide/NAME.html)

Qt draws the sandbox offscreen (QT_QPA_PLATFORM=offscreen is set here). Headless Chrome
draws a guide page in the light theme, 1300 px wide. The picture is cut into pieces
1100 px tall (OUT-0.png, OUT-1.png, ...), small enough to read one by one. Pictures go to
the folder SCRATCH names, or to /tmp.
"""

import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
SCRATCH = Path(os.environ.get("SCRATCH", "/tmp"))
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"


def sandbox(key, steps=0, out=None):
    """Save a picture of the sandbox with the preset `key` loaded, after `steps` steps."""
    from PySide6 import QtWidgets

    app = QtWidgets.QApplication.instance() or QtWidgets.QApplication([])
    from viz.app import SandboxWindow

    window = SandboxWindow()
    window.resize(1600, 980)
    window.show()
    window.load_preset(key)
    for _ in range(int(steps)):
        window.step_once()
    app.processEvents()
    out = Path(out) if out else SCRATCH / f"sandbox_{key}.png"
    window.grab().save(str(out))
    print(out)
    window.close()


def guide(name, out=None):
    """Save a picture of the guide page `name`, cut into pieces 1100 px tall."""
    from PySide6.QtGui import QImage

    out = Path(out) if out else SCRATCH / f"guide_{name}.png"
    page = ROOT / "docs" / "guide" / f"{name}.html"
    subprocess.run(
        [CHROME, "--headless=new", "--disable-gpu", "--force-prefers-color-scheme=light",
         "--window-size=1300,12000", f"--screenshot={out}", page.as_uri()],
        check=True, capture_output=True,
    )  # fmt: skip
    image = QImage(str(out))
    for i, top in enumerate(range(0, image.height(), 1100)):
        piece = out.with_name(f"{out.stem}-{i}.png")
        image.copy(0, top, image.width(), 1100).save(str(piece))
        print(piece)


if __name__ == "__main__":
    kind, *rest = sys.argv[1:] or ["help"]
    if kind == "sandbox":
        sandbox(*rest)
    elif kind == "guide":
        guide(*rest)
    else:
        print(__doc__)
