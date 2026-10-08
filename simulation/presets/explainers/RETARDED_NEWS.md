**The question.** A charge of 1 nC, the mover, starts to move at t = 0, speeding up uniformly to 0.1 c within 1 ns. A second charge of 1 nC, the watcher, sits 1 m away along x. Tier 11a pushed the watcher at once; in our universe, when does the watcher first feel the start, and what does it feel then?

**The calculator's answer.** News of the start leaves at c, so it needs 1 m / c = **3.33564 ns** to arrive. Until then the watcher feels Coulomb's push from the mover's old place, k q² / r² = 8.98755 nN along x, with no y part. After it, the push gains a y part from the acceleration's pulse. Its size is estimated from the far field of an accelerated charge, E = −q a⊥ / (4π ε₀ c² r), with a = 0.1 c / 1 ns = 2.99792 × 10¹⁶ m/s² and r the distance from the mover's place when the news left, which the run reads at 3.4 ns as r = 1.000000002 m (the news left at t_r = 64.359 ps): k q² a / (c² r) = **2.99792 nN**. That is a first-order estimate, which leaves out the corrections of relative size v / c = 0.1 and the near field.

**In the scene.** The scene's electromagnetic field is the retarded one (`scene.set_field_formulation("retarded")`, A11.49): Liénard and Wiechert's field of each charge from its place when its news left. Both charges are driven, their motion given and their forces read (A11.53). The **Watcher** marks the second charge. The scene steps every 0.1 ns and stops at 5 ns. `readings.propagation` gives the electromagnetic force a row of its own: in the retarded formulation it assumes no action at once, so the row is not flagged; light crosses the largest separation, 1 m, in 3.33564 ns, and the crossing ratio, 0.1, is the mover's speed over c.

**Look.**

*t = 0 and 1 ns.* The force on the watcher is (8.98755, 0) nN, Coulomb's from the mover's old place. At 1 ns the mover has gone 1.499 cm, and the watcher has heard nothing of it.

*t = 3.3 ns.* Still (8.98755, 0) nN, 36 ps before the news is due. The mover, whose own field comes from the watcher at rest, already feels a y push of 0.7465 nN, because the watcher's field is Coulomb's at the mover's place now: the two forces do not cancel, and the difference is paid by field momentum (see [The third law fails and the field pays](preset:THIRD_LAW_FAILS_AND_THE_FIELD_PAYS)).

*t = 3.4 ns.* The news has arrived, sent at t_r = 64.359 ps from r = 1.000000002 m: the force on the watcher is (8.98698, −3.05632) nN. The y part, 3.05632 nN, is within 1.9% of the far-field estimate of 2.99792 nN above.

*t = 5 ns.* (8.78935, −1.18574) nN: the pulse has passed, and what is left is the field of a charge moving on at 0.1 c, still read from its retarded place.

**What it shows.** Coulomb's push between two charges, acting at once, was the limit of a field whose news travels at c (spec A5). Its test is one ratio, the time light takes to cross the scene over the time the sources take to change; here the ratio is 0.1, and the instantaneous reading, outside its domain, would have had the watcher answer 3.3 ns early. The retarded field keeps the cause before the effect. The same scene in a universe without Maxwell's current is [What if Maxwell had not added his current](preset:WITHOUT_DISPLACEMENT_CURRENT); the same delay seen on the grid is [A sheet's field reaches 1 m away at 3.33564 ns](preset:SHEETS_IN_ONE_DIMENSION).

**Try.** Choose the instantaneous formulation: `readings.propagation` flags the row at once, naming A11.49 and A11.52, since light crosses the scene in a tenth of the time the charges take to change. Slow light to 10 m/s with [What if light crawled at 10 m/s](preset:SLOW_LIGHT_UNIVERSE): the same delay at human scale.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.0000000001", SECOND))
scene.set_field_formulation("retarded")
one_nC = decimal("0.000000001", COULOMB)
scene.add_driven_charge(
    "mover", one_nC, Starting((0.0, 0.0, 0.0), (0.0, 0.1 * LIGHT, 0.0), 1e-9)
)
scene.add_driven_charge("watcher", one_nC, Rest((1.0, 0.0, 0.0)))
zero_v, zero_a = decimal("0", METRE_PER_SECOND), decimal("0", METRE_PER_SECOND_SQUARED)
scene.add_object(
    "Watcher",
    x=Vector(decimal("1", METRE), decimal("0", METRE)),
    v=Vector(zero_v, zero_v),
    a=Vector(zero_a, zero_a),
)
scene.stop_at_time(decimal("0.000000005", SECOND))
```

**Sources.** J. D. Jackson, *Classical Electrodynamics*, 3rd ed. (1999), §14.1 (the Liénard–Wiechert fields and their radiation term, eq. 14.18); R. P. Feynman, R. B. Leighton and M. Sands, *The Feynman Lectures on Physics*, Vol. I, ch. 28 (electromagnetic radiation).
