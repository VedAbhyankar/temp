### The question

A car enters a bend of 120 m radius at 12 m/s and speeds up at 1.5 m/s² as it goes round. How large is its acceleration across the road, the part the tyres must provide, and how does it grow?

### The calculator's answer

The speed is $v = 12 + 1.5t$ m/s. Split along the path, with $ρ = 120 m$:

$$
a_t = dv/dt = 1.5 m/s²
a_n = v²/ρ
$$

| $t$, s | 0 | 4 | 9 |
|---|---|---|---|
| $v$, m/s | 12 | 18 | 25.5 |
| $a_n$, m/s² | 1.2 | 2.7 | 5.42 |

At 9 s the whole acceleration is

$$ |a| = √(1.5² + 5.42²) m/s² = 5.62 m/s² $$

0.57 of the standard $g$.

::: figure vectors
unit: m/s²
vector: along | 1.5 | 0
vector: across | 0 | 5.42
sum: a
components: yes
caption: The car's acceleration at 9 s as its two parts, tip to tail: 1.5 m/s² along the road, the driver's, and 5.42 m/s² across it, the tyres'. The sum points mostly across the road.
:::

### In the scene

A prescribed path, the Car, entering the bend at the origin heading along $x$, the bend's centre 120 m up. The readings split its acceleration along and across the path. The run stops at 9 s, the car having turned 80.6°. The step is 10 ms.

### Look

At $t = 0 s$, the car enters at 12 m/s. Its acceleration is $(1.5, 1.2) m/s²$: 1.5 along the road, 1.2 toward the centre. The osculating circle is the bend itself, $ρ = 120 m$.

At $t = 4 s$, the car is at $(57.5, 14.7) m$ doing 18 m/s. The along part is still 1.5 m/s²; the across part has grown to 2.7 m/s², by $(18/12)² = 2.25$.

At $t = 9 s$, the car is at $(118.4, 100.3) m$ doing 25.5 m/s. The across part is 5.42 m/s², and the acceleration points mostly across the road.

### What it shows

On a bend of fixed radius the part across the road grows as $v²$ while the part along it stays at the driver's 1.5 m/s². Speeding up through a bend asks more of the tyres at every metre.

### Try

Enter at 25.5 m/s and brake at 1.5 m/s²: the across part falls from 5.42 to 1.2 m/s² over the same 9 s, and $dv/dt$ reads $−1.5 m/s²$.

### Where the model stops

The path is prescribed (A1.20); whether the tyres can supply 5.62 m/s² is friction's question, Tier 7's.

### Sources

MIT 8.01 Fall 1999 (Lewin), Lecture 5. The radius, speed and rate of speeding up are illustrative, chosen for the scene.
