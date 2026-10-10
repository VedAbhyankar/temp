**The question.** A cannon rides on a flat car of a train running at 25 m/s. It fires two balls at the same moment, each at 25 m/s along the track and 9.82 m/s up, measured on the train: one backwards, one forwards. To the gunner the two shots are mirror images. What does someone standing beside the track see?

**The calculator's answer.** Velocities add. Over the ground the backward ball moves at the train's velocity plus its shot, (25, 0) + (−25, 9.82) = **(0, 9.82) m/s**: straight up. The forward ball moves at (25, 0) + (25, 9.82) = **(50, 9.82) m/s**. Both are given the Earth's pull at the ground, (0, −9.82) m/s², so both come back to the height they left at t = 2 × 9.82/9.82 = **2 s**: the backward ball where it started, **x = 0 m**, having risen 4.91 m and fallen straight back; the forward ball **100 m** along. The cannon is then at 50 m, halfway between them: seen from the train, each ball landed 50 m from the gun, one behind and one ahead.

**In the scene.** A flat scene stepped every millisecond, three bodies without a mass, all at the muzzle, (0, 0) m, at the start. The **Cannon on the train** moves at (25, 0) m/s with no acceleration. The **Ball fired backwards** moves at the train's velocity plus (−25, 9.82) m/s, the **Ball fired forwards** at the train's velocity plus (25, 9.82) m/s, each given (0, −9.82) m/s². A watch asks when each ball is back at y = 0; the scene stops at 2.2 s.

**Look.**

*t = 1.* Both balls are at their highest, 4.91491 ± 0.0049 m up (the calculator: 4.91 m). The backward ball is still at x = 0 m, directly above where it was fired, while the cannon has moved to 25 m; the forward ball is at 50 m. Relative motion, the backward ball seen from the cannon: position (−25, 4.91491 ± 0.0049) m, velocity (−25, 0) m/s.

*t = 2.001.* Both balls are noticed back at y = 0, window 1.999 to 2.003 s, holding the calculator's 2 s, both **validated**. Over the window the backward ball's x is exactly 0 m, its horizontal velocity exactly zero; the forward ball's x lies within 100.05 ± 0.1 m. Seen from the cannon at 2 s: (−50, 0.00982 ± 0.0098) m and (50, 0.00982 ± 0.0098) m, the mirror images the gunner expects, each moving at 25 m/s along the track away from the gun.

**What it shows.** Galilean addition of velocities, v_ground = v_train + v_shot, in both directions at once. One shot, and the platform sees a ball that only rises and falls, with no horizontal motion at all; the train sees a ball fired back at 25 m/s. Neither view is the true one. Each is the motion relative to a body, and the two differ by the train's velocity, every moment, at every place (A1.13). The vertical motion is the same in both, since the train's velocity has no vertical part.

**Try.** Fire the backward ball at 30 m/s instead, (−30, 9.82) m/s from the train: over the ground it now moves backwards at 5 m/s and lands 10 m behind the point of firing. Stop the train (give the cannon and both shots no train velocity): the shots land 50 m on either side of the cannon, as they did seen from the moving train.

**Build it yourself.**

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

**Sources.** Galileo Galilei, *Dialogue Concerning the Two Chief World Systems* (1632), Second Day (the stone let fall from a moving ship's mast); MIT 8.01 Fall 1999 (Lewin), Lec. 4 (projectiles; relative motion).
