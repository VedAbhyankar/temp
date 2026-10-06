**The question.** Nikolaus Otto's petrol engine of 1876 compresses its charge, burns it at the smallest volume, lets it expand and exhausts it. Its ideal cycle has no isotherm at all. What sets its efficiency?

**The calculator's answer.** Otto's cycle has four legs (A12.71, A12.72): adiabatic compression by the ratio r = L_max/L_min, heating at the smallest volume to T₃, adiabatic expansion, and cooling at the largest volume back to T₁. On an adiabat T L^(γ−1) is kept, so the two adiabats multiply every temperature by the same factor r^(γ−1), and the heats at fixed volume stand in that ratio:

    η = 1 − Q_c/Q_h = 1 − (T₄ − T₁)/(T₃ − T₂) = 1 − r^(1−γ).

The temperatures drop out. For this cylinder's gas, γ = 3 and r = 2: η = 1 − 2⁻² = **0.75**. With T₁ = 300 K and T₃ = 2400 K, compression reaches T₂ = 300 × 4 = 1200 K and expansion ends at T₄ = 600 K; the heating takes in Q_h = ½ N k (2400 − 1200) K = 8.284 × 10⁻¹⁸ J for 1000 atoms.

**In the scene.** One engine of 1000 argon atoms, seed 1, between 1 µm and 2 µm, its piston at 3.5 m/s. The heating is a stay of 0.320 µs against a bath at 2400 K, standing for the burning charge; the exhaust is a stay against a bath at 300 K. A turn lasts 1.212 µs, and the scene stops at 4.9 µs, after four turns.

**Look.**

*t = 1.21 µs.* The first turn: Q_h = 7.145 × 10⁻¹⁸ J, short of 8.284 × 10⁻¹⁸ J because 40 crossings leave the gas below 2400 K; W = 5.358 × 10⁻¹⁸ J; efficiency **0.7498**.

*t = 4.9 µs.* The four turns read 0.7498, 0.7500, 0.7503 and 0.7498, a mean of **0.74998 ± 0.0001**: 0.23 standard errors from 0.75. Carnot's bound between the same baths is 1 − 300/2400 = 0.875.

**What it shows.** Otto's efficiency depends on the compression ratio and γ alone. The heat each turn takes in varies by 13 percent from turn to turn, and the efficiency does not move from 0.750 in its fourth place: on a slow stroke along one axis each atom keeps v L, so every atom's energy is multiplied by r² on compression and divided by r² on expansion, whatever energy it carries. Real engines run with air, γ = 1.4, for which r = 2 gives 0.24; their compression ratios of 8 to 12 are limited by the knocking of the charge. The cycle falls below Carnot's 0.875 because its heat enters between 1200 K and 2400 K and leaves between 600 K and 300 K: across temperature differences.

**Try.** A ratio of 3 with T₃ = 5400 K: η = 1 − 1/9 = 0.889. A ratio of 4 with T₃ = 2400 K is refused: compression alone reaches 4800 K, and the heating would cool.

**Build it yourself.**

```python
scene.set_step_size(decimal("1e-8", SECOND))
scene.add_heat_engine("Otto engine", "otto", decimal("2400", KELVIN), decimal("300", KELVIN),
                      decimal("1e-6", METRE), decimal("2e-6", METRE),
                      decimal("3.5", METRE_PER_SECOND), count=1000, seed=1)
scene.stop_at_time(decimal("4.9e-6", SECOND))
```

**Sources.** N. A. Otto, German patent 532 (1877). MIT 8.333 Statistical Mechanics I (Kardar), Lec. 2.
