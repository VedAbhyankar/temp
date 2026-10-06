**The question.** Landauer's k T ln 2 is a bound reached by a slow erasure. What does a demon pay when it works fast?

**The calculator's answer.** On a slow stroke the molecule meets the bath hundreds of times and stays at T; the work is k T ln 2 out and k T ln 2 in. At a partition speed u the molecule lags: expanding, it loses 2 m u v at each rebound from the receding partition and reaches the bath cooler than T, so it pushes less; compressed, it gains and pushes back harder. The work out falls below k T ln 2 and the erasure's cost rises above it, by amounts that grow with u over the molecule's speed, 250 m/s at 300 K.

**In the scene.** Two engines with erasure, one argon atom each at 300 K in 1 µm cylinders, partitions at 2.5 m/s (1 percent of 250 m/s) and 25 m/s (10 percent). A turn lasts 0.4 µs and 0.04 µs; the scene stops at 160 µs, after 400 and 4000 turns.

**Look.**

*t = 20 µs.* The slower engine, 50 turns: work 0.960 ± 0.037, erasure 1.038 ± 0.041 k T ln 2. The faster, 500 turns: work 0.654 ± 0.031, erasure 1.343 ± 0.035.

*t = 160 µs.* The slower: work **0.884 ± 0.020**, erasure **1.026 ± 0.015**, net −0.142 ± 0.024 k T ln 2. The faster: work **0.602 ± 0.011**, erasure **1.335 ± 0.012**, net −0.732 ± 0.016: it disagrees with zero by 45 standard errors, on the side the second law allows.

**What it shows.** k T ln 2 is the price of a bit only in the limit of slow erasure; a fast one costs more, and a fast engine yields less, as the molecular Carnot engine of [Slow is efficient, fast is powerful](preset:CARNOT_SLOW_AND_FAST) does. Every finite-speed process makes entropy, and the demon's books show it in the negative net.

**Try.** Run at 0.25 m/s: the work comes within 0.2 percent of k T ln 2 over 1000 turns, at ten times the time a turn.

**Build it yourself.**

```python
scene.set_step_size(decimal("4e-8", SECOND))
for name, speed, seed in (("At 2.5 m/s", "2.5", 1), ("At 25 m/s", "25", 2)):
    scene.add_szilard_engine(name, decimal("300", KELVIN), decimal("1e-6", METRE),
                             decimal(speed, METRE_PER_SECOND), erase=True, seed=seed)
scene.stop_at_time(decimal("1.6e-4", SECOND))
```

**Sources.** R. Landauer, *IBM Journal of Research and Development* 5, 183 (1961). A. Bérut et al., *Nature* 483, 187 (2012). MIT 8.333 Statistical Mechanics I (Kardar), Lec. 2.
