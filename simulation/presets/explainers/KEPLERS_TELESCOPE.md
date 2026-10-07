**The question.** Kepler proposed in 1611 a telescope of two convex lenses: a long objective that forms an image of a distant star, and a short eyepiece that looks at that image. Starlight arrives as parallel rays. How much larger does the eyepiece make the angle between two stars?

**The calculator's answer.** A thin lens of focal length f takes a ray at height h and slope u to slope u − h/f; a gap d takes it to height h + d u. Two lenses f_o and f_e set f_o + f_e apart form an afocal system: parallel rays in, parallel rays out, with angular magnification

  M = −f_o / f_e.

The lenses here are biconvex N-BK7, the objective with both radii 0.5168 m and 4 mm thick, the eyepiece with radii 51.68 mm and 6 mm thick. The lensmaker's formula with the thickness term (A11.72) gives f_o = **0.501130 m** and f_e = **0.051056 m** at 589.3 nm, so M = **−9.815**: a star half a degree off the axis is seen 4.91° off, turned over.

**In the scene.** One table in air, 1.5 m across. The objective stands at the origin and the eyepiece f_o + f_e = 0.5522 m beyond it. A beam of five parallel rays of starlight 3 cm wide arrives at 0.5° to the axis.

**Look.**

*t = 1 ns.* The fronts have crossed the objective and converge toward its focal plane, 0.50 m on, 4.4 mm below the axis.

*t = 2.6 ns.* The scene stops. The five rays leave the eyepiece heading −4.9697°, −4.9431°, −4.9443°, −4.9524° and −4.9470°: parallel within 0.03°, at a mean of 4.951°, a magnification of **9.90**. The paraxial formula gives 9.815. The difference, 0.9 percent, is the spherical surfaces' own error, spherical aberration, which the paraxial theory leaves out: rays 1.5 cm from the axis are bent a little more than the formula says.

**What it shows.** A telescope enlarges angles, and its power is the ratio of two focal lengths. The objective's size sets how much light is gathered and how fine a detail the wave's diffraction allows, about λ/D; the eyepiece makes that detail large enough to see. The image is inverted because the rays cross at the shared focal plane.

**Try.** Move the eyepiece 5 mm closer: the rays leave diverging, as for an eye that needs a nearer image. Replace the eyepiece with one of 25.84 mm radii (f = 25 mm): the magnification doubles to 19.2.

**Build it yourself.**

```python
from simulation.presets.tier11d import at, heading

scene.set_step_size(decimal("1e-10", SECOND))
scene.stop_at_time(decimal("2.6e-9", SECOND))
scene.add_optical_table("Kepler's telescope", size=decimal("0.75", METRE))
scene.add_lens("Kepler's telescope", "Objective", at("0", "0"), decimal("0.5168", METRE),
               decimal("0.5168", METRE), decimal("0.004", METRE), decimal("0.03", METRE))
scene.add_lens("Kepler's telescope", "Eyepiece", at("0.5522", "0"), decimal("0.05168", METRE),
               decimal("0.05168", METRE), decimal("0.006", METRE), decimal("0.012", METRE))
scene.add_beam("Kepler's telescope", "Starlight", at("-0.2", "0.0"), heading("0.5"),
               decimal("0.03", METRE), 5)
```

**Sources.** J. Kepler, *Dioptrice* (1611). SCHOTT, N-BK7 (D11d.6). E. Hecht, *Optics*, 5th ed. (2017), §5.7.
