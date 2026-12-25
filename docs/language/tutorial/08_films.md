# 8. Films

A program says what the world is and what to ask of it. It can also say how a run is shown: a film of the run, with
its shots, its captions and its stills. The statements that say it are presentation. They change no Scene call, so the
run is the same with them and without them, and they need no tier. This chapter writes a film in four statements,
renders it, and reads the refusals the checker gives.

## A film in four statements

The program below is chapter 3's launch with a film. The first lines are the launch; the last five are the film.

<!-- include: 08_film_of_a_launch.scene -->
```scene
scene "A launch, filmed"

tier 1

axes 2
step 0.001 s

body Ball
  place (0.0, 0.0) m
  velocity polar(20 m/s, 45 deg)
  acceleration (0.0 m/s^2, -surface_pull(earth))

watch landing: Ball.y reaches 0.0 m

stop when landing

film fps 30 size 1280 x 720
shot layout plane from 0 s to 2.9 s seconds 6
caption at 0 s "A ball leaves the ground at 20 m/s, 45 degrees above the horizontal."
caption at 3 s "It falls under the Earth's pull and lands 40.7 m away."
still at 3 s
```

`film` sets the frame rate and the size of the frame in pixels. Both are optional. A film that states neither has 60 frames a second and 1920 by 1080 pixels. A `shot` runs the scene's clock from its `from` to its `to`, both times of the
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

<!-- run: stage check 08_film_of_a_launch.scene -->
```console
$ python tools/world.py stage check tests/language/tutorial/08_film_of_a_launch.scene
tests/language/tutorial/08_film_of_a_launch.scene: 0 errors.
```

<!-- run: build --no-write 08_film_of_a_launch.scene -->
```console
$ python tools/world.py build --no-write tests/language/tutorial/08_film_of_a_launch.scene
file   tests/language/tutorial/08_film_of_a_launch.scene
built  checked, not written
```

## Rendering it

`render` checks the program, runs it, and writes the film into a directory.

```console
python tools/world.py render tests/language/tutorial/08_film_of_a_launch.scene --out ~/Desktop/renderings/launch
```

The directory holds `film.mp4`, a `stills/` folder with a picture at each still, `run.log`, a copy of the program, and
a `README.md`. The README records the commit, the command and the readings at the end of the run. It also gives the assumptions that the scene can bend, with the rule of each, and what the pictures show. Each number in the film and in the README is a reading of the simulation. The view rounds it to the digits that its span can show. The shading of a body and the colour of a path are pictures only.

A program with no `shot` is shown by one `plane` shot over the whole run, in 10 seconds of film. The statement
`film fps 24` alone, or no film statement at all, is enough to render a run. The renderer draws the plane on white and frames the whole motion. It puts each frame at its own time between the recorded steps of the scene. Thus the motion is smooth for each `step`. A film with no `fps` runs at 60 frames a second. The film opens with a title card: the title and the description of the scene. It closes with an end card: what stopped the run, and the last place and speed of each body. The shot fades in from the card and out to it. The times of `caption` and `still` count only the time of the shots. The cards add no time.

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
scene "A shot run backwards"

tier 1

axes 2
step 0.001 s

body Ball
  place (0.0, 0.0) m
  velocity polar(20 m/s, 45 deg)
  acceleration (0.0 m/s^2, -surface_pull(earth))

watch landing: Ball.y reaches 0.0 m

stop when landing

shot layout plane from 2.9 s to 0 s seconds 6
```

<!-- run: stage check 08_error_shot_backwards.scene -->
```console
$ python tools/world.py stage check tests/language/tutorial/08_error_shot_backwards.scene
tests/language/tutorial/08_error_shot_backwards.scene:17:24-28: error E428: the shot runs the clock from 2.9 s to 0 s, and 2.9 s is not before 0 s (rule 6.7.1).
  help: write the shot's from before its to
tests/language/tutorial/08_error_shot_backwards.scene: 1 errors.
```

The scene runs forward only, so a shot cannot run the clock backwards, and a second shot cannot start before the first
has ended (E429). A caption or a still must lie inside the film, from 0 s to the sum of the shots' seconds.

<!-- include: 08_error_caption_outside.scene -->
```scene
scene "A caption after the film"

tier 1

axes 2
step 0.001 s

body Ball
  place (0.0, 0.0) m
  velocity polar(20 m/s, 45 deg)
  acceleration (0.0 m/s^2, -surface_pull(earth))

watch landing: Ball.y reaches 0.0 m

stop when landing

shot layout plane from 0 s to 2.9 s seconds 6
caption at 7 s "The ball has landed."
```

<!-- run: stage check 08_error_caption_outside.scene -->
```console
$ python tools/world.py stage check tests/language/tutorial/08_error_caption_outside.scene
tests/language/tutorial/08_error_caption_outside.scene:18:12-14: error E431: the caption at 7 s lies outside the film, which lasts 6 s (rule 6.7.1).
  help: put the caption from 0 s to 6 s of the film's time.
tests/language/tutorial/08_error_caption_outside.scene: 1 errors.
```

The compiler also refuses these: a layout that is not in the list (E413); a time that is not a time (E401); a frame rate or a number of seconds that is not more than zero (E430); a second `film` line (E611).

## Exercises

1. Write the launch of this chapter as two shots: the rise to 1.44 s and the fall after it, each 4 seconds of film. Give each shot a caption, and put a still at the start of the second.
2. Render the launch with no shot at all, at 24 frames a second, and a still at 5 s of the film.

### Answers

<!-- include: 08_exercise_1_answer.scene -->
```scene
scene "Exercise 1: the rise and the fall as two shots"

tier 1

axes 2
step 0.001 s

body Ball
  place (0.0, 0.0) m
  velocity polar(20 m/s, 45 deg)
  acceleration (0.0 m/s^2, -surface_pull(earth))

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
scene "Exercise 2: a launch with the default film at 24 frames a second"

tier 1

axes 2
step 0.001 s

body Ball
  place (0.0, 0.0) m
  velocity polar(20 m/s, 45 deg)
  acceleration (0.0 m/s^2, -surface_pull(earth))

watch landing: Ball.y reaches 0.0 m

stop when landing

film fps 24
still at 5 s
```

<!-- run: stage check 08_exercise_2_answer.scene -->
```console
$ python tools/world.py stage check tests/language/tutorial/08_exercise_2_answer.scene
tests/language/tutorial/08_exercise_2_answer.scene: 0 errors.
```

The second program has no shot, so the check reports the default shot: the whole run in 10 seconds of film.
