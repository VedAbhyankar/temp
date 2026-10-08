**The question.** Ampère's law of 1826 says that the loop integral of B round any closed curve is μ₀ times the current through it. In 1861 to 1865 Maxwell asked which current. A wire charges a capacitor: draw a loop round the wire, and span it with a flat disc that the wire crosses, and the law gives μ₀ I. Span the same loop with a surface that bulges between the plates, where no wire passes, and it gives zero. One loop, one B, two answers. What does B round the gap do?

**The calculator's answer.** Charge is conserved, so the current I that arrives at a plate is the rate dQ/dt at which its charge grows, and by Gauss's law the flux of E out of the plate grows at I / ε₀. Maxwell added the term that makes the law agree with both:

∮ B · dl = μ₀ (I + ε₀ dΦ_E/dt),

Φ_E the flux of E through the surface the loop bounds. Through the flat disc round the wire the conduction current carries the law; through a surface in the gap the displacement current ε₀ dΦ_E/dt carries it, and the two surfaces give one value. On a Yee grid the Ampère-Maxwell half-step is this law on every cell (A11.33): the change of E on a patch is S times the circulation of c B round it less the current's kicks. Summed over a patch, the curls inside cancel in pairs and leave the loop round its edge, so the grid's circulation equals μ₀ (I + ε₀ dΦ_E/dt) through the patch to the rounding.

**In the scene.** Space, a box of 20 × 20 × 20 cells of 1 cm with conducting walls, stepped at S = 0.5, dt = 16.678 ps. A wire runs up the box's axis from wall to wall, carrying I = (1 A) sin(ωt) with ω = π × 10⁸ rad/s, 50 MHz, as current elements of 0.01 A m on every cell but two: the gap between z = 9 cm and 11 cm, whose faces are the plates. The wire's ends meet the walls, which carry the return current. The current starts at zero and rises to 1 A at a quarter period, 5 ns; a plate's charge is (1 − cos ωt)/ω × 1 A, 3.18 nC at 5 ns. Two square loops of 7 cm a side lie across the axis: one at z = 4.5 cm round the wire, one at z = 9.5 cm in the gap. `capacitor_loops` reads each loop's circulation of B from the grid, the conduction current through its flat patch from the sources, and the displacement current from the change of E over the grid's last step. The **Gap** marks the gap's centre.

**Look.**

*t = 0.98 ns, step 59.* The current is 0.302 A. Round the wire, B's circulation is 3.410 × 10⁻⁷ T m; Ampère's μ₀ I is 3.792 × 10⁻⁷ T m, and Maxwell's μ₀ (I + ε₀ dΦ/dt) is 3.410 × 10⁻⁷ T m, with a displacement current of −0.030 A through the patch: the field leaving the lower plate turns back down through it. Round the gap the circulation is 2.620 × 10⁻⁷ T m. Ampère's law, with the conduction current through the flat patch zero to 1.3 × 10⁻¹⁶ A, asks zero; Maxwell's, with a displacement current of 0.209 A, asks 2.620 × 10⁻⁷ T m.

*t = 2.49 ns, step 149.* The current is 0.702 A. Round the wire: 8.589 × 10⁻⁷ T m, against Ampère's 8.821 × 10⁻⁷ and Maxwell's 8.589 × 10⁻⁷. Round the gap: 6.832 × 10⁻⁷ T m, against Ampère's zero and Maxwell's 6.832 × 10⁻⁷, a displacement current of 0.544 A.

*t = 4.99 ns, step 299.* The current is 1.000 A. Round the wire: 1.1813 × 10⁻⁶ T m, against Ampère's 1.2566 × 10⁻⁶ and Maxwell's 1.1813 × 10⁻⁶. Round the gap: 9.307 × 10⁻⁷ T m, against Ampère's zero and Maxwell's 9.307 × 10⁻⁷, a displacement current of 0.741 A. The grid's rounding radius is 1.8 × 10⁻³ V/m on fields up to 7.5 × 10⁵ V/m.

**What it shows.** B curls round the gap where no charge moves, and Ampère's law, which counts only moving charge, cannot say why. With Maxwell's term every loop agrees: round the gap 0.741 A of displacement current crosses the 7 cm patch, three quarters of the 1 A; the rest of the field between the plates bulges out beyond the loop and crosses it outside. Round the wire Ampère misses by 6%, the plate's field returning through the patch as −0.060 A of displacement current. The same term lets a change in E make B where no current flows, and so lets the two curls pass a wave along (see [Without Maxwell's current](preset:WITHOUT_DISPLACEMENT_CURRENT)).

**Try.** Widen the loops: the gap's displacement current approaches 1 A and the wire's Ampère value approaches μ₀ I. Raise the frequency toward the box's own resonance, near 1 GHz: the field no longer follows the current at once, and the loops' readings swing as the box rings.

**Build it yourself.**

```python
scene.set_axes(3)
scene.set_step_size(decimal("0.0000000001", SECOND))
scene.add_field_grid("box", cells=(20, 20, 20), cell=decimal("0.01", METRE), courant=0.5,
                     boundary="conducting")
for k in range(20):
    if k in (9, 10):
        continue
    scene.add_field_source(f"wire {k}", "box", "oscillating", (0.1, 0.1, 0.005 + 0.01 * k), 2,
                           decimal("0.01", AMPERE * METRE),
                           angular_frequency=decimal("314159265.3589793", SECOND**-1))
scene.add_object("Gap", x=Vector(decimal("0.1", METRE), decimal("0.1", METRE), decimal("0.1", METRE)),
                 v=Vector(*(decimal("0", METRE_PER_SECOND) for _ in range(3))),
                 a=Vector(*(decimal("0", METRE_PER_SECOND_SQUARED) for _ in range(3))))
scene.stop_at_time(decimal("0.000000005", SECOND))
```

**Sources.** A.-M. Ampère, *Mémoire sur la théorie mathématique des phénomènes électrodynamiques uniquement déduite de l'expérience* (1826); J. C. Maxwell, "On physical lines of force", *Phil. Mag.* 21 and 23 (1861 to 1862), Part III; J. C. Maxwell, "A dynamical theory of the electromagnetic field", *Phil. Trans. R. Soc.* 155, 459–512 (1865); K. S. Yee, *IEEE Trans. Antennas Propag.* 14, 302 (1966).
