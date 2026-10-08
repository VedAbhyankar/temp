### The question

Thermodynamics speaks of a gas's pressure and of the number of molecules in half a room as fixed numbers. They are averages over molecules that move at random. How large are the fluctuations about them, and why does thermodynamics never see them?

### The calculator's answer

In Ehrenfest's urns each ball is in urn A with chance 1/2, independently, so the count n is binomial: mean N/2, variance N/4, spread √N/2. The spread of the share n/N is therefore

    σ(n/N) = 1/(2√N):

16 percent for 10 balls, 5 percent for 100, 1.6 percent for 1000, and 6 × 10⁻¹³ for a mole, 6 × 10²³. The relative fluctuation falls as one over the square root of the number of parts.

### In the scene

Three pairs of urns of 10, 100 and 1000 balls, each started even, seeds 1, 2 and 3. The urns of 10 and 100 move one ball a tick, the urns of 1000 move ten, so each relaxes in about N/(2 × moves) = 5, 50 and 50 ticks. The scene stops after 20 000 ticks.

### Look

At t = 20000 s, over each run's second half:

| Balls | Mean n | Spread | Spread of n/N | Expected |
|---|---|---|---|---|
| 10 | 4.970 ± 0.049 | 1.561 | 15.6 percent | 15.8 percent |
| 100 | 50.25 ± 0.46 | 4.852 | 4.9 percent | 5.0 percent |
| 1000 | 499.8 ± 1.7 | 17.03 | 1.7 percent | 1.6 percent |

Each mean agrees with N/2 within one standard error.

### What it shows

The fluctuations grow as √N while the mean grows as N, so their share shrinks. A thermodynamic quantity is an average over so many parts that its fluctuation lies below every instrument. Near a critical point, where the parts move together, the fluctuations grow large again, and the light scattered by them turns carbon dioxide milky (critical opalescence).

### Try

Add urns of 10 000 balls moving 100 a tick: their share wanders by 0.5 percent.

### Build it yourself

```python
scene.set_step_size(decimal("1", SECOND))
for count, seed, moves in ((10, 1, 1), (100, 2, 1), (1000, 3, 10)):
    scene.add_urns(f"{count} balls", count, count // 2, seed=seed, moves=moves)
scene.stop_at_time(decimal("20000", SECOND))
```

### Sources

P. and T. Ehrenfest, *Physikalische Zeitschrift* 8, 311 (1907). MIT 8.333 Statistical Mechanics I (Kardar), Lec. 5 (the central limit theorem). Stanford Statistical Mechanics (Susskind), Lec. 6 (fluctuations).
