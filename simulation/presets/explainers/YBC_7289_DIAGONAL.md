### The question

The Babylonian clay tablet YBC 7289 (1800 to 1600 BC) shows a square of side 30 with its diagonal marked 42;25,35 in base 60, and beside it the ratio 1;24,51,10. How long is the diagonal of a square of side 30, and is the tablet's number that length?

### The calculator's answer

The diagonal joins (0, 0) to (s, s), so its Euclidean length is √(s² + s²) = s√2 (A1.3). For s = 30 that is 42.426407. The tablet's numbers in decimal: 42;25,35 = 42 + 25/60 + 35/3600 = 42.426389, and 1;24,51,10 = 1.4142130, against √2 = 1.4142136.

### In the scene

One body, Corner, at rest at (30, 30) m; the run stops after one step of 1 ms and reads its distance from the origin by the scene's norm. The tablet writes no unit; 30 m is a labelled choice, and no ratio depends on it.

### Look

At t = 0.001 s, the place is (30, 30) m and its length reads 42.4264 m, Euclid's length. The tablet's 42.42639 lies 1.8 × 10⁻⁵ below it.

### What it shows

The diagonal of a square exceeds its side by the irrational factor √2, and a scribe some 3700 years ago wrote it to the precision of a six-figure decimal. The same displacement, read by other measures of length, is 60 m by the taxicab metric and 30 m by the max metric; the Babylonian figure is Euclid's.

### Try

Bend A1.3 to manhattan: the length reads 60 m and the tablet no longer matches, though the place is unchanged. Set the side to 40 m: the diagonal is 56.5685 m, and the tablet's ratio still gives it.

### The measurement

Each of the tablet's numbers is written to its last sexagesimal place, which sets its standard uncertainty: 1.3 × 10⁻⁶ for the ratio and 8.0 × 10⁻⁵ for the diagonal. √2 lies 0.45 standard uncertainties from 1;24,51,10, and 30√2 lies 0.22 from 42;25,35: both agree. The tablet's last place, a least count, decides how sharp a test it is.

### Where the model stops

The tablet's own method of finding the root is not reconstructed here; the run tests its result.

### Build it yourself

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.001", SECOND))
scene.add_object(
    "Corner",
    x=Vector2(decimal("30", METRE), decimal("30", METRE)),
    v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
    a=Vector2(0.0 * METRE_PER_SECOND_SQUARED, 0.0 * METRE_PER_SECOND_SQUARED),
)
scene.stop_at_time(decimal("0.001", SECOND))
```

### Sources

Fowler, D. and Robson, E. (1998), "Square root approximations in Old Babylonian mathematics: YBC 7289 in context", *Historia Mathematica* 25, 366 to 378: the primary, unread in this sprint, and listed for the owner. The figures here are read from the English Wikipedia article "YBC 7289" (secondary): the square of side 30, the numbers 42;25,35 and 1;24,51,10, and the date. The sexagesimal conversions and the half-unit ranges are the project's own arithmetic (`docs/project/stops/stop01_specs.md`, section 1.5).
