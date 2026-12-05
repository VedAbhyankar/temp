# Films finish (2026-12-02)

The films of the language (`tools/world.py render FILE.scene`) were drawn on a dark ground, with tick labels printed
over one another on a motion of one axis, names printed over one another, a view that took the whole frame whatever
the shape of the motion, and a picture that showed the scene at the scene's own step, which falls between frames. This stop
redraws the plane layout and the recorder. The stills before and after are in `docs/project/plans/films_finish/`
(`before_*.png`, `after_*.png`).

## What a film is now

- Ground: the plane layout and the cards use `theme.PAPER`, a palette of ink, dim, grid, rule
  and six series colours. The layouts of the physical subjects (heat engine, gas, light, slinky) keep the dark ground
  and the bloom they were drawn for; `theme.LIGHT_LAYOUTS` names the layouts on white.
- View: the box is the bounds of every path, at one scale on both axes, so a
  drop is a tall box and a throw a wide one. The view, the readings and the timeline are centred as one group. A
  motion with no sideways extent has no horizontal axis; the box is not a sliver. The ticks are 1, 2 or 5 times a power
  of ten, at most seven to an axis, with true minus signs.
- Motion: the scene steps at its own `step`; a frame is drawn at its own clock between two recorded
  samples of the trace, by the cubic through their places and velocities (`plane.sample`). For BALL_DROP at 120 frames
  over the fall, the second difference of the height between frames is constant, -0.002780 m to -0.002779 m (g times
  the square of the frame time, 0.00277 m); showing the first step at or after each clock, as the recorder did, gave
  second differences from -0.0217 m to +0.0170 m, about eight times the true size, which is the stutter. The
  interpolation places the picture between states the scene recorded; no physics is computed in `viz/`.
- Frame rate: a film with no `fps` runs at 60 frames a second (`render.FPS`); a program that states `fps` keeps it.
- Bodies: a shaded disc with a paper rim; a solid trail made so far, the rest of the path ahead as
  a dotted line; an arrow for the velocity, all arrows on one scale (the greatest speed of the run); a ring where a
  watch noticed a body (the landing, the apex, a meeting), with a tick for it on the timeline. Names stand beside their
  bodies, placed by least overlap with the other names, the discs, the arrow tips, the rings and the trails, and keep
  their place between frames until it is crowded.
- Type: Avenir Next for titles, captions and labels; Menlo for numbers. The readings beside the view are the
  simulation's, rounded to the digits the view's span can show (about four significant digits of the span), and a
  line in the film names the rounding. A reading that rounds to zero carries no sign.
- Captions: they stand low in the frame at the group's left edge with an accent rule, and fade in over 0.35 s.
- Cards: a film whose dict names a `title` opens with a title card (the scene's title and description, 2 s) and
  closes with an end card (what stopped the run and a table of each body's last place and speed, 3 s). The first shot
  fades in from the paper and the last fades out to it. The times of `caption` and `still` count the shots' own time.
- Encoder: libx264, CRF 14 at the `slow` preset, `-tune animation`, High profile, 4:2:0, with the BT.709 matrix
  applied in the scale filter and tagged in the stream (color space, primaries, transfer, range), `+faststart`. The
  default film has stills at 0.6 s, the middle, and 0.6 s before the end, clear of the fades.

## Where

`viz/film/plane.py` (the layout, `sample`, `fit_scene`), `viz/film/cards.py`, `viz/film/recorder.py`,
`viz/film/theme.py` (the palettes), `tools/scene_tools/render.py` (the title, the description, the frame rate, the fit
from the run that found the stop, one run fewer than before). Documentation: `docs/language/tutorial/08_films.md` and
the `--fps` line of `docs/language/reference/tools.md`.

## Films rendered

In `~/Desktop/renderings/language_films/`, each a folder with `film.mp4`, `stills/`, the program, `run.log` and
`README.md`, 1920 by 1080 at 60 frames a second:

| Folder | Program | Film |
|---|---|---|
| `ball_drop` | `worlds/tier0/BALL_DROP.scene` | 13 s: a ball let go from 20 m, 8 s of film over 2.019 s of fall |
| `launch_45` | `worlds/tier1/LAUNCH_45.scene` | 15 s: one projectile, apex ring, 10 s over 2.882 s of flight |
| `complementary_angles` | `worlds/tier1/COMPLEMENTARY_ANGLES.scene` | 17 s: five bodies, five landings |
| `monkey_and_hunter` | `worlds/tier1/MONKEY_AND_HUNTER.scene` | 13 s: two bodies that meet |

The `before/` folder holds the first films from the earlier code.

## Open points

- `tests/test_language_film.py::test_a_program_renders_a_film_and_its_stills` expects 6 frames of a 1 s film at 6 fps
  and now finds 6 plus the cards (12 and 18 frames); the test file is not in this lane's list, so the expectation is
  left for its owner (`recorder.TITLE_SECONDS`, `recorder.END_SECONDS`).
- The scene's bodies pass through y = 0 and keep falling after they land (COMPLEMENTARY_ANGLES): the film shows that,
  and the view reaches -60 m. The rings mark the landings.
- `tools/film.py` (film scripts of presets) still writes its README line about the glow and the bloom; its films have no
  title, so they have no cards, and a script that uses the plane layout is drawn on white now.
- The sandbox's drawing helpers (shaded disc, arrow, label placement) have film-side copies in `viz/film/plane.py`;
  the sandbox-look lane may fold the two together.
- A follow camera (a view that moves with a body) is not built: the view holds the whole motion.
