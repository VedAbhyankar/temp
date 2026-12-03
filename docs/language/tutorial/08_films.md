# 8. Films

A program says what the world is and what to ask of it. It can also say how a run is shown: a film of the run, with
its shots, its captions and its stills. The statements that say it are presentation. They change no Scene call, so the
run is the same with them and without them, and they need no tier. This chapter writes a film in four statements,
renders it, and reads the refusals the checker gives.

## A film in four statements

The program below is chapter 3's launch with a film. The first lines are the launch; the last five are the film.

<!-- include: 08_film_of_a_launch.scene -->
```scene
language 1
scene "A launch, filmed"

tier 1

axes 2
step 0.001 s

body Ball
  x (0.0, 0.0) m
  v polar(20 m/s, 45 deg)
  a (0.0 m/s^2, -surface_pull(earth))

watch landing: Ball.y reaches 0.0 m

stop when landing

film fps 30 size 1280 x 720
shot layout plane from 0 s to 2.9 s seconds 6
caption at 0 s "A ball leaves the ground at 20 m/s, 45 degrees above the horizontal."
caption at 3 s "It falls under the Earth's pull and lands 40.7 m away."
still at 3 s
```

`film` sets the frame rate and the size of the frame in pixels, both optional: a film that states none is rendered at 60
frames a second and 1920 by 1080 pixels. A `shot` runs the scene's clock from its `from` to its `to`, both times of the
scene with their units, in as many seconds of film as `seconds` gives. This shot runs the clock from 0 s to 2.9 s in 6
seconds of film, so the film plays the flight at about half speed. A `caption` begins at a time of the film and stays
until the next one. A `still` saves a picture at a time of the film.

Two clocks are in play, and the statements keep them apart. The scene's clock is the `from` and `to` of a shot. The
film's own time is the `seconds` of a shot, the `at` of a caption and the `at` of a still. The film here lasts 6 s, so
the caption at 3 s and the still at 3 s fall in the middle of it.

The `layout` names how a shot is drawn. `plane` draws every body at its place on the scene's axes, to one scale on both,
with the trail it has made and its place and speed below. The other layouts are those of the films the project has made
of its own presets: `clock`, `heat_engine`, `gas_blast`, `light`, `reversed_gas`, `slinky` and `slinky_weight`. Each
draws a scene of its own kind, and the layout of a gas does not draw a ball.

The checker reads the statements back, as it reads every statement.

<!-- run: check 08_film_of_a_launch.scene -->
```console
$ python tools/world.py check tests/language/tutorial/08_film_of_a_launch.scene
tests/language/tutorial/08_film_of_a_launch.scene: language 1, 0 errors.
  tier 1, stated; the constructs need tier 1.
  axes 2; 5 calls: phase 2, 2; phase 3, 1; phase 5, 1; phase 6, 1.
  watches: landing.
  film: 1 shot, 2 captions, 1 still, 30 fps, 1280 x 720.
  defaults:
    integrator explicit_euler, the Scene's default (A5.7)
    metric euclidean, the Scene's default (A1.3)
    planet none, the Scene's default (A5.27)
```

<!-- run: explain 08_film_of_a_launch.scene -->
```console
$ python tools/world.py explain tests/language/tutorial/08_film_of_a_launch.scene
08_film_of_a_launch.scene, written in language 1.
  line 2   The scene is called "A launch, filmed".
  line 4   The scene stands on Tier 1.
  line 6   The scene's number of axes is 2.
  line 7   Each step advances the time by 0.001 s, exact.
  line 9   A body named Ball.
  line 10  Ball starts at (0.0, 0.0) m.
  line 11  Ball moves at polar(20 m/s, 45 deg).
  line 12  Ball accelerates at (0.0 m/s^2, -surface_pull(earth)).
  line 14  A watch named landing fires when Ball.y reaches 0.0 m.
  line 16  The run stops when landing fires.
  line 18  The film is made at 30 frames a second and 1280 by 720 pixels.
  line 19  A shot of the layout plane runs the clock from 0 s to 2.9 s in 6 seconds of film.
  line 20  The film says "A ball leaves the ground at 20 m/s, 45 degrees above the horizontal." from 0 s of its time.
  line 21  The film says "It falls under the Earth's pull and lands 40.7 m away." from 3 s of its time.
  line 22  The film saves a still at 3 s of its time.
Left to the language:
  integrator explicit_euler, the Scene's default (A5.7).
  metric euclidean, the Scene's default (A1.3).
  planet none, the Scene's default (A5.27).
The scene stands on Tier 1, as stated; each construct it holds needs Tier 1.
```

## Rendering it

`render` checks the program, runs it, and writes the film into a directory.

```console
python tools/world.py render tests/language/tutorial/08_film_of_a_launch.scene --out ~/Desktop/renderings/launch
```

The directory holds `film.mp4`, a `stills/` folder with a picture at each still, `run.log`, a copy of the program, and
a `README.md`. The README records the commit, the command, the readings at the end of the run, the assumptions the
scene may bend and the rule each follows, and what the pictures show. Every number in the film and in the README is the
simulation's reading, rounded for display to the digits the view's span can show; the shading of a body and the colour of a path are pictures.

A program with no `shot` is shown by one `plane` shot over the whole run, in 10 seconds of film. The statement
`film fps 24` alone, or no film statement at all, is enough to render a run. The plane is drawn on white, framed to the
whole of the motion; each frame is placed at its own time between the scene's recorded steps, so the motion is smooth
whatever the scene's `step` is, and a film with no `fps` runs at 60 frames a second. The film opens with a title card
(the scene's title and description) and closes with an end card (what stopped the run and each body's last place and
speed); the shot fades in from the card and out to it, and the times of `caption` and `still` count the shots' own time and leave the cards out.

A film that is already a Python script of `tools/film.py` is written the same way: its preset is the program, its
`SHOTS` are the statements. The launch of this chapter is `films/launch_45.py` and `worlds/films/LAUNCH_45.scene`, and
the two show the same run.

## Two shots

A film may hold as many shots as it likes. They run one after another, and the scene's clock runs forward through them:
a shot starts where the shot before it ended, or later. The rise and the fall of the launch make two shots of 4 seconds each, the second
starting at 1.44 s, where the first stopped; exercise 1 writes them.

## What the checker refuses

A shot's `from` is before its `to`. The program below runs the clock backwards.

<!-- include: 08_error_shot_backwards.scene -->
```scene
language 1
scene "A shot run backwards"

tier 1

axes 2
step 0.001 s

body Ball
  x (0.0, 0.0) m
  v polar(20 m/s, 45 deg)
  a (0.0 m/s^2, -surface_pull(earth))

watch landing: Ball.y reaches 0.0 m

stop when landing

shot layout plane from 2.9 s to 0 s seconds 6
```

<!-- run: check 08_error_shot_backwards.scene -->
```console
$ python tools/world.py check tests/language/tutorial/08_error_shot_backwards.scene
tests/language/tutorial/08_error_shot_backwards.scene:18:24-28: error E428: the shot runs the clock from 2.9 s to 0 s, and 2.9 s is not before 0 s.
  help: write the shot's from before its to
tests/language/tutorial/08_error_shot_backwards.scene: 1 errors.
```

The scene runs forward only, so a shot cannot run the clock backwards, and a second shot cannot start before the first
has ended (E429). A caption or a still must lie inside the film, from 0 s to the sum of the shots' seconds.

<!-- include: 08_error_caption_outside.scene -->
```scene
language 1
scene "A caption after the film"

tier 1

axes 2
step 0.001 s

body Ball
  x (0.0, 0.0) m
  v polar(20 m/s, 45 deg)
  a (0.0 m/s^2, -surface_pull(earth))

watch landing: Ball.y reaches 0.0 m

stop when landing

shot layout plane from 0 s to 2.9 s seconds 6
caption at 7 s "The ball has landed."
```

<!-- run: check 08_error_caption_outside.scene -->
```console
$ python tools/world.py check tests/language/tutorial/08_error_caption_outside.scene
tests/language/tutorial/08_error_caption_outside.scene:19:12-14: error E431: the caption at 7 s lies outside the film, which lasts 6 s.
  help: put the caption from 0 s to 6 s of the film's time.
tests/language/tutorial/08_error_caption_outside.scene: 1 errors.
```

The other refusals are a layout that is no layout of the list (E413), a time that is no time (E401), a frame rate or a
number of seconds that is not above zero (E430) and a second `film` line (E611).

## Exercises

1. Write the launch of this chapter as two shots, the rise to 1.44 s and the fall after it, each 4 seconds of film,
   with a caption for each and a still at the start of the second.
2. Render the launch with no shot at all, at 24 frames a second, and a still at 5 s of the film.

### Answers

<!-- include: 08_exercise_1_answer.scene -->
```scene
language 1
scene "Exercise 1: the rise and the fall as two shots"

tier 1

axes 2
step 0.001 s

body Ball
  x (0.0, 0.0) m
  v polar(20 m/s, 45 deg)
  a (0.0 m/s^2, -surface_pull(earth))

watch landing: Ball.y reaches 0.0 m

stop when landing

film fps 30 size 1280 x 720
shot layout plane from 0 s to 1.44 s seconds 4
shot layout plane from 1.44 s to 2.9 s seconds 4
caption at 0 s "The ball rises."
caption at 4 s "The ball falls."
still at 4 s
```

<!-- include: 08_exercise_2_answer.scene -->
```scene
language 1
scene "Exercise 2: a launch with the default film at 24 frames a second"

tier 1

axes 2
step 0.001 s

body Ball
  x (0.0, 0.0) m
  v polar(20 m/s, 45 deg)
  a (0.0 m/s^2, -surface_pull(earth))

watch landing: Ball.y reaches 0.0 m

stop when landing

film fps 24
still at 5 s
```

<!-- run: check 08_exercise_2_answer.scene -->
```console
$ python tools/world.py check tests/language/tutorial/08_exercise_2_answer.scene
tests/language/tutorial/08_exercise_2_answer.scene: language 1, 0 errors.
  tier 1, stated; the constructs need tier 1.
  axes 2; 5 calls: phase 2, 2; phase 3, 1; phase 5, 1; phase 6, 1.
  watches: landing.
  film: 0 shots, 0 captions, 1 still, 24 fps, 1920 x 1080, the default shot.
  defaults:
    integrator explicit_euler, the Scene's default (A5.7)
    metric euclidean, the Scene's default (A1.3)
    planet none, the Scene's default (A5.27)
```

The second program has no shot, so the check reports the default shot: the whole run in 10 seconds of film.
