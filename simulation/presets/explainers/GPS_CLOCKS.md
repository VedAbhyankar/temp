### The question

A GPS satellite's clock runs in two fields at once: it stands higher in the Earth's potential, where clocks run faster, and it moves faster, where clocks run slower. Which effect is larger, and what is the daily net that the satellites' clocks are corrected for?

### The calculator's answer

Over one day, T = 86 400 s, the satellite's clock on its circular orbit of radius a = 26 561.75 km gains on a clock on the ground (R = 6 371 008.8 m) by the height's share and loses by the speed's share.

The height's share is (G M/c²)(1/R - 1/a) T, with G M = 3.986004418 × 10¹⁴ m³/s². It is 5.29120 × 10⁻¹⁰ of the time, 45.72 μs a day.

The speed's share is v²/(2c²) T with v² = G M/a, that is 8.345 × 10⁻¹¹ of the time, 7.21 μs a day.

The net, from the weak-field clock's path integral (A15a.4) over the orbit, is 4.45670 × 10⁻¹⁰, 38.506 μs a day. Ashby (2003) gives the satellite's rate offset as 4.4647 × 10⁻¹⁰ (equation 35), which is 38.575 μs a day, as a frequency offset.

### In the scene

A satellite clock, a massless body on a circle of radius 26 561.75 km at the orbit's speed, and a ground clock held at the surface, in a relativistic scene that stands on the Earth. The scene steps every 60 s for one day. Tier 13b's speed alone sets the scene's clocks: the satellite's clock loses 7.21 μs a day to its speed, and the ground clock keeps the scene's time.

### Look

At the end of the day, the scene's satellite clock is behind the ground clock by 7.21 μs: the speed's share, the whole of Tier 13b's answer.

Tier 15a's path integral gives the satellite clock 38.506 μs a day ahead of the ground, with a range of about 0.001 μs, the rounding alone. Ashby's offset, read as the same gain, is 38.575 μs. The two differ by 0.069 μs a day, 0.18 percent, which the point-mass potential leaves out: the Earth's oblateness and the orbit's eccentricity. Ashby's figure carries no uncertainty, so the comparison is not in standard uncertainties.

### What it shows

The height's share is about six times the speed's, and the two signs are opposite. Tier 13b alone predicts a satellite clock running slow by 7.2 μs a day. The height's share is what the satellites' clocks gain on the ground, and the speed's share is what they lose.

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

N. Ashby, "Relativity in the Global Positioning System", Living Rev. Relativ. 6, 1 (2003), https://link.springer.com/article/10.12942/lrr-2003-1; equation (35) for the rate offset, section 9 for the semi-major axis, as simulation/datasets/relativity.py records them.

The data: simulation/datasets/relativity.py (GPS figures). The engine: engine/tier15a_clocks_in_gravity/clocks.py, proper_time_along.
