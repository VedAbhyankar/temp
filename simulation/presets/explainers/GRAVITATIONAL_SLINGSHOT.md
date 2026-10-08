**The question.** A probe swings past a planet and leaves. Seen from the planet, the pull is a hill the probe rolls down and back up, and it leaves as fast as it came. Seen from the frame the planet moves through, can it leave faster? Where would the energy come from?

**The calculator's answer.** The calculator has no closed form for bodies pulling on each other (A5.9), so the answer is worked by hand. The planet has the mass of Jupiter, 1.898 × 10²⁷ kg, so G m = 1.26677 × 10¹⁷ m³/s², and moves at (−13 000, 0) m/s. The probe starts 1.5 × 10⁹ m before it and 2.406 × 10⁸ m to one side, at (10 000, 0) m/s, so at (23 000, 0) m/s in the planet's frame. In that frame the planet is at rest and its pull keeps energy: ½ v² − G m / r = ½ v∞², with r = 1.5192 × 10⁹ m at the start, gives the speed far from the planet, v∞ = √(23 000² − 2 × 1.26677 × 10¹⁷ / 1.5192 × 10⁹) = 19 032 m/s, the same coming in and going out. The pull turns the path by the angle of a hyperbola, 2 arcsin(1/e) = 100.5° for the eccentricity e = 1.3005 the start gives. Back in the scene's frame, add the planet's velocity: far before, the probe came at 6.04 km/s, nearly along the planet's line; far after, it leaves at 24.78 km/s. The probe gains 18.7 km/s and (24.78² − 6.04²) / 2 × 10⁶ = 289 MJ per kilogram.

**In the scene.** A flat scene with gravitation between its bodies and no field, stepped every 50 s by velocity Verlet. The Planet, 1.898 × 10²⁷ kg and 69 911 km in radius, starts at the origin moving at (−13 000, 0) m/s; the Probe, 800 kg, starts at (−1.5 × 10⁹, −2.406 × 10⁸) m moving at (10 000, 0) m/s. The scene stops at 140 000 s.

**Look.**

t = 0. The system's momentum reads (−2.4674 × 10³¹, 0) kg m/s, the planet's; the Laws table reads energy, momentum and angular momentum kept.

t = 70 000. The probe has passed the planet and turned: it reads (−7.57922 × 10⁸, 4.24129 × 10⁸) m, moving at (−15 172.7, 30 328.4) m/s, 33.9 km/s.

t = 140 000. The probe reads (−1.90405 × 10⁹, 2.10321 × 10⁹) m, moving at (−16 497.8 ± 2.8, 21 687.8 ± 0.55) m/s: 27.25 km/s, 2.1 × 10⁹ m from the planet and slowing as it climbs. In the planet's frame it moves at (−3497.8, 21 687.8) m/s, 21 968 m/s, and ½ × 21 968² − G m / 2.105 × 10⁹ m gives v∞ = 19 032 m/s again: the probe's energy in the planet's frame is what it was. The planet still reads (−13 000, 0) m/s: the probe's velocity changes by 29.3 km/s between far before and far after, from (6030, −286) to (−16 191, 18 763) m/s, and 800 kg × 29.3 km/s spread over 1.898 × 10²⁷ kg is 1.2 × 10⁻²⁰ m/s. The system's energy and momentum read kept.

**What it shows.** Energy is kept by the system; one body's energy is free to change. In the planet's frame the probe's energy is kept, since a pull from a body at rest gives and takes back as much. In a frame where the planet moves, the pull acts on a probe while the planet moves under it, so the work it does on the way in and the way out differ: the probe leaves 289 MJ per kilogram richer, and the planet pays it all from its own motion, too little to see. Voyager 2 reached Uranus and Neptune by such swings past Jupiter and Saturn.

**Try.** Read the same scene from the planet's frame: give the Planet the velocity (0, 0) m/s and the Probe (23 000, 0) m/s. The probe now climbs away at 21 968 m/s at 140 000 s, as it read in the planet's frame before, and its speed far away is 19.03 km/s going out as coming in. Or start the probe on the planet's other side, at y = +2.406 × 10⁸ m: the path is the mirror image, and it leaves at the same 24.78 km/s.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("50", SECOND))
scene.set_integrator("velocity verlet")
scene.set_gravitation(True)
scene.add_body(
    "Planet",
    x=Vector2(0.0 * METRE, 0.0 * METRE),
    v=Vector2(decimal("-13000", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
    mass=decimal("1.898e27", KILOGRAM),
    radius=decimal("69911000", METRE),
)
scene.add_body(
    "Probe",
    x=Vector2(decimal("-1.5e9", METRE), decimal("-2.406e8", METRE)),
    v=Vector2(decimal("10000", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
    mass=decimal("800", KILOGRAM),
)
scene.stop_at_time(decimal("140000", SECOND))
```

**Sources.** MIT 8.01 Fall 1999 (Lewin), Lecture 22, "Kepler's Laws - Elliptical Orbits - Satellites - Change of Orbits"; Jupiter's mass and radius from NASA's Jupiter Fact Sheet (D. R. Williams, NSSDCA), G from CODATA 2018. The far speeds and the turn are worked from the two-body hyperbola in the planet's frame, from the state at the start and again from the state at 140 000 s: both give 19 032 m/s.
