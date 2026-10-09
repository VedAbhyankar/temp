**The question.** Daniel Colladon showed in 1842 a jet of water carrying light along its curve. A glass rod does the same. What holds the light in, and when does it leak out?

**The calculator's answer.** Light inside glass meeting the wall at incidence θ refracts out only if sin θ < n_out/n_glass. Past the critical angle, θ_c = asin(n_out/n_glass), no refracted ray exists and all the light reflects: total internal reflection. In air, N-BK7 against air has n = 1.516315 at 589.3 nm and θ_c = **41.2613°**. In water the ratio falls to 1.516728/1.333349 = 1.137532 and θ_c = **61.5335°**.

A ray entering the end face at α from the axis refracts to β with sin α = n sin β and meets the side wall at 90° − β. In air: α = 20° gives β = 13.04° and a wall incidence of 76.96°; α = 45° gives β = 27.80° and 62.20°. Both exceed 41.26°, so both are trapped. In water: α = 20° gives 72.49°, above 61.53°, trapped; α = 45° gives β = 38.43° and 51.57°, below it, so that ray leaves at its first wall.

**In the scene.** Two tables, one in air and one in water, each 30 cm across. On each, a rod of N-BK7 12 cm long and 4 mm thick lies along the axis, its end face at x = −9 cm. Two rays start on the axis 1.5 mm before the end face, at 20° and 45°.

**Look.**

*t = 0.5 ns.* In air both rays zigzag along the rod. In water the 45° ray has left the rod through its side wall.

*t = 1.4 ns.* The scene stops. In air the 20° ray made 7 total reflections and left the far end with 0.917 of its power, the rest lost to the two partial reflections at the end faces; the 45° ray made 16 total reflections and kept 0.898. In water the 20° ray made 10 total reflections and kept 0.992, since the end faces reflect less against water; the 45° ray refracted out at its first wall, and its readings show "refracted at Glass rod" twice and nothing between.

**What it shows.** Total reflection loses no light at the wall: the reflected share is exactly one. An optical fibre keeps light for kilometres this way, its glass core wrapped in a cladding of slightly lower index so that the walls are never touched. The cladding sets the acceptance: here water plays the cladding, and the numerical aperture √(n_glass² − n_water²) = 0.7230 admits rays within asin(0.7230/1.3333) = 32.8° of the axis in water, while bare glass in air, with √(n² − 1) above one, traps every ray that enters its end.

**Try.** Tilt the 20° ray in water to 30°: it is still trapped; at 35° it leaks. A smaller index step, a cladding of 1.50 round the glass, gives a critical angle of 81.5° and admits from air only rays within 13.0° of the axis.

**Build it yourself.**

```python
from simulation.presets.tier11d import at, heading

scene.set_step_size(decimal("1e-11", SECOND))
scene.stop_at_time(decimal("1.4e-9", SECOND))
scene.add_optical_table("Fibre in air", size=decimal("0.15", METRE))
scene.add_optical_table("Fibre in water", ambient="water", size=decimal("0.15", METRE))
for table in ("Fibre in air", "Fibre in water"):
    scene.add_slab(table, "Glass rod", at("-0.03", "0"), decimal("0.12", METRE),
                   decimal("0.004", METRE))
    for angle in ("20", "45"):
        scene.add_ray(table, f"Entering at {angle} degrees", at("-0.0915", "0"), heading(angle))
```

**Sources.** SCHOTT, N-BK7 (D11d.6); IAPWS R9-97 (D11d.7). MIT 8.02 (Lewin), Spring 2002, Lecture 29.
