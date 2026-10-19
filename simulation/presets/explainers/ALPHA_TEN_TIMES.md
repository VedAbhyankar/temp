# A universe with ten times the fine-structure constant: the anomaly's series still converges

### The question

Make the fine-structure constant ten times larger, alpha = 0.0729735 in place of 0.00729735, and keep the QED series. Does the anomaly's series still converge, and how far does its first term move?

### The calculator's answer

The anomaly is a_e = sum A_n (alpha / pi)^n (A17b.1). With alpha ten times ours, x = alpha / pi = 0.0232282 and the terms are A_1 x = 0.0116141, A_2 x² = -0.00017723, A_3 x³ = 0.0000148042. The series to order 3 is 0.0114517, and its first omitted term, A_4 x⁴ = -5.6 × 10⁻⁷, is some 4 per cent of the third term.

### In the scene

The scene holds one body at rest, Electron in a universe with ten times alpha, and stops after one second. The series is the engine's, with alpha replaced; the body's motion plays no part in it.

### Look

The partial sums are 0.0116141 at order 1, 0.0114369 at order 2, and 0.0114517 at order 3. Each term is smaller than the one before, by a factor of 65 from the first to the second and of 12 from the second to the third, so the series converges at this alpha.

In our universe the ratios of successive terms are about 1/660 and 1/120; at ten times alpha they are 1/65 and 1/12, so the terms shrink more slowly.

### What it shows

The series is an expansion in alpha / pi, and it converges for alpha well above ours. The electron's anomaly in this universe is some ten times larger, 0.0115, and its first term is the whole answer to the first figure. The coefficients do not depend on alpha; only the size of the powers does. A universe with a much larger alpha would make the series divergent at a higher order, and the expansion would need the coefficients' growth to say where that is.

### Build it yourself

    scene.set_step_size(decimal("1", SECOND))
    scene.add_object("Electron in a universe with ten times alpha", decimal("0", METRE), decimal("0", METRE_PER_SECOND),
                     decimal("0", METRE_PER_SECOND / SECOND))
    scene.stop_at_time(decimal("1", SECOND))
