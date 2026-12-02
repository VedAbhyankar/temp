# A GPU 3D view for the sandbox: the prototype and its measurement (owner note 156)

Owner note 156 asks for the finish of Universe Sandbox and Kerbal Space Program: perspective, lit spheres and many bodies
at the frame budget. The sandbox's solid view draws three axes orthographically with QPainter. A prototype sprint
(2026-12-02) built a view in Qt Quick 3D for one preset, measured its frame time against the solid view at 1, 10, 100
and 1 000 bodies, and took the decision below from the measurement.

## What was built

`viz/gpu3d/` holds the view, opened beside the solid view with `python3 -m viz --preset ADAMS_PLANET --gpu3d` or
View > "Open the GPU 3D view (prototype)".

- `view.py`, `Gpu3DView`: a `QQuickWidget` over `scene.qml`. `show_state` takes the arguments the solid view's
  `show_state` takes (the snapshot, the watch rows, the paths, the calculator's paths, the strobe, the selected id,
  the extents) and draws from them alone. It computes no physics and imports neither engine; `tests/test_architecture.py`
  passes.
- `scene.qml`: a `View3D` with a perspective camera (40 degrees), two directional lights, an orbit controller (left
  drag orbits, wheel zooms, Shift+drag pans), the three axes in the solid view's colours and a ground grid.
- `items.py`: `BodyInstances`, one sphere drawn once per body by GPU instancing (position, radius and colour per
  instance, one draw call for any N), and `LineGeometry`, an indexed set of line segments, for the paths and the axes.
- `window.py`: the window the sandbox feeds from `Refresh.refresh` (`viz/refresh.py`, `_show_gpu3d`) with the scene's own
  frame; a flat scene is drawn in the plane z = 0.
- `benchmark.py`: the measurement below, `python3 -m viz.gpu3d.benchmark`.

A body is a sphere in its colour at its place. Its drawn radius is its radius where it has one, at least 1.0 percent of the
scene's extent; a body without a radius is drawn at 1.8 percent. These sizes are a choice of the drawing. A
planet's true radius is a millionth of its orbit's, so every body here takes the least size. The scene is fitted once, to
200 scene units across its largest extent, and again when the set of bodies changes.

Screenshot: `docs/project/plans/gpu_3d_view/adams_planet_gpu3d.png`, ADAMS_PLANET (the Sun, Jupiter, Saturn, Uranus,
Neptune and two predicted planets from DE441's states of 1846 Nov 20) run to its stop of 730 days, seen from above and to one side,
with each body's path, the axes and the ground grid.

Not built: body names and arrows, picking and dragging a body, the field overlays, the side views, the frame drawn
from a chosen reference frame, and a path that fades. Each is an overlay on the same scene graph and does not
change the measurement. Lines are one pixel wide on Metal, which Qt Quick 3D does not widen.

## Environment

- The default Python of the repository (conda) holds PySide6 6.9.2, which ships no Qt Quick 3D. `--gpu3d` names the missing module in the
  status line and the rest of the sandbox runs. The prototype ran in a virtual environment with PySide6 6.11.3 from pip
  (PySide6-Addons carries Qt Quick 3D). The brief names 6.11; 6.8 or later has the module.
- Apple M1 Pro, macOS (Darwin 25.2), Metal through Qt's RHI, a 900 x 700 point view on a Retina display.
- Qt Quick 3D draws only on a screen. Under `QT_QPA_PLATFORM=offscreen` Qt Quick uses its software renderer, which has no
  RHI graphics API, and `View3D` shows nothing ("Qt Quick 3D is not functional in such an environment"). Every
  GPU number below was taken on screen. The test `tests/test_viz_gpu3d.py` builds the view offscreen and checks the
  spheres and segments it hands the scene graph (the picture is the screenshot); it is skipped where Qt Quick 3D is
  missing.

## Method

The stress scene is a real snapshot of ADAMS_PLANET (`simulation.readings.snapshot`), its second body copied N times,
each copy on its own inclined circle about the origin with its own colour and a path of 51 places (50 segments). The
data of each frame is built before the clock starts. For each N and each view, per frame:

- "feed": the call of `show_state`, in milliseconds. This is the Python the view runs to turn the snapshot into what it
  draws.
- "frame": `show_state` plus the time until the frame is drawn. The solid view's frame ends at the return of
  `repaint()`, which paints synchronously. The GPU view's frame ends at the Qt Quick window's `afterFrameEnd`, and the
  next frame is fed at once. The window is presented at the display's rate, so a GPU frame near 16.7 ms is the display's
  refresh.
- "render" (GPU view only): the time from Qt Quick's synchronisation to the end of the frame, free of the display's rate.

The solid view is measured as the sandbox shows it (its three side views on) and alone (side views off, the main view
only, the fair comparison to the GPU view). Each entry is the median of 20 frames after 5 of warm-up, except where the table says otherwise (the solid view took seconds a
frame at 200 bodies and more, so those entries are the median of 2 frames after 1, the GPU view's 1 000 the median of 5 after 2,
and the solid view's 1 000 one frame). The numbers are timings of one machine and one run each; `--only solid-alone`, `--only gpu`
and `--counts` rerun any entry.

## Frame time

| Bodies | Solid view as shown: feed / frame | Solid view alone: feed / frame | GPU view: feed | GPU view: frame | GPU view: render |
|---|---|---|---|---|---|
| 1 | 0.06 / 7.5 | 0.06 / 5.4 | 0.11 | 16.6 | 0.89 |
| 10 | 0.15 / 20.0 | 0.17 / 12.4 | 0.33 | 16.4 | 0.93 |
| 100 | 1.03 / 258 | 1.10 / 203 | 2.42 | 14.7 | 1.85 |
| 200 | not measured | 1.86 / 600 | not measured | not measured | not measured |
| 400 | not measured | 3.80 / 3 854 | not measured | not measured | not measured |
| 1 000 | not measured | 7.0 / 54 876 (one frame) | 23.5 | 30.7 | 6.63 |

All in milliseconds. The GPU frame at 1 to 100 bodies is the display's refresh (about 60 Hz, 16.7 ms; a value a little under
is the compositor's pacing); the render column is the work Qt Quick does. The solid view as shown at 1 000 bodies was not run: its main view alone took
55 s for one frame.

## Reading the table

- The solid view's frame grows with N faster than N: 100 bodies take 203 ms, 200 take 600 ms, 400 take 3.9 s and 1 000 take
  55 s, about the 2.7th power of N between 200 and 400. Its Python feed is small (7 ms at 1 000); the time is in the
  painter pass of each body, its labels, the label placement among the names already drawn, and each body's 51-point path.
  At 10 bodies it already misses 60 Hz (12 to 20 ms), and at 100 it draws about 4 frames a second.
- The GPU view holds 60 Hz to 100 bodies (the frame is the display's refresh; Qt Quick's own work is 0.9 to 1.9 ms) and
  draws 1 000 bodies with 50-point paths in 30.7 ms, 33 frames a second, 1 800 times the solid view's frame at that N.
- At 1 000 bodies the GPU view's frame is bound by Python: 23.5 ms of the 30.7 ms is `show_state` laying the 51 000 path
  vertices into a table (`_draw_trails`), 4 ms is the spheres, and Qt Quick's render is 6.6 ms. The spheres are one
  instanced draw call. The first version of the path feed took 188 ms at 1 000 bodies; indexed vertices and slice
  assignment brought it to 37 ms in the profile. A feed that appends only the new places of each path, or builds the
  table in the numeric backend of Phase R (item 142), would bring it under the render time.
- The comparison is of the scene's drawing alone: the solid view also draws names, arrows, rings and the side views, which
  the GPU view does not. "Solid view alone" removes the side views only. The GPU view's advantage at 1 to 10 bodies is
  none to speak of (both are under a frame at 1 body); the solid view's cost there is its extras.

## Decision

Keep both for now; make the GPU view the sandbox's view of a scene of three axes when it has the solid view's overlays; the
solid view then stays for the planes' sake and as the fallback where Qt Quick 3D is missing.

- The measurement settles speed: the solid view cannot draw a scene of 100 bodies at an interactive rate and cannot draw 1 000
  at all, and the GPU view does both. Owner note 156's finish (many bodies at the frame budget) needs this view.
- The prototype is not yet a replacement: it has no names, no arrows (velocity, force, acceleration), no picking or dragging of
  a body, no field overlays, no side views and no frame drawn from a chosen reference frame, and the sandbox's Python
  (6.9.2 in the repository's conda) has no Qt Quick 3D. Replacing the solid view today would remove capabilities of Tiers 1 to
  13b that the lessons use.
- The path to replacement: (1) the one dependency, PySide6-Addons 6.8 or later, in the project's requirements; (2) names as a
  2D overlay over the view and arrows as line models, built from `Refresh` as the solid view's are; (3) picking by
  `View3D.pick` (a ray from the pointer), and dragging in the plane the camera faces as the solid view does; (4) the path
  feed made incremental; (5) then the solid view becomes the fallback and the default switches on three axes.
- The offscreen limit stays: Qt Quick 3D draws nothing under `QT_QPA_PLATFORM=offscreen`, so the sandbox's `--screenshot` of
  this view and any film of it need a screen (Qt's software RHI backend was not tried). The tests check what the view hands the
  scene graph.
