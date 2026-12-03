"""Pictures of the sandbox and of the guide pages, to look at what they draw.

    python tools/screenshot.py sandbox KEY|FILE.scene [STEPS|stop] [OUT.png]   the window with a preset or a program, after STEPS
                                                                     (stop: run to the preset's stop)
    python tools/screenshot.py guide NAME [OUT.png]            a guide page (docs/lab/guide/NAME.html)
    python tools/screenshot.py book NAME [OUT.png]             a page of the book (docs/book/NAME.html)
    python tools/screenshot.py lab NAME [OUT.png]              a tier's lab page (docs/lab/NAME.html)

Qt draws the sandbox offscreen (QT_QPA_PLATFORM=offscreen is set here). Headless Chrome
draws a guide page or a page of the book in the light theme (Blink's preferredColorScheme), 1300 px wide and whole; the browser is
CHROME if set, else Google Chrome's usual place on a Mac. The picture is cut into pieces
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
CHROME = os.environ.get("CHROME", "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")


def sandbox(key, steps=0, out=None):
    """Save a picture of the sandbox with the preset `key` loaded, after `steps` steps, or at the
    preset's stop when `steps` is "stop" (run in the window's chunks, which redraws far less)."""
    from PySide6 import QtWidgets

    app = QtWidgets.QApplication.instance() or QtWidgets.QApplication([])
    from viz.app import SandboxWindow

    window = SandboxWindow()
    window.resize(1600, 980)
    window.show()
    if str(key).endswith(".scene"):  # a program: compiled, and installed as a preset's Scene is
        window.open_program(key)
    else:
        window.load_preset(key)
    if str(steps) == "stop":
        window.run_to_stop()
    else:
        for _ in range(int(steps)):
            window.step_once()
    if window.scene.gases():  # Tier 12: the drawer opens on the Gas page, with its views
        window.drawer.setCurrentWidget(window.readings_page)
        window.readings_tabs.setCurrentWidget(window.gas_panel)
        window.drawer.set_folded(False)
        window.scene_split.setSizes([300, 680])
        window.refresh()
    if window.scene.bends():  # an alternate universe: the side opens on the Universe page
        window.side_tabs.setCurrentWidget(window.universe_panel)
        window.refresh()
    app.processEvents()
    out = Path(out) if out else SCRATCH / f"sandbox_{Path(key).stem}.png"
    window.grab().save(str(out))
    print(out)
    window.close()


PAGES = {"guide": ROOT / "docs" / "lab" / "guide", "book": ROOT / "docs" / "book", "lab": ROOT / "docs" / "lab"}


def guide(name, out=None, folder="guide"):
    """Save a picture of the page `name` (a guide page, docs/lab/guide/NAME.html, or a page of the
    book, docs/book/NAME.html), cut into pieces 1100 px tall. A page that is not there, or a
    picture Chrome did not write, stops with the reason."""
    from PySide6.QtGui import QImage

    page = PAGES[folder] / f"{Path(name).stem}.html"
    if not page.exists():
        raise SystemExit(f"screenshot.py {folder}: no page {page.relative_to(ROOT)}")
    out = Path(out) if out else SCRATCH / f"{folder}_{page.stem}.png"
    out.unlink(missing_ok=True)
    run = subprocess.run(
        [CHROME, "--headless=new", "--disable-gpu", "--no-sandbox", "--blink-settings=preferredColorScheme=1",
         "--window-size=1300,40000", "--virtual-time-budget=5000",
         f"--screenshot={out}", page.as_uri()],
        check=False, capture_output=True, text=True,
    )  # fmt: skip
    if not out.exists():
        raise SystemExit(f"screenshot.py {folder}: Chrome wrote no picture of {page.name}: {run.stderr[-400:]}")
    image = QImage(str(out))
    for i, top in enumerate(range(0, _content_height(image), 1100)):
        piece = out.with_name(f"{out.stem}-{i}.png")
        image.copy(0, top, image.width(), 1100).save(str(piece))
        print(piece)


def _content_height(image):
    """The height down to the page's last drawn row: the window is taller than any page, and the blank below the
    page's end, all of the bottom row's colour, is left out of the pieces."""
    blank = image.pixel(0, image.height() - 1)
    columns = range(0, image.width(), 50)
    for row in range(image.height() - 1, 0, -10):
        if any(image.pixel(x, row) != blank for x in columns):
            return min(image.height(), row + 40)
    return image.height()


if __name__ == "__main__":
    kind, *rest = sys.argv[1:] or ["help"]
    if kind == "sandbox":
        sandbox(*rest)
    elif kind == "guide":
        guide(*rest)
    elif kind in ("book", "lab"):
        guide(*rest[:2], folder=kind)
    else:
        print(__doc__)
