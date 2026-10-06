**The question.** A cylinder holds 1000 argon atoms. Its end wall can be touched to a bath at 600 K or to one at 300 K, or left insulating, and a piston closes its other end. Worked round Carnot's cycle, what share of the heat the hot bath gives can the atoms turn into work on the piston?

**The calculator's answer.** The cylinder's atoms move along one axis. Two equal point atoms that meet on a line exchange velocities, so the gas is ideal with one quadratic term per atom: U = ½ N k T and P L = N k T, with γ = 1 + 2/f = 3 (A12.74). Carnot's cycle has four legs (A12.71):

1. isothermal expansion at T_h = 600 K from L₁ = 1 µm to L₂ = 2 µm: the gas takes in Q_h = N k T_h ln(L₂/L₁) = 1000 × 1.380649 × 10⁻²³ J/K × 600 K × 0.693147 = **5.742 × 10⁻¹⁸ J**;
2. adiabatic expansion, T L² kept, from 600 K to 300 K: L₃ = L₂ √2 = 2.828 µm;
3. isothermal compression at T_c = 300 K to L₄ = L₁ √2 = 1.414 µm: the gas gives out Q_c = N k T_c ln 2 = 2.871 × 10⁻¹⁸ J;
4. adiabatic compression back to 1 µm and 600 K.

The net work is Q_h − Q_c = 2.871 × 10⁻¹⁸ J, and the efficiency W/Q_h = 1 − T_c/T_h = **0.5**, the sum of the legs and the closed form agreeing within 6 × 10⁻¹⁵. The legs' entropy changes, N k ln 2 and −N k ln 2, sum to zero: Clausius's integral of dQ/T over a reversible cycle.

**In the scene.** One heat engine of 1000 argon atoms (39.948 Da), drawn at 600 K from seed 1. The piston moves at 1.75 m/s, 0.7 percent of the atoms' thermal speed √(kT_c/m) = 250 m/s, so a turn lasts 3.657 µm / 1.75 m/s = 2.090 µs. The scene steps every 10 ns and stops at 8.4 µs, after four turns.

**Look.**

*t = 2.09 µs.* The first turn ends. The atoms did W = 2.358 × 10⁻¹⁸ J on the piston and took Q_h = 5.215 × 10⁻¹⁸ J from the hot bath: efficiency 0.452.

*t = 4.18 µs.* The second turn: W = 2.709 × 10⁻¹⁸ J, Q_h = 5.556 × 10⁻¹⁸ J, efficiency 0.488. The third and fourth give 0.476 and 0.493.

*t = 8.4 µs.* The mean of the four turns is **0.477 ± 0.009**, 2.55 standard errors below 0.5: it agrees with the quasi-static cycle. The books of the first law read dU = 1.116090336 × 10⁻¹⁹ J and Q − W = 1.116090336 × 10⁻¹⁹ J, equal within a rounding bound of 1.1 × 10⁻²⁹ J (A12.73).

**What it shows.** Carnot's efficiency is a property of the two temperatures alone: no working substance and no mechanism enters 1 − T_c/T_h. A gas of real molecules, each rebound counted, reaches it as the piston slows. At 1.75 m/s the atoms lag the bath a little: on the hot isotherm each atom loses 2mu v at every rebound from the receding piston, so the gas expands a few kelvin below 600 K and is compressed a few kelvin above 300 K. Both lags cost work, and the four turns fall short of 0.5 by about 2 percent.

**Try.** Slow the piston to 0.35 m/s: the turns come closer to 0.5, each turn takes five times as long. Raise the hot bath to 900 K: Carnot's figure becomes 2/3, and L₃ = L₂ √3. [Slow is efficient, fast is powerful](preset:CARNOT_SLOW_AND_FAST) sets three speeds side by side.

**Build it yourself.**

```python
scene.set_step_size(decimal("1e-8", SECOND))
scene.add_heat_engine("Carnot engine", "carnot", decimal("600", KELVIN),
                      decimal("300", KELVIN), decimal("1e-6", METRE), decimal("2e-6", METRE),
                      decimal("1.75", METRE_PER_SECOND), count=1000, seed=1)
scene.stop_at_time(decimal("8.4e-6", SECOND))
```

**Sources.** S. Carnot, *Réflexions sur la puissance motrice du feu* (1824). R. Clausius, *Annalen der Physik* 93, 481 (1854). MIT 8.333 Statistical Mechanics I (Kardar), Lec. 2 (the second law, Carnot engines); Stanford Statistical Mechanics (Susskind), Lec. 4.
