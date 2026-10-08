**The question.** On a night of 1849 Hippolyte Fizeau sent a beam of light from a house in Suresnes through the gaps of a toothed wheel to a mirror on Montmartre, "à une distance approximative de 8633 mètres", and watched it come back through the same wheel. The wheel carried 720 teeth. Turning slowly, it let the light back through the gap it left by; turning faster, it put a tooth in the way. He saw the first eclipse "vers 12,6 tours par seconde". What speed of light does that rate give, and what does the light do at c?

**The calculator's answer.** The light's round trip takes t = 2L / c = 2 × 8633 m / 299 792 458 m/s = **57.5932 μs**. The wheel's 720 teeth and 720 gaps of equal width repeat every 2π/720 rad, so a gap is replaced by a tooth when the wheel turns half of that, π/720 rad, in the round trip. The first eclipse falls at

f = c / (4 N L) = 299 792 458 / (4 × 720 × 8633) = **12.0578 turns a second**.

Turned the other way round, Fizeau's 12.6 turns a second gives c = 4 N L f = 4 × 720 × 8633 m × 12.6 /s = 313 275 000 m/s. His note gives 70 948 leagues of 25 to the degree a second, from 28 observations averaged; Maxwell quoted it in 1865 as 314 858 000 m/s. Neither figure carries an uncertainty, and "vers 12,6" and "approximative" are Fizeau's own words for his digits.

At 12.6 turns a second the wheel turns θ = 2π × 12.6 × 57.5932 μs = 4.5596 × 10⁻³ rad in the round trip, 0.5225 of a pitch: just past the full eclipse. A beam as wide as a gap comes back onto a gap shifted by the phase p, and the share let through is the overlap of the two, 1 − 2|p − round(p)| = 1 − 2 × 0.4775 = **0.045**.

**In the scene.** Two axes, one step of 0.1 μs. The **Wheel** is a Tier 6 disc turning at 2π × 12.6 rad/s, its centre 5 cm below the beam so its rim crosses it at the origin; at t = 0 a gap's centre stands on the beam. The disc's radius of 5 cm and its mass of 0.2 kg are drawn sizes: Fizeau's note gives neither, and the light's timing depends on neither. **Light going** leaves the origin at c along x. The mirror's return is drawn by the method of images: **Light coming back** starts at 2L = 17 266 m and runs back at c, the mirror image of the going light beyond the mirror. The two meet at the mirror, 8633 m out, at L / c, and from then on the image is the returning light itself. A watch asks when the two meet, and another when the returning light reaches the wheel.

**Look.**

*t = 28.75 μs.* The meeting's window is 28.75 ± 0.05 μs, validated: the calculator's moment, L / c = 28.7966 μs, lies in it. The light is at the mirror.

*t = 57.55 μs.* The returning light reaches the wheel in the window 57.55 ± 0.05 μs, validated against 2L / c = 57.5932 μs. Over that window the wheel has turned 4.556 × 10⁻³ ± 4 × 10⁻⁶ rad (`light_history.light_let_back`, read by `fizeau_reading`), and the share of the light let back is 0.0442 ± 0.0009: a tooth all but covers the gap. The light is all but eclipsed, as Fizeau saw.

*t = 60 μs.* The scene stops. The wheel has turned 4.750 × 10⁻³ rad, its angular momentum 0.019792 kg m²/s kept.

**What it shows.** A speed of 3 × 10⁸ m/s is measured on the ground with two lengths and a rate: the 8633 m path, the 720 teeth and the turns a second at the eclipse. The light's time over 17 km, 58 μs, becomes the time a tooth takes to cover a gap. At c the eclipse falls at 12.06 turns a second, 4.3% below the 12.6 Fizeau read, which his figure of about 313 000 km/s carries. The evidence row sets Maxwell's c beside Fizeau's figure as Maxwell quoted it: undecided, since Fizeau printed no uncertainty.

**Try.** Set the wheel's spin to 2π × 12.0578 rad/s: the share let back falls to zero, the full eclipse at c. Double the rate to 24.1 turns a second: the light comes back through the next gap, bright again. Triple it: the second eclipse, which Fizeau also used.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.0000001", SECOND))
two_pi = decimal("6.283185307179586", DIMENSIONLESS)
scene.add_rigid_body(
    "Wheel",
    x=Vector2(decimal("0", METRE), decimal("-0.05", METRE)),
    v=Vector2(decimal("0", METRE_PER_SECOND), decimal("0", METRE_PER_SECOND)),
    mass=decimal("0.2", KILOGRAM),
    shape=shapes.Disc(decimal("0.05", METRE)),
    omega=two_pi * decimal("12.6", DIMENSIONLESS) * decimal("1", RADIAN_PER_SECOND),
)
still = Vector2(decimal("0", METRE_PER_SECOND_SQUARED), decimal("0", METRE_PER_SECOND_SQUARED))
going = scene.add_object("Light going", x=Vector2(decimal("0", METRE), decimal("0", METRE)),
                         v=Vector2(decimal("299792458", METRE_PER_SECOND), decimal("0", METRE_PER_SECOND)), a=still)
coming = scene.add_object("Light coming back", x=Vector2(decimal("17266", METRE), decimal("0", METRE)),
                          v=Vector2(decimal("-299792458", METRE_PER_SECOND), decimal("0", METRE_PER_SECOND)), a=still)
scene.watch_meeting(going.id, coming.id, axis=0)
scene.watch_position(coming.id, decimal("0", METRE), axis=0)
scene.stop_at_time(decimal("0.00006", SECOND))
```

**Sources.** H. Fizeau, "Sur une expérience relative à la vitesse de propagation de la lumière", *Comptes rendus* 29, 90–92 (1849), pp. 91–92 (`simulation/datasets/light_speed.py`, LIGHT_SPEED_APPARATUS); J. C. Maxwell, "A dynamical theory of the electromagnetic field", *Phil. Trans. R. Soc.* 155, 459–512 (1865), Part VI.
