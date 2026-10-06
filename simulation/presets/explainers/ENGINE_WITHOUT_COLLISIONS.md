### The question

Suppose argon atoms passed through one another as if each were alone in the cylinder. A piston would still push them, and a hot wall would still heat them. Would Carnot's engine still run?

### The calculator's answer

Carnot's cycle for argon in three axes is built for an equilibrated gas: three quadratic terms per atom, γ = 5/3, and on an adiabat T L^(2/3) is kept. Between 600 K and 300 K, from 1 µm to 2 µm, the adiabatic expansion runs to L₃ = 2 × 2^(3/2) = 5.657 µm and the isothermal compression to L₄ = 2.828 µm. Its efficiency is 0.5 (A12.71, A12.72).

Atoms that never meet obey a different rule. The piston moves along one axis, so it changes only the motion along it; on a slow stroke each atom keeps v_x L, and the temperature along the axis follows T_x L², with γ = 3, while the motion across the axis keeps its temperature (A12.74). The adiabatic expansion by 2.83 cools the motion along the axis by 8, from 600 K to 75 K, and leaves the motion across it at 600 K.

### In the scene

One engine of 1000 argon atoms in three axes, its atoms never meeting, seed 1, its piston at 3.5 m/s. A turn lasts 2.661 µs; the scene stops at 8.0 µs, after three turns.

### Look

At t = 2.66 µs s, the first turn: the gas takes 4.576 × 10⁻¹⁸ J from the hot bath, gives 4.549 × 10⁻¹⁸ J to the cold one, and the piston does 8.664 × 10⁻¹⁸ J of work on the gas. The efficiency is −1.89.

At t = 5.32 µs s, the second turn: the hot bath receives 3.874 × 10⁻¹⁸ J, the cold bath 5.027 × 10⁻¹⁸ J, and the piston supplies 7.864 × 10⁻¹⁸ J. The third turn is alike.

At t = 8.0 µs s, the gas reads 572 K along the axis and 601 K across it. The first law balances: dU = Q − W = −8.92452433 × 10⁻¹⁹ J, within a rounding bound of 10⁻²⁹ J.

### What it shows

The engine has become a heater: work goes in, and both baths are warmed. The adiabats were cut for a gas that shares its energy among three axes, and these atoms share nothing. Each bath meets a gas whose motion along the axis is far from the bath's temperature: the compressed gas arrives at the hot wall with its motion along the axis near 2400 K, and gives heat to the hot bath. Collisions are what make a gas one system with one temperature; equipartition, and with it γ = 5/3 for argon, is their work. In our universe a gas compressed along one axis shares the energy with the others within a few collision times, and Carnot's cycle closes.

### Try

Set the atoms in one axis: the same cylinder runs as [An engine made of molecules](preset:CARNOT_ENGINE), with γ = 3 matching the atoms' own rule, and the engine works again.

### Build it yourself

```python
scene.set_step_size(decimal("1e-8", SECOND))
scene.add_heat_engine("Molecules that never meet", "carnot", decimal("600", KELVIN),
                      decimal("300", KELVIN), decimal("1e-6", METRE), decimal("2e-6", METRE),
                      decimal("3.5", METRE_PER_SECOND), count=1000, axes=3, seed=1)
scene.stop_at_time(decimal("8.0e-6", SECOND))
```

### Sources

J. C. Maxwell, 'Illustrations of the dynamical theory of gases', "Philosophical Magazine" 19, 19 (1860). MIT 8.333 Statistical Mechanics I (Kardar), Lec. 7 (the approach to equilibrium).
