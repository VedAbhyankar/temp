### The question

A ball falls from rest. How far does it fall in its first second, its second, its third and its fourth?

### The calculator's answer

By time $t$ the ball has fallen $½gt²$, with $g = 9.820 m/s²$; the $k$-th second covers

$$
½g k² − ½g (k − 1)²
= ½g (2k − 1)
$$

the odd numbers, Galileo's first corollary to the law of fall:

| $t$, s | 1 | 2 | 3 | 4 |
|---|---|---|---|---|
| fallen by $t$, m | 4.91 | 19.64 | 44.19 | 78.56 |
| in that second, m | 4.91 | 14.73 | 24.55 | 34.37 |
| ratio | 1 | 3 | 5 | 7 |

### In the scene

The Ball starts at 80 m, at rest, with the Earth's surface pull, $−9.820 m/s²$. The strobe marks every second; the run stops at 4 s. The step is 1 ms.

### Look

::: figure run
mark: 1 | t = 1 s: 75.09 m
mark: 2 | t = 2 s: 60.37 m
mark: 3 | t = 3 s: 35.82 m
caption: The ball's height against time, read from the run, with the strobe's marks each second. The drops between marks are 4.91, 14.73, 24.55 and 34.37 m, as 1 : 3 : 5 : 7; the run ends at 4 s, 1.46 m above the ground.
:::

At $t = 1 s$, the ball is at 75.09 m, 4.91 m down.

At $t = 2 s$, it is at 60.37 m: 14.73 m in the second second, three times the first.

At $t = 3 s$, it is at 35.82 m: 24.55 m in the third, five times.

At $t = 4 s$, it is 1.46 m above the ground, falling at 39.28 m/s: 34.37 m in the fourth, seven times. The run stops. The strobe marks spread down the screen in the odd numbers.

### What it shows

Equal times, odd-number distances: the signature of a speed that grows uniformly. Each second's distance is the speed at its middle times one second,

$$ Δy_k = v(k − ½) × 1 s = g (k − ½) × 1 s $$

and those speeds, 4.91, 14.73, 24.55 and 34.37 m/s, step up by $g$ each second.

### Try

Set the strobe to 0.5 s: the half-second distances run 1.23, 3.68, 6.14 m, …, still 1 : 3 : 5. Throw the ball down at 5 m/s: the distances lose the odd ratios, and their differences stay 9.82 m.

### The measurement

Galileo's folio 107v gives distances in equal beats down a plane; fitted as $d ∝ nᵇ$ they give $b = 2.014 ± 0.004$ against the 2 that the odd numbers sum to,

$$ 1 + 3 + 5 + … + (2n − 1) = n² $$

The two are $(2.014 − 2)/0.004 = 3.9$ standard uncertainties apart, in tension, and the tension rests on the folio's first row (GALILEOS_FOLIO_107V).

### Where the model stops

No air (A0.14): over 78 m a real ball's drag shortens the later seconds' distances below the odd numbers.

### Sources

Galileo, *Two New Sciences* (1638), Third Day, Theorem II, Corollary I; Ms. Gal. 72, folio 107v (`simulation/datasets/galileo.py`); MIT 8.01 Fall 1999 (Lewin), Lec. 2.
