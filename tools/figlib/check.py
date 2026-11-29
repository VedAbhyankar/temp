"""The render check: every figure of a page, drawn at two widths, tested for overlapping words.

    python tools/figlib/check.py PAGE.html [OUT_DIR]

For each <svg> of the page the overlap test (tools/book_figures/_labelcheck.py) runs on its own text;
the page itself is then rendered in headless Chrome at 1000 px and at 390 px, the pictures written to
OUT_DIR, and the figure that is hidden at a width is skipped at that width (the page's CSS shows
the narrow drawing below 620 px).

Chrome's headless window will not go below 500 px wide (it draws the page 500 px wide and cuts the
picture), so the phone width is made by an <iframe width=390> inside a wider wrapper page: the iframe's
own width is what the media queries read, so the page lays out as on a 390 px phone.
"""

import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

TOOLS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(TOOLS))
sys.path.insert(0, str(TOOLS.parent))

from book_figures._labelcheck import problems  # noqa: E402

CHROME = os.environ.get("CHROME", "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")


def svgs(page_html):
    """Each <svg>...</svg> of the page text."""
    return re.findall(r"<svg .*?</svg>", page_html, flags=re.S)


def overlaps(page_html):
    """(index, message) for each overlapping or escaping word of each figure of the page."""
    found = []
    for i, one in enumerate(svgs(page_html)):
        for message in problems(one):
            found.append((i, message))
    return found


def render(page, out, width, height=2400):
    """A picture of `page` as it lays out `width` px wide, by the iframe route below 600 px."""
    page = Path(page).resolve()
    args = [CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=1"]
    if width >= 600:
        subprocess.run(args + [f"--window-size={width},{height}", f"--screenshot={out}", page.as_uri()],
                       check=True, capture_output=True, timeout=120)
        return out
    wrapper = Path(tempfile.mkdtemp()) / "phone.html"
    wrapper.write_text(
        f'<!doctype html><body style="margin:0;background:#888"><iframe src="{page.as_uri()}" width="{width}" '
        f'height="{height}" style="border:0;display:block;margin:0 auto;background:#fff"></iframe></body>'
    )
    subprocess.run(args + [f"--window-size={width + 40},{height}", f"--screenshot={out}", wrapper.as_uri()],
                   check=True, capture_output=True, timeout=120)
    return out


def slices(picture, height=1500):
    """Cut a tall picture into pieces `height` px tall (picture-0.png, ...), by macOS's sips; the paths."""
    picture = Path(picture)
    info = subprocess.run(["sips", "-g", "pixelHeight", "-g", "pixelWidth", str(picture)], capture_output=True, text=True).stdout
    tall = int(re.search(r"pixelHeight: (\d+)", info).group(1))
    wide = int(re.search(r"pixelWidth: (\d+)", info).group(1))
    out = []
    for k in range(0, tall, height):
        piece = picture.with_name(f"{picture.stem}-{k // height}.png")
        subprocess.run(["sips", "-c", str(min(height, tall - k)), str(wide), "--cropOffset", str(k), "0", str(picture), "--out", str(piece)],
                       check=True, capture_output=True)
        out.append(piece)
    return out


def check(page, out_dir=None, widths=(1000, 390), height=9000):
    """The overlap test on the page's figures, then a picture at each width; returns (problems, pictures)."""
    page = Path(page)
    found = overlaps(page.read_text())
    pictures = []
    if out_dir is not None:
        Path(out_dir).mkdir(parents=True, exist_ok=True)
        for width in widths:
            pictures += slices(render(page, Path(out_dir) / f"{page.stem}-{width}.png", width, height))
    return found, pictures


if __name__ == "__main__":
    bad, pics = check(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
    for i, message in bad:
        print(f"figure {i}: {message}")
    for pic in pics:
        print(pic)
    sys.exit(1 if bad else 0)
