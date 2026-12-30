"""The film recorder: a scene run on its own clock, each frame drawn by a layout from the scene's
readings, the frames piped to ffmpeg, and the stills saved at their marks.

A film is a dict (tools/figures_cli/film.py builds it from a script's SHOTS):
    fps, size: the frame rate and the frame's (width, height) in pixels;
    shots: a list of {"layout": NAME, "clock": (from, to) in seconds of the scene's clock,
        "seconds": the film time the shot lasts};
    captions: a list of (film time in seconds, text), each held until the next;
    stills: film times in seconds at which a PNG is saved.

A film that names a "title" (render.py gives the scene's title and description) opens with a title card and closes
with an end card, each on the paper, and its first shot fades in from the paper and its last fades out to it.

Shots run one after another. The scene runs forward only: a shot whose clock starts before the
scene's clock is refused. Each frame steps the scene to the first of its own steps at or after
the frame's clock (A0.22) and is drawn at the frame's own clock: a layout that reads the clock from the context
(the plane layout) places the picture between the scene's recorded steps, so the motion is smooth at the film's
frame rate; the other layouts show the scene at that step. The frame's clock and the step it reached are logged.
The frames are 32-bit RGB as QImage's Format_RGB32 (bgr0 for ffmpeg), encoded with libx264 (BT.709, 4:2:0).

Drawing only: the layouts read the scene's readings (simulation/) and draw them. The glow and
the tints are pictures; the README labels them as such.
"""

import shutil
import subprocess
from pathlib import Path

from PySide6.QtCore import QRectF
from PySide6.QtGui import QColor, QGuiApplication, QPainter

from viz.film import cards, theme
from viz.film.layouts import LAYOUTS

FFMPEG = shutil.which("ffmpeg") or "/opt/homebrew/bin/ffmpeg"
FRAME_FORMAT = "bgr0"  # QImage's Format_RGB32 in ffmpeg's naming: four bytes, the first unused
CAPTION_PIXELS = 34  # the caption's height in a 1080-pixel frame, scaled to the frame
CAPTION_MARGIN = 0.075  # of the frame's width
TITLE_SECONDS = 2.0  # the title card's length, fades included
END_SECONDS = 3.0  # the end card's length, fades included
FADE_SECONDS = 0.45  # a fade between a card and a shot
CAPTION_FADE = 0.35  # a caption's fade in
INTERMEDIATE = False  # True while a split film renders its halves (viz/film/split.py): _pipe writes lossless RGB
CRF = 14  # libx264's constant rate factor: visually lossless for flat drawings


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


def draw_caption(painter, width, height, text, palette=theme.NIGHT, age=1.0, left=None):
    """The caption, in the caption face: low in the frame on a light ground (above the timeline, with a rule at its
    left), at the top on a dark one. `age` is the seconds since it began: it fades in over CAPTION_FADE."""
    if not text:
        return
    painter.save()
    painter.setOpacity(min(1.0, max(0.0, age / CAPTION_FADE)))
    margin = CAPTION_MARGIN * width if left is None else left
    painter.setPen(palette.ink)
    if palette.light:
        painter.setFont(theme.caption_font(_caption_pixels(width)))
        painter.fillRect(QRectF(margin, 0.883 * height, 4 * width / 1920.0, 0.034 * height), palette.series[0])
        painter.drawText(int(margin + 18 * width / 1920.0), int(0.91 * height), text)
    else:
        painter.setFont(theme.caption_font(_caption_pixels(width)))
        painter.drawText(int(margin), int(0.09 * height), text)
    painter.restore()


def caption_age(captions, time):
    """Seconds since the caption held at film time `time` began (a large number when there is none)."""
    started = [start for start, _ in captions if start <= time + 1e-12]
    return time - max(started) if started else 1e9


def _veil(image, alpha, palette):
    """The palette's paper over the frame, thicker the smaller `alpha` is (1 leaves the frame whole)."""
    if alpha >= 1.0:
        return
    painter = QPainter(image)
    paper = palette.paper
    painter.fillRect(QRectF(0, 0, image.width(), image.height()),
                     QColor(paper.red(), paper.green(), paper.blue(), round(255 * (1.0 - max(alpha, 0.0)))))
    painter.end()


def draw_frame(scene, shot, context, caption, age=1.0):
    """One frame: the layout's drawing (and, on a dark ground, the bloom over it), then the caption."""
    width, height = context["size"]
    palette = theme.palette_of(shot["layout"])
    image = theme.blank(width, height, palette)
    painter = QPainter(image)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    painter.setRenderHint(QPainter.RenderHint.TextAntialiasing)
    LAYOUTS[shot["layout"]](painter, scene, shot, context)
    painter.end()
    if not palette.light:
        theme.bloom(image)
    painter = QPainter(image)
    painter.setRenderHint(QPainter.RenderHint.TextAntialiasing)
    draw_caption(painter, width, height, caption, palette, age, context.get("left"))
    painter.end()
    return image


def _card_image(size, draw, *args, alpha):
    width, height = size
    image = theme.blank(width, height, theme.PAPER)
    painter = QPainter(image)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    painter.setRenderHint(QPainter.RenderHint.TextAntialiasing)
    draw(painter, size, *args, alpha=1.0)
    painter.end()
    _veil(image, alpha, theme.PAPER)
    return image


def _card_alpha(k, count, fps, fade_in=True, fade_out=True):
    """A card's opacity at its frame k of count: a ramp up over FADE_SECONDS and a ramp down over the same."""
    ramp = max(1, round(FADE_SECONDS * fps))
    up = min(1.0, (k + 1) / ramp) if fade_in else 1.0
    down = min(1.0, (count - k) / ramp) if fade_out else 1.0
    return min(up, down)


def _pipe(path, fps, size, audio_path=None):
    """ffmpeg reading raw frames on its standard input, writing an H.264 film at `path`: BT.709 matrix, tagged so,
    4:2:0, constant rate factor CRF at the slow preset, tuned for animation (flat colour, thin lines). Muxes an
    optional PCM `.wav` track when `audio_path` is provided."""
    width, height = size
    if INTERMEDIATE:  # a half of a split film (viz/film/split.py): lossless RGB, read back and composed
        command = [FFMPEG, "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", FRAME_FORMAT,
                   "-s", f"{width}x{height}", "-r", str(fps), "-i", "-", "-an",
                   "-c:v", "libx264rgb", "-preset", "veryfast", "-crf", "0", str(path)]  # fmt: skip
        return subprocess.Popen(command, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    audio_args = (
        ["-i", str(audio_path), "-af", "apad", "-c:a", "aac", "-b:a", "192k", "-shortest"]
        if audio_path is not None and Path(audio_path).exists()
        else ["-an"]
    )
    command = [
        FFMPEG, "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", FRAME_FORMAT,
        "-s", f"{width}x{height}", "-r", str(fps), "-i", "-",
        *audio_args,
        "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p",
        "-c:v", "libx264", "-preset", "slow", "-tune", "animation", "-crf", str(CRF), "-profile:v", "high",
        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
        "-movflags", "+faststart", str(path),
    ]  # fmt: skip
    return subprocess.Popen(command, stdin=subprocess.PIPE, stderr=subprocess.PIPE)


def _bytes(image):
    """The frame's pixels, row by row, as bytes."""
    return bytes(image.constBits())


def record(make_scene, film, out, log=print):
    """Run the scene of `make_scene()` on the film's shots and write the film into `out`:
    film.mp4, stills/, and the log through `log`. Returns a summary dict: frames (the cards' included), steps, the
    clock reached, each still's film time (the shots' own time, the title card not counted) and path, and the film's
    length in seconds."""
    application()
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    fps, size = film["fps"], tuple(film["size"])
    title = film.get("title")
    context = {"size": size, "fps": fps, "clock_end": clock_end(film), "film_seconds": film_length(film),
               "title": title}  # fmt: skip
    marks = {round(t * fps): t for t in film.get("stills", [])}
    if marks:
        (out / "stills").mkdir(parents=True, exist_ok=True)
    scene = make_scene()
    audio_path = film.get("audio")
    pipe = _pipe(out / "film.mp4", fps, size, audio_path=audio_path)
    frame, written, steps, stills, previous = 0, 0, 0, [], 0.0
    fade = max(1, round(FADE_SECONDS * fps))
    total = sum(round(shot["seconds"] * fps) for shot in film["shots"])

    def write(image):
        nonlocal written
        pipe.stdin.write(_bytes(image))
        written += 1

    try:
        if title:
            count = round(TITLE_SECONDS * fps)
            log(f"title card: {count} frames")
            for k in range(count):
                alpha = _card_alpha(k, count, fps)
                write(_card_image(size, cards.draw_title, title, film.get("subtitle"), alpha=alpha))
        for index, shot in enumerate(film["shots"]):
            if shot["layout"] not in LAYOUTS:
                raise ValueError(f"shot {index}: no layout {shot['layout']!r}")
            start, end = shot["clock"]
            if start < previous - 1e-15 * max(start, 1e-300):
                raise ValueError(f"shot {index} starts at clock {start} s, before the shot "
                                 f"before it ends at {previous} s: a film runs its clock forward")
            previous = end
            count = round(shot["seconds"] * fps)
            context["rate"] = (end - start) / shot["seconds"] if shot["seconds"] > 0 else 0.0
            palette = theme.palette_of(shot["layout"])
            log(f"shot {index}: {shot['layout']}, clock {start:g} to {end:g} s, "
                f"{count} frames, film time {frame / fps:g} s")  # fmt: skip
            for k in range(count):
                clock = _clock_at(shot, k, count)
                steps += _advance(scene, clock)
                context["clock"] = clock
                time = frame / fps
                captions = film.get("captions", [])
                image = draw_frame(scene, shot, context, caption_at(captions, time), caption_age(captions, time))
                if title and frame < fade:
                    _veil(image, (frame + 1) / fade, palette)
                if title and frame >= total - fade:
                    _veil(image, (total - frame) / fade, palette)
                write(image)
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
        if title:
            count = round(END_SECONDS * fps)
            log(f"end card: {count} frames")
            last = film["shots"][-1]
            extra = 0
            while hasattr(scene.stop, "object_ids") and not scene.stopped and extra < 10:
                scene.step()  # the step that notices the firing, which the card reads the proof of
                extra += 1
            for k in range(count):
                write(_card_image(size, cards.draw_end, scene, title, last, alpha=_card_alpha(k, count, fps)))
    finally:
        pipe.stdin.close()
        error = pipe.stderr.read().decode(errors="replace")
        code = pipe.wait()
    if code != 0:
        raise RuntimeError(f"ffmpeg failed ({code}): {error}")
    log(f"film: {written} frames at {fps} fps, {written / fps:g} s, {steps} steps, clock "
        f"{scene.time.value:.9g} s")  # fmt: skip
    return {"frames": written, "steps": steps, "clock": scene.time.value, "stills": stills,
            "seconds": written / fps, "scene": scene}  # fmt: skip
