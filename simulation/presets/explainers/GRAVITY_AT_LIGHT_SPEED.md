**The question.** Newton's pull acts at once. Two Suns of 1.989 × 10³⁰ kg circle their centre 1.496 × 10¹¹ m apart, Tier 5's binary. If the pull went at light's speed, as the field of a charge does, how late would each star feel the other, and what would the lateness do to the orbit? What has been measured of the pull's speed?

**The calculator's answer.** Light crosses 1.496 × 10¹¹ m in 499.0 s. The stars' separation changes in r / v_rel = 1.496 × 10¹¹ m / 42 128 m/s = 3.551 × 10⁶ s, so the crossing ratio is 499.0 s / 3.551 × 10⁶ s = **1.41 × 10⁻⁴**: small, and action at once holds to that share. Two measures of what it leaves out, both estimated (general relativity is beyond the engine): (v / c)² = 4.94 × 10⁻⁹ and G M / (r c²) = 1.97 × 10⁻⁸. A what if beside them: were the pull aimed at the other star's retarded place, as a charge's Coulomb push would be if its news were all that mattered, the separation of a circular binary would widen, to first order, by 4π v / c = **8.83 × 10⁻⁴** of itself each orbit (derived in the notes: 8π m₁m₂ V / ((m₁ + m₂)² c) for any two, 4π v / c for equal masses each at v). Laplace's own model, a fluid streaming toward the attracting body, brakes each body by a pull of the same size against its motion and would shrink an orbit by as much; in 1805 he found that at 7 × 10⁶ c it would make up the Moon's whole secular equation, and so bounded the speed from below.

**In the scene.** Gravitation on, the velocity Verlet step of one day, two bodies at ±7.48 × 10¹⁰ m moving at ±21 064 m/s across the line between them, stopped after 259 steps, one orbit. `readings.propagation` gives gravitation (A5.1) a row, kept, with the crossing ratio above and the two post-Newtonian sizes. The aberration estimate is in the row's own text, labelled a what if (A11.51): no pull in the engine goes to a retarded place.

**Look.**

*t = 0.* The row reads: gravitation (A5.1), crossing ratio 0.000141; (v / c)² = 4.94 × 10⁻⁹, G M / (r c²) = 1.97 × 10⁻⁸, estimated; the retarded-place what if, 4π v / c = 0.000883 an orbit, first order, estimated. Momentum, energy and angular momentum are kept.

*t = 22 377 600 s, 259 steps.* Star A stands at (−7.4789 × 10¹⁰, −1.28085 × 10⁹) m with velocity (360.6, −21 060.9) m/s: the orbit has closed to within the integrator's range, as Newton's pull at once makes it. A retarded pull would have left it 0.088% wider, 1.3 × 10⁸ m, by now.

**Against what was measured.** Two limits on the pull's speed are set beside the three pulls (`simulation/datasets/gravity_speed.py`, each read in its source). Laplace's, in the *Traité de mécanique céleste* IV (1805), Livre X, no. 22, bounds c / c_g of his fluid's pull below 1 / 7 × 10⁶ = 1.43 × 10⁻⁷ (no uncertainty or confidence stated; his own conclusion, 'au moins cent millions de fois', 10⁸ c, rests on his lunar theory taking almost all of the secular equation): Newton's pull at once (c / c_g = 0) is **allowed**; a pull to the retarded place at c (c / c_g = 1) is **excluded**, 7 × 10⁶ times over the limit, by analogy: its aberration is of the size of the fluid's. The binary neutron star merger GW170817 and its gamma-ray burst arrived 1.74 ± 0.05 s apart, and the speed of gravitational waves lies within −3 × 10⁻¹⁵ and +7 × 10⁻¹⁶ of c (Abbott et al., *Astrophys. J. Lett.* 848, L13, 2017, section 4.1: the distance taken at 26 Mpc, the lower end of its 90% credible interval, and the two signals assumed to leave 0 to 10 s apart): general relativity's waves at c (|c_g − c| / c = 0) are **allowed** by the larger side, 3 × 10⁻¹⁵. The two limits do not contradict each other: the first limits the speed of a pull aimed at a retarded place, the second the speed of waves of changing gravitation.

**What it shows.** The pull of two Suns at once is good to a ten-thousandth of their own time scale; the first correction is the field's own, of order (v / c)², and Newton's law is its limit. Laplace's argument bounds the pull's speed because a pull to the retarded place would be seen in the Moon's orbit; the resolution, by analogy with Heaviside's field of a charge in uniform motion ([The third law fails and the field pays](preset:THIRD_LAW_FAILS_AND_THE_FIELD_PAYS) shows the charges' version), is a field that points to the source's present place to first order, so that the aberration cancels (S. Carlip, *Phys. Lett. A* 267, 81, 2000).

**Try.** Change the stars' speed with the Bodies panel: the crossing ratio follows v / c. Set the stars 100 times closer on a circular orbit: their speed rises 10-fold, and so does the ratio, which is v_rel / c. Compare with the contact version of the same lesson, [A push down a long rod takes time](preset:PUSH_A_LONG_ROD), where the carrier is sound and the ratio is not small at all.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("86400", SECOND))
scene.set_integrator("velocity verlet")
scene.set_gravitation(True)
for name, side in (("Star A", "-"), ("Star B", "")):
    scene.add_body(
        name,
        x=Vector2(decimal(side + "7.48e10", METRE), 0.0 * METRE),
        v=Vector2(0.0 * METRE_PER_SECOND, decimal(side + "21064", METRE_PER_SECOND)),
        mass=decimal("1.989e30", KILOGRAM),
    )
scene.stop_at_time(decimal("22377600", SECOND))
```

**Sources.** P.-S. Laplace, *Traité de mécanique céleste*, Vol. IV (1805), Livre X, ch. VII, no. 22, pp. 325-326 (the bound, read in the scan at archive.org, traitdemcaniquec04lapl); B. P. Abbott et al., *Astrophys. J. Lett.* 848, L13 (2017); S. Carlip, "Aberration and the speed of gravity", *Phys. Lett. A* 267, 81 (2000), arXiv gr-qc/9909087; J. D. Jackson, *Classical Electrodynamics*, 3rd ed. (1999), §11.10 (the field of a uniformly moving charge).
