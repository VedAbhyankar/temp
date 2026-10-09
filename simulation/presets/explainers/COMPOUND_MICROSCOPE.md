**The question.** A magnifying glass of focal length f enlarges an object held at its focus by N/f, where N = 25 cm is the nearest distance the eye sees sharply. A strong lens has a short focus and soon reaches its limit. How do two lenses in a tube reach magnifications of fifty and more?

**The calculator's answer.** The objective, focal length f_o, forms a real image of a specimen placed a little beyond its focus. At distance u the image lies at v with 1/u + 1/v = 1/f_o, enlarged v/u times and inverted. The eyepiece, focal length f_e, then acts as a magnifying glass on that image, N/f_e. Together

  M = −(v/u)(N/f_e).

The objective here is biconvex N-BK7 with radii 10.336 mm, 4 mm thick: the lensmaker's formula gives f_o = **10.715 mm**. The eyepiece, radii 25.84 mm and 6 mm thick, gives f_e = **26.053 mm**. A specimen 12.5 mm before the objective images at v = 1/(1/10.715 − 1/12.5) mm = **75.0 mm**, enlarged 6.00 times; the eyepiece adds 250/26.053 = 9.60, and M = **−57.6**.

**In the scene.** One table in air, 50 cm across. The objective stands at the origin; the eyepiece at 101.1 mm, so that the objective's image lies at the eyepiece's focus. Four rays leave one point of the specimen, 12.5 mm before the objective and 0.2 mm above the axis, at slopes of −2°, −1°, 1° and 2°.

**Look.**

*t = 0.3 ns.* The rays have crossed the objective and converge toward the image, 75 mm beyond it and 1.2 mm below the axis: the specimen's point turned over and six times farther from the axis.

*t = 1 ns.* The scene stops. The four rays leave the eyepiece heading 2.87°, 2.73°, 2.46° and 2.34°: within 0.53° of one another, nearly parallel, so the eye sees the point as if at a great distance, at about 2.6° from the axis. Without the instrument the same point seen from 25 cm subtends 0.2/250 rad = 0.046°, 57 times less. The spread of 0.53° comes from the objective's spherical aberration: its rays meet the 3 mm aperture at up to 0.6 mm from the axis, where a sphere's surface bends more than the paraxial formula allows.

**What it shows.** A microscope multiplies two magnifications: a real image enlarged by the objective, and that image seen through a magnifying glass. Its limit is diffraction, about λ/(2 NA) for an objective of numerical aperture NA, which rays alone cannot show.

**Try.** Bring the specimen to 11.5 mm: the image recedes to 157 mm, the enlargement grows to 13.6, and the eyepiece must move back to keep the rays parallel.

**Build it yourself.**

```python
from simulation.presets.tier11d import at, heading

scene.set_step_size(decimal("1e-11", SECOND))
scene.stop_at_time(decimal("1e-9", SECOND))
scene.add_optical_table("Microscope", size=decimal("0.25", METRE))
scene.add_lens("Microscope", "Objective", at("0", "0"), decimal("0.010336", METRE),
               decimal("0.010336", METRE), decimal("0.004", METRE), decimal("0.003", METRE))
scene.add_lens("Microscope", "Eyepiece", at("0.1011", "0"), decimal("0.02584", METRE),
               decimal("0.02584", METRE), decimal("0.006", METRE), decimal("0.0075", METRE))
for k, slope in enumerate(("-2", "-1", "1", "2")):
    scene.add_ray("Microscope", f"From the specimen {k + 1}", at("-0.0125", "0.0002"),
                  heading(slope))
```

**Sources.** R. Hooke, *Micrographia* (1665). SCHOTT, N-BK7 (D11d.6). E. Hecht, *Optics*, 5th ed. (2017), §5.7.
