### The question

A cannon rides on a flat car of a train running at 25 m/s. It fires two balls at once, each at 25 m/s along the track and 9.82 m/s up, measured on the train: one backwards, one forwards. To the gunner the two shots are mirror images. What does someone beside the track see?

### The calculator's answer

Over the ground the backward ball moves at (25, 0) + (−25, 9.82) = (0, 9.82) m/s, straight up; the forward ball at (25, 0) + (25, 9.82) = (50, 9.82) m/s. Both rise and fall with the same vertical motion and are back at muzzle height at t = 2 × 9.82 / 9.82 = 2 s: the backward ball where it was fired, x = 0, the forward ball 100 m along. The cannon is then at 50 m, halfway: to the gunner each ball landed 50 m away, one behind and one ahead.

### In the scene

The Cannon on the train moves at (25, 0) m/s. The Ball fired backwards and the Ball fired forwards leave the muzzle at the train's velocity plus their shots, each with (0, −9.82) m/s². Watches mark each ball's return to muzzle height; the run stops at 2.2 s. The step is 1 ms.

### Look

At t = 0 s, both balls leave the muzzle. The backward ball's 25 m/s cancels the train's, and from the track it rises straight up at 9.82 m/s.

At t = 2.001 s, both balls are back at muzzle height together: the backward ball at x = 0, where it was fired, the forward ball at 100 m, the cannon at 50 m between them.

At t = 2.2 s, the run stops with both balls 2.15 m below muzzle height, at x = 0 and 110 m.

### What it shows

Velocities add, for either sign: a ball fired backward at the train's own speed stands still along the track for the watcher beside it, and falls straight back down. The vertical motion is the same for both balls, since the shots differ only along the track.

### Try

Fire the backward ball at 10 m/s relative to the train: over the ground it moves at (15, 9.82) m/s, still returns at 2 s, and lands 30 m along, ahead of where it was fired.

### Where the model stops

No air (A0.14), and the cannon feels no recoil: momentum is Tier 3's.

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
