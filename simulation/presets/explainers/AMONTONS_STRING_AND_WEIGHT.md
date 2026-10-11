### The question

In December 1699 Guillaume Amontons pulled a block along a table with a string over a wheel and a hanging weight, and found that the weight that just starts the block is about a third of the block's load, whatever the area of contact. What weight starts a 1 kg block on greased iron?

### The calculator's answer

With the block's load m g and friction μ m g, the block starts when the hanger's pull equals the friction: W_th = μ m = (1/3) × 1 kg = 0.33333 kg. Above it, the block slides with a = g (W − μ m) / (m + W): at W = 0.34 kg, a = 9.82022 × (0.34 − 1/3) / 1.34 = 0.048857 m/s². The wheel is ideal here, so it adds no inertia.

### In the scene

A flat scene on the Earth, stepped every 1 ms, e = 0. The Table is a static box 2 m by 1 m, its top at y = 0, its edge at x = 0. The Block is 1 kg, 0.2 m by 0.1 m, its centre at (−0.3, 0.05) m, its right face at x = −0.2 m. The String runs horizontally at y = 0.05 m from the block's right face to the wheel's leftmost point, the wheel being a 5 cm radius at (0.05, 0.05) m, and down from its rightmost point to the Hanger, a 2 cm disc of W kg at (0.1, −0.45) m, beside the table's edge. Both surfaces are "greased iron", and the pair's row holds Amontons's one third for both coefficients, the dataset's figure of 1699 for greased metals and wood. The scene stops at 1 s.

The string's first leg leaves the block horizontally, and the model takes its direction along the leg: the model's legs run from the wheel's tangent points, and its arc is absorbed in the length. The leg's direction is exact for the model; the string's touching point on a real wheel differs from the leftmost point by a constant length, which the model absorbs.

### Look

At W = 0.34 kg, at t = 1 s the block moves at 0.0488576 ± 0.0038 m/s toward the wheel, the Hanger falls at the same speed, and the block's own slide is 0.0244 m at 0.5 s. The calculator's a = 0.048857 m/s² gives 0.0488571 m/s after 1 s, the run's figure to its printed digits.

At W = 0.332 kg the block holds: its speed stays below 10⁻³ m/s over 0.5 s. At W = 0.335 kg, a = 0.012259 m/s², and after 0.5 s the block moves at 0.0061303 m/s against the calculator's 0.0061300 m/s.

### What it shows

Amontons's third in a run, and its independence of the contact's area: the threshold is the same for a block 0.2 m wide and for one 0.05 m wide, the two areas being 0.02 m² and 0.005 m², four times apart. The engine takes friction as μ times the normal force, so the independence is written into the friction law; the run shows the law's bookkeeping, and what Amontons measured is that the law holds for real surfaces, which the engine does not test.

### Try

Set the hanger's weight to 0.3333 kg, a hair under the threshold: the block holds. Put the block's width at 0.05 m: the threshold does not move.

### Build it yourself

`amontons_string_and_weight(scene, width, weight, stop)` in simulation/presets/tier8_history.py: the table, the block, the hanger, `scene.add_pulley(...)` with the wheel at (0.05, 0.05) m, the surfaces and the friction row.
