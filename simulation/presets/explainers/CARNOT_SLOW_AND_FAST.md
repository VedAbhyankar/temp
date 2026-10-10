**The question.** Carnot's efficiency belongs to an engine whose piston moves infinitely slowly, and such an engine delivers no power. What does a real engine trade when it runs faster?

**The calculator's answer.** The quasi-static cycle between 600 K and 300 K, from 1 µm to 2 µm, gives efficiency 0.5 at any piston speed; its path is 3.657 µm a turn, so a piston at speed u turns once in 3.657 µm / u. At finite speed the gas on the hot isotherm lags the bath and the gas on the cold isotherm leads it. The lag grows with u divided by the atoms' thermal speed, 250 m/s at 300 K, and each lag costs work.

**In the scene.** Three Carnot engines of 400 argon atoms, seeds 1, 2 and 3, with pistons at 35, 7 and 1.4 m/s: 14, 2.8 and 0.56 percent of the thermal speed. A turn lasts 0.104 µs, 0.522 µs and 2.612 µs. The scene stops at 7.9 µs, after 75, 15 and 3 turns.

**Look.**

*t = 7.9 µs.* The fast engine's 75 turns average an efficiency of **0.276 ± 0.012**, 19 standard errors below 0.5, and a power of 3.3 × 10⁻¹² W. The middling engine's 15 turns average **0.437 ± 0.011**, 5.5 standard errors below 0.5. The slow engine's 3 turns average **0.497 ± 0.043**: it agrees with Carnot's figure, at a power near 4 × 10⁻¹³ W, an eighth of the fast engine's.

**What it shows.** Efficiency and power pull against each other. A quasi-static cycle is the limit of a slower and slower piston: it reaches Carnot's efficiency and delivers its work in an infinite time. Engines built to deliver power run at a finite speed and lose efficiency. The fast engine's 0.28 lies near 1 − √(T_c/T_h) = 0.293, Curzon and Ahlborn's efficiency at greatest power for an engine whose heat crosses finite conductances; [Three power stations and Carnot's bound](preset:POWER_STATIONS) sets that formula beside real plants. The molecular engine is a different model of the losses, and the nearness here is one point, unproven as a law.

**Try.** Add an engine at 70 m/s: its turns waste still more heat. Give the slow engine 2000 atoms: its standard error falls as one over the square root of the atom count.

**Build it yourself.**

```python
scene.set_step_size(decimal("1e-8", SECOND))
for name, speed, seed in (("Fast, 35 m/s", "35", 1), ("Middling, 7 m/s", "7", 2),
                          ("Slow, 1.4 m/s", "1.4", 3)):
    scene.add_heat_engine(name, "carnot", decimal("600", KELVIN), decimal("300", KELVIN),
                          decimal("1e-6", METRE), decimal("2e-6", METRE),
                          decimal(speed, METRE_PER_SECOND), count=400, seed=seed)
scene.stop_at_time(decimal("7.9e-6", SECOND))
```

**Sources.** F. L. Curzon and B. Ahlborn, *American Journal of Physics* 43, 22 (1975). MIT 8.333 Statistical Mechanics I (Kardar), Lec. 2.
