### The question

A player strikes the cue ball high, at its centre, or low, and sends it straight at an object ball. The object ball goes off at almost the cue ball's speed each time. The cue ball then follows it forward, stops dead, or comes back toward the player. Where does the cue ball's later motion come from, when the blow between the two balls is the same in all three shots?

### The calculator's answer

Two equal balls meet head on along the line of their centres. Tier 7's contact pushes along that line, through both centres, so it changes the speeds and leaves both spins alone. With restitution e, a cue ball at u meets an object ball at rest and the two leave at

v_cue = u (1 − e) / 2,   v_object = u (1 + e) / 2.

At e = 0.95 and u = 1.5 m/s: v_cue = 0.0375 m/s and v_object = 1.4625 m/s. The cue ball keeps whatever spin it had.

On the cloth each ball then slides until its speed is ω R, keeping its angular momentum about a point of the cloth ([A cue ball slides, then rolls](preset:CUE_BALL_SLIDES_THEN_ROLLS)). With ω₀ the spin, positive for a forward roll, it rolls on at

v_roll = (5 v + 2 R ω₀) / 7.

- Follow. The cue ball arrives rolling, ω₀ R = u = 1.5 m/s. After the blow v_roll = (5 × 0.0375 + 2 × 1.5) / 7 = 0.455357 m/s, forward.
- Stun. The cue ball arrives sliding without spin. It keeps 5/7 of 0.0375 m/s, 0.0267857 m/s: it all but stops.
- Draw. The cue ball arrives sliding with backspin, ω₀ R = −1.5 m/s. It rolls back at (5 × 0.0375 − 2 × 1.5) / 7 = −0.401786 m/s.

The object ball leaves without spin each time and rolls on at (5/7) × 1.4625 = 1.04464 m/s. The friction μ m g changes each ball's speed at μ g = 1.96404 m/s² until it rolls, so the follow and the object ball take (1.4625 − 1.04464)/1.96404 = 0.2128 s to settle, and the draw (0.0375 + 0.401786)/1.96404 = 0.2237 s.

In the 2.85 mm the cue ball travels before the blow, about 1.9 ms, the cloth changes the sliding balls a little: the stun ball gains a forward spin of ω R = (5/2) μ g t ≈ 0.009 m/s, and the draw ball loses μ g t ≈ 0.004 m/s of speed and about 0.009 m/s of its backspin's ω R. The rolling ball meets no friction before the blow.

The step adds a shift of its own. The blow and the cloth's friction are solved in one step, and the blow's row restores the parting speed e u after the friction rows have pushed, so in that step a ball keeps the friction's turn and only part of its push. At 1 ms the follow cue ball leaves the blow at 0.038533 m/s, 0.001033 m/s above e's 0.0375, with 0.3480 rad/s less spin, and the object ball at 1.463532 m/s, 0.001032 m/s above 1.4625, with a backward turn of 0.1674 rad/s. A ball rolls on at v_roll = (5 v − 2 R ω)/7, its angular momentum about the cloth kept: 0.453254 m/s for the cue ball, 0.0021 m/s short of the formula, and 1.046747 m/s for the object ball, 0.0021 m/s beyond it. The shift is of first order in the step: the follow row alone at 0.2 ms steps rolls at 0.455077 ± 0.021 m/s and its object ball at 1.04492 ± 0.021 m/s, against the formula's 0.455357 and 1.04464.

### In the scene

Three tables seen from the side, one above another at heights 0.4 m (Follow), 0.2 m (Stun) and 0 (Draw), each a bed of cloth with a cue ball and an object ball of radius 0.028575 m and mass 0.17 kg (`shapes.Ball`, I = (2/5) m R²). The object balls rest at x = 0; the cue balls start at x = −0.06 m, 2.85 mm short of them, at 1.5 m/s, with ω = −52.4934 rad/s (rolling, clockwise), 0, and +52.4934 rad/s (backspin). Ball and cloth slide at μ = 0.2; two balls meet with e = 0.95 and without friction between them. The step is 1 ms, the scene stops at 0.5 s.

### Look

At t = 0.03 s. The three blows came at about 2 ms. The object balls move at 1.40854 ± 0.13 m/s (Follow) and 1.40363 ± 0.14 m/s (Stun and Draw), already slowed from 1.4625 m/s by 0.028 s of sliding. The cue balls: Follow at 0.0935266 ± 0.14 m/s and ω = −47.334 rad/s, picking up speed from its spin; Stun at 0.0281535 ± 0.11 m/s; Draw at −0.0195064 ± 0.14 m/s, already moving back.

At t = 0.3 s. Every ball rolls. Follow cue ball 0.453253 ± 0.11 m/s, against the calculator's 0.455357; Stun cue ball 0.0281535 ± 0.11 m/s, against 0.0267857; Draw cue ball −0.400418 ± 0.11 m/s, against −0.401786. The object balls roll at 1.04675 ± 0.11 m/s and 1.04327 ± 0.11 m/s, against 1.04464. Each rolling ball's ω times R is its speed: the draw ball's 14.0129 rad/s × 0.028575 m = 0.400419 m/s.

The ranges are Tier 8's estimates for an island of lasting contacts. They jump from ± 0.002 m/s to ± 0.14 m/s at the blow, solved in one island with the cloth's rows, and fall to ± 0.11 m/s once the balls roll, where they stay to 0.5 s: each step's solve takes back the error its rows' geometry adds, along the direction the rows push (A8.8, A8.23). They shrink with the step, ± 0.021 m/s at 0.2 ms. At 1 ms the follow and the draw balls lie apart from the stun ball beyond their ranges; the stun ball's 0.0281535 ± 0.11 m/s still holds both signs. The comparison with the formula rests on the nominal values, which agree to 0.0021 m/s for the reasons above, and on the 0.2 ms run.

At t = 0.5 s. Nothing has changed but the places: the follow cue ball at x = 0.124 m, the stun cue ball at −0.043 m, the draw cue ball back at −0.208 m, each object ball near 0.56 m. The angular momentum about the origin, −0.160288 ± 0.027 kg m²/s, is the same as at 0.3 s; the momentum, 0.546429 kg m/s of the starting 0.765, lost the rest to the cloth.

### What it shows

The blow between the balls is the same in all three shots, and the cue ball stops at it each time. The spin, which the blow leaves alone, decides the rest: on the cloth, the ball's angular momentum about its contact point turns into motion forward (follow) or back (draw), 2/7 of the spin's speed ω R. The object ball, struck through its centre, starts without spin and keeps 5/7 of its speed.

What the engine leaves out: the throw of the object ball by friction between the two balls, which needs a row of friction for ball against ball and an off-centre hit; side spin and the curve of a massé shot, which need rotation in three axes (A6.5); rolling resistance, which would bring every ball here to rest within a few metres.

### Try

Set the pair restitution of the draw row to 1: the cue ball stops at the blow and draws back at 2/7 × 1.5 = 0.428571 m/s. Give the follow cue ball twice the rolling spin: it follows at (5 × 0.0375 + 2 × 3)/7 = 0.883929 m/s, faster than a rolling ball would have, as a player does with a hard top-spin stroke.

### Build it yourself

```python
_table_from_the_side(scene)
speed = decimal("1.5", METRE_PER_SECOND)
rolling = speed / RADIUS  # ω R = v: the cue ball rolls (a turn clockwise is below zero)
for row, height, omega in (("Follow", "0.4", -rolling), ("Stun", "0.2", 0.0 * rolling),
                           ("Draw", "0", rolling)):
    top = decimal(height, METRE)
    _cloth(scene, f"{row} cloth", top)
    cue = _ball(scene, f"{row} cue ball", decimal("-0.06", METRE), top, speed, omega)
    struck = _ball(scene, f"{row} object ball", 0.0 * METRE, top, 0.0 * speed, 0.0 * omega)
    scene.set_pair_restitution(cue.id, struck.id, BALLS)
scene.stop_at_time(decimal("0.5", SECOND))
```

`_table_from_the_side`, `_cloth`, `_ball`, `RADIUS` and `BALLS` (e = 0.95) are in `simulation/presets/tier7_billiards.py`.

### Sources

G.-G. Coriolis, *Théorie mathématique des effets du jeu de billard* (Paris, 1835), unread here (`docs/project/sources/TO_READ.md`). MIT 8.01 Fall 1999 (Lewin), Lecture 16 (elastic and inelastic collisions) and Lecture 24, "Rolling Motion - Gyroscopes". The restitution between two phenolic balls, e = 0.95, is the scene's choice: measured values near it have not been traced from this session (`docs/project/sources/TO_READ.md`).
