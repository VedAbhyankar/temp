### The question

In the Second Day of the *Dialogo* (1632, p. 148) a levelled gun on a tower fires shots parallel to the horizon that fall 1000, 4000, 6000 and 10 000 braccia away. Sagredo says each takes the same time as a stone dropped from the muzzle. Is that so?

### The calculator's answer

A level shot starts with no vertical velocity, so its height follows the fall alone, whatever its horizontal speed $u$:

$$
x = ut,   y = H − ½gt²
$$

From a muzzle at $H = 50 m$, with $g = 9.82 m/s²$, every shot and the dropped stone land at

$$ t = √(2H/g) = √(2 × 50 m / 9.82 m/s²) = 3.191 s $$

A shot of $n$ braccia must leave at

$$
u = n × 0.5671 m / 3.191 s
  = 178, 711, 1066, 1777 m/s   for n = 1000, 4000, 6000, 10 000
$$

with the braccio's midpoint, 0.5671 m.

::: figure plot
xlabel: x, m
ylabel: y, m
path: 1000 braccia | 177.7*t | 50 - 4.91*t*t | 0 | 3.191
path: 4000 braccia | 710.9*t | 50 - 4.91*t*t | 0 | 3.191
path: 6000 braccia | 1066.3*t | 50 - 4.91*t*t | 0 | 3.191
path: 10 000 braccia | 1777.2*t | 50 - 4.91*t*t | 0 | 3.191
path: the dropped stone | 0*t | 50 - 4.91*t*t | 0 | 3.191 | 4 3
point: at 1.6 s, one row | 284.3 | 37.44
point: at 1.6 s, one row | 1137.4 | 37.44
point: at 1.6 s, one row | 1706.1 | 37.44
point: at 1.6 s, one row | 2843.5 | 37.44
caption: The four shots and the stone, from the formulas: at 1.6 s all are 37.44 m up in one level row, and all reach the ground at 3.191 s, at 567, 2269, 3404 and 5673 m.
:::

### In the scene

Four shots leave a muzzle 50 m up, each at its own horizontal speed, with the Earth's surface pull. The braccio is carried as 0.5671 ± 0.0165 m (0.5506 to 0.5836 m, two Florentine units), so each speed carries that range. Watches mark each landing. The step is 1 ms.

### Look

At $t = 0 s$, the four shots leave the muzzle at 178, 711, 1066 and 1777 m/s: arrows differing tenfold from one point.

At $t = 1.6 s$, the four shots are at one height, in one level row while their horizontal spread grows:

$$ y = 50 m − ½ × 9.82 m/s² × (1.6 s)² = 37.44 m $$

12.56 m below the muzzle.

At $t = 3.192 s$, all four land together, at the stone's 3.191 s: at 567, 2269, 3404 and 5673 m from the tower's foot, each to ±2.9 %, the braccio's own uncertainty,

$$ 0.0165 m / 0.5671 m = 2.9 % $$

### What it shows

The fall fixes the time, the shot fixes the place: the four shots share one vertical motion and differ only in their horizontal speed. Their ranges stand in the ratio of their braccia whatever the braccio is, so the unit's uncertainty enters every place and no ratio.

### Try

Raise the tower to 200 m: the fall takes 6.38 s, twice as long, and each shot needs half the speed to land at the same place, 888.6 m/s for the 10 000 braccia.

### Where the model stops

No air (A0.14): a ball at 1777 m/s, five times the speed of sound, would lose most of its speed to drag within the 3 s; and a field held uniform over 5.7 km, whose turning, 9 × 10⁻³ m/s², is carried as the model error.

### Sources

Galileo, *Dialogo sopra i due massimi sistemi* (Florence, 1632), Second Day, p. 148 (Sagredo; the page head reads "148 Dialogo secondo", from the archive.org OCR of the first edition, to be checked on the page image). The braccio is the project's range of 0.5506 to 0.5836 m (`simulation/presets/tier0_worlds.py`, `GALILEOS_INCLINED_PLANE`'s explainer). The uniform field's errors are `simulation/uniform_field.py`.
