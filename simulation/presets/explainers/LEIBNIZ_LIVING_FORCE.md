### The question

In 1686 Leibniz put a case to the followers of Descartes. Lifting one pound four feet takes as much as lifting four pounds one foot, and a body that falls from a height arrives able to climb back to it. So one pound fallen four feet (A) and four pounds fallen one foot (B) arrive with equal force. Descartes measured force by the quantity of motion, mass times speed. Do A and B arrive with equal $mv$?

### The calculator's answer

A body falling from rest through a height $h$ arrives at $v = √(2gh)$, Galileo's result. In the Earth's pull at its mean radius, $g = 9.82022 m/s²$ (the planet's $G M$ over $R²$), with the international pound, 0.45359237 kg, and foot, 0.3048 m, standing for Leibniz's:

$$
v_A = √(2 × 9.82022 × 1.2192) m/s = 4.89343 m/s
v_B = √(2 × 9.82022 × 0.3048) m/s = 2.44671 m/s
$$

Four times the height gives twice the speed. With $m_A = 0.45359237 kg$ and $m_B = 1.81436948 kg$:

| | $m$, kg | $h$, m | $v$, m/s | $mv$, kg m/s | $mv²$, kg m²/s² |
|---|---|---|---|---|---|
| A | 0.45359237 | 1.2192 | 4.89343 | 2.21962 | 10.8616 |
| B | 1.81436948 | 0.3048 | 2.44671 | 4.43924 | 10.8616 |

The quantities of motion are in the ratio 1 : 2; the products $mv²$ are equal, each twice $mgh$, the work done in lifting it:

$$
m_A v_A² = m_A × 2g × 4h₁ = 8 m_A g h₁
m_B v_B² = 4m_A × 2g × h₁ = 8 m_A g h₁
$$

with $h₁$ one foot. The pound and the foot cancel from both ratios, so the verdict holds in Leibniz's units as in these.

### In the scene

A plane, the Earth's pull on (`set_planet("earth")`), stepped every 0.1 ms. A, 0.45359237 kg, starts at rest 1.2192 m up; B, 1.81436948 kg, at rest 0.3048 m up, 0.5 m to the side. Two watches ask when each reaches the ground, $y = 0$; the scene stops when A lands.

### Look

::: figure run
mark: 0.2492 | t = 0.2492 s: B lands
caption: The two bodies' heights against time, read from the run: two copies of one parabola, B's starting a quarter as high. B lands at 0.2492 s, when A has fallen the same 0.3048 m; A lands at 0.4984 s, twice the time for four times the height.
:::

At $t = 0.2492 s$, B lands, in the window

$$ 0.2491 s ≤ t ≤ 0.2493 s $$

that holds the calculator's 0.249151 s: validated. At the step that notices it B moves at 2.4472 m/s, the speed 0.05 ms after landing, 0.02 % above $√(2gh) = 2.44671 m/s$. Its momentum is $1.81437 × 2.4472 = 4.4401 kg m/s$. A is still 0.914 m up, moving at the same 2.4472 m/s: both have fallen 0.3048 m.

At $t = 0.4984 s$, A lands, in a window 0.4983 to 0.4985 s holding the calculator's 0.498301 s. It moves at 4.8944 m/s at the step that notices it, 0.02 % above 4.89343 m/s for the same reason. From the readings:

$$
m_A v_A = 0.45359 × 4.8944 = 2.2201 kg m/s = ½ m_B v_B
m_A v_A² = 0.45359 × 4.8944² = 10.866 kg m²/s²
m_B v_B² = 1.81437 × 2.4472² = 10.866 kg m²/s²
$$

equal, and the readings' 0.04 % above 10.8616 is the step's lateness alone. The Readings panel keeps the two bodies' mechanical energy at 10.8616 J at the start, in the run's ranges throughout.

### What it shows

Two motions that can do the same work, raising a pound four feet or four pounds one foot, carry quantities of motion in the ratio 1 : 2 and equal $mv²$. Leibniz called $mv²$ the living force, vis viva. The dispute that followed over which was the true measure of force ran for half a century; d'Alembert (1743) called it a dispute of words. A force acting for a time changes $mv$ (Tier 4); a force acting through a distance changes $½mv²$ (Tier 3):

$$
F Δt = Δ(mv)
F Δx = Δ(½mv²)
$$

Both are kept, each in its own sense, and neither is the force.

### Try

Lift B to 0.6096 m, two feet: it lands at 3.46 m/s with $mv²$ twice A's. Turn the planet off and set a uniform $g$ of 9.8 m/s²: the speeds fall by 0.1 % and the $mv²$ by 0.2 %, and the ratios stay 1 : 2 and 1 : 1.

### Sources

G. W. Leibniz, "Brevis demonstratio erroris memorabilis Cartesii", *Acta Eruditorum* (March 1686), pp. 161 to 163 (the one pound and four feet, the four pounds and one foot); J. le R. d'Alembert, *Traité de dynamique* (1743), preface; the international yard and pound agreement of 1959 (the pound and the foot, exact); MIT 8.01 Fall 1999 (Lewin), Lec. 11 (work and kinetic energy). Leibniz's figures are the pounds and feet; the international units stand for his.
