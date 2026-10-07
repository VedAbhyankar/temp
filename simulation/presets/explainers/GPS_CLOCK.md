### The question

A GPS satellite circles the Earth on an orbit of semi-major axis 26 561.75 km, carrying an atomic clock. How much does the clock lose a day to its speed, and what does the rest of its rate come from? On 23 June 1977 NTS-2 was launched with the first caesium clock in orbit and a synthesizer that could correct its rate later, since, as Ashby writes, "there was uncertainty as to its magnitude as well as its sign".

### The calculator's answer

On a circular orbit the speed is √(G M/a) = 3873.83 m/s, with G M = 3.986004418 × 10¹⁴ m³/s². A clock at that speed runs slow by 1 − 1/γ ≈ v²/(2c²) = G M/(2 a c²) = 8.3486 × 10⁻¹¹, and loses 7.2131 μs a day against a clock at rest in the Earth's centred frame. Ashby's equation (35) prints the satellite's two rate terms: 3 G M/(2 a c²) = 2.5046 × 10⁻¹⁰, a third of it the speed's part, and the geoid's effective potential Φ0/c² = −6.9693 × 10⁻¹⁰. The rest, −G M/(a c²) − Φ0/c² = +5.29957 × 10⁻¹⁰, is the clock's height in the Earth's potential: +45.788 μs a day. In all the satellite's clock gains 38.575 μs a day, and it is set before launch to 10.22999999543 MHz so that it ticks 10.23 MHz as seen from the ground.

The height's part is general relativity's weak-field term, outside Tier 13b. The scene sets each clock's rate from its speed alone and names what it leaves out (A13.29): for a sphere's potential −G M/r, a clock at r runs faster than one at r_ref by G M (1/r_ref − 1/r)/c². From the equator, a1 = 6378.137 km, to the GPS orbit that is 5.28378 × 10⁻¹⁰, 45.652 μs a day; Ashby's 45.788 adds the Earth's flattening and the ground clock's own rotation, 1.58 × 10⁻¹², the limit of the sphere.

### In the scene

A relativistic scene in a plane, stepped every minute. The satellite's clock moves at the GPS orbit's speed in a straight line, and NTS-2's at the speed of an orbit of 4.2 Earth radii, 3857.42 m/s: a clock's rate depends on its speed alone (A13.10, A13.29), and Tier 13b keeps gravitation out of a relativistic scene (A13.16). A ground clock is at rest. The scene stops after a day.

### Look

At t = 1 day. The satellite's clock reads 7.2104 ± 0.0031 μs behind the scene's, a range that holds the calculator's 7.2131 μs. NTS-2's clock reads 7.1519 ± 0.0035 μs behind.

The Evidence panel sets three predictions beside NTS-2's rate, measured over about 20 days in 1977 as +442.5 × 10⁻¹² over the ground clocks. Ashby prints no uncertainty for it, so each verdict reads undecided. Tier 13b's speed alone gives −81.8 to −83.8 × 10⁻¹² (4.2 Earth radii read as 4.15 to 4.25): the wrong sign, the clock slow where it was found fast. The speed with the height left out (A13.29) gives +444.0 to +450.0 × 10⁻¹². General relativity, as Ashby quotes it, predicted +446.5 × 10⁻¹², 0.9% above the measured rate.

### What it shows

Special relativity gives a GPS clock's loss to its speed, 7.2 μs a day, and the loss is real: without it the clocks would gain the height's whole 45.8 μs a day, where they are set for 38.6 μs. The larger part of the rate comes from gravity, and a clock in orbit runs fast. Each microsecond of clock error is 300 m of range at the speed of light, so a day's 38.6 μs left uncorrected would put a receiver kilometres off. That gain is the trigger of a later tier, general relativity's (Tier 15), outside this spec.

### Try

Set the satellite's speed to 7660 m/s, the International Space Station's: its clock loses 28.2 μs a day to its speed, more than its height gains it. Ashby's figure 2 puts the orbit where the two cancel at a ≈ 9545 km.

### Build it yourself

```python
scene.set_axes(2)
scene.set_step_size(decimal("60", SECOND))
scene.set_relativity(True)
orbit = RELATIVITY["GPS orbit's semi-major axis"].value
v = Vector2(sqrt(EARTH_GM / orbit), 0.0 * METRE_PER_SECOND)
scene.add_object("Satellite clock", Vector2(ZERO, orbit), v, NO_ACCELERATION)
scene.add_object("Ground clock", Vector2(ZERO, ZERO), STILL, NO_ACCELERATION)
nts2 = NTS2_RADII * EARTH_RADIUS
w = Vector2(sqrt(EARTH_GM / nts2), 0.0 * METRE_PER_SECOND)
scene.add_object("NTS-2 clock", Vector2(ZERO, -nts2), w, NO_ACCELERATION)
scene.stop_at_time(DAY)
```

### Sources

N. Ashby, "Relativity in the Global Positioning System", Living Rev. Relativity 6, 1 (2003): equations (18), (35) and (36), section 5 (NTS-2) and section 9 (a0, a1); J. A. Buisson, R. L. Easton and T. B. McCaskill, "Initial results of the NAVSTAR GPS NTS-2 satellite", 9th PTTI Meeting (1978), as Ashby cites it.
