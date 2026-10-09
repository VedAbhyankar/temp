**The question.** Suppose water's index were the same at every wavelength. What would a rainbow look like, and what would a prism do to sunlight?

**The calculator's answer.** The bow's angle depends on the index alone: with n held at its value for 589.3 nm, 1.332986 against air, cos² i = (n² − 1)/3 gives the primary bow at **42.0801°** and the secondary at **50.8871°** for every colour. Nothing separates violet from red, so the bow is a white ring. A prism turns every colour through the same angle and Newton's spectrum shrinks to the Sun's own disc.

**In the scene.** The drop of [The rainbow's 42 degrees](preset:RAINBOW_FROM_A_DROP), the same three rays in three colours, with the table's what-if "colourless" switched on: every index, water's and air's, is held at its value for 589.3 nm. The readings flag the what-if in the table's title.

**Look.**

*t = 0.01 ns.* The fronts of the three colours of each ray move as one: inside the drop they keep one path.

*t = 0.03 ns.* The scene stops. The readings give the primary bow as 42.08014° at 400, 589.3 and 700 nm alike, and the secondary as 50.8871°. The ray at 0.86 mm leaves at −137.92° in all three colours; its three drawn paths lie on one line.

**What it shows.** Colour in a rainbow and in a prism is dispersion, the fall of the index with wavelength. Our water's index falls from 1.343187 at 400 nm to 1.330159 at 700 nm, 1 percent, and that spreads the bow 1.87° from violet to red. A universe whose matter answered every frequency alike would have white bows and no spectra. That universe has no Sellmeier resonances: its electrons would respond at once at every frequency, with no inertia, and nothing in it would have colour by refraction.

**Try.** Switch the what-if off from the table's right-click menu: the colours separate at once, violet inside at 40.62° and red outside at 42.49°.

**Build it yourself.**

```python
from simulation.presets.tier11d import at, colours, heading

scene.set_step_size(decimal("1e-13", SECOND))
scene.stop_at_time(decimal("3e-11", SECOND))
scene.add_optical_table("Raindrop", size=decimal("0.004", METRE))
scene.add_drop("Raindrop", "Drop", at("0", "0"), decimal("0.001", METRE))
for k, height in enumerate(("0.00080", "0.00086", "0.00092")):
    scene.add_ray("Raindrop", f"Sunlight {k + 1}", at("-0.0035", height), heading("0"),
                  colours("400e-9", "589.3e-9", "700e-9"), split=True)
scene.set_optics_what_if("Raindrop", "colourless")
```

**Sources.** IAPWS R9-97 (D11d.7). I. Newton, *Opticks*, Book I, Part II, Proposition IX (the rainbow's colours from refrangibility). MIT 8.02 (Lewin), Spring 2002, Lecture 31.
