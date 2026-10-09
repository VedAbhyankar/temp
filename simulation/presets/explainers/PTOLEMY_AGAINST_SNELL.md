**The question.** In the second century Ptolemy set a bronze disc upright in a basin of water, half in and half out, and read off the angle a sight line made in the water for each angle in the air, at 10° steps (OPTICS, D11d.1, from A. M. Smith's translation, p. 233). Fifteen centuries before Snell, did his table find the law of refraction?

**The calculator's answer.** Snell's law, sin i = n sin r, with water against air from IAPWS R9-97 and the Edlén equation, n = 1.332986 at 589.3 nm, gives r = 7.4852°, 14.8673°, 22.0304°, 28.8303°, 35.0774°, 40.5181°, 44.8258° and 47.6291° for i = 10° to 80°. Ptolemy's table reads 8, 15½, 22½, 29, 35, 40½, 45½ and 50. His translator judges the observations good "to within around half a degree"; read as a bound a = 0.5°, a rectangular distribution has σ = a/√3 = 0.289° (DATA.md).

The table has a pattern no readings have. Its first differences are 7½, 7, 6½, 6, 5½, 5, 4½: they fall by exactly half a degree at every step, so r = 0.825 i − 0.0025 i² reproduces every entry. Smith notes this rule of constant second differences, used in Babylonian astronomy for ephemerides. Ptolemy measured, then smoothed his readings with a rule.

**In the scene.** A table of air over a basin of water, 30 cm across. Eight rays meet one point of the surface at 10° to 80°.

**Look.**

*t = 0.1 ns.* The rays have entered the water and bent toward the normal.

*t = 0.5 ns.* The scene stops. Inside the water the rays head −82.5148°, −75.1327°, −67.9696°, −61.1697°, −54.9226°, −49.4819°, −45.1742° and −42.3709°, that is 7.4852° to 47.6291° from the downward normal: Snell's law, ray by ray. The evidence rows set each beside Ptolemy's entry: 1.78σ, 2.19σ, 1.63σ, 0.59σ, 0.27σ, 0.06σ and 2.34σ from 10° to 70°, each **agrees**; at 80°, 2.37° apart, **8.21σ: disagrees**.

**What it shows.** Ptolemy's table holds Snell's law within his half degree up to 70°, and fails beyond, where the sine law flattens toward the critical angle and his quadratic keeps climbing. His rule is a different curve: its own index, fitted by least squares to the eight entries, is 1.3057, and its residuals swing from positive at the ends to negative in the middle, a smooth pattern no random error makes. The figures behind the table were measurements; the table's last digits are arithmetic.

**Try.** Read his table for glass, also in the dataset (Table V.2: 7, 13½, 19½, 25, 30, 34½, 38½, 42): its second differences are half a degree too, and its fitted index is 1.495. Fill the basin with N-BK7 and compare.

**Build it yourself.**

```python
from engine.tier1_vectors.vector import Vector2
from engine.tier11d_optics import functions

scene.set_step_size(decimal("1e-11", SECOND))
scene.stop_at_time(decimal("5e-10", SECOND))
scene.add_optical_table("Ptolemy's basin", size=decimal("0.15", METRE))
scene.add_slab("Ptolemy's basin", "Water", Vector2(decimal("0", METRE), decimal("-0.04", METRE)),
               decimal("0.18", METRE), decimal("0.08", METRE), "water")
for angle in ("10", "20", "30", "40", "50", "60", "70", "80"):
    theta = decimal(angle, DIMENSIONLESS) * (functions.PI / 180.0)
    start = Vector2(-0.02 * functions.tan(theta) * METRE, decimal("0.02", METRE))
    scene.add_ray("Ptolemy's basin", f"Incidence {angle} degrees", start,
                  Vector2(functions.sin(theta), -functions.cos(theta)))
```

**Sources.** Ptolemy, *Optics*, Book V, tr. A. M. Smith, *Trans. Am. Phil. Soc.* 86(2) (1996), p. 233, ¶11, Table V.1 and notes 8 and 9 (D11d.1). IAPWS R9-97 (D11d.7). MIT 8.02 (Lewin), Spring 2002, Lecture 29.
