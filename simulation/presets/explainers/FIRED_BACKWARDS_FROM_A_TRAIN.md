### The question

A cannon rides on a flat car of a train running at 25 m/s. It fires two balls at the same moment, each at 25 m/s along the track and 9.82 m/s up, measured on the train: one backwards, one forwards. To the gunner the two shots are mirror images. What does someone standing beside the track see?

### The calculator's answer

Velocities add. Over the ground the backward ball moves at the train's velocity plus its shot, (25, 0) + (−25, 9.82) = (0, 9.82) m/s: straight up. The forward ball moves at (25, 0) + (25, 9.82) = (50, 9.82) m/s. Both are given the Earth's pull at the ground, (0, −9.82) m/s², so both come back to the height they left at t = 2 × 9.82/9.82 = 2 s: the backward ball where it started, x = 0 m, having risen 4.91 m and fallen straight back; the forward ball 100 m along. The cannon is then at 50 m, halfway between them: seen from the train, each ball landed 50 m from the gun, one behind and one ahead.

### In the scene

A flat scene stepped every millisecond, three bodies without a mass, all at the muzzle, (0, 0) m, at the start. The Cannon on the train moves at (25, 0) m/s with no acceleration. The Ball fired backwards moves at the train's velocity plus (−25, 9.82) m/s, the Ball fired forwards at the train's velocity plus (25, 9.82) m/s, each given (0, −9.82) m/s². A watch asks when each ball is back at y = 0; the scene stops at 2.2 s.

### Look

At t = 0 s, the cannon on the train moves at (25, 0) m/s, and both balls leave the muzzle at the origin. The ball fired backwards has the velocity (0, 9.82) m/s, because the 25 m/s backwards along the train cancels the train's 25 m/s. The ball fired forwards has (50, 9.82) m/s. Look at the first velocity: its horizontal part is zero, so for a person on the platform the backwards ball rises straight up and falls straight down. The run gives both balls' vertical speeds as 9.82 ± 1.8e-15 m/s, and the calculator agrees.

At t = 2.001 s, the backwards ball reaches y = 0 m. The window of this event, 2.001 ± 0.0021 s, holds the calculator's landing at 2.0 s, so the event is validated. The ball is at (0, |y| ≤ 0.0099) m, back at the place it left the cannon, and its velocity is (0, −9.82982 ± 9e-13) m/s. The forwards ball lands in the same window, validated, and it is at (100.05 ± 1.5e-11, |y| ≤ 0.0099) m. The cannon has moved on to (50.025 ± 7.5e-12, 0) m in the same time. The two balls land at the same instant, one at its muzzle's place and one 100 m beyond it.

At t = 2.2 s, the run ends by the preset's own stop. The cannon is at (55 ± 8.9e-12, 0) m. The backwards ball is at (0, −2.1496 ± 0.011) m, and the calculator's (0, −2.1604) m lies inside that range. The forwards ball is at (110 ± 1.8e-11, −2.1496 ± 0.011) m. Both have passed the ground, since the run has no floor, and both have the same height. Each is at its own x: 0 m and 110 m.

### What it shows

Velocities add. The ball's velocity on the platform is the train's 25 m/s plus the 25 m/s the cannon gives it, or minus it, and the vertical motion is the same for both balls because the cannon fires only along the track. A ball fired against the train's motion stands still along x for the platform, so the rule that the ball's velocity sums with the train's holds for both signs.

The 2D/3D switch: this preset is in two axes, x along the track and y up. Switching to 3D keeps every body in the plane z = 0 and places a new body there.

The step of 0.001 s makes the landing 0.001 s late in the run, which is why the events are noticed at 2.001 s, and the window of 0.0021 s holds the calculator's 2.0 s. At 2.2 s the vertical error of the Euler step is 0.011 m at most.

### Try

Fire the backwards ball at 10 m/s relative to the train, not 25 m/s. Its velocity on the platform is then (15, 9.82) m/s, so it still rises and falls in the same time, 2.001 s, but it lands ahead of its muzzle and no longer at the muzzle's place. The run of this change gives the backwards ball at (33 ± 5.3e-12, −2.1496 ± 0.011) m at 2.2 s, moving at (15, −11.784) m/s, and both events validated at 2.001 ± 0.0021 s.

### Build it yourself

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.001", SECOND))
train = Vector2(decimal("25", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND)
backwards = Vector2(decimal("-25", METRE_PER_SECOND), decimal("9.82", METRE_PER_SECOND))
forwards = Vector2(decimal("25", METRE_PER_SECOND), decimal("9.82", METRE_PER_SECOND))
fall = Vector2(0.0 * METRE_PER_SECOND_SQUARED, decimal("-9.82", METRE_PER_SECOND_SQUARED))
none = Vector2(0.0 * METRE_PER_SECOND_SQUARED, 0.0 * METRE_PER_SECOND_SQUARED)
muzzle = Vector2(0.0 * METRE, 0.0 * METRE)
scene.add_object("Cannon on the train", x=muzzle, v=train, a=none)
back = scene.add_object("Ball fired backwards", x=muzzle, v=train + backwards, a=fall)
ahead = scene.add_object("Ball fired forwards", x=muzzle, v=train + forwards, a=fall)
scene.watch_position(back.id, 0.0 * METRE, axis=1)
scene.watch_position(ahead.id, 0.0 * METRE, axis=1)
scene.stop_at_time(decimal("2.2", SECOND))
```

### Sources

Galileo Galilei, *Dialogue Concerning the Two Chief World Systems* (1632), Second Day (the stone let fall from a moving ship's mast); MIT 8.01 Fall 1999 (Lewin), Lec. 4 (projectiles; relative motion).
