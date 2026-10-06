**The question.** Robert Stirling's engine of 1816 joins two isotherms by heating and cooling at fixed volume. Between 600 K and 300 K, what is its efficiency, and what does Stirling's regenerator, a mesh that stores the heat between strokes, change?

**The calculator's answer.** For a gas of one quadratic term per atom, 1000 atoms, between L₁ = 1 µm and L₂ = 2 µm (A12.71, A12.72):

| Leg | Heat taken in |
|---|---|
| isothermal expansion at 600 K | N k T_h ln 2 = 5.742 × 10⁻¹⁸ J |
| cooling to 300 K at 2 µm | −½ N k (T_h − T_c) = −2.071 × 10⁻¹⁸ J |
| isothermal compression at 300 K | −N k T_c ln 2 = −2.871 × 10⁻¹⁸ J |
| heating to 600 K at 1 µm | +2.071 × 10⁻¹⁸ J |

The net work is 2.871 × 10⁻¹⁸ J. Without a regenerator the hot bath supplies both heatings, Q_h = 7.813 × 10⁻¹⁸ J, and

    η = (T_h − T_c) ln r / (T_h ln r + ½ (T_h − T_c)) = 207.9 / 565.9 = **0.367**.

With an ideal regenerator the heat given out in the cooling is stored and given back in the heating, so Q_h = 5.742 × 10⁻¹⁸ J and η = 1 − T_c/T_h = **0.5**, Carnot's figure.

**In the scene.** One engine of 1000 argon atoms, seed 1, its piston at 1.75 m/s on the isotherms. Each leg at fixed volume is a stay of 40 crossings of the 2 µm cylinder at 250 m/s, 0.320 µs, with the end wall the bath that heats or cools. A turn lasts 1.783 µs; the scene stops at 7.2 µs, after four turns.

**Look.**

*t = 1.78 µs.* The first turn: W = 2.628 × 10⁻¹⁸ J, Q_h = 7.258 × 10⁻¹⁸ J, efficiency 0.362.

*t = 7.2 µs.* The four turns give 0.362, 0.360, 0.381 and 0.363, a mean of **0.3665 ± 0.0049**: 0.20 standard errors from 0.367, and 27 below Carnot's 0.5.

**What it shows.** An engine reaches Carnot's efficiency only if every heat it takes in is taken at the hot bath's temperature and every heat it gives out at the cold's. The heating at fixed volume takes heat across a temperature difference: the gas at 300 K touches the bath at 600 K, and the entropy made there is lost work. Stirling's regenerator gives that heat back inside the engine, so the heat crossing to the baths crosses at their own temperatures.

**Try.** Widen the stroke to 4 µm: ln r grows from 0.693 to 1.386, the isotherms outweigh the heatings, and η rises to 0.42. Run [An engine made of molecules](preset:CARNOT_ENGINE) between the same baths to see 0.5 reached.

**Build it yourself.**

```python
scene.set_step_size(decimal("1e-8", SECOND))
scene.add_heat_engine("Stirling engine", "stirling", decimal("600", KELVIN),
                      decimal("300", KELVIN), decimal("1e-6", METRE), decimal("2e-6", METRE),
                      decimal("1.75", METRE_PER_SECOND), count=1000, seed=1)
scene.stop_at_time(decimal("7.2e-6", SECOND))
```

**Sources.** R. Stirling, British patent 4081 (1816). MIT 8.333 Statistical Mechanics I (Kardar), Lec. 2.
