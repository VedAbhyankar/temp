**The question.** A rainbow stands about 42° from the point opposite the Sun, whatever the rain and wherever the watcher. Descartes filled a glass globe with water, found the bow's colours in it, and computed the angle from water's refraction, which he measured "as 187 to 250" (OPTICS, D11d.5). Where does the 42° come from, and why is red on the outside?

**The calculator's answer.** A ray meets a spherical drop at incidence i, refracts to r with sin i = n sin r, reflects k times inside and leaves, turned through

  D(i) = 2(i − r) + k(180° − 2r).

D has a least where dD/di = 0, at cos² i = (n² − 1)/(k(k + 2)). Near that least many neighbouring rays leave in one direction: they bunch, and the bunch is the bow, at 180° − D_min from the antisolar point for one reflection. Water against air, from IAPWS R9-97 and the Edlén equation (D11d.7, D11d.9), has n = 1.332986 at 589.3 nm: cos² i = 0.258951, i = 59.41°, r = 40.23°, D_min = 137.92°, and the primary bow lies at **42.0801°**. Two reflections give the secondary bow at **50.8871°**. Violet light, n = 1.343187 at 400 nm, gives 40.6196° and 53.5254°; red, n = 1.330159 at 700 nm, 42.4931° and 50.1432°. So the primary bow has red outside, and the secondary has red inside.

Descartes's index, 250/187 = 1.336898, gives by the same formula 41.515° and 51.907°, which is 41°31′ and 51°54′. He printed 41°30′ and 51°54′ for the greatest and least angles, then added and took away 17′ for the Sun's half-width to give 41°47′ and 51°37′ for the bows' edges. His figures are a computation from his index, carried to the minute.

**In the scene.** A drop of water 1 mm in radius sits in air on a table 4 mm across. Three rays of sunlight run along x at heights 0.80, 0.86 and 0.92 mm, each in three colours (400, 589.3 and 700 nm). Each is split by Fresnel's weights at every surface, so every reflected part carrying more than a thousandth of the power is traced too.

**Look.**

*t = 0.01 ns.* The fronts are inside the drop. Most of each ray's power crosses it and leaves on the far side; a few percent reflect from the back wall.

*t = 0.03 ns.* The scene stops. The once-reflected paths leave heading back toward the Sun's side. The ray at 0.86 mm, the height where sin i = 0.86 and i = 59.3°, sits at the least deviation: in yellow it leaves heading −137.92°, turned through 137.92°, so it is seen 180° − 137.92° = **42.08°** from the antisolar point, the bow itself. In violet it is seen at 40.61° and in red at 42.49°. The rays at 0.80 and 0.92 mm are seen at 41.26° and 40.73° in yellow: both inside the bow, so the sky inside a rainbow is brighter than outside it. The twice-reflected paths leave on the far side of the antisolar point, between 50° and 55°.

**What it shows.** The bow is a caustic: the place where the turning angle stands still as the ray's height changes, so a band of heights sends its light to one angle. Its colour order follows from the index's fall with wavelength. Between the two bows no once- or twice-reflected light can arrive, and the sky there is darker: Alexander's dark band, from 42.5° to 50.1°.

**Try.** Raise one ray to 0.95 mm: it is seen farther inside the bow. Fill the drop with N-BK7: n = 1.516 and the primary bow shrinks to 21.40°. Switch on the what-if "light without colours" from the right-click menu: every colour leaves at 42.08° and the bow is white ([A universe where light has no colours](preset:COLOURLESS_RAINBOW)).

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
```

**Sources.** R. Descartes, *Les Météores* (1637), Discours VIII, in *Œuvres*, ed. Adam and Tannery, vol. 6, pp. 337 and 340 (D11d.5). IAPWS R9-97 (D11d.7). MIT 8.02 (Lewin), Spring 2002, Lecture 31.
