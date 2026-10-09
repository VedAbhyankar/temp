**The question.** Entropy is said to be the logarithm of the number of arrangements a system can be in. For two tiny solids every arrangement can be listed. Does a run of random exchanges spend its time on the macrostates in proportion to their counts?

**The calculator's answer.** Two Einstein solids of three oscillators each share six quanta. The table of arrangements, Ω_A(q_A) Ω_B(6 − q_A) with Ω(3, q) = C(q + 2, 2):

| q_A | 0 | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|---|
| Ω_A | 1 | 3 | 6 | 10 | 15 | 21 | 28 |
| Ω_B | 28 | 21 | 15 | 10 | 6 | 3 | 1 |
| Ω_A Ω_B | 28 | 63 | 90 | 100 | 90 | 63 | 28 |

The total is 462 = C(11, 6), ln 462 = 6.136. The macrostate q_A = 3 has 100 arrangements, ln 100 = 4.605, and is the most probable; the mean of q_A is **3** by the table's symmetry. The start, q_A = 6, has 28 of the 462 arrangements: a share of 0.0606.

**In the scene.** The pair, seed 1, one hop offered a tick, for 20 000 ticks. The six quanta start in the first solid.

**Look.**

*t = 20000.* The pair reads q_A = 5. Over the run's second half q_A averages **2.987 ± 0.12**, 0.11 standard errors from 3. The standard error counts the correlation between successive ticks (A12.62): a hop changes q_A by at most one, so ticks close together are alike.

**What it shows.** With six quanta the second law is a weak tendency: the start, all the energy in one solid, recurs about one tick in 17, and the "most probable" macrostate holds only 22 percent of the time. The law becomes certain only through large numbers, as [Two solids share their energy](preset:TWO_EINSTEIN_SOLIDS) shows with 500 oscillators.

**Try.** Give each solid 30 oscillators and 60 quanta in all: the share of the start falls to 5 × 10⁻¹², and a run of 20 000 ticks does not return to it.

**Build it yourself.**

```python
scene.set_step_size(decimal("1", SECOND))
scene.add_einstein_solids("Three and three", 3, 3, 6, 0, seed=1, hops=1)
scene.stop_at_time(decimal("20000", SECOND))
```

**Sources.** D. V. Schroeder, *An Introduction to Thermal Physics* (2000), section 2.3, Table 2.2. Stanford Statistical Mechanics (Susskind), Lec. 1.
