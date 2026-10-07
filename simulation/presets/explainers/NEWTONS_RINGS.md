**The question.** Newton pressed a lens of long focal length on a flat plate of glass and saw rings round the point where they touch. In the *Opticks* he measured, in light of one colour, the thickness of the air at the brightest part of each of the first six rings: 1, 3, 5, 7, 9 and 11 parts of 178 000 of an inch (OPTICS, D11d.2). The centre, where the glasses touch, was dark. Why do the thicknesses climb by odd numbers, and why is the middle dark?

**The calculator's answer.** The film of air between two pieces of glass reflects twice. The wave in the upper glass meets the air with Fresnel's amplitude ρ = (n − 1)/(n + 1), which is 0.2054 for N-BK7 at 571 nm. The wave in the air meets the lower glass with −ρ: the sign flips because the second medium is denser, a half-wave shift. Airy's sum of the two reflections, with δ = 2π n_air t/λ the phase across a gap t, gives

  R = 4ρ² sin²δ / ((1 − ρ²)² + 4ρ² sin²δ).

R is zero where the glasses touch (t = 0) and greatest, 4ρ²/(1 + ρ²)² = 0.1554, where δ = π/2, 3π/2, 5π/2 and so on, that is at t = (2m − 1) λ/(4 n_air). The brightest parts therefore lie at 1, 3, 5, 7, 9, 11 times the first thickness, as Newton measured. The first thickness fixes the wavelength: 1/178 000 inch is 142.70 nm, so λ = 4 n_air × 142.70 nm = 570.95 nm with air's index 1.000277. The scene takes this wavelength, chosen so that ring 1 meets Newton's figure.

A lens surface of radius of curvature R = 1 m leaves a gap t = R − √(R² − r²), close to r²/(2R), at a distance r from the contact. Ring m is then at r = √((m − ½) λ R/n_air): 0.5342 mm for ring 1.

**In the scene.** One wave bench, "Newton's rings", with one experiment, "Lens on glass": a lens surface of N-BK7 with a radius of curvature of 1 m on a flat of N-BK7, light of 570.95 nm, six rings drawn. The bench holds the steady pattern (A11.82), so the clock of 2 ms only gives the scene its stop. The plot shows the reflectance against the distance from the contact, from 0 to 1.851 mm, the last dark ring.

**Look.**

*t = 0 s.* The curve starts at zero at the contact and rises to six peaks of 0.1554, each closer to the last, the rings crowding as r² grows. Dotted marks stand at the found rings.

*t = 0.002 s.* The scene stops. The reflectance at the contact is 2 × 10⁻³¹ ± 2 × 10⁻³¹: zero. The bright rings sit at gaps of 1.000014, 3.000041, 5.000069, 7.000096, 9.000123 and 11.00015 parts of 178 000 inch, each ± 9 × 10⁻⁸, found by golden-section search on the curve (A11.85). Their radii are 0.5342, 0.9253, 1.1946, 1.4134, 1.6027 and 1.7718 mm. The closed form √(λR/2) for ring 1 gives 0.5342258 mm ± 1 × 10⁻⁷, and the search gives 0.5342258 mm ± 2 × 10⁻⁸. The six evidence rows set each gap beside Newton's figure; his carry no uncertainty, so every verdict is undecided (DATA.md).

**What it shows.** Odd numbers follow from the half-wave flip: the two reflections cancel where the film is thin, and add where the extra path of 2t makes up half a wavelength. Newton explained the same sequence by "fits of easy reflection and of easy transmission" that each particle of light passes through at equal intervals; the wave explanation also gives the dark centre, which the fits must assume. Young's table of wavelengths (YOUNGS_DOUBLE_SLIT) was computed from these rings.

**Try.** Right-click the bench and switch on "What if a reflection had no half-wave flip". The centre now reflects 0.1554, the same as the greatest reflectance, and the bright rings move to even multiples: gaps of 2.000027, 4.000055, 6.000082 and 8.00011 parts of 178 000 inch, with ring 1 at 0.7555 mm. A centre that is bright is not what Newton saw. Click the plot to place the probe: at 0.5342 mm it reads 0.155423, at 0.8 mm it reads 0.024802.

**Build it yourself.**

```python
from simulation.presets.tier11d_bench import m

scene.set_step_size(decimal("1e-3", SECOND))
scene.stop_at_time(decimal("2e-3", SECOND))
scene.add_wave_bench("Newton's rings")
scene.add_newtons_rings("Newton's rings", "Lens on glass", m("1"), (m("570.95e-9"),))
```

**Sources.** I. Newton, *Opticks*, 4th ed. (1730), Book II, Part I, Observation 6, and Part II (OPTICS, D11d.2). SCHOTT, N-BK7 (D11d.6). Stone and Zimmerman, NIST, the modified Edlén equation (D11d.9). MIT 8.03 (Lewin), Fall 2004, Lecture 20.
