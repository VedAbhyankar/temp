### The question

Four carts start from the same place at the same speed with the same acceleration of 2 m/s², each acceleration known to a different least count: 0, 0.05, 0.1 and 0.2 m/s². How does the spread of the place at 5 s depend on the least count of the acceleration?

### The calculator's answer

From $x = x₀ + v₀t + ½at²$, an uncertainty in each input spreads the place by

$$
r_x = r₀ + r_v t + ½ r_a t²
r_x(5 s) = 0.01 + 0.25 + 12.5 r_a  (metres, r_a in m/s²)
$$

| $r_a$, m/s² | 0 | 0.05 | 0.1 | 0.2 |
|---|---|---|---|---|
| $r_x(5 s)$, m | 0.26 | 0.885 | 1.51 | 2.76 |

a straight line in $r_a$ of slope $½t² = 12.5 m per m/s²$.

::: figure plot
xlabel: least count of the acceleration, m/s²
ylabel: half-width of the place at 5 s, m
curve: r_x = 0.26 + 12.5 r_a | 0.26 + 12.5*x | 0 | 0.2
point: the run | 0 | 0.27
point: the run | 0.05 | 0.9
point: the run | 0.1 | 1.6
point: the run | 0.2 | 2.8
caption: The spread of the place at 5 s against the acceleration's least count: the calculator's straight line of slope 12.5 m per m/s², and the run's four half-widths, each a little above it from the step's declared error and the rounding up of a radius to two figures.
:::

### In the scene

Four carts at $0.0 ± 0.01 m$, moving at $3.0 ± 0.05 m/s$, with $a = 2.0 m/s²$ and its own range. The run stops at 5 s. The step is 1 ms.

### Look

At $t = 5 s$, the four bands stand side by side around 40 m, with half-widths of 0.27, 0.9, 1.6 and 2.8 m; the speeds' half-widths, $0.05 m/s + 5 s × r_a$, are 0.05, 0.3, 0.55 and 1.05 m/s.

### What it shows

The acceleration enters the place through $½t²$, so its least count is magnified by 12.5 m per m/s² at 5 s and by $t²$ as time runs on: for a long run, the acceleration's precision sets the precision of the place.

### Try

Stop the run at 1 s: the slope falls to $½ × 1² = 0.5 m per m/s²$, and the half-widths, 0.062, 0.087, 0.12 and 0.17 m, owe as much to the place's and the speed's least counts (0.06 m together) as to the acceleration's.

### Where the model stops

Each acceleration is one fixed value inside its range (A0.14); an acceleration that wanders within the range moves the place by less.

### Sources

The kinematic formula of the Third Day; the ranges are the labelled least counts of the acceleration (A0.8, A0.10).
