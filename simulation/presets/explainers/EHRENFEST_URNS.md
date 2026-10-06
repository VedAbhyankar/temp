**The question.** In 1907 Paul and Tatiana Ehrenfest proposed a model of a gas spreading into an empty room that a child can play. 100 numbered balls sit in urn A; each tick a number is drawn at random and its ball moves to the other urn. How fast does A empty, and does it ever fill again?

**The calculator's answer.** Let n be the count in A. A tick draws a ball from A with chance n/N and moves it out, or a ball from B with chance (N − n)/N and moves it in, so the mean count changes by (N − 2n)/N a tick. Its departure from N/2 shrinks by a factor 1 − 2/N each tick:

    ⟨n(t)⟩ = N/2 + (n₀ − N/2)(1 − 2/N)^t = 50 + 50 × 0.98^t.

At t = 25 that is 80.2, at 50 it is 68.2, at 100 it is 56.6. Every one of the 2¹⁰⁰ placements of the balls is equally likely in the long run, so n settles into the binomial distribution: mean N/2 = **50**, spread √N/2 = **5**. The macrostate with n balls in A has C(N, n) arrangements; its entropy is ln C(N, n), 0 at the start and 66.78 at n = 50.

**In the scene.** 100 balls, all in A, seed 1, one move a tick, for 4000 ticks.

**Look.**

*t = 25.* n = 81, ln W = 46.33.

*t = 50.* n = 76, ln W = 52.73: the run lags the mean curve's 68 by 8, within the spread of a single run.

*t = 100.* n = 60, ln W = 64.79.

*t = 4000.* n = 52. Over the second half n averages **49.33 ± 0.82**, 0.82 standard errors from 50, and spreads by 4.60 about it.

**What it shows.** The count runs down to 50 and stays near it. Each move is reversible, and a ball is as likely to return as to leave; the tendency comes from the numbers alone, more balls in the fuller urn to be drawn. The entropy ln C(N, n) rises from 0 to near its maximum, then wanders within a unit or two of it. The start's return is not forbidden: it is expected after 2¹⁰⁰ = 1.3 × 10³⁰ ticks, as [Every state returns](preset:EHRENFEST_RECURRENCE) works out.

**Try.** Start with 1000 balls: the departure falls as 0.998^t, ten times more slowly, and the spread of the share in A shrinks to 1.6 percent.

**Build it yourself.**

```python
scene.set_step_size(decimal("1", SECOND))
scene.add_urns("100 balls", 100, 100, seed=1)
scene.stop_at_time(decimal("4000", SECOND))
```

**Sources.** P. and T. Ehrenfest, *Physikalische Zeitschrift* 8, 311 (1907). M. Kac, 'Random walk and the theory of Brownian motion', *American Mathematical Monthly* 54, 369 (1947). MIT 8.333 Statistical Mechanics I (Kardar), Lec. 7.
