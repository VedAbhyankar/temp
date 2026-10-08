**The question.** In 1686 Leibniz put a case to the followers of Descartes. Lifting one pound four feet takes as much as lifting four pounds one foot, and a body that falls from a height arrives able to climb back to it. So one pound fallen four feet (A) and four pounds fallen one foot (B) arrive with equal force. Descartes measured force by the quantity of motion, mass times speed. Do A and B arrive with equal m v?

**The calculator's answer.** A body falling from rest through a height h arrives at v = √(2gh), Galileo's result. In the Earth's pull at its mean radius, g = 9.82022 m/s² (the planet's G M over R²), with the international pound, 0.45359237 kg, and foot, 0.3048 m, standing for Leibniz's:

- A: m = 0.45359237 kg, h = 1.2192 m, v = √(2 × 9.82022 × 1.2192) = 4.89343 m/s;
- B: m = 1.81436948 kg, h = 0.3048 m, v = √(2 × 9.82022 × 0.3048) = 2.44671 m/s.

Four times the height gives twice the speed. The quantities of motion are m v = 2.21962 and 4.43924 kg m/s, in the ratio 1 : 2. The products m v² are 10.8616 and 10.8616 kg m²/s², equal; each is twice m g h, the work done in lifting it. The pound and the foot cancel from both ratios, so the verdict holds in Leibniz's units as in these.

**In the scene.** A plane, the Earth's pull on (`set_planet("earth")`), stepped every 0.1 ms. **A**, 0.45359237 kg, starts at rest 1.2192 m up; **B**, 1.81436948 kg, at rest 0.3048 m up, 0.5 m to the side. Two watches ask when each reaches the ground, y = 0; the scene stops when A lands.

**Look.**

*t = 0.2492 s.* B lands, in a window 0.2491 to 0.2493 s that holds the calculator's 0.249151 s: validated. At the step that notices it B moves at 2.4472 m/s, the speed 0.05 ms after landing, 0.02 % above √(2gh) = 2.44671 m/s. Its m v is 1.81437 × 2.4472 = 4.4401 kg m/s. A is still 0.914 m up, moving at the same 2.4472 m/s: both have fallen 0.3048 m.

*t = 0.4984 s.* A lands, in a window 0.4983 to 0.4985 s holding the calculator's 0.498301 s. It moves at 4.8944 m/s at the step that notices it, 0.02 % above 4.89343 m/s for the same reason. Its m v is 0.45359 × 4.8944 = 2.2201 kg m/s, half of B's. Its m v² is 0.45359 × 4.8944² = 10.866 kg m²/s², and B's was 1.81437 × 2.4472² = 10.866 kg m²/s²: equal, and the readings' 0.04 % above 10.8616 is the step's lateness alone. The Readings panel keeps the two bodies' mechanical energy at 10.8616 J at the start, in the run's ranges throughout.

**What it shows.** Two motions that can do the same work, raising a pound four feet or four pounds one foot, carry quantities of motion in the ratio 1 : 2 and equal m v². Leibniz called m v² the living force, *vis viva*. The dispute that followed over which was the true measure of force ran for half a century; d'Alembert (1743) called it a dispute of words. A force acting for a time changes m v (Tier 4); a force acting through a distance changes ½ m v² (Tier 3). Both are kept, each in its own sense, and neither is the force.

**Try.** Lift B to 0.6096 m, two feet: it lands at 3.46 m/s with m v² twice A's. Turn the planet off and set a uniform g of 9.8 m/s²: the speeds fall by 0.1 % and the m v² by 0.2 %, and the ratios stay 1 : 2 and 1 : 1.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.0001", SECOND))
scene.set_planet("earth")
zero = 0.0 * METRE_PER_SECOND
light = scene.add_body(
    "A: one pound from four feet",
    x=Vector2(0.0 * METRE, decimal("4", DIMENSIONLESS) * FOOT),
    v=Vector2(zero, zero),
    mass=POUND,
)
heavy = scene.add_body(
    "B: four pounds from one foot",
    x=Vector2(decimal("0.5", METRE), FOOT),
    v=Vector2(zero, zero),
    mass=decimal("4", DIMENSIONLESS) * POUND,
)
scene.watch_position(heavy.id, 0.0 * METRE, axis=1)
scene.stop_when(scene.watch_position(light.id, 0.0 * METRE, axis=1))
```

**Sources.** G. W. Leibniz, "Brevis demonstratio erroris memorabilis Cartesii", *Acta Eruditorum* (March 1686), pp. 161 to 163 (the one pound and four feet, the four pounds and one foot); J. le R. d'Alembert, *Traité de dynamique* (1743), preface; the international yard and pound agreement of 1959 (the pound and the foot, exact); MIT 8.01 Fall 1999 (Lewin), Lec. 11 (work and kinetic energy). Leibniz's figures are the pounds and feet; the international units stand for his.
