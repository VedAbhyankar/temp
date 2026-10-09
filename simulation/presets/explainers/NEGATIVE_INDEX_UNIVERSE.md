**The question.** Every transparent material we know has a positive index. Veselago asked in 1967 what light would do in a medium whose permittivity and permeability were both negative. Snell's law would then give a negative index. What would a slab of such matter do to the rays from a point?

**The calculator's answer.** Snell's law, sin θ₁ = n sin θ₂, with n = −1 gives θ₂ = −θ₁: the refracted ray leaves on the same side of the normal as the incident one. Through a slab of thickness d, rays from a point a distance a before it cross the axis again at depth a inside, and once more d − a beyond the far face. Every ray from the point arrives there, whatever its angle: a flat lens. Its optical length, the sum of n times each piece, is a/cos θ − d/cos θ + (d − a)/cos θ = 0 for every ray from the point to its image: all arrive in step. With a matched index, n = −1 against vacuum's 1, Fresnel's weights give no reflection at all.

For comparison, N-BK7 against vacuum, n = 1.516728 at 589.3 nm, bends each ray toward the normal: θ₂ = 6.574° for θ₁ = 10°, and the rays leave parallel to how they came, displaced, spreading on from the point.

**In the scene.** Two tables in vacuum, each with a slab 2 m thick and 3 m tall centred on the origin. One is N-BK7. The other has a chosen index of −1, allowed by the table's what-if "negative index" (A11.71, A11.78), which its readings flag. On each, three rays leave a point 1 m before the slab at 10°, 25° and 40°.

**Look.**

*t = 3 ns.* The fronts have run 0.9 m from the point and reach the slabs' near faces; the paths beyond are drawn already. In glass each ray bends toward the normal; in the what-if slab each heads down as steeply as it rose.

*t = 16 ns.* The scene stops. In glass the pieces head 6.5741° and 16.1789° for the 10° and 25° rays; the 40° ray, at 25.07° inside, meets the slab's top face past the critical angle and is reflected wholly. In the what-if slab the pieces head −10°, −25° and −40°, and every ray leaves crossing the axis at **x = 2 m**, 1 m beyond the far face. Each kept its full power: 1, with nothing reflected.

**What it shows.** Our universe's matter has positive ε and μ at optical frequencies, so its index is positive, rays bend toward the normal and a flat slab forms no image. A negative index keeps Snell's law and changes the sign of matter's response. Metamaterials built from small circuits have shown negative refraction at microwave frequencies since 2000. The engine refuses such an index unless the what-if is on, since nothing natural has it.

**Try.** Change the what-if slab's index to −1.5: the rays still cross, but at different places for different angles; the perfect image needs the index matched to the surroundings. Move the source to 0.5 m before the slab: the image moves to 1.5 m beyond it.

**Build it yourself.**

```python
from simulation.presets.tier11d import at, heading

scene.set_step_size(decimal("1e-10", SECOND))
scene.stop_at_time(decimal("1.6e-8", SECOND))
for table, index in (("Glass, n = 1.517", "N-BK7"),
                     ("A what-if glass, n = -1", decimal("-1", DIMENSIONLESS))):
    scene.add_optical_table(table, ambient="vacuum", size=decimal("2.4", METRE))
    scene.add_slab(table, "Slab", at("0", "0"), decimal("2", METRE), decimal("3", METRE), index)
    for slope in ("10", "25", "40"):
        scene.add_ray(table, f"From the point, {slope} degrees", at("-2", "0"), heading(slope))
scene.set_optics_what_if("A what-if glass, n = -1", "negative index")
```

**Sources.** V. G. Veselago, *Soviet Physics Uspekhi* 10, 509 (1968). J. B. Pendry, *Phys. Rev. Lett.* 85, 3966 (2000). The index −1 is chosen.
