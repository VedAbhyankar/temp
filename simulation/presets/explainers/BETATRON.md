**The question.** In 1940 D. W. Kerst accelerated electrons to 2.3 MeV with no electrode anywhere to push them, by the electric field that accompanies a changing magnetic field, on stable circular orbits in a tube 7.5 cm in radius (Phys. Rev. 58, 841 (1940), D11b.9; the paper unread, its account as search summaries give it, listed in docs/sources/TO_READ.md). How can a field with no charge at either end speed a particle up, and what keeps the particle on its circle while it gains speed?

**The calculator's answer.** Two fields rise together. A guide field B_g fills the orbit and rises at Ḃ_g = 100 T/s; a core of radius R₀ = 5 cm inside the orbit carries an extra field rising at Ḃ_c. On the orbit, r = 7.5 cm, Faraday's law gives the induced field round it, E = (1/(2π r)) dΦ/dt with Φ = π R₀² B_c + π r² B_g (A11.25). The tangential push e E changes the momentum: dp/dt = e E. A circle of radius r in the guide field needs p = e B_g r, so dp/dt = e Ḃ_g r. The two agree when

    R₀² Ḃ_c + r² Ḃ_g = 2 r² Ḃ_g,   that is   Ḃ_c = (r/R₀)² Ḃ_g = 225 T/s:

the field on the orbit is half the mean field inside it, the betatron condition. Each part then gives E = 3.75 V/m on the orbit, 7.5 V/m in all. Starting from rest when both fields are zero, the proton's speed grows as v = (e/m) Ḃ_g r t = 7.1841 × 10⁸ t m/s, and it turns through (e/m) Ḃ_g t²/2 radians. The condition holds whatever the particle's mass, and it holds for Kerst's fast electrons as well, since p = e B r and dp/dt = e E stay true at any speed.

**In the scene.** A flat scene, no planet. A proton starts at rest 7.5 cm from the axis; two ramped solenoids share the axis, the guide field 0.2 m in radius and the core 5 cm. The scene steps by Boris every 40 ns, the solenoids' E and B read at each step's clock (A11.25). The run stops at 0.2 ms. Energy, momentum and angular momentum are withheld: the induced field's work is paid by whatever ramps the solenoids (A11.17).

**Look.**

*t = 0.05 ms.* The proton at (0.0621963, 0.041916) m, 0.0750022 m from the axis, moving at 35 920.1 m/s, the calculator's 35 920.6 m/s. Its kinetic energy is 1.07905 × 10⁻¹⁸ J, 6.735 eV. It has turned 1.91 times, clockwise.

*t = 0.1 ms.* 0.0750092 m from the axis at 71 837 m/s against 71 841 m/s, 26.94 eV: twice the speed, four times the energy, in four times the turning (7.62 turns).

*t = 0.2 ms.* 0.07504 ± 0.0035 m from the axis at 143 647 m/s against 143 682 m/s; 1.72569 × 10⁻¹⁷ J, 107.71 eV against 107.76 eV, after 30.49 turns. The guide field has reached 0.02 T. The proton lies at −173.85° against the calculator's −176.53°: Boris's phase lag, 0.047 rad in 191.6 rad, which grows with the square of the angle turned in a step (0.077 rad a step at the end). At 20 ns it is 0.0117 rad, a quarter. β = 4.8 × 10⁻⁴, well inside the Newtonian bound (A11.14).

**What it shows.** A field with no source does work: no charge sits anywhere in the scene, and the proton gains 108 eV going round. The radius stays at 7.5 cm because the field on the orbit is half the mean field inside it. Kerst's machine used the same condition, with iron shaping the fields. His 2.3 MeV electrons are another matter: on a 7.5 cm orbit they need p = e B r with p c = 2.7642 MeV, a guide field of 0.12294 T. Newton's p = √(2 m T) gives 0.06819 T and a speed of 3.000 c. Kerst's own field decides between the two and is to be read, so the verdict is undecided (A0.40); the speed of 0.98333 c that relativity gives is Tier 13b's.

**Try.** Ramp the core at 100 T/s, the same as the guide field: the mean field inside the orbit falls below twice the field on it, the proton gains too little momentum for its circle, and it spirals in. Ramp the core at 400 T/s: it spirals out.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.00000004", SECOND))
centre = Vector2(0.0 * METRE, 0.0 * METRE)
proton = scene.add_body(
    "Proton",
    Vector2(decimal("0.075", METRE), 0.0 * METRE),
    Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
    PROTON_MASS,
)
scene.set_charge(proton.id, ELEMENTARY_CHARGE)
# the guide field fills the orbit; the core's flux is the other half of the orbit's flux
scene.ramp_solenoid(
    "Guide field", centre, decimal("0.2", METRE), decimal("100", TESLA_PER_SECOND)
)
# (0.075 m / 0.05 m)^2 x 100 T/s: the betatron condition
scene.ramp_solenoid("Core", centre, decimal("0.05", METRE), decimal("225", TESLA_PER_SECOND))
scene.stop_at_time(decimal("0.0002", SECOND))
```

**Sources.** D. W. Kerst, "Acceleration of electrons by magnetic induction", Phys. Rev. 58, 841 (1940); D. W. Kerst and R. Serber, Phys. Rev. 60, 53 (1941) (to read); MIT 8.02 Spring 2002 (W. Lewin), Lecture 16; Feynman, Lectures Vol. II, §17-3 (from memory).
