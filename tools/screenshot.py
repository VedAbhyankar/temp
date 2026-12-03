"""Pictures of the sandbox and of the guide pages, to look at what they draw.

    python tools/screenshot.py sandbox KEY|FILE.scene [STEPS|stop] [OUT.png]   the window with a preset or a program, after STEPS
                                                                     (stop: run to the preset's stop)
    python tools/screenshot.py guide NAME [OUT.png]            a guide page (docs/lab/guide/NAME.html)
    python tools/screenshot.py book NAME [OUT.png]             a page of the book (docs/book/NAME.html)
    python tools/screenshot.py lab NAME [OUT.png]              a tier's lab page (docs/lab/NAME.html)

Qt draws the sandbox offscreen (QT_QPA_PLATFORM=offscreen is set here). Headless Chrome
draws a guide page or a page of the book in the light theme (Blink's preferredColorScheme), 1300 px wide and whole
(measured, then taken in strips); the browser is
CHROME if set, else Google Chrome's usual place on a Mac. The picture is cut into pieces
1100 px tall (OUT-0.png, OUT-1.png, ...), small enough to read one by one. Pictures go to
the folder SCRATCH names, or to /tmp.
"""

import os
import re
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
            if window.scene.stopped:  # the Play button stops at the stop, and so does the picture
                break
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


PIECE = 1100  # the height of one piece of a page's picture
STRIP = 15 * PIECE  # the height of Chrome's window: a page is taken in strips this tall, each moved up into it
SHOT = """<script>
addEventListener("load", () => {{
  for (const el of document.querySelectorAll("*")) {{  // a sticky or fixed box stays where the page puts it
    const at = getComputedStyle(el).position;
    if (at === "sticky") el.style.position = "relative";
    if (at === "fixed") el.style.position = "absolute";
  }}
  document.documentElement.dataset.height = document.documentElement.scrollHeight;
  document.body.style.position = "relative";  // the page moved up under the window: headless Chrome paints no scrolled view
  document.body.style.top = "-{top}px";
}});
</script>"""


def guide(name, out=None, folder="guide"):
    """Save a picture of the page `name` (a guide page, docs/lab/guide/NAME.html, or a page of the
    book, docs/book/NAME.html), whole, cut into pieces 1100 px tall (OUT-0.png, OUT-1.png, ...).
    Chrome first measures the page's height, then takes it in strips of STRIP px, the page moved up
    under the window for each, so that a page of any length comes out whole. A page that is not
    there, or a picture Chrome did not write, stops with the reason."""
    from PySide6.QtGui import QImage

    page = PAGES[folder] / f"{Path(name).stem}.html"
    if not page.exists():
        raise SystemExit(f"screenshot.py {folder}: no page {page.relative_to(ROOT)}")
    out = Path(out) if out else SCRATCH / f"{folder}_{page.stem}.png"
    height = _page_height(page, out)
    piece = 0
    for top in range(0, height, STRIP):
        scrolled = max(0, min(top, height - STRIP))  # the last strip ends at the page's end
        strip = QImage(str(_shoot(page, out, scrolled)))
        for at in range(top, min(top + STRIP, height), PIECE):
            path = out.with_name(f"{out.stem}-{piece}.png")
            strip.copy(0, at - scrolled, strip.width(), min(PIECE, height - at)).save(str(path))
            print(path)
            piece += 1


def _copy(page, out, top):
    """A copy of `page` beside the picture, its links read from the page's folder, moved up by `top` px."""
    text = page.read_text(encoding="utf-8")
    base = f'<base href="{page.parent.as_uri()}/">'
    text = text.replace("<head>", "<head>" + base, 1) if "<head>" in text else base + text
    text = text.replace("</body>", SHOT.format(top=top) + "</body>", 1)
    copy = out.with_name(f"{out.stem}-page.html")
    copy.write_text(text, encoding="utf-8")
    return copy


def _chrome(page, out, top, *task):
    copy = _copy(page, out, top)
    try:
        return subprocess.run(
            [CHROME, "--headless=new", "--disable-gpu", "--no-sandbox", "--blink-settings=preferredColorScheme=1",
             f"--window-size=1300,{STRIP}", "--hide-scrollbars", "--virtual-time-budget=5000", *task, copy.as_uri()],
            check=False, capture_output=True, text=True,
        )  # fmt: skip
    finally:
        copy.unlink(missing_ok=True)


def _page_height(page, out):
    """The page's height in px, as Chrome lays it out in the window the pictures are taken in."""
    run = _chrome(page, out, 0, "--dump-dom")
    found = re.search(r'data-height="(\d+)"', run.stdout)
    if not found:
        raise SystemExit(f"screenshot.py: Chrome gave no height for {page.name}: {run.stderr[-400:]}")
    return int(found.group(1))


def _shoot(page, out, top):
    """A picture of the window over the page moved up by `top` px."""
    shot = out.with_name(f"{out.stem}-strip.png")
    shot.unlink(missing_ok=True)
    run = _chrome(page, out, top, f"--screenshot={shot}")
    if not shot.exists():
        raise SystemExit(f"screenshot.py: Chrome wrote no picture of {page.name}: {run.stderr[-400:]}")
    return shot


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
