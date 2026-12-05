### The question

The Babylonian clay tablet YBC 7289 (1800 to 1600 BC) shows a square of side 30 with its diagonal marked 42;25,35 in base 60, and beside it the ratio 1;24,51,10. How long is the diagonal of a square of side 30, and is the tablet's number that length?

### The calculator's answer

The diagonal joins $(0, 0)$ to $(s, s)$, so its Euclidean length (A1.3) is

$$
|d| = √(s² + s²) = s√2
30√2 = 42.426407
$$

The tablet's numbers in decimal:

$$
42;25,35 = 42 + 25/60 + 35/3600 = 42.426389
1;24,51,10 = 1 + 24/60 + 51/3600 + 10/216 000 = 1.4142130
√2 = 1.4142136
$$

::: figure plot
xlabel: x, m
ylabel: y, m
path: the square, side 30 | 15*(math.fabs(t) - math.fabs(t - 1) - math.fabs(t - 2) + math.fabs(t - 3)) | 15*(math.fabs(t - 1) - math.fabs(t - 2) - math.fabs(t - 3) + math.fabs(t - 4)) | 0 | 4
path: the diagonal, 30√2 = 42.4264 | 30*t | 30*t | 0 | 1 | 4 3
point: Corner | 30 | 30
caption: The tablet's square of side 30 and its diagonal, as the sandbox draws them, with the Corner the run reads at (30, 30) m.
:::

### In the scene

Four paths walk the square's sides in 1 s and a fifth walks the diagonal from the origin, so the square and its diagonal are drawn in the sandbox. One body, Corner, rests at $(30, 30) m$; the run stops at 1 s and reads its distance from the origin by the scene's norm. The tablet writes no unit; 30 m is a labelled choice, and no ratio depends on it.

### Look

At $t = 1 s$, the four sides close the square and the diagonal reaches its far corner. The place is $(30, 30) m$ and its length reads 42.4264 m, Euclid's length. The tablet's figure lies below it by

$$ 42.426407 − 42.426389 = 1.8 × 10⁻⁵ $$

### What it shows

The diagonal of a square exceeds its side by the irrational factor $√2$, and a scribe some 3700 years ago wrote it to the precision of a six-figure decimal. The same displacement, read by other measures of length, is 60 m by the taxicab metric and 30 m by the max metric; the Babylonian figure is Euclid's:

$$
|(30, 30)|₁ = 30 + 30 = 60
|(30, 30)|_∞ = max(30, 30) = 30
$$

### Try

Bend A1.3 to manhattan: the length reads 60 m and the tablet no longer matches, though the place is unchanged. Set the side to 40 m: the diagonal is $40√2 m = 56.5685 m$, and the tablet's ratio still gives it.

### The measurement

Each of the tablet's numbers is written to its last sexagesimal place, which sets its standard uncertainty, half a unit of that place over $√3$:

$$
σ_{ratio} = ½ × 60⁻³ / √3 = 1.3 × 10⁻⁶
σ_{diagonal} = ½ × 60⁻² / √3 = 8.0 × 10⁻⁵
$$

and the two comparisons, in standard uncertainties:

$$
(1.4142136 − 1.4142130) / 1.3 × 10⁻⁶ = 0.45
(42.426407 − 42.426389) / 8.0 × 10⁻⁵ = 0.22
$$

Both agree. The tablet's last place, a least count, decides how sharp a test it is.

### Where the model stops

The tablet's own method of finding the root is not reconstructed here; the run tests its result.

### Sources

Fowler, D. and Robson, E. (1998), "Square root approximations in Old Babylonian mathematics: YBC 7289 in context", *Historia Mathematica* 25, 366 to 378: the primary, unread in this sprint, and listed for the owner. The figures here are read from the English Wikipedia article "YBC 7289" (secondary): the square of side 30, the numbers 42;25,35 and 1;24,51,10, and the date. The sexagesimal conversions and the half-unit ranges are the project's own arithmetic (`docs/project/stops/stop01_specs.md`, section 1.5).
