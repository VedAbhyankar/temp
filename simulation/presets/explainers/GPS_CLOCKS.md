### The question

A GPS satellite's clock runs in two fields at once: it stands higher in the Earth's potential, where clocks run faster, and it moves faster, where clocks run slower. Which effect is larger, and what is the daily net that the satellites' clocks are corrected for?

### The calculator's answer

Over one day, T = 86 400 s, the satellite's clock on its circular orbit of radius a = 26 561.75 km gains on a clock on the ground by the height's share and loses by its own speed's share. Ashby's rate offset is set against a clock on the geoid, which turns with the Earth, so the ground clock here stands on the equator, at Ashby's a₁ = 6 378 137 m, and moves at ω_E a₁ = 465.1 m/s with ω_E = 7.292115 × 10⁻⁵ rad/s.

The height's share is (G M/c²)(1/a₁ - 1/a) T, with G M = 3.986004418 × 10¹⁴ m³/s². It is 5.28378 × 10⁻¹⁰ of the time, 45.652 μs a day.

The satellite's speed's share is v²/(2c²) T with v² = G M/a, that is 8.3485 × 10⁻¹¹ of the time, 7.213 μs a day. The ground clock's own speed costs it 1.2034 × 10⁻¹², 0.104 μs a day, which the satellite gains.

The net, from the weak-field clock's path integrals (A15a.4), is 4.46096 × 10⁻¹⁰, 38.543 μs a day. Each clock keeps its distance and its speed, so each integrand is constant, its second derivative is 0, and the range is proven: the rounding alone. Ashby (2003) gives the rate offset as 4.4647 × 10⁻¹⁰ (equation 35), 38.575 μs a day.

### In the scene

A satellite clock, a massless body at 26 561.75 km moving at the orbit's speed, and a ground clock held at the surface, in a relativistic scene that stands on the Earth. A massless body feels no pull, so the satellite clock moves on a straight line at the orbit's speed; Tier 13b's clock reads the speed alone, the same on the line as on the circle. The scene steps every 60 s for one day.

### Look

At the end of the day, the scene's satellite clock is behind the ground clock by 7.21 μs: the speed's share, the whole of Tier 13b's answer.

Tier 15a's path integrals give the satellite clock 38.543 μs a day ahead of the ground clock on the turning equator. Ashby's offset, read as the same gain, is 38.575 μs. The two differ by 0.032 μs a day, 3.75 × 10⁻¹³ of the time. That is the Earth's quadrupole term in Ashby's geoid potential, G M J₂/(2 a₁ c²) = 3.764 × 10⁻¹³ (equation 18), 0.0325 μs a day: the point mass of A15a.2 leaves it out. The orbit's eccentricity adds a periodic term with no daily mean (Ashby's e sin E), and the Sagnac correction applies to signals between clocks and leaves their rates alone, so neither enters the offset. Ashby's figure carries no uncertainty, so the comparison is not in standard uncertainties.

A ground clock at rest at the Earth's mean radius, 6 371 008.8 m, gives 38.506 μs a day instead: its larger height share (+0.067 μs) and its missing rotation (-0.104 μs) and quadrupole (-0.0325 μs) leave it 0.069 μs short.

### What it shows

The height's share is about six times the satellite's speed's share, and the two signs are opposite. Tier 13b alone predicts a satellite clock running slow by 7.2 μs a day. The height's share is what the satellites' clocks gain on the ground, and the speed's share is what they lose.

### Try

Load [Pound and Rebka's tower](preset:POUND_REBKA_1960), the same weak field at 22.5 m, where the height's share is 2.46 × 10⁻¹⁵ and the speed's share vanishes.

### Build it yourself

    scene.set_axes(2)
    scene.set_step_size(decimal("60", SECOND))
    scene.set_relativity(True)
    scene.set_planet("earth")
    scene.add_object("Satellite clock", Vector2(ZERO, ORBIT), Vector2(0 * METRE_PER_SECOND, speed), NO_ACCELERATION)
    _held(scene, "Ground clock", EARTH_RADIUS)
    scene.stop_at_time(DAY)

### Sources

N. Ashby, "Relativity in the Global Positioning System", Living Rev. Relativ. 6, 1 (2003), https://link.springer.com/article/10.12942/lrr-2003-1; equation (35) for the rate offset, equation (18) for the geoid's potential and its quadrupole term, section 9 for the semi-major axis and the equatorial radius, as simulation/datasets/relativity.py records them.

The data: simulation/datasets/relativity.py (GPS figures). The engine: engine/tier15a_clocks_in_gravity/clocks.py, proper_time_along.
