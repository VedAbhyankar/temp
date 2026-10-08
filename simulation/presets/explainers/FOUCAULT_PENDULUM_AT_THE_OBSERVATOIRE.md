### The question

On 3 February 1851 Léon Foucault told the Académie des sciences what a heavy bob on a long wire does. In a cellar a 5 kg brass sphere hung on a 2 m wire; its plane of swing drifted to the observer's left, and its trace on the floor, he wrote, "ne fait pas un tour entier dans les vingt-quatre heures". In the Méridienne room of the Observatoire he gave the wire 11 m. His note states a law for the drift: the plane's displacement equals the Earth's angular motion in the same time multiplied by the sine of the latitude. It prints no rate in degrees an hour. What does that law give for an 11 m pendulum at the Observatoire, and does the cellar's one measured statement allow it?

### The calculator's answer

Seen from the stars, nothing turns the plane. For small swings the wire's tension pulls the bob back toward the point below the pivot with a horizontal force −(m g / L) r, where r is the bob's place in the horizontal plane: the tension's horizontal share for an angle θ is m g sin θ, and sin θ = r / L. That pull points along r, so it never pushes the bob off the line it swings on.

The floor turns under it. The Earth spins at Ω = 7.292115 × 10⁻⁵ rad/s. At latitude λ the share of that spin about the local vertical is Ω sin λ. The Observatoire's latitude, 48° 50′ 11″ N, is 48 + 50/60 + 11/3600 = 48.83639°, and sin λ = 0.752833. So the floor turns anticlockwise, seen from above, at Ω sin λ = 7.292115 × 10⁻⁵ × 0.752833 = 5.48975 × 10⁻⁵ rad/s.

Read from the floor, the bearing of a swing through the centre turns at

φ̇' = (x' × v') / |x'|² = −ω = −Ω sin λ = −5.48975 × 10⁻⁵ rad/s,

or 5.48975 × 10⁻⁵ × (180/π) × 3600 = 11.323 degrees an hour, clockwise seen from above: a full turn in 31.79 hours. Clockwise seen from above is leftward for the observer, the way Foucault saw the trace move.

Foucault's cellar bounds the rate from above: a full turn in 24 hours is 360° / 24 h = 15° an hour, and the rate lies below it. The sine law predicts 11.323 / 15 = 0.755 of that bound, and every rate the run allows lies below it.

### In the scene

A flat scene, the horizontal plane at the Observatoire seen from above, stepped every 1 ms. The Floor is a rigid disc of 1000 kg and radius 1 m at the origin, turning at Ω sin λ, computed in the preset from the IERS figure for Ω and the latitude. The Bob, 5 kg, starts at rest at (0.1, 0) m, 0.1 m from the point below the pivot: an angle of 0.1 / 11 = 0.0091 rad. The wire's horizontal pull is a spring of zero rest length to that point, k = m g / L = 5 × 9.8202 / 11 = 4.464 N/m (Tier 9's spring, standing in for the tension's small-angle share). The scene is read from a frame riding the floor and turning with it (`set_frame(floor.id, turning=True)`, A6.13). It stops at 0.5 s.

The note prints the wire's length, 11 m, and prints no mass for that bob. The Bob's 5 kg is the cellar sphere's. The turning does not depend on the mass, since the pull scales with it.

### Look

The Frame tab lists the bob as the floor reads it; the Evidence panel sets its turning beside Foucault's bound.

At t = 0.5 s, in the floor's frame the bob is at (0.0890659, −2.44475 × 10⁻⁶) m and moving at (−0.0430074, −3.70899 × 10⁻⁶) m/s: the floor has turned 2.74 × 10⁻⁵ rad beneath it, and 2.74 × 10⁻⁵ × 0.0890659 = 2.44 × 10⁻⁶ m. The Coriolis force on it reads (−2.0 × 10⁻⁹, 2.361 × 10⁻⁵) N, 2 × 5 × 5.48975 × 10⁻⁵ × 0.0430074. Its bearing turns at −5.48975 × 10⁻⁵ ± 6.8 × 10⁻⁸ rad/s: 11.323 ± 0.014 degrees an hour clockwise. Beside Foucault's bound of 7.27221 × 10⁻⁵ rad/s the prediction stands at 0.75 of the limit, and the Evidence panel reads "allowed".

### What it shows

The sine law is the Earth's spin read from its floor: the first law holds among the stars, and the floor's frame needs the Coriolis force to explain what it sees. At Paris the plane takes 31.79 hours for a turn. Foucault's note gives the law and one measured statement, that the cellar's plane turns less than once in 24 hours; the statement allows the law and does little more, since every rate from zero to 15° an hour passes it. It prints no measured rate in degrees an hour and no latitude, so no measured rate of 1851 stands beside the law. The sine law is Foucault's prediction and has no row in the datasets; the measured rates are Scatena and Cammarosano's runs at Blumenau, 26.9° S, in [Foucault's pendulum on the turning Earth](preset:FOUCAULT_PENDULUM_AT_BLUMENAU), where the same law gives 6.81 degrees an hour. The limit of the idealization stands: the floor turns as one rigid body and the pull acts at once (A5), and the swing's own Airy precession, which grows with the amplitude, is absent from a swing of 0.0091 rad.

### Try

Untick "count the frame's forces": the verdict for the bob fails. Its unexplained acceleration reads (−1.4 × 10⁻¹⁰, 4.72199 × 10⁻⁶) m/s², the Coriolis force over 5 kg, 4.7 × 10⁻⁶ m/s² across the swing, outside the narrow range across it. Move the scene to the equator by giving the floor no spin: the bearing never turns. Move it to the North Pole by giving the floor Ω itself: the bearing turns clockwise at 15.04 degrees an hour, a full turn in 23.93 hours, a sidereal day.

### Build it yourself

```python
EARTH_SPIN = decimal("7.292115e-5", RADIAN_PER_SECOND)
OBSERVATOIRE = (
    decimal("48", DIMENSIONLESS)
    + decimal("50", DIMENSIONLESS) / decimal("60", DIMENSIONLESS)
    + decimal("11", DIMENSIONLESS) / decimal("3600", DIMENSIONLESS)
)
scene.set_axes(2)
scene.set_step_size(decimal("0.001", SECOND))
vertical_spin = EARTH_SPIN * angles.sin(angles.degrees(OBSERVATOIRE))
floor = scene.add_rigid_body(
    "Floor",
    x=Vector2(0.0 * METRE, 0.0 * METRE),
    v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
    mass=decimal("1000", KILOGRAM),
    shape=shapes.Disc(decimal("1", METRE)),
    omega=vertical_spin,
)
bob = scene.add_body(
    "Bob",
    x=Vector2(decimal("0.1", METRE), 0.0 * METRE),
    v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
    mass=decimal("5", KILOGRAM),
)
pull = decimal("4.464", NEWTON / METRE)
scene.add_spring("Wire's pull", bob.id, pull, anchor=Vector2(0.0 * METRE, 0.0 * METRE),
                 rest_length=0.0 * METRE)
scene.set_frame(floor.id, turning=True)
scene.stop_at_time(decimal("0.5", SECOND))
```

### Sources

L. Foucault, "Démonstration physique du mouvement de rotation de la terre au moyen du pendule", Comptes rendus de l'Académie des sciences 32, 135-138 (1851, session of 3 February), p. 136 for the sine law, p. 137 for the cellar's wire and sphere, p. 138 for the 24 hours and the 11 m wire, read in the proofread transcription of the volume's scan at fr.wikisource.org; the Observatoire's latitude, 48° 50′ 11″ N, from the French Wikipedia article "Observatoire de Paris" (a secondary source); G. Petit and B. Luzum (eds.), IERS Conventions (2010), IERS Technical Note 36, Table 1.2, the Earth's nominal mean angular velocity; D. Kleppner and R. Kolenkow, An Introduction to Mechanics (2nd ed., 2014), chapter 9.
