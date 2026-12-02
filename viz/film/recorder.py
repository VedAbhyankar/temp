"""The film recorder: a scene run on its own clock, each frame drawn by a layout from the scene's
readings, the frames piped to ffmpeg, and the stills saved at their marks.

A film is a dict (tools/film.py builds it from a script's SHOTS):
    fps, size: the frame rate and the frame's (width, height) in pixels;
    shots: a list of {"layout": NAME, "clock": (from, to) in seconds of the scene's clock,
        "seconds": the film time the shot lasts};
    captions: a list of (film time in seconds, text), each held until the next;
    stills: film times in seconds at which a PNG is saved.

Shots run one after another. The scene runs forward only: a shot whose clock starts before the
scene's clock is refused. Each frame steps the scene to the first of its own steps at or after
the frame's clock (A0.22), so a frame shows the scene at a step's time; the frame's clock and
the step it reached are logged. The frames are 32-bit RGB as QImage's Format_RGB32 (bgr0 for
ffmpeg), encoded with libx264.

Drawing only: the layouts read the scene's readings (simulation/) and draw them. The glow and
the tints are pictures; the README labels them as such.
"""

import shutil
import subprocess
from pathlib import Path

from PySide6.QtGui import QGuiApplication, QPainter

from viz.film import theme
from viz.film.layouts import LAYOUTS

FFMPEG = shutil.which("ffmpeg") or "/opt/homebrew/bin/ffmpeg"
FRAME_FORMAT = "bgr0"  # QImage's Format_RGB32 in ffmpeg's naming: four bytes, the first unused
CAPTION_PIXELS = 34  # the caption's height in a 1080-pixel frame, scaled to the frame
CAPTION_MARGIN = 0.05  # of the frame's width


def application():
    """The Qt application the fonts and painters need; one per process. A QApplication (a QGuiApplication that also
    takes widgets), so a sandbox window made later in the same process (the language's `open`, the tests) finds the
    kind of application it needs: Qt aborts a widget made under a bare QGuiApplication."""
    from PySide6.QtWidgets import QApplication

    return QGuiApplication.instance() or QApplication([])


def caption_at(captions, time):
    """The text held at film time `time`: the last caption not after it, or None."""
    text = None
    for start, words in sorted(captions):
        if start <= time + 1e-12:
            text = words
    return text


def film_length(film):
    """The film's length in seconds: the sum of its shots' seconds."""
    return sum(shot["seconds"] for shot in film["shots"])


def clock_end(film):
    """The furthest clock time any shot reaches: the strip's axis runs to it."""
    return max(shot["clock"][1] for shot in film["shots"])


def _advance(scene, clock):
    """Step the scene until its clock reaches `clock`, or its stop; the steps taken."""
    steps = 0
    while scene.time.value < clock - 1e-15 * max(clock, 1e-300) and not scene.stopped:
        scene.step()
        steps += 1
    return steps


def _clock_at(shot, k, count):
    """The clock of the shot's frame k of count: from the shot's start to its end."""
    start, end = shot["clock"]
    if count <= 1:
        return start
    return start + (end - start) * k / (count - 1)


def _caption_pixels(width):
    return CAPTION_PIXELS * width / 1920.0


def draw_caption(painter, width, height, text):
    """The caption, at the frame's top, in the caption face."""
    if not text:
        return
    painter.setPen(theme.INK)
    painter.setFont(theme.caption_font(_caption_pixels(width)))
    margin = CAPTION_MARGIN * width
    painter.drawText(int(margin), int(0.09 * height), text)


def draw_frame(scene, shot, context, caption):
    """One frame: the layout's drawing, the bloom over it, then the caption."""
    width, height = context["size"]
    image = theme.blank(width, height)
    painter = QPainter(image)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    LAYOUTS[shot["layout"]](painter, scene, shot, context)
    painter.end()
    theme.bloom(image)
    painter = QPainter(image)
    painter.setRenderHint(QPainter.RenderHint.TextAntialiasing)
    draw_caption(painter, width, height, caption)
    painter.end()
    return image


def _pipe(path, fps, size):
    """ffmpeg reading raw frames on its standard input, writing an H.264 film at `path`."""
    width, height = size
    command = [
        FFMPEG, "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", FRAME_FORMAT,
        "-s", f"{width}x{height}", "-r", str(fps), "-i", "-", "-an", "-c:v", "libx264",
        "-preset", "slow", "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart",
        str(path),
    ]  # fmt: skip
    return subprocess.Popen(command, stdin=subprocess.PIPE, stderr=subprocess.PIPE)


def _bytes(image):
    """The frame's pixels, row by row, as bytes."""
    return bytes(image.constBits())


def record(make_scene, film, out, log=print):
    """Run the scene of `make_scene()` on the film's shots and write the film into `out`:
    film.mp4, stills/, and the log through `log`. Returns a summary dict: frames, steps, the
    clock reached, each still's film time and path, and the film's length in seconds."""
    application()
    out = Path(out)
    (out / "stills").mkdir(parents=True, exist_ok=True)
    fps, size = film["fps"], tuple(film["size"])
    context = {"size": size, "fps": fps, "clock_end": clock_end(film),
               "film_seconds": film_length(film)}  # fmt: skip
    marks = {round(t * fps): t for t in film.get("stills", [])}
    scene = make_scene()
    pipe = _pipe(out / "film.mp4", fps, size)
    frame, steps, stills, previous = 0, 0, [], 0.0
    try:
        for index, shot in enumerate(film["shots"]):
            if shot["layout"] not in LAYOUTS:
                raise ValueError(f"shot {index}: no layout {shot['layout']!r}")
            start, end = shot["clock"]
            if start < previous - 1e-15 * max(start, 1e-300):
                raise ValueError(f"shot {index} starts at clock {start} s, before the shot "
                                 f"before it ends at {previous} s: a film runs its clock forward")
            previous = end
            count = round(shot["seconds"] * fps)
            log(f"shot {index}: {shot['layout']}, clock {start:g} to {end:g} s, "
                f"{count} frames, film time {frame / fps:g} s")  # fmt: skip
            for k in range(count):
                clock = _clock_at(shot, k, count)
                steps += _advance(scene, clock)
                caption = caption_at(film.get("captions", []), frame / fps)
                image = draw_frame(scene, shot, context, caption)
                pipe.stdin.write(_bytes(image))
                if frame in marks:
                    path = out / "stills" / f"still_{marks[frame]:06.2f}s.png"
                    image.save(str(path), "PNG")
                    stills.append((marks[frame], str(path), scene.time.value))
                    log(f"still at film time {marks[frame]:g} s: {path.name}, scene clock "
                        f"{scene.time.value:.9g} s")  # fmt: skip
                if frame % 100 == 0:
                    log(f"frame {frame}: film time {frame / fps:.3f} s, clock "
                        f"{scene.time.value:.9g} s, steps {steps}, stopped {scene.stopped}")
                frame += 1
    finally:
        pipe.stdin.close()
        error = pipe.stderr.read().decode(errors="replace")
        code = pipe.wait()
    if code != 0:
        raise RuntimeError(f"ffmpeg failed ({code}): {error}")
    log(f"film: {frame} frames at {fps} fps, {frame / fps:g} s, {steps} steps, clock "
        f"{scene.time.value:.9g} s")  # fmt: skip
    return {"frames": frame, "steps": steps, "clock": scene.time.value, "stills": stills,
            "seconds": frame / fps, "scene": scene}  # fmt: skip
