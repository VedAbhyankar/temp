**The question.** In Experiment 3 of the *Opticks* Newton let sunlight through a hole a quarter of an inch wide and through a prism whose refracting angle was 64°, set so that the refractions at entry and exit were equal. On a wall 18½ feet away the Sun's round image was about 2⅛ inches broad and about 10¼ inches long (OPTICS, D11d.2). A prism of the same angle in N-BK7 turns each colour by its own amount: by how much, and how long a spectrum does it make?

**The calculator's answer.** A ray crosses a prism of apex A symmetrically when it is turned least, and then

  D_min = 2 asin(n sin(A/2)) − A,

with n the glass's index against the air around it. SCHOTT's Sellmeier formula for N-BK7 (D11d.6) and the Edlén equation for air (D11d.9) give n = 1.530423 at 400 nm and 1.512654 at 700 nm. With A = 64°, violet is turned 2 asin(1.530423 × 0.529919) − 64° = **44.3876°** and red **42.5634°**: a spectrum **1.824°** long. At the sodium line, 589.3 nm, n = 1.516315 and D_min = 42.9360°, met when the ray strikes the first face at (A + D)/2 = 53.468°.

Newton's own spectrum, read from his figures: the Sun's half degree widens every colour's image alike, so the spread of the colours is the length less the breadth, (10¼ − 2⅛) inches over 18½ feet = 8.125/222 = 0.036599 rad = **2.097°**; his straight sides, about 8 inches, give 2.065°. His figures carry Newton's own "about" and no uncertainty, so the comparison gives no verdict. His glass and his eye's range of colours both enter his 2.1°.

**In the scene.** One table in air, 9 cm across. A prism of N-BK7 with sides of 3 cm and an apex of 64° stands on the x axis. A ray of sunlight starts at (−5.45 cm, −0.56 cm) heading 21.47° above the axis; the first face's inward normal points 32° below the axis, so the ray meets it at 53.47°, the least deviation's angle for yellow light. It carries seven wavelengths, 400 to 700 nm, each traced by itself.

**Look.**

*t = 0 s.* Every colour leaves the source together; the seven paths lie on one line up to the first face.

*t = 0.2 ns.* The fronts have crossed the prism. Inside the glass each colour runs on its own line: violet heads 0.33° below the axis, yellow 0.0009° above it, red 0.088° above. The yellow ray runs parallel to the base, the mark of the least deviation.

*t = 0.6 ns.* The scene stops. The 589.3 nm ray leaves heading −21.4660°: turned through 21.47 + 21.4660 = 42.936°, its least deviation. Violet leaves at −22.9279°, turned 44.398°; red at −21.0940°, turned 42.564°. Each lies within 0.011° of its own least deviation; only yellow crosses exactly symmetrically. The spectrum leaving the prism is 22.9279 − 21.0940 = **1.834°** long.

**What it shows.** Glass's index falls as the wavelength grows, and every colour obeys Snell's law with its own index. Glass bends blue more than red because its electrons, bound like springs with resonances in the ultraviolet, answer the faster oscillation more strongly: Sellmeier's formula. Newton's spectrum is that law seven times over, and his 2.1° stands 15 percent beyond N-BK7's 1.8° from 400 to 700 nm: his glass, or the colours his eye counted beyond that range, spread the light further.

**Try.** Turn the source a degree either way: every colour is turned a little more, since 42.94° is a least. Fill the prism with water (`set_element_medium`): its spectrum is 1.12° long. Switch on the what-if "light without colours" from the table's right-click menu: the seven paths become one.

**Build it yourself.**

```python
from simulation.presets.tier11d import WHITE, at, colours, degrees, heading

scene.set_step_size(decimal("1e-11", SECOND))
scene.stop_at_time(decimal("6e-10", SECOND))
scene.add_optical_table("Newton's prism", size=decimal("0.09", METRE))
scene.add_prism("Newton's prism", "Prism", at("0", "0"), decimal("0.03", METRE), degrees("64"))
scene.add_ray("Newton's prism", "Sunlight", at("-0.0545", "-0.0056"), heading("21.47"),
              colours(*WHITE))
```

**Sources.** I. Newton, *Opticks*, 4th ed. (1730), Book I, Part I, Proposition II, Experiment 3 (D11d.2). SCHOTT, Optical Glass Datasheet Collection, N-BK7 (D11d.6). Stone and Zimmerman, NIST, the modified Edlén equation (D11d.9). MIT 8.02 (Lewin), Spring 2002, Lecture 29.
