**The question.** Newton explained refraction by a pull of the denser medium on light's particles: crossing into water, their speed across the surface is kept and their speed into it grows, so light must run faster in water, by the factor n. The wave theory explains refraction by crests that keep in step across the surface: light must run slower in water, at c/n. On 6 May 1850 Foucault reported to the Académie which it was (OPTICS, D11d.10). By how much does the front in water fall behind?

**The calculator's answer.** A front moves at the phase speed c/n, so crossing a length L takes n L / c. Over 3 m of water beside 3 m of air the delay is (n_water − n_air) L / c. IAPWS R9-97 gives n_water = 1.333349 and the Edlén equation n_air = 1.000272 at 589.3 nm and 20 °C: the delay is 0.333077 × 3 m / 299 792 458 m/s = **3.333 ns**. Newton's corpuscles would make the water's light arrive 3 m (1 − 1/n)/c = 2.50 ns earlier. A pulse's envelope moves at the group speed c/n_g, with n_g = n − λ dn/dλ, about 1.35 in water; the front drawn here is the phase.

**In the scene.** One table in air, 4.4 m across. A tube of water 3 m long and 10 cm high lies along the axis from x = −1.5 m to 1.5 m. Two rays start at x = −1.7 m: one through the middle of the water, one 20 cm above it, through air.

**Look.**

*t = 5 ns.* The air ray's front stands at x = −0.201 m. The water ray's front entered the water at 0.667 ns and stands at x = −0.526 m: 0.324 m behind.

*t = 10 ns.* The fronts stand at 1.297 m in air and 0.598 m in water: 0.699 m apart, since the gap grows by (1 − 1/1.33335) c every second the light spends in water.

*t = 15 ns.* The scene stops. The water ray's whole path has optical length 4.898018 m, and the air ray's 3.898788 m: their travel times are **16.338 ns** and **13.005 ns**, 3.333 ns apart, the calculator's figure. The water ray kept 0.960 of its power, the rest reflected at the tube's two ends.

**What it shows.** Light in matter is slower, and the factor is the index: the wave theory's prediction, which Foucault's rotating mirror confirmed with a column of water up to 3 m long, light crossing it twice. He could not yet give numbers; he saw the image's deviation larger after water than after air, "sensiblement proportionnelles aux indices de réfraction", observable to a thirtieth of its size, and Arago declared the experiment decisive between the two systems. The scene has no evidence row. The claim that the speed in air over the speed in water is n has no measured ratio for water traced here: Foucault's 1850 note prints "sensiblement proportionnelles aux indices", with no figure to set beside n. The one measured ratio read is Michelson's of 1884 for carbon disulphide, a liquid: the liquid's speed to the air's "as one to 1.75", where he gives the refractive index, "the theoretical value", as 1.65 (`LIGHT_SPEED`). He prints no uncertainty, so a comparison with it is undecided, and his figure for water is unread. Foucault's own measurement of the speed of light in space is its own preset, FOUCAULT_SPEED_OF_LIGHT_1862.

**Try.** Fill the tube with N-BK7: the delay grows to 5.17 ns. Make the tube 1 m long: the delay falls to 1.11 ns, in proportion.

**Build it yourself.**

```python
from simulation.presets.tier11d import at, heading

scene.set_step_size(decimal("2e-10", SECOND))
scene.stop_at_time(decimal("1.5e-8", SECOND))
scene.add_optical_table("Foucault's tube", size=decimal("2.2", METRE))
scene.add_slab("Foucault's tube", "Water", at("0", "-0.1"), decimal("3", METRE),
               decimal("0.1", METRE), "water")
scene.add_ray("Foucault's tube", "Through the water", at("-1.7", "-0.1"), heading("0"))
scene.add_ray("Foucault's tube", "Through the air", at("-1.7", "0.1"), heading("0"))
```

**Sources.** L. Foucault, *C. R. Acad. Sci.* 30, 551 (1850), pp. 555–557 (D11d.10). IAPWS R9-97 (D11d.7). Stone and Zimmerman, NIST (D11d.9). A. A. Michelson, *Report of the British Association* (Montreal, 1884), p. 654 (`LIGHT_SPEED`).
