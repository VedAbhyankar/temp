### The question

A Babylonian clay tablet, YBC 7289 (dated 1800 to 1600 BC), shows a square of side 30 with its diagonal marked 42;25,35 in sexagesimal, and the ratio 1;24,51,10 beside it. How long is the diagonal of a square of side 30, and is the tablet's number that length?

### The calculator's answer

The diagonal of a square of side s joins (0, 0) to (s, s), so its length is the square root of s^2 + s^2 = s sqrt(2) (A1.3, Euclid's length). For s = 30 m that is 30 sqrt(2) = 42.42640687 m. The tablet's two numbers in decimal: 42;25,35 = 42 + 25/60 + 35/3600 = 42.42638889, and the ratio 1;24,51,10 = 1.41421296. Their agreement with the calculator's value is a test of the number's precision. The tablet's 42;25,35 stands for the range 42.42638889 ± 1/7200 (half a unit of its last sexagesimal place), and the calculator's 42.42640687 lies inside it, by 1.8e-5 m, a seventh of the half-unit. The ratio stands for 1.41421296 ± 1/432 000 (half a unit of its last place), and sqrt(2) = 1.41421356 lies inside it, by 6.0e-7, again a fraction of the half-unit.

### In the scene

A plane of two axes, stepped every millisecond. One body, Corner, starts at rest at (30, 30) m, with a = (0, 0). The scene stops at 0.001 s, so the reading is a record of the place: the length of the place from the origin, read by the scene's norm. The unit of the tablet's 30 is not written on the tablet. It is taken as 30 m, a labelled assumption: the ratio is dimensionless, so the choice does not change any ratio in the record.

### Look

At t = 0.001 s the place is (30, 30) m with each component exact. Its length reads 42.4264 m, and its range is 7e-15 m: the scene's norm gives the square root of the sum of the squares, which is Euclid's length (A1.3). The place's two components read 30 m each, so the arrow is the vector (30, 30) and the length is its hypotenuse.

The tablet's number reads 42.42639 m, in the same units. The two agree to the tablet's precision, 1.8e-5 m against its half-unit of 1.4e-4 m.

The same displacement, (30, 30) m, is 60 m in the taxicab norm and 30 m in the max norm. Those readings belong to the bends of A1.3 (`bend A1.3 manhattan`, `bend A1.3 chebyshev`), set in the sandbox; the place does not change, only the measure of its length.

### What it shows

The diagonal is one length in three measures. Euclid's length is the one a surveyor's ruler gives, and it is the value of the tablet. A square's diagonal is longer than its side by the factor sqrt(2), an irrational number; the tablet's scribe wrote it in base 60 to six decimal places, which is the precision the calculator's range reproduces. The tablet is evidence that the scribes had a method for square roots, a method Tier 1 does not reconstruct here.

The taxicab length is the sum of the components, so the same diagonal is twice the side. The max length is the larger component, the side itself. Under A1.3 the three measures are three metrics, each with its own unit circle: a circle, a diamond and a square.

### Try

Bend A1.3 to the taxicab metric: the length of the place reads 60 m, and the tablet's 42.43 m no longer matches the diagonal, though the place is unchanged.

Set the side to 40 m: the diagonal is 56.5685 m, and the tablet's ratio gives the same 1.41421296 with its half-unit of 2.3e-6 unchanged.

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
