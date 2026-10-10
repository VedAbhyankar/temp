**The question.** In 1896 Ernst Zermelo turned Poincaré's theorem against Boltzmann: a bounded mechanical system returns as close as one likes to its start, so a gas that spread must one day gather again, and entropy must fall. Boltzmann answered that the wait is unimaginably long. How long?

**The calculator's answer.** In Ehrenfest's urns every placement of the N balls has the same share of the long run, 2^(−N). Kac proved (1947) that the mean time between visits to a state is the inverse of its share. All N balls in urn A is a macrostate with one placement, so it recurs on average every

    2^N / C(N, N) = 2^N ticks.

For 10 balls: **1024 ticks**. For 100 balls: 1.27 × 10³⁰ ticks. For a mole of molecules, 2^(6 × 10²³).

**In the scene.** 10 balls, all in urn A, seed 1, one move a tick, for 20 000 ticks.

**Look.**

*t = 20000.* All ten balls have been back in urn A **25 times**, once every 800 ticks; Kac's theorem gives 20 000 / 1024 = 19.5 visits on average. The returns cluster: a visit is often followed by another a few ticks later, when a ball leaves and comes straight back. Over the second half n averages 4.96 ± 0.05 and spreads by 1.59, against the binomial's 5 and √10/2 = 1.58.

**What it shows.** Zermelo and Boltzmann were both right. The urns return to their start, as Poincaré's theorem requires, and the second law holds as a statement about almost all the time. With 10 balls entropy falls to zero every few hundred ticks; with 100, a run of the age of the universe at a tick a nanosecond, 4 × 10²⁶ ticks, would see the return with a chance of 3 × 10⁻⁴. The arrow of time is a property of large numbers.

**Try.** Start with 20 balls: the mean wait becomes 2²⁰ = 1 048 576 ticks, and a run of 20 000 ticks sees no return.

**Build it yourself.**

```python
scene.set_step_size(decimal("1", SECOND))
scene.add_urns("10 balls", 10, 10, seed=1)
scene.stop_at_time(decimal("20000", SECOND))
```

**Sources.** E. Zermelo, *Annalen der Physik* 57, 485 (1896); L. Boltzmann, *Annalen der Physik* 57, 773 (1896). M. Kac, *Bulletin of the American Mathematical Society* 53, 1002 (1947). MIT 8.333 Statistical Mechanics I (Kardar), Lec. 7.
