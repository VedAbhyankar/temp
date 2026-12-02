# The sandbox redesign: a calm window

Written 2026-12-02 at the owner's word that the sandbox is cluttered and its 2D and 3D views are "meh". The
finish the project aims for is Universe Sandbox's and Kerbal's (`roadmap.md`, the landscape), dark text on white
(`CLAUDE.md`). This page sets out the window before, the window after, and the rules of the layout. Another lane
(`viz/sandbox-play-fit`) owns play, the view's fit and the hitches; nothing here touches them.

## Before

The window opened with, all at once: the menu bar; the top bar (Presets, New, the title, Line / 2D / 3D, Show, Fit);
the vector bar (r, Δr, from t =, v, a, Forces, components, x-t y-t, e h); the view with a long caption, a column of
selected-body values and the arrow legend over it; the run bar (reset, play, step, run to stop, the clock, speed,
step, stop, the stop's time); the drawer's tab bar (Graphs, Readings, Events, Evidence, Compare); the status bar;
and a side panel of five tabs (Guide, Body, Environment, Assumptions, Universe). Seven bars and rows stood round the
view before a body moved. In the view, a body was a disc with a heavy ink rim and a black core, a trail was one
line of one weight, the numbers of the grid stood along the bottom without ticks or a unit, and a name was moved
down only when it hit another.

Screenshots: `sandbox_redesign/before_BALL_DROP.png`, `before_LAUNCH_45.png`, `before_KICKS_IN_SPACE.png`.

## After

![LAUNCH_45 after](sandbox_redesign/after_LAUNCH_45.png)

The window opens on four things: the view, large; the slim run bar (reset, play and pause, step, the time, the
speed, the step dt, fit); the guide, the preset's explanation, in the one side panel. Everything else is one click
away in the Panels menu of the top bar, or on a button of the run bar.

Screenshots: `sandbox_redesign/after_BALL_DROP.png`, `after_LAUNCH_45.png`, `after_KICKS_IN_SPACE.png`, and
`after_LAUNCH_45_panels.png` with some panels opened.

### What moved where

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

### The 2D view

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

### The rules of the layout

1. The window opens with the view, the run bar, the time and the step, and the guide. Nothing else is open.
2. Every panel is one click away in the Panels menu; none is removed, none is more than one click from the top bar.
3. A panel opened stays opened across a session and the next; a panel raised by code (a click on a body, a law flag)
   is opened first.
4. Over the view only what the person switched on: no caption, no values, no arrows, no vector bar until asked.
5. Controls that act on the clock are on the run bar; controls that choose what is drawn are in Show; panels are in
   Panels. A control is in one of the three.
6. The view gets all the room the open panels leave; the drawer, with no page open, takes none.
7. Dark ink on white; one font; one accent colour for what is chosen.

### Left for the owner

The defaults for velocity and force arrows stay as the presets teach them (on). A fresh empty scene could start
with both off; that changes what many tests and lessons read, so it is a decision for a later stop.
