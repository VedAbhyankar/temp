"""The film of two programs side by side (`split world FILE | world FILE`, simulation/language/lowering/film.py, read_view).

Each half is its own program's film at half the width, drawn by that program's own back end, on the split program's
shots: the same clocks, the same film seconds and the same frame rate, so frame k of the left half and frame k of the
right half show one film time and one scene clock. Each half keeps its own readings and its own captions. This module
composes the two halves: it reads both back frame by frame (each written losslessly by recorder._pipe with
recorder.INTERMEDIATE set), draws them in one frame with a rule between them, and adds the split program's title
card, its captions (above the halves' captions) and the fades.
"""

import subprocess
from pathlib import Path

from PySide6.QtCore import QPointF, QRectF
from PySide6.QtGui import QColor, QImage, QPainter, QPen

from viz.film import recorder
from viz.film.wire_film import caption, smooth, title_card

TITLE_SECONDS = 3.2
FADE = 0.8


def side_film(film, captions):
    """The film one half renders: the split program's shots without the split line, half the width, no title card,
    and the half's own captions."""
    width, height = film["size"]
    shots = []
    for shot in film["shots"]:
        view = dict(shot.get("view") or {})
        view["worlds"] = None
        shots.append({**shot, "view": view})
    return {"fps": film["fps"], "size": (width // 2, height), "shots": shots, "captions": list(captions),
            "stills": [], "title": "", "subtitle": None}


def _frames(path, size):
    """The frames of a half's film, one bytes object each (bgr0, as QImage's Format_RGB32)."""
    width, height = size
    command = [recorder.FFMPEG, "-loglevel", "error", "-i", str(path), "-f", "rawvideo",
               "-pix_fmt", recorder.FRAME_FORMAT, "-"]  # fmt: skip
    pipe = subprocess.Popen(command, stdout=subprocess.PIPE)
    count = width * height * 4
    try:
        while True:
            data = pipe.stdout.read(count)
            if len(data) < count:
                return
            yield data
    finally:
        pipe.stdout.close()
        pipe.wait()


def _upper_caption(painter, width, height, text, alpha):
    """The split program's caption, set above the band where each half sets its own."""
    painter.save()
    painter.translate(0.0, -120.0 * height / 1080.0)
    caption(painter, width, height, text, alpha)
    painter.restore()


def compose(halves, film, out, log=print):
    """The split film into out/film.mp4 and out/stills/ from the halves' films (two paths). Returns the summary."""
    out = Path(out)
    (out / "stills").mkdir(parents=True, exist_ok=True)
    width, height = film["size"]
    half = (width // 2, height)
    fps = film["fps"]
    length = sum(shot["seconds"] for shot in film["shots"])
    marks = {round(t * fps): t for t in film.get("stills", [])}
    captions = list(film.get("captions", []))
    head, _, tail = (film.get("title") or "").partition(":")
    pipe = recorder._pipe(out / "film.mp4", fps, (width, height))
    stills, k = [], 0
    try:
        for left, right in zip(_frames(halves[0], half), _frames(halves[1], half)):
            time = k / fps
            image = QImage(width, height, QImage.Format.Format_RGB32)
            image.fill(QColor(0, 0, 0))
            painter = QPainter(image)
            painter.setRenderHint(QPainter.RenderHint.Antialiasing)
            painter.setRenderHint(QPainter.RenderHint.TextAntialiasing)
            for j, data in enumerate((left, right)):
                painter.drawImage(QPointF(j * half[0], 0.0), QImage(data, half[0], height, QImage.Format.Format_RGB32))
            s = height / 1080.0
            painter.setPen(QPen(QColor(255, 255, 255, 70), 2 * s))
            painter.drawLine(QPointF(width / 2, 0), QPointF(width / 2, height))
            if time < TITLE_SECONDS and head:
                title_card(painter, width, height, head.strip(), tail.strip(),
                           smooth(time / 0.6) * (1.0 - smooth((time - TITLE_SECONDS + 0.8) / 0.8)))  # fmt: skip
            text = recorder.caption_at(captions, time)
            if text:
                age = recorder.caption_age(captions, time)
                end = min([at for at, _ in captions if at > time] + [length])
                _upper_caption(painter, width, height, text, min(smooth(age / 0.35), smooth((end - time) / 0.35)))
            veil = min(smooth(time / FADE), smooth((length - time) / FADE))
            if veil < 1.0:
                painter.fillRect(QRectF(0, 0, width, height), QColor(0, 0, 0, round(255 * (1.0 - veil))))
            painter.end()
            pipe.stdin.write(recorder._bytes(image))
            if k in marks:
                path = out / "stills" / f"still_{marks[k]:06.2f}s.png"
                image.save(str(path), "PNG")
                stills.append((marks[k], str(path), None))
            if k % 150 == 0:
                log(f"split: frame {k}, film time {time:.2f} s")
            k += 1
    finally:
        pipe.stdin.close()
        error = pipe.stderr.read().decode(errors="replace")
        code = pipe.wait()
    if code != 0:
        raise RuntimeError(f"ffmpeg failed ({code}): {error}")
    log(f"split film: {k} frames at {fps} fps, {k / fps:g} s")
    return {"frames": k, "steps": 0, "stills": stills, "seconds": k / fps}
