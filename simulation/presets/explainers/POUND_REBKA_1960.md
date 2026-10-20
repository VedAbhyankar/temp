### The question

Two clocks stand 22.5 m apart in the Earth's field. Does the upper one tick faster, and by how much? In 1960 Pound and Rebka sent gamma rays up the tower of Harvard's Jefferson Laboratory and measured the shift of their frequency at the top, then sent them down and measured again (Phys. Rev. Lett. 4, 337). They printed the difference of the two shifts, twice the one-way shift: turning the path round cancels every shift that keeps its sign, such as the small mismatch between the source's line and the absorber's.

### The calculator's answer

A clock at rest where the potential is Φ runs at dτ/dt = √(1 + 2Φ/c²), which to the first order is 1 + Φ/c². With Φ = -G M / r, the upper clock gains on the lower by

    (Φ_top - Φ_bottom)/c² = G M h / (R (R + h) c²)

with G M = 3.986004418 × 10¹⁴ m³/s² (Tier 5's Earth), R = 6 371 008.8 m, h = 22.5 m and c = 299 792 458 m/s. This is 2.45845 × 10⁻¹⁵, the fractional shift of gh/c² with g = G M/R² = 9.82 m/s², and both ways together 4.9169 × 10⁻¹⁵. The first-order remainder of the ratio is at most 1.5 × 10⁻¹⁸ (A15a.3), a thousandth of the shift, and the range carries it.

The first comparison is special relativity alone, with no weak field: each clock's rate depends on its speed alone, and both are at rest, so its central value is zero.

### In the scene

Two massless clocks are held at 6 371 008.8 m and 6 371 031.3 m from the Earth's centre, at rest, with no acceleration, in a relativistic scene that stands on the Earth (set_planet "earth"). The scene steps every 0.1 s for 1 s. Each clock counts its own time, and the readings are compared with Pound and Rebka's measurement.

### Look

At t = 1.0 s, both clocks read 1.0 s. Special relativity alone, the scene's clocks differ by zero, within ± 4.44 × 10⁻¹⁵ both ways: each clock's proper time is 1 ± 1 × 10⁻¹⁵ s over its ten rounded steps, the ratio of two gives 2.22 × 10⁻¹⁵, and both ways doubles it (the bound the scene's own clock readings carry), with no planet in the scene (the run prints it without the Earth). That bound is wider than the shift: it holds both the flat model's zero and the weak field's 4.9169 × 10⁻¹⁵, so the flat model's range cannot decide between the two. The evidence row prints "agrees" at 1.2σ, since some value the range allows lies within 3σ of the measurement, (5.13 ± 0.51) × 10⁻¹⁵, but that row is no test of special relativity alone. The zero is the prediction of the model; the bound is a width of the scene's clocks, and the weak field plays no part in it. Narrowing that width until the row can discriminate is an open sprint of Tier 13b's audit (Sprint 20).

The weak-field clocks give 4.9169 × 10⁻¹⁵ both ways, which agrees with the measurement at 0.42σ. The scene's own clocks, read from the run as the gap of their proper times over the run's 1 s, give the same 4.9169 × 10⁻¹⁵ both ways (A15a.5): the held clocks feel the planet's potential at R and R + h, the scene's origin being the surface. Pound and Rebka's ratio of measured to predicted shift, 1.05 ± 0.10, lies 0.5σ from 1. Pound and Snider's 1965 ratio, 0.9990 ± 0.0076, the ± statistical with a systematic limit of 0.010 given apart (Phys. Rev. 140, B788), lies 0.13σ from 1.

### What it shows

Gravity alters a clock's rate through the potential at its place. Over 22.5 m the alteration is 2.5 parts in 10¹⁵. Special relativity alone is the limit Φ → 0 of the weak field.

### Try

Load [GPS: the height gains and the speed loses](preset:GPS_CLOCKS), which uses the same weak field at satellite height. The shift grows with the height h to first order: at 100 m it is 1.09 × 10⁻¹⁴, about 4.4 times the 22.5 m shift, from G M h / (R (R + h) c²).

### Build it yourself

    scene.set_axes(2)
    scene.set_step_size(decimal("0.1", SECOND))
    scene.set_relativity(True)
    scene.set_planet("earth")
    scene.add_object("Bottom clock", Vector2(ZERO, ZERO), STILL, NO_ACCELERATION)  # the surface: R from the centre
    scene.add_object("Top clock", Vector2(ZERO, TOWER), STILL, NO_ACCELERATION)  # R + h from the centre
    scene.stop_at_time(decimal("1", SECOND))

### Sources

R. V. Pound and G. A. Rebka, "Apparent weight of photons", Phys. Rev. Lett. 4, 337 (1960), https://doi.org/10.1103/PhysRevLett.4.337. The difference of the two directions' shifts, (5.13 ± 0.51) × 10⁻¹⁵, and the ratio +1.05 ± 0.10, traced through J. Mester's IHP 2006 lecture and arXiv:2604.23250 (equation 13); the page itself is still to be read. The one-way (2.57 ± 0.26) × 10⁻¹⁵ often quoted is half the printed figure.

R. V. Pound and J. L. Snider, Phys. Rev. 140, B788 (1965), https://doi.org/10.1103/PhysRev.140.B788. The ratio 0.9990 ± 0.0076, from the abstract; the page is still to be read.

The data: simulation/datasets/gravity_clocks.py. The engine: engine/tier15a_clocks_in_gravity/clocks.py.
