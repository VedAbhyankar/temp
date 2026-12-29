"""The space layout's back end: it executes the `space` shots of a program's film (simulation/language/lowering/film.py,
read_view) in 3D with render3d.py, for a scene of wires and test charges (Tier 11c's moving fields).

The run is made once, to the program's stop, before the first frame: a space shot replays it, in the frame its
`frame` line names. A shot in the rest frame of a test charge has the clock of that frame, and every charge is drawn
at that frame's time (simulation/observables/wire_readings.py, rest_picture): the boost re-times the events. A `frame A to B`
shot slides each charge from its place in A to its place in B. A `split` shot draws two frames side by side at one
clock, each with its own side camera; its `table` line adds the frame check's numbers.

The camera of a shot: `orbit` (around a body's drawn place or a point, from one bearing to another, the elevation
from 18 to 12 degrees unless given), `follow` (the eye at an offset from the body, which stays near the middle),
`look_at` (the target), and `ease`: `in` glides from the last camera of the shot before over the first 40 % of the
shot and starts slowly, `out` ends slowly, `in_out` does both. A shot with no camera line orbits the middle of the
test charge's path.

Captions quote live readings, `{Muon.F}`, through wire_readings.quote, at the event the shot shows. The film opens
with the program's title over its first 3 s (the part after a colon as the subtitle), fades in from black and out to
black. The numbers drawn are the run's; the glow, the bloom, the grid and the dashes along the field lines are
pictures.
"""

import math

from PySide6.QtCore import QRectF
from PySide6.QtGui import QColor, QPainter

from simulation.observables import wire_readings
from viz.film import recorder, render3d, wire_film
from viz.film.wire_film import (B_LINE, E_LINE, arrow, badge, bracket, caption, divider, ease, label, line_ribbons,
                                morph_picture, orbit, panel, sci, smooth, spheres_of, title_card,
                                trail_ribbon)  # fmt: skip

TITLE_SECONDS = 3.2
FADE = 0.8
FOLLOW_OFFSET = (-6.0, 3.2, 8.5)  # the eye's place from a followed body, in wire spacings, when the line gives none
FOLLOW_LEAD = (3.0, -1.4, 0.0)  # the target's place from a followed body, in wire spacings
ARROW_NEWTONS = 1.6e-16  # the push drawn one spacing long (a picture's scale, the same in every program)


def _frame_name(frame):
    if frame["kind"] == "lab":
        return "LAB FRAME"
    return f"REST FRAME OF {frame['of'].upper()}"


class SpaceFilm:
    """A program's space film over its run: frame(time) is the picture at a film time."""

    def __init__(self, scene, film, log=print):
        self.scene, self.film, self.log = scene, film, log
        self.width, self.height = film["size"]
        self.s = self.height / 1080.0
        space = scene.moving_fields
        if not space.wires or not space.test_charges:
            raise ValueError("the space layout draws a scene of wires and test charges; this scene holds "
                             f"{len(space.wires)} wires and {len(space.test_charges)} test charges")
        self.wire_name = next(iter(space.wires))
        self.wire = space.wires[self.wire_name]
        self.body = next(iter(space.test_charges))
        if scene.time.value == 0.0:
            scene.run()  # the run, made once: every shot replays it
        log(f"space: the run reaches {scene.time.value:.4g} s")
        self.a = self.wire.spacing
        wire_film.UM = 1.0 / self.a  # a scene unit is one spacing
        self.checks = {name: wire_readings.frame_check(scene, self.wire_name, name) for name in space.test_charges}
        self.rest = {name: wire_readings.rest_history(scene, self.wire_name, name) for name in space.test_charges}
        self.end_lab = scene.time.value
        self.lines = {}
        self.renderer = render3d.Renderer(self.width, self.height)
        self.renderer.set_tube(-1.3 * self.wire.rings / 2, 1.3 * self.wire.rings / 2, 1.55 * self.wire.radius / self.a)
        self.starts, t = [], 0.0
        for shot in film["shots"]:
            self.starts.append(t)
            t += shot["seconds"]
        self.length = t
        self.last_camera = None
        self.title = film.get("title") or ""
        self.labelled = next((k for k, shot in enumerate(film["shots"]) if _plain_lab(shot)), None)

    # --- the pictures of a frame --------------------------------------------------------------------------------

    def picture(self, frame, t):
        if frame["kind"] == "lab":
            return wire_readings.lab_picture(self.scene, self.wire_name, self.body, t)
        return wire_readings.rest_picture(self.scene, self.wire_name, frame["of"], t, boosted=self.rest[frame["of"]])

    def lab_time(self, frame, t):
        """The lab time of the event the frame's body shows at its time t."""
        if frame["kind"] == "lab":
            return t
        path = self.rest[frame["of"]][0]
        history = self.scene.moving_fields.test_charges[frame["of"]].history
        k = min(range(len(path)), key=lambda i: abs(path[i][0] - t))
        return history[k][0]

    def field_lines(self, frame):
        key = "lab" if frame["kind"] == "lab" else frame["of"]
        if key not in self.lines:
            a = self.a
            history = self.scene.moving_fields.test_charges[self.body if key == "lab" else key].history
            if key == "lab":
                xs = [h[1][0] for h in history]
                seeds = [x for x in _range(min(xs) - 12 * a, max(xs) + 12 * a, 8 * a)]
                self.lines[key] = wire_readings.field_lines(self.scene, self.wire_name, self.body, "lab", seeds,
                                                            [1.4 * a, 2.6 * a, 4.0 * a])  # fmt: skip
            else:
                x0 = history[0][1][0]
                seeds = [x0 + k * a for k in range(-36, 40, 6)]
                self.lines[key] = wire_readings.field_lines(self.scene, self.wire_name, key, "rest", seeds,
                                                            (0.75 * a, 6.5 * a), angles=8, points=32)  # fmt: skip
            self.log(f"space: field lines of the {key} frame traced")
        return self.lines[key]

    def charge_glow(self, frame):
        """The tube's warm glow: the wire's net charge in the frame over each species' charge per metre."""
        if frame["kind"] == "lab":
            return 0.0
        net, _ = wire_readings.quote(self.scene, self.wire_name, "net", frame, 0.0, self.checks)
        return min(1.0, net.value / self.wire.line_density)

    # --- the camera -------------------------------------------------------------------------------------------

    def camera(self, view, picture, u, frame):
        a = self.a
        here = [p / a for p in picture["charge"]]
        target, eye = None, None
        moves = view["camera"] if view else []
        how = (view or {}).get("ease")
        p = u
        if how in ("in", "in_out"):
            p = p * p
        if how in ("out", "in_out"):
            p = smooth(u) if how == "in_out" else 1.0 - (1.0 - u) ** 2
        for move in moves:
            if move["move"] == "orbit":
                centre = self.place(move["around"], picture)
                elevation = move["elevation"] or (math.radians(18.0), math.radians(12.0))
                bearing = move["from"] + (move["to"] - move["from"]) * p
                tilt = elevation[0] + (elevation[1] - elevation[0]) * p
                target = centre
                eye = orbit(centre, move["radius"] / a, math.degrees(bearing), math.degrees(tilt))
            elif move["move"] == "follow":
                body = self.place(move["target"], picture)
                offset = [x / a for x in move["offset"]] if move["offset"] else FOLLOW_OFFSET
                eye = tuple(b + o for b, o in zip(body, offset))
                target = tuple(b + o for b, o in zip(body, FOLLOW_LEAD))
            elif move["move"] == "look_at":
                target = self.place(move["target"], picture)
        if target is None:
            xs = [h[1][0] / a for h in self.scene.moving_fields.test_charges[self.body].history]
            target = (0.5 * (min(xs) + max(xs)), 1.0, 0.0)
            eye = orbit(target, 28.0, -40.0 + 60.0 * p, 15.0)
        if eye is None:
            eye = tuple(t + o for t, o in zip(target, (0.0, 6.0, 26.0)))
        camera = render3d.Camera(eye, target, fov=41.0)
        if how in ("in", "in_out") and self.last_camera is not None and u < 0.4:
            b = smooth(u / 0.4)
            last = self.last_camera
            camera = render3d.Camera(ease(last.eye, camera.eye, b), ease(last.target, camera.target, b), fov=41.0)
        return camera

    def place(self, target, picture):
        """A view line's target in scene units: a body's drawn place, or a point."""
        if "point" in target:
            return tuple(x / self.a for x in target["point"])
        name = target["body"]
        if name in self.scene.moving_fields.test_charges:
            return tuple(x / self.a for x in picture["charge"])
        if name in self.scene.moving_fields.wires:
            return tuple(x / self.a for x in self.scene.moving_fields.wires[name].centre)
        raise KeyError(f"a view line names {name!r}, which the scene does not hold")

    # --- one shot ---------------------------------------------------------------------------------------------

    def draw_view(self, camera, picture, frame, time, viewport=None, lines=1.0, glow=None, push=True):
        centre = camera.target[0]
        spheres = spheres_of(picture, centre, glow=False)
        ribbons = trail_ribbon(picture["trail"])
        if lines > 0.0:
            colour, dash = (B_LINE, 7.0) if frame["kind"] == "lab" else (E_LINE, 9.0)
            if frame["kind"] == "lab":
                fade = lambda f, p: math.exp(-(((p[0] - centre) / 26.0) ** 2))  # noqa: E731
            else:
                fade = lambda f, p: (1.0 - f) ** 1.5 * math.exp(-(((p[0] - centre) / 18.0) ** 2))  # noqa: E731
            ribbons += line_ribbons(self.field_lines(frame), colour, 0.0, width=0.035 if dash == 7.0 else 0.022,
                                    strength=(0.9 if dash == 7.0 else 0.75) * lines, dash=dash, fade=fade)  # fmt: skip
        if push:
            end = self.push_end(picture, frame)
            if end is not None:
                ribbons += arrow(tuple(x / self.a for x in picture["charge"]), end)
        g = self.charge_glow(frame) if glow is None else glow
        tint = tuple(x + g * (y - x) for x, y in zip((0.45, 0.6, 1.0), (1.0, 0.55, 0.25)))
        return self.renderer.draw(camera, spheres, ribbons, tube=(tint, 0.0, centre, 60.0),
                                  ground=None,
                                  viewport=viewport)  # fmt: skip

    def push_end(self, picture, frame):
        """The push's arrow: toward the wire, one spacing for ARROW_NEWTONS of the infinite wire's push at the start
        (the closed form: the lattice's own unevenness is left out of the picture), gamma times that in the rest
        frame (F' = gamma F)."""
        check = self.checks[self.body]
        start = check["closed_lab"].value
        if abs(start) / ARROW_NEWTONS < 0.02:
            return None
        mx, my, mz = (x / self.a for x in picture["charge"])
        r = math.hypot(my, mz)
        if r == 0.0:
            return None
        size = abs(start) / ARROW_NEWTONS * (check["gamma"].value if frame["kind"] == "rest" else 1.0)
        return (mx, my - size * my / r, mz - size * mz / r)

    def shot_at(self, time):
        for k, start in enumerate(self.starts):
            if time < start + self.film["shots"][k]["seconds"] or k == len(self.starts) - 1:
                return k, (time - start) / self.film["shots"][k]["seconds"]
        return len(self.starts) - 1, 1.0

    def frame(self, time):
        k, u = self.shot_at(time)
        u = min(max(u, 0.0), 1.0)
        shot = self.film["shots"][k]
        view = shot.get("view") or {"frame": {"from": {"kind": "lab"}, "to": None}, "split": None, "camera": [],
                                    "ease": None, "table": None}  # fmt: skip
        if k > 0 and u == 0.0:
            pass
        t0, t1 = shot["clock"]
        clock = t0 + (t1 - t0) * u
        overlays = []
        w, h = self.width, self.height
        if view["split"]:
            image, overlays = self.split(view, clock, u, time)
        else:
            first, second = view["frame"]["from"], view["frame"]["to"]
            if second is None:
                picture = self.picture(first, clock)
                frame = first
                glow = None
            else:
                picture = morph_picture(self.picture(first, clock), self.picture(second, clock), u)
                frame = second if u > 0.5 else first
                glow = smooth(u) * self.charge_glow(second) + (1.0 - smooth(u)) * self.charge_glow(first)
            camera = self.camera(view, picture, u, frame)
            view_matrix, proj = self.draw_view(camera, picture, frame, time, glow=glow,
                                               lines=1.0 if second is None else smooth((u - 0.6) / 0.4))  # fmt: skip
            self.last_camera = camera
            image = self.renderer.finish(exposure=render3d.FILM_EXPOSURE)
            title = "CHANGING FRAMES" if second is not None else _frame_name(frame)
            overlays.append(("badge", 44, title, B_LINE if frame["kind"] == "lab" else E_LINE,
                             self.badge_lines(frame, clock, second is not None)))  # fmt: skip
            if k == self.labelled:
                overlays += self.labels(picture, view_matrix, proj, u, smooth(time - TITLE_SECONDS))
            if second is None and frame["kind"] == "rest":
                overlays += self.spacings(picture, view_matrix, proj, frame, u)
        captions = [(at, text) for at, text in self.film.get("captions", [])]
        text = recorder.caption_at(captions, time)
        age = recorder.caption_age(captions, time)
        end = min([at for at, _ in captions if at > time] + [self.length])
        alpha = min(smooth(age / 0.35), smooth((end - time) / 0.35))
        frame_now = view["split"][1] if view["split"] else (view["frame"]["to"] or view["frame"]["from"])
        text = self.quoted(text, frame_now, self.lab_time(frame_now, clock)) if text else text
        return self.paint(image, time, overlays, text, alpha)

    def split(self, view, clock, u, time):
        w, h = self.width, self.height
        half = w // 2
        overlays = [("divider",)]
        for side, frame in enumerate(view["split"]):
            picture = self.picture(frame, clock)
            if frame["kind"] == "lab":
                xs = [h_[1][0] / self.a for h_ in self.scene.moving_fields.test_charges[self.body].history]
                cx = 0.5 * (min(xs) + max(xs))
            else:
                cx = picture["charge"][0] / self.a + 3.0
            camera = render3d.Camera((cx, 3.0, 30.0), (cx, -3.5, 0.0), fov=52.0)
            viewport = (0, 0, half, h) if side == 0 else (half, 0, w - half, h)
            self.draw_view(camera, picture, frame, time, viewport=viewport, lines=0.8)
            short = ["t = " if frame["kind"] == "lab" else "t′ = "]
            lines = [f"{short[0]}{clock * 1e9:5.3f} ns",
                     "wire neutral" if frame["kind"] == "lab" else "wire charged",
                     "push: magnetic" if frame["kind"] == "lab" else "push: electric"]  # fmt: skip
            overlays.append(("badge", 44 if side == 0 else w / 2 / self.s + 44, _frame_name(frame),
                             B_LINE if frame["kind"] == "lab" else E_LINE, lines))  # fmt: skip
        image = self.renderer.finish(exposure=render3d.FILM_EXPOSURE)
        if view["table"] and u > 0.55:
            check = self.checks[view["table"]]
            rows = [
                ("", "lab frame", f"rest frame of {view['table']}"),
                ("net charge of the wire", "0 C/m", sci(check["net_lambda"].value, 5, "C/m")),
                (f"push, sum of {check['charges']} fields", sci(check["lab"][1].value, 5, "N"),
                 sci(check["rest"][1].value, 5, "N")),
                ("kind of push", "magnetic", "electric"),
                ("γ = 1/√(1 − V²/c²)", f"{check['gamma'].value:.9f}", f"F′/(γF) = 1 ± {check['ratio'].radius:.1e}"),
            ]  # fmt: skip
            overlays.append(("panel", QRectF(0.16 * w, 0.555 * h, 0.68 * w, 0.30 * h), rows, smooth((u - 0.55) / 0.1),
                             "From the run, at the start (proven ranges)"))  # fmt: skip
        return image, overlays

    # --- the overlays -----------------------------------------------------------------------------------------

    def badge_lines(self, frame, clock, morph):
        if morph:
            g = self.checks[self.body]["gamma"].value
            return [f"boost by {self.scene.moving_fields.test_charges[self.body].start[1][0] / 1e3:g} km/s: γ = {g:.5f}",
                    "lengths along the wire change"]  # fmt: skip
        at = self.lab_time(frame, clock)
        net, _ = wire_readings.quote(self.scene, self.wire_name, "net", frame, at, self.checks)
        r, _ = wire_readings.quote(self.scene, self.body, "r", frame, at, self.checks)
        lines = [("t = " if frame["kind"] == "lab" else "t′ = ") + f"{clock * 1e9:5.3f} ns",
                 f"wire: net charge {sci(net.value, 4, 'C/m') if net.value else '0 C/m'}",
                 f"{self.body.lower()}: {r / self.a:4.2f} spacings from the axis"]  # fmt: skip
        if frame["kind"] == "lab":
            F, _ = wire_readings.quote(self.scene, self.body, "F", frame, at, self.checks)
            check = self.checks[self.body]
            smooth_wire = check["closed_lab"].value * check["r"].value / max(r, 1e-30)  # the infinite wire's, at r
            kind = "magnetic" if abs(F / smooth_wire - 1.0) < 0.2 else "mostly the lattice's unevenness"
            lines.append(f"push now: {sci(F, 3, 'N')}  ({kind})")
        else:
            lines.append(f"push at the start: {sci(self.checks[frame['of']]['rest'][1].value, 5, 'N')}  (electric)")
        return lines

    def labels(self, picture, view, proj, u, after_title=1.0):
        w, h = self.width, self.height
        a = self.a
        fade = smooth((u - 0.12) / 0.05) * (1.0 - smooth((u - 0.5) / 0.05)) * after_title
        mid = picture["charge"][0] + 30.0 * a
        ion = min(picture["ions"], key=lambda p: abs(p[0] - mid) + 10 * a * (p[1] < 0) + 1e3 * abs(p[2]))
        electron = min(picture["electrons"], key=lambda p: abs(p[0] - mid - 4.0 * a))
        drift = self.wire.drift
        return [
            ("label", render3d.project(view, proj, tuple(x / a for x in ion), w, h), "ions, +e, at rest",
             (255, 190, 140), (-40, -90), fade),
            ("label", render3d.project(view, proj, tuple(x / a for x in electron), w, h),
             f"electrons, −e, drifting at {drift / 1e3:g} km/s →", (150, 200, 255), (40, 80), fade),
            ("label", render3d.project(view, proj, tuple(x / a for x in picture["charge"]), w, h),
             f"{self.body.lower()}, {'−' if self.scene.moving_fields.test_charges[self.body].charge < 0 else '+'}e",
             (225, 205, 255), (40, -50), smooth((u - 0.45) / 0.05) * (1.0 - smooth((u - 0.8) / 0.05))),
        ]  # fmt: skip

    def spacings(self, picture, view, proj, frame, u):
        w, h = self.width, self.height
        a = self.a
        alpha = smooth((u - 0.06) / 0.06) * (1.0 - smooth((u - 0.85) / 0.06))
        mx = picture["charge"][0]
        found = []
        rings = sorted({round(p[0], 15) for p in picture["ions"]}, key=lambda x: abs(x - mx - a))
        ion, _ = wire_readings.quote(self.scene, self.wire_name, "ion_spacing", frame, 0.0, self.checks)
        electron, _ = wire_readings.quote(self.scene, self.wire_name, "electron_spacing", frame, 0.0, self.checks)
        lab_ion, lab_electron = self.wire.spacing, self.wire.spacing / self.wire.around
        if len(rings) >= 2:
            i0, i1 = sorted(rings[:2])
            found.append(("bracket", render3d.project(view, proj, (i0 / a, 0.62, 0.0), w, h),
                          render3d.project(view, proj, (i1 / a, 0.62, 0.0), w, h),
                          f"ions {ion * 1e6:.3f} µm (lab {lab_ion * 1e6:.3f})", (255, 190, 140), alpha, False))  # fmt: skip
        es = sorted(picture["electrons"], key=lambda p: abs(p[0] - mx - 1.2 * a))
        e0, e1 = sorted(es[:2], key=lambda p: p[0])
        found.append(("bracket", render3d.project(view, proj, (e0[0] / a, -0.62, 0.0), w, h),
                      render3d.project(view, proj, (e1[0] / a, -0.62, 0.0), w, h),
                      f"electrons {electron * 1e6:.3f} µm (lab {lab_electron * 1e6:.3f})", (150, 200, 255), alpha,
                      True))  # fmt: skip
        return found

    def quoted(self, text, frame, at):
        """A caption with each quote `{name.reading}` replaced by the run's value in the shot's frame."""
        from simulation.language.lowering import film as film_module

        for name, reading in film_module.caption_quotes(text):
            value, unit = wire_readings.quote(self.scene, name, reading, frame, at, self.checks)
            text = text.replace("{" + f"{name}.{reading}" + "}", _number(value, unit))
        return text

    def scale_note(self, painter):
        """A scale bar of one wire spacing at the camera's target, and what is drawn larger than it is."""
        from PySide6.QtCore import QPointF

        camera, s = self.last_camera, self.s
        if camera is None:
            return
        per_unit = self.height / (2.0 * math.tan(math.radians(camera.fov / 2)) * camera.distance())
        bar, x1, y = per_unit, self.width - 60 * s, self.height - 250 * s
        painter.fillRect(QRectF(x1 - bar, y, bar, 3 * s), QColor(220, 226, 240))
        painter.setFont(wire_film._font(17 * s, mono=True))
        painter.setPen(QColor(220, 226, 240))
        text = sci(self.a, 2, "m") + " (one ion spacing)"
        painter.drawText(QPointF(x1 - painter.fontMetrics().horizontalAdvance(text), y - 12 * s), text)
        painter.setFont(wire_film._font(13 * s))
        note = "charges drawn as spheres of 0.085 to 0.26 spacings; field lines traced from the computed field"
        painter.drawText(QPointF(x1 - painter.fontMetrics().horizontalAdvance(note), y + 28 * s), note)

    def paint(self, image, time, overlays, text, alpha):
        w, h, s = self.width, self.height, self.s
        painter = QPainter(image)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setRenderHint(QPainter.RenderHint.TextAntialiasing)
        for item in overlays:
            kind = item[0]
            if kind == "badge":
                badge(painter, item[1] * s, 40 * s, s, item[2], item[3], item[4])
            elif kind == "label":
                label(painter, item[1], item[2], s, item[3], item[4], item[5])
            elif kind == "bracket":
                bracket(painter, item[1], item[2], item[3], s, item[4], item[5], item[6])
            elif kind == "divider":
                divider(painter, w, h, s)
            elif kind == "panel":
                panel(painter, item[1], item[2], s, item[3], item[4])
        if time < TITLE_SECONDS and self.title:
            head, _, tail = self.title.partition(":")
            title_card(painter, w, h, head.strip(), tail.strip(),
                       smooth(time / 0.6) * (1.0 - smooth((time - TITLE_SECONDS + 0.8) / 0.8)))  # fmt: skip
        self.scale_note(painter)
        caption(painter, w, h, text, alpha)
        veil = min(smooth(time / FADE), smooth((self.length - time) / FADE))
        if veil < 1.0:
            painter.fillRect(QRectF(0, 0, w, h), QColor(0, 0, 0, round(255 * (1.0 - veil))))
        painter.end()
        return image


def _plain_lab(shot):
    """Whether a shot runs the lab's clock on its own (no split, no change of frame): the first such is labelled."""
    view = shot.get("view")
    if shot["clock"][1] - shot["clock"][0] < 1e-12:
        return False
    return view is None or (not view["split"] and view["frame"]["to"] is None and view["frame"]["from"]["kind"] == "lab")


def _range(a, b, step):
    x = a
    while x <= b:
        yield x
        x += step


def _number(value, unit):
    """A quoted reading for the screen: a proven range as value ± radius, an estimate to three figures; lengths in
    µm."""
    if hasattr(value, "radius"):
        if unit == "" and abs(value.value - 1.0) < 1e-3 and value.radius < 1e-3:
            return f"1 ± {sci(value.radius, 2)}"
        return sci(value.value, 5, unit)
    if unit == "m" and abs(value) < 1e-3:
        return f"{value * 1e6:.2f} µm"
    return sci(value, 3, unit)


def _platform():
    """The offscreen Qt platform has no OpenGL on macOS: the native one is chosen there before the application is
    made (the renderer draws into its own offscreen surface, and no window opens)."""
    import os
    import sys

    from PySide6.QtGui import QGuiApplication

    if sys.platform == "darwin" and os.environ.get("QT_QPA_PLATFORM") == "offscreen" and not QGuiApplication.instance():
        os.environ["QT_QPA_PLATFORM"] = "cocoa"


def _film_of(scene, film, log):
    """The space film of a scene: wires and test charges here, a world of the action's rows in viz/film/bodies.py
    (decision S4)."""
    if not scene.moving_fields.wires:
        from viz.film import bodies

        return bodies.BodiesFilm(scene, film, log=log)
    return SpaceFilm(scene, film, log=log)


def record(make_scene, film, out, log=print):
    """Render a program's space film into `out`: film.mp4 and stills/. Returns a summary dict like the recorder's."""
    from pathlib import Path

    _platform()
    recorder.application()
    out = Path(out)
    (out / "stills").mkdir(parents=True, exist_ok=True)
    scene = make_scene()
    space = _film_of(scene, film, log)
    fps = film["fps"]
    count = round(space.length * fps)
    marks = {round(t * fps): t for t in film.get("stills", [])}
    pipe = recorder._pipe(out / "film.mp4", fps, (space.width, space.height))
    stills = []
    try:
        for k in range(count):
            image = space.frame(k / fps)
            pipe.stdin.write(recorder._bytes(image))
            if k in marks:
                path = out / "stills" / f"still_{marks[k]:06.2f}s.png"
                image.save(str(path), "PNG")
                stills.append((marks[k], str(path), scene.time.value))
            if k % 300 == 0:
                log(f"frame {k} of {count}, film time {k / fps:.2f} s")
    finally:
        pipe.stdin.close()
        error = pipe.stderr.read().decode(errors="replace")
        code = pipe.wait()
    if code != 0:
        raise RuntimeError(f"ffmpeg failed ({code}): {error}")
    log(f"film: {count} frames at {fps} fps, {count / fps:g} s")
    return {"frames": count, "steps": 0, "clock": scene.time.value, "stills": stills, "seconds": count / fps,
            "scene": scene, "checks": space.checks}  # fmt: skip


def still(make_scene, film, times, out, log=print):
    """Only the frames at `times` (film seconds), saved as PNGs in out/stills."""
    from pathlib import Path

    _platform()  # the offscreen platform has no OpenGL on macOS (as in record)
    recorder.application()
    out = Path(out)
    (out / "stills").mkdir(parents=True, exist_ok=True)
    space = _film_of(make_scene(), film, log)
    for t in times:
        space.frame(t).save(str(out / "stills" / f"still_{t:06.2f}s.png"), "PNG")
    return space
