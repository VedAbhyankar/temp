### The question

Two clocks stand 22.5 m apart in the Earth's field. Does the upper one tick faster, and by how much? In 1960 Pound and Rebka sent gamma rays up the tower of Harvard's Jefferson Laboratory and measured the shift of their frequency at the top (Phys. Rev. Lett. 4, 337).

### The calculator's answer

A clock at rest where the potential is Φ runs at dτ/dt = √(1 + 2Φ/c²), which to the first order is 1 + Φ/c². With Φ = -G M / r, the upper clock gains on the lower by

    (Φ_top - Φ_bottom)/c² = G M h / (R (R + h) c²)

with G M = 3.986004418 × 10¹⁴ m³/s² (Tier 5's Earth), R = 6 371 008.8 m, h = 22.5 m and c = 299 792 458 m/s. This is 2.45845 × 10⁻¹⁵, the fractional shift of gh/c² with g = G M/R² = 9.82 m/s². The first-order remainder of the ratio is at most 1.5 × 10⁻¹⁸ (A15a.3), a thousandth of the shift.

Tier 13b's clocks give no shift at all: each clock's rate depends on its speed alone, and both are at rest.

### In the scene

Two massless clocks are held at 6 371 008.8 m and 6 371 031.3 m from the Earth's centre, at rest, with no acceleration, in a relativistic scene that stands on the Earth (set_planet "earth"). The scene steps every 0.1 s for 1 s. Each clock counts its own time, and the readings are compared with Pound and Rebka's measurement.

### Look

At t = 1.0 s, both clocks read 1.0 s. The scene's clocks differ by zero: Tier 13b's answer, 9.9σ from the measurement of 2.57 × 10⁻¹⁵ with σ = 0.26 × 10⁻¹⁵.

The weak-field clock gives 2.45845 × 10⁻¹⁵, which agrees with the measurement at 0.43σ. The 1965 ratio of measured to predicted shift, 0.9990 ± 0.0076 (Pound and Snider, Phys. Rev. 140, B788; the figure is to be verified against the paper), lies 0.13σ from 1.

### What it shows

Gravity alters a clock's rate through the potential at its place. Over 22.5 m the alteration is 2.5 parts in 10¹⁵. The flat clocks of Tier 13b are the limit Φ → 0.

### Try

Load [GPS: the height gains and the speed loses](preset:GPS_CLOCKS), which uses the same weak field at satellite height. The shift grows with the height h to first order: at 100 m it is 1.09 × 10⁻¹⁴, about 4.4 times the 22.5 m shift, from G M h / (R (R + h) c²).

### Build it yourself

    scene.set_axes(2)
    scene.set_step_size(decimal("0.1", SECOND))
    scene.set_relativity(True)
    scene.set_planet("earth")
    scene.add_object("Bottom clock", Vector2(ZERO, EARTH_RADIUS), STILL, NO_ACCELERATION)
    scene.add_object("Top clock", Vector2(ZERO, EARTH_RADIUS + TOWER), STILL, NO_ACCELERATION)
    scene.stop_at_time(decimal("1", SECOND))

### Sources

R. V. Pound and G. A. Rebka, "Apparent weight of photons", Phys. Rev. Lett. 4, 337 (1960), https://doi.org/10.1103/PhysRevLett.4.337. The measured shift (2.57 ± 0.26) × 10⁻¹⁵ and the prediction 2.46 × 10⁻¹⁵ as the owner's brief and docs/plans/beyond_tier_13.md give them.

R. V. Pound and J. L. Snider, Phys. Rev. 140, B788 (1965), https://doi.org/10.1103/PhysRev.140.B788. The ratio 0.9990 ± 0.0076, verify against the paper.

The data: simulation/datasets/gravity_clocks.py. The engine: engine/tier15a_clocks_in_gravity/clocks.py.
