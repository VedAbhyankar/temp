# The sandbox's look: from plain widgets to a simulation instrument

The owner opened the sandbox on 2026-12-02 and judged the sandbox, its presets and its films close to a school project.
This sheet records what in the screenshots reads as amateur, the visual system that replaces it, and the sprints that
build it. The screenshots of each sprint are in `sandbox_look/`, before and after, of the same five presets: BALL_DROP,
LAUNCH_45, MOON_CENTRIPETAL (Tier 1's orbit), MIRROR_HELIX (a solid scene of Tier 1) and KICKS_IN_SPACE (Tier 3 in
three axes).

## What reads as amateur now

Taken from `sandbox_look/before_*.png`, after the morning's declutter (`sandbox_redesign/after_*.png`).

- The chrome is Qt's default controls under a thin sheet: the speed box is a stock combo box with a bevelled arrow,
  the step field a stock line edit, the scroll bar of the Guide a stock grey trough with arrow buttons, the tabs plain
  text with a blue underline. Every control has its own height (the Play button 26 px, the combo 24 px, the step field
  22 px), so the run bar's row does not line up.
- One type size does everything. The title, the tier line, the tick numbers, the labels on the view and the run
  bar's clock differ only in weight. Nothing tells the eye where to look first.
- The plane reads as a spreadsheet. Every grid line has the same weight, with no minor lines between them; the axis
  bands are filled with the same white as the view and cut off what lies under them: in BALL_DROP the weight arrow and
  its name "weight" vanish under the bottom band.
- The ground is a beige wash with a 1.4 px line and a sentence written on it. It does not read as ground.
- A body is a flat disc in a cloud of its own colour (the halo), the look of a glow effect. It sits on the plane with
  no sense of a solid object. Its name floats beside it in plain text.
- The arrows are thin lines with small heads, drawn straight over the trail and the grid; the velocity arrow of
  LAUNCH_45 is lost against its own dashed path. The legend is a box with a hairline and no hierarchy.
- In three axes the ground is a flat beige sheet ruled with equal lines out to its edge; nothing ties a body to the
  ground, so a body's height cannot be read; there is no shadow, no fall-off with distance and no shading on the
  bodies. MIRROR_HELIX shows only its axes and "No bodies": the prescribed paths of a solid scene are drawn on the plane
  only.
- The side views of the solid view are three grey boxes with a title in the corner, the same weight as the main view.

## The target

A desktop instrument: calm chrome that recedes, a view that carries the physics, one accent colour, and depth where
the scene has depth. Dark ink on white paper stays the rule; colour is spent on the physics (bodies, arrows, fields)
and on the one accent that marks what is chosen.

### Palette

The tokens live in `viz/theme.py`; every drawing and the style sheet read them there.

| Token | Value | Use |
|---|---|---|
| paper | #ffffff | the view's ground, panels |
| canvas | #f6f7f9 | the chrome: top bar, run bar, side panel's ground |
| raised | #ffffff | cards and controls on the chrome |
| ink | #15181d | text, the axes |
| ink_2 | #4b5360 | secondary text: tier line, captions, tick numbers |
| ink_3 | #8a929e | tertiary: units, minor ticks, hints |
| line | #e3e6eb | hairlines between parts, card borders |
| line_strong | #cdd2d9 | control borders |
| grid_minor | #f0f2f5 | minor grid lines |
| grid_major | #e1e5ea | major grid lines |
| axis | #9aa3ae | the lines x = 0 and y = 0 |
| accent | #2458e6 | the chosen tab, the checked switch, the Play button, the selection ring |
| accent_soft | #eaf0fe | a checked button's ground |
| accent_ink | #1a3fa8 | text on accent_soft |
| ground_line | #5a4a36 | the ground's edge |
| ground_fill | #b39a78 at 0.20 to 0.04 | the soil below it, fading with depth |
| shadow | #0f172a at 0.08 to 0.18 | card shadows, a body's contact shadow |

The arrows keep their four validated hues (`viz/vector_arrows.py`), which are told apart under protanopia and
deuteranopia and carry a pen style each.

### Type

The system's interface face (SF Pro on macOS), one scale of five steps: 11 px for units and ticks, 12 px for body text
and labels on the view, 13 px for controls, 15 px semibold for a section's title, 17 px semibold for the scene's
title. Numbers on the view and the clock use tabular figures where the face has them. Labels on the view are 11 px in
ink on a white chip with a hairline border.

### Lines

Hairline 1 px for grid and borders; 1.25 px for the axes; 2.5 px for a trail; 2.4 px for an arrow's shaft with a
head 3.6 times the shaft's width; every arrow and trail laid over a white casing 2 px wider at 85 percent opacity, so
it reads over the grid, the ground and other paths.

### Depth

- Cards (the arrow legend, the readout, the scale bar's chip) carry a soft shadow of two offset layers.
- A body is a lit sphere: a radial gradient from a highlight at the upper left through its colour to a darker rim,
  a 1 px rim, and a contact shadow beneath it, offset down and right. The halo goes.
- In three axes: a ground plane whose grid fades with distance from the scene's centre; each body's shadow on the
  ground and a thin drop line from the body to it, so its height reads; paths and bodies farther from the viewer drawn
  lighter (aerial perspective); the background a faint vertical gradient from white to #f1f4f8 at the horizon.

### Ground

On the plane the ground is the edge of a solid: a 1.75 px line in ground_line, short diagonal hatch strokes below it
(the engineering drawing's mark of a fixed support), and soil below fading from 0.20 to 0.04 opacity. Its sentence
moves into a small label at the left end of the line.

### The 3D view on the GPU

The Qt Quick 3D view (`viz/gpu3d`) takes the solid view's place in finish: physically based materials (a body is a
dielectric sphere of roughness 0.35 in its colour), a warm key light that casts soft shadows on the ground, a cool
fill light and a rim light from behind, screen-space ambient occlusion, 4x multisampling, a ground disc in a pale
warm grey with a grid that fades out with distance, and the same pale sky gradient as the solid view.

### Motion

The play loop is another lane's. The look adds no animation of its own beyond what the run draws: trails fade with
age, a hovered control eases its ground in 120 ms where Qt allows it, and the selection ring is steady.

## Sprints

1. The theme module and the chrome: `viz/theme.py`, the style sheet applied to the window, the top bar's hierarchy,
   one control height (28 px), tabs, combo boxes, scroll bars, folding sections.
2. The plane: grid hierarchy, the frame's bands, the ground, the bodies as lit spheres, labels as chips, cased
   arrows and trails, the legend card.
3. The solid view: sky, fading ground grid, shadows and drop lines, aerial perspective, shaded bodies, the side views
   as quiet insets, and the prescribed paths of a solid scene drawn in three axes.
4. The GPU 3D view: materials, lights, shadows, ambient occlusion, sky.

## Built (2026-12-03)

The four sprints are on the branch `viz/sandbox-look`. The screenshots of the same presets before and after are in
`sandbox_look/`: `before_*.png` and `after1_*.png` for the window (BALL_DROP, LAUNCH_45, MOON_CENTRIPETAL, MIRROR_HELIX,
KICKS_IN_SPACE), and `before_gpu3d_KICKS_IN_SPACE.png`, `after_gpu3d_KICKS_IN_SPACE.png` and
`after_gpu3d_LAUNCH_45.png` for the GPU view, taken on screen (Qt Quick 3D draws nothing offscreen).

- The chrome: `viz/theme.py` and its style sheet on the window; the switch between a line, a plane and space and the
  solid view's buttons as segmented controls.
- The plane: the grid with minor lines, fading edge bands, the hatched ground over fading soil, lit spheres, chips,
  cased arrows and trails, the legend card.
- The solid view: sky, a ground and grid fading from the centre, shadows and drop lines, aerial perspective, side views
  as cards. A solid scene's prescribed paths are drawn in space: MIRROR_HELIX shows its two helices.
- The GPU view: the horizon colour as the clear colour with the ground disc fading into it, a key light casting soft
  shadows with a fill and a rim light, ambient occlusion and depth fog, glossy spheres, drop lines, axes through the
  scene's origin, paths fading with age, and each body's name on a chip that follows it as the camera turns.

Open: the GPU view's lines are one pixel wide on Metal, so its paths are thin; arrows, picking and the prescribed paths'
bodies are not drawn there yet. The arrows' weight label in BALL_DROP falls under the bottom band where the fit leaves
the arrow's tip, which is the fit's to settle.

## The sandbox redesign: a calm window

Written 2026-12-02 at the owner's word that the sandbox is cluttered and its 2D and 3D views are "meh". The
finish the project aims for is Universe Sandbox's and Kerbal's (`roadmap.md`, the landscape), dark text on white
(`CLAUDE.md`). This page sets out the window before, the window after, and the rules of the layout. Another lane
(`viz/sandbox-play-fit`) owns play, the view's fit and the hitches; nothing here touches them.

### Before

The window opened with, all at once: the menu bar; the top bar (Presets, New, the title, Line / 2D / 3D, Show, Fit);
the vector bar (r, Δr, from t =, v, a, Forces, components, x-t y-t, e h); the view with a long caption, a column of
selected-body values and the arrow legend over it; the run bar (reset, play, step, run to stop, the clock, speed,
step, stop, the stop's time); the drawer's tab bar (Graphs, Readings, Events, Evidence, Compare); the status bar;
and a side panel of five tabs (Guide, Body, Environment, Assumptions, Universe). Seven bars and rows stood round the
view before a body moved. In the view, a body was a disc with a heavy ink rim and a black core, a trail was one
line of one weight, the numbers of the grid stood along the bottom without ticks or a unit, and a name was moved
down only when it hit another.

Screenshots: `sandbox_redesign/before_BALL_DROP.png`, `before_LAUNCH_45.png`, `before_KICKS_IN_SPACE.png`.

### After

![LAUNCH_45 after](sandbox_redesign/after_LAUNCH_45.png)

The window opens on four things: the view, large; the slim run bar (reset, play and pause, step, the time, the
speed, the step dt, fit); the guide, the preset's explanation, in the one side panel. Everything else is one click
away in the Panels menu of the top bar, or on a button of the run bar.

Screenshots: `sandbox_redesign/after_BALL_DROP.png`, `after_LAUNCH_45.png`, `after_KICKS_IN_SPACE.png`, and
`after_LAUNCH_45_panels.png` with some panels opened.

#### What moved where

| It was | It is now |
|---|---|
| Body, Environment, Assumptions, Universe tabs, always shown | Panels > Body, Environment, Assumptions, Universe; a tab appears beside the Guide when opened, and its x closes it |
| The drawer's tab bar (Graphs, Readings, Events, Evidence, Compare), always shown | Panels > the same five; with none open the drawer is not drawn and the view has the whole height; G opens the graphs |
| The vector bar, shown over every plane and space | Panels > Vectors (the Show menu's toggles and each preset's own arrows are unchanged) |
| Run to stop, the stop's drop-down and its time, on the run bar | One button, "Stop", at the end of the run bar; also Panels > Stop controls (Ctrl+R still runs to the stop) |
| Fit in the top bar | Fit on the run bar (F still fits) |
| the GPU 3D view, deep in View | View > the 3D view, first in its group when PySide6 has Qt Quick 3D |

Nothing is removed. What the user opened is written to the user's settings (`panels/open`) and read back at the
next start; a headless run (a test, a screenshot) neither reads nor writes it.

#### The 2D view

- Bodies are clean discs: a thin rim of a darker shade of their colour, a small highlight, and a soft halo of the
  colour fading to nothing. The selected body wears one ring of ink. A mass is in the name ("Ball · 1 kg"), no longer
  a dark core. The solid view draws its discs the same way.
- A trail fades with age: 24 pieces, the newest at full opacity, the oldest at a tenth.
- The frame has ticks (minor at a fifth of the step, major at the step) and numbers in SI units on the bottom and
  left edges, in the SI prefix the step calls for, named once in the axis's title ("x (km)", "y (m)"), and a scale
  bar of one step with its length written beside it.
- A name is placed at the first of eight places round its disc that is inside the view and clear of every disc,
  name and arrow label already drawn, on a faint patch of paper.
- Velocity and force arrows draw when their toggle is on (the vector bar, the Show menu, a preset), and the key
  appears only when an arrow does. Every toggle works as before.
- Light grid lines (about 6 percent ink) on white, the axes at x = 0 and y = 0 a little darker, dark text, the
  application's one font.

#### The rules of the layout

1. The window opens with the view, the run bar, the time and the step, and the guide. Nothing else is open.
2. Every panel is one click away in the Panels menu; none is removed, none is more than one click from the top bar.
3. A panel opened stays opened across a session and the next; a panel raised by code (a click on a body, a law flag)
   is opened first.
4. Over the view only what the person switched on: no caption, no values, no arrows, no vector bar until asked.
5. Controls that act on the clock are on the run bar; controls that choose what is drawn are in Show; panels are in
   Panels. A control is in one of the three.
6. The view gets all the room the open panels leave; the drawer, with no page open, takes none.
7. Dark ink on white; one font; one accent colour for what is chosen.

#### Left for the owner

The defaults for velocity and force arrows stay as the presets teach them (on). A fresh empty scene could start
with both off; that changes what many tests and lessons read, so it is a decision for a later stop.
