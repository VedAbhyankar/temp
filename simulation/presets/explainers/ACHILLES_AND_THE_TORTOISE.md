### The question

Achilles runs at 10 m/s; a tortoise, given 100 m of start, crawls at 1 m/s. Zeno argued that Achilles never passes it: each time he reaches the place the tortoise was, it has moved on, and there are infinitely many such places. When, and where, does Achilles draw level?

### The calculator's answer

Each of Zeno's stages takes a tenth of the time of the one before, since the tortoise covers a tenth of Achilles's distance. The stages sum as a geometric series:

$$
10 s + 1 s + 0.1 s + …
= 10 s / (1 − 1/10)
= 100/9 s
= 11.111 s
$$

Setting the positions equal gives the same moment:

$$
10t = 100 + t
⇔ 9t = 100
⇔ t = 100/9 s
$$

at 111.1 m: the gap closes at $10 − 1 = 9 m/s$.

### In the scene

Achilles starts at $x = 0$ at 10 m/s, the Tortoise at 100 m at 1 m/s. Four watches mark Achilles at 100, 110, 111 and 111.1 m, Zeno's first four places; a fifth stops the run when he meets the tortoise. The step is 1 ms.

### Look

::: figure run
mark: 10 | t = 10 s: Achilles at 100 m
mark: 11 | t = 11 s: at 110 m
caption: The two runners' positions against time, read from the run: Achilles's steep line meets the tortoise's shallow one at 11.112 s, 111.11 m. Zeno's stages are the dashed marks at 10 s and 11 s and the ones after them, crowding toward the crossing.
:::

At $t = 10 s$, Achilles reaches 100 m; the tortoise is at 110 m.

At $t = 11 s$, he reaches 110 m; the tortoise is at 111 m. This stage took 1 s.

At $t = 11.1 s$, he reaches 111 m; the tortoise is 0.1 m ahead, after a stage of 0.1 s.

At $t = 11.11 s$, he reaches 111.1 m and the tortoise is 1 cm ahead. The next stage lasts 1 ms, one step of the clock, so the stages after it fall inside single steps.

At $t = 11.112 s$, the meeting is noticed and the run stops. The watch places it in

$$ 11.111 s ≤ t ≤ 11.112 s $$

around $100/9 s$, at 111.11 m.

::: figure plot
xlabel: stage, k
ylabel: time at its end, s
curve: 10 (1 − 10⁻ᵏ)/(1 − 1/10) | 100/9*(1 - 0.1**x) | 1 | 6
curve: 100/9 s, the meeting | 100/9 + 0*x | 1 | 6 | 4 3
point: the run's watches | 1 | 10
point: the run's watches | 2 | 11
point: the run's watches | 3 | 11.1
point: the run's watches | 4 | 11.11
caption: The partial sums of Zeno's series against the number of stages: each stage closes nine tenths of the distance left to $100/9 s$. The dots are the run's four watches.
:::

### What it shows

Infinitely many stages fit in a finite time when each is a fixed fraction of the last: the series converges, and its sum is the moment of meeting. The scene's clock cuts the same stretch into 11 112 equal steps, and the meeting falls inside one of them.

### Try

Give the tortoise 5 m/s: the stages halve, 10, 5, 2.5 s, …, and the meeting comes at

$$ 10 s / (1 − ½) = 20 s $$

at 200 m. At 10 m/s the stages never shrink and the meeting watch never fires (CHASE_AT_EQUAL_SPEEDS).

### Where the model stops

Both runners are points at speeds that never vary (A0.13).

### Sources

Aristotle, *Physics*, Book VI, chapter 9, 239b14 (Zeno's Achilles); MIT 18.01 Fall 2006 (Jerison), Lec. 37, "Infinite Series" (recorded in 2007, its notes numbered lecture 36: the geometric series and its sum); MIT 8.01 Fall 1999 (Lewin), Lec. 2 (motion along a line).
