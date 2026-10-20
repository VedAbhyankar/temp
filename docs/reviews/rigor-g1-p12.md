# Review: rigor/g1-p12 (head be1c6c88), 2026-10-19

Verdict: fail. Not merged. The same rung (Haiku worker) with these notes will do: the code holds, and the defects
are figures in three explainers' text.

## What holds

- `simulation/uniform_field.turning_model_error`: across a horizontal distance d the pull turns by d/R, and the
  uniform field misses it by g_R sin(d/R), first order g_R d/R. It refuses negative distances and distances past
  the radius (A0.14).
- Each fall's spans are upper bounds rounded up: LAUNCH_45 10.19 m and 40.74 m, PROJECTILE_IN_COMPONENTS 20.37 m and
  61.11 m, SAME_UPWARD_SPEED 11.01 m and 74.9 m, COMPLEMENTARY_ANGLES 19.1 m and 40.74 m, ROLLED_OFF_A_TABLE 1.225 m
  and 1.50 m.
- After merging main: `tests/test_tier1_presets.py`, test_simulation_presets, test_tier0_model_error, test_tier1_notes,
  test_architecture and test_style pass (249). The style scan reports 0 hits. LAUNCH_45's Look section matches its
  run to the printed digits.

## Defects, each with its fix

1. Three explainers' "The calculator's answer" still solve with 9.8 m/s², while their scenes run on −9.820223 m/s²:
   - `simulation/presets/explainers/CLIFF_LAUNCH.md`, line 7: "30 + 7.5t − 4.9t² = 0: t = (7.5 + √644.25)/9.8 =
     3.355314 s", the range 43.587 m, the velocity at landing and the other root −1.8247 s. On the record's pull the
     root is (7.5 + √(56.25 + 4 × 4.910112 × 30))/9.820223 = 3.35085 s. Recompute every figure of the paragraph
     with g = 9.820223 m/s² and ½g = 4.910112 m/s².
   - `simulation/presets/explainers/BALL_FROM_A_MOVING_CART.md`, lines 3 to 11: the throw at 9.8 m/s now stops rising
     at 9.8/9.820223 = 0.99794 s and lands at 1.99588 s (the text says 1 s and 2 s); its top is 9.8²/19.640446 = 4.8899 m,
     and the cart is at 3.99176 m when the ball lands. Either keep the throw at 9.8 m/s and recompute, or make the
     throw g_R × 1 s from the record, so that the round numbers return. The preset (`tier1.py`, line 487) and the
     text must say the same, and the event expectations in tests/test_tier1_presets.py must follow.
   - `simulation/presets/explainers/GALILEOS_CHORDS.md`, lines 3 to 11: with g = 9.820223 m/s², every chord takes
     t = √(2 × 19.6/9.820223) = 1.99794 s, not 2 s. The accelerations are polar(9.820223 cos 30°, −60°) and so on,
     and the end points and speeds change with them. The theorem, that every chord takes the same time, stands;
     only the numbers change. Alternatively take the circle's diameter as 2 g_R (1 s)² from the record, so that t is
     2 s again; say which in the text.
   Before reporting, grep the 14 explainers for `9.8`, `4.9`, `19.6`, and every figure derived from them, and read
   each against its run with `python tools/run_preset.py KEY --at ...`.
2. LAUNCH_45's Try paragraph read "it still holds 2.886150 s", the old −9.8 moment, and gave 5.7603 s for the 40 m/s
   flight. It now reads 2.88021 s and 5.7604 s. I fixed this on the branch and checked the run: at 10 ms the window is
   2.895 ± 0.015 s, and the 40 m/s landing is at 5.76041 s.
3. `simulation/presets/tier1_handedness.py`, line 59, keeps `decimal("-9.8", METRE_PER_SECOND_SQUARED)`. Put it on
   `surface_pull("earth")` with its model error, as the other falls are, or say in the preset why it keeps the
   literal.
4. `simulation/presets/tier1_curvilinear.py`: the new `from simulation.uniform_field import ...` line sits between
   two `engine.tier1_vectors` imports. Move it after the engine imports.
