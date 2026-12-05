### The question

In the Third Day of *Two New Sciences* (1638) Sagredo proposes, as Galileo had once held, that a falling body's speed grows in proportion to the distance it has fallen. Salviati refutes it. What does that rule do to a ball let go from rest?

### The calculator's answer

Speed in proportion to distance is, with $k$ in 1/s,

$$
dx/dt = kx
⇒ x(t) = x₀ eᵏᵗ
$$

A ball let go from rest at $x₀ = 0$ stays at 0 for ever, and the solution through each start is unique (Picard–Lindelöf), so the rule has no motion that leaves rest. A ball given 1 mm of start grows by $e$ in each $1/k$: with $k = 1/s$,

$$
x(1 s) = e × 1 mm = 2.718 mm
x(3 s) = e³ × 1 mm = 20.09 mm
$$

Galileo's law, a constant acceleration, leaves rest at once: $x = ½at²$, 0.5 m after 1 s at 1 m/s².

### In the scene

Two balls on the rate law $v = kx$ with $k = 1/s$ (A0.45): Sagredo's ball from rest at 0, and Sagredo's ball nudged to 1 mm. Beside them Galileo's ball from rest at 1 m/s². The run stops at 3 s. The step is 1 ms.

### Look

::: figure run
caption: The three balls' positions against time, read from the run: Galileo's parabola climbs to 4.50 m at 3 s, while both of Sagredo's balls stay pressed to zero at this scale, the one from rest exactly so.
:::

At $t = 1 s$, Sagredo's ball from rest is at 0 m exactly. The nudged ball is at 2.72 mm; Galileo's ball is at 0.50 m.

At $t = 2 s$, the first is still at 0 m, the nudged ball at 7.38 mm, Galileo's at 2.00 m.

At $t = 3 s$, the first is still at 0 m, the nudged ball at

$$ 20.06 ± 0.031 mm $$

a range that holds $e³ mm = 20.09 mm$ though its midpoint lags it by the step; Galileo's is at 4.50 m.

::: figure plot
xlabel: time, s
xunit: s
ylabel: position, mm
curve: Sagredo's rule from 1 mm, x = 1 mm × eᵗ | math.exp(x) | 0 | 3
curve: Sagredo's rule from rest, x = 0 | 0*x | 0 | 3
point: the nudged ball, from the run | 1 | 2.72
point: the nudged ball, from the run | 2 | 7.38
point: the nudged ball, from the run | 3 | 20.06 | 0.031
caption: Sagredo's rule at the millimetre scale: from 1 mm the distance grows by $e$ each second, through the run's 2.72, 7.38 and 20.06 mm; from rest it stays at zero.
:::

### What it shows

Salviati's refutation as a run: a speed in proportion to the distance gives a ball at rest no way to start. A started ball under the rule doubles its distance in a fixed time,

$$ ln 2 / k = 0.69 s $$

from 1 mm to 2 mm as from 1 m to 2 m. The true law makes the speed a function of distance too,

$$ v = √(2ax) $$

and that one can leave rest, since $√x$ has no Lipschitz bound at zero.

### Try

Start Sagredo's first ball at $10⁻¹² m$: in 3 s it reaches $2 × 10⁻¹¹ m$, still nothing. Set the step to 1 s: the rate body refuses it, since $k dt = 1$ breaks the step's bound (A0.45).

### Where the model stops

The rate law is taken as given (A0.45); no measured fall follows it, and Galileo's own planes gave distances as the squares of the times (GALILEOS_FOLIO_107V).

### Sources

Galileo Galilei, *Discourses and Mathematical Demonstrations Relating to Two New Sciences* (1638), Third Day, "Naturally Accelerated Motion", the discussion of the definition before Theorem I, pp. 167 to 168 in the translation of H. Crew and A. de Salvio (Macmillan, 1914); MIT 18.03 Spring 2010 (Mattuck), Lec. 2 (Euler's method); MIT 18.01 Fall 2006 (Jerison), Lec. 1 (rates of change). Galileo gives no figures for the rule; k = 1/s and the 1 mm nudge are chosen.
