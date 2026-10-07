**The question.** The Earth is a magnet, and charged particles from the Sun are caught by its field and run along its lines from one hemisphere to the other. What are the three motions of one proton in a dipole's field, and how well does the first-order theory of a charge circling a changing field describe a run of them?

**The calculator's answer.** A point dipole of moment m along +z makes on its equator, at the distance r, B = (μ₀/4π) m/r³ pointing along −z (A11.11): at r = 1 m, for m = 2.2 × 10⁵ A m², B₀ = 10⁻⁷ × 2.2 × 10⁵ = 0.022 T. The numbers are chosen, scaled down from the Earth, whose moment and distance the register does not hold. A proton at 5 × 10⁴ m/s with a pitch angle of 40° at the equator has v⊥ = 32139.4 m/s and v∥ = 38302.2 m/s. It gyrates at Ω = q B₀/m = 2.10734 × 10⁶ rad/s, a turn in 2.9816 μs, on a circle of m v⊥/(q B₀) = 1.5251 cm, 1.5% of the distance 1 m to the dipole. To first order in that ratio the proton has three motions (Jackson ch. 12). It gyrates about a line of the field. It bounces along the line between two mirror points, where B = B₀/sin² α₀ = 2.4203 B₀; on the line r = L cos² λ the field is B = B₀ √(1 + 3 sin² λ)/cos⁶ λ, so the mirror lies at the latitude λ_m = 26.249°, z_m = L cos² λ_m sin λ_m = 0.35576 m. The path from the equator to a mirror is 0.48235 L and takes 18.39 μs, by ∫ ds/v∥ with v∥ = v √(1 − sin² α₀ B/B₀): a half bounce, mirror to mirror, 36.78 μs, and the bounce 73.55 μs. And it drifts round the Earth, in longitude, because B falls outward and its lines curve: at the equator, (3 m/(q B₀ L)) (v⊥²/2 + v∥²) = 2.82 km/s, less off the equator.

**In the scene.** A scene in space, a **Dipole, 2.2e5 A m²** at the origin along +z (a magnet, A11.11), and a **Proton** at (1.015251, 0, 0) m, one gyroradius outside the line r = 1 m, moving with (0, 32139.38, 38302.22) m/s. The step is 30 ns, Ω dt = 0.063 at the equator and 0.15 at the mirror (A11.12). The run stops after 2467 steps, 74 μs, a bounce and a little. The Coulomb push is irrelevant to one charge.

**Look.**

*t = 0.* The speed reads 5 × 10⁴ m/s. The field at the proton's place is 0.0210 T, since it sits 1.5 cm outside the line.

*t = 1.8e-5.* The proton is at (0.68077, 0.02565, 0.3613) m, at the northern mirror: its gyration-averaged latitude is 28.2°, and v∥ reads −3982 m/s, nearly zero. The calculator's z_m is 0.3558 m; the proton's own z reaches 0.37600 m in the run and −0.37598 m at the southern mirror, 0.0202 m beyond, 2.1 gyroradii of 9.8 mm at the mirror: the theory holds to the first order in the ratio of the gyroradius to the scale of B.

*t = 5.67e-5.* At the southern mirror, (0.67782, 0.05306, −0.36333) m. The turning points came at about 19 μs and 57 μs, a half bounce of 38 μs, 3% above the calculator's 36.8 μs. The equator was crossed near 37.8 μs, moving south.

*t = 7.4e-5.* At (0.97634, 0.12044, −0.065) m, returning to the equator. Its longitude, averaged over a gyration, has risen from 0.63° to 6.25° by 72 μs: 3.1° each half bounce eastward, 1.4 km/s on the average, about half of the 2.82 km/s at the equator. The speed reads 49999.998 m/s, within 4 × 10⁻⁸ of its start: the magnetic force does no work (A11.6). The ranges read ±1.1 mm on the place and ±1.7 km/s on the velocity, ±2.2 mm and ±6.2 km/s near the mirror, the proven error of a step that turns 0.15 rad (the step's own phase lag, π (Ω dt)²/6 = 0.012 rad a turn at the mirror).

**What it shows.** One motion at a time is a circle, a mirror or a drift; the three together, at scales 1.5 cm, 1 m and a whole circuit, are the radiation belt that holds the particles of the aurora. The scales can be told apart only because the gyroradius is small beside the line's length: the run's 3% error in the bounce and 2 gyroradii in the mirror are the price of 1.5%, and they fall with it. At each hemisphere the bounce ends where the field has doubled and a half; a particle whose mirror lies in the atmosphere, below 100 km in the Earth's, is lost to it and makes the light. The calculator's figures are first-order theory, and the run is the check: they differ by 3% in the bounce and by 2 gyroradii in the mirror.

**Try.** Raise the pitch angle toward 90° (set the proton's velocity across z): the mirror comes nearer the equator, z_m → 0. Lower it: by the formula the mirror lies at 52.5° latitude for 10° and at 60.7° for 5°, and at 0° there is none, the proton running down the line into the atmosphere. Turn the dipole round (a moment along −z, as the Earth's is, pointing south): the same orbit, mirrored, and the proton drifts west, as the Earth's protons do.

**Build it yourself.**

```python
scene.set_axes(3)
scene.set_step_size(decimal("3e-8", SECOND))  # Omega dt = 0.063 at the equator
moment = decimal("2.2e5", AMPERE_METRE_SQUARED)
scene.add_magnet("Dipole, 2.2e5 A m²", _place("0", "0", "0"),
                 Vector3(0.0 * moment, 0.0 * moment, moment))  # fmt: skip
proton = scene.add_body("Proton", _place("1.015251", "0", "0"),
                        _speed("0", "32139.38", "38302.22"), PROTON_MASS)  # fmt: skip
scene.set_charge(proton.id, ELEMENTARY_CHARGE)
scene.stop_at_time(decimal("7.4e-5", SECOND))  # 2467 steps, one bounce
```

**Sources.** MIT 8.02, Walter Lewin, Spring 2002: Lecture 19 (the aurora borealis). J. D. Jackson, *Classical Electrodynamics*, 3rd ed., ch. 12 (motion in slowly varying fields; the Earth's radiation belts). R. P. Feynman, R. B. Leighton and M. Sands, *The Feynman Lectures on Physics*, Vol. II, ch. 29. The Earth's dipole moment, the register does not hold: the figures here are chosen.
