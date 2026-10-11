### The question

In 1851 Léon Foucault hung a heavy bob on a long wire and let it swing. Over the hours its plane of swing turned, steadily, as if pushed by nothing. In 2026 E. Scatena and V. A. Cammarosano ran a 2.4 m pendulum with a 7 kg bob at Blumenau, Brazil, 26.9208° south, for four runs of four days, and read its plane turning anticlockwise at 6.8, 6.8, 7.0 and 7.1 degrees an hour, each ± 0.3. What turns it?

### The calculator's answer

Seen from the stars, nothing turns the plane. For small swings the string's tension pulls the bob back toward the point below the pivot with a horizontal force −(m g / L) r, where r is the bob's place in the horizontal plane: the tension's horizontal share for an angle θ is m g sin θ, and sin θ = r / L. That pull points along r, so it never pushes the bob off the line it swings on, and the plane stays fixed among the stars.

The floor turns under it. The Earth spins at Ω = 7.292115 × 10⁻⁵ rad/s about its axis. At latitude λ that spin has a share Ω sin λ about the local vertical, the share that turns the horizontal plane. At Blumenau, λ = −26.9208°, and Ω sin λ = 7.292115 × 10⁻⁵ × (−0.452762) = −3.30159 × 10⁻⁵ rad/s: the floor turns clockwise, seen from above.

Read from the floor, the swing's bearing turns the other way. With the turning frame's velocity v' = Rᵀ v − ω k × x', and a bob that swings through the centre, x × v = 0, the bearing turns at

φ̇' = (x' × v') / |x'|² = −ω = −Ω sin λ = 3.30159 × 10⁻⁵ rad/s,

or 3.30159 × 10⁻⁵ × (180/π) × 3600 = 6.810 degrees an hour, anticlockwise: a full turn in 52.9 hours. In the floor's frame this turning is the Coriolis force at work, −2 m ω k × v', across the swing.

### In the scene

A flat scene, the horizontal plane at Blumenau seen from above, stepped every 1 ms. The Floor is a rigid disc of 1000 kg and radius 1 m at the origin, turning at Ω sin λ, computed in the preset from the IERS figure for Ω and the latitude as Scatena and Cammarosano print it. The Bob, 7 kg, starts at rest at (0.1, 0) m, 0.1 m from the point below the pivot: an angle of 0.1 / 2.4 = 0.042 rad. The string's horizontal pull is a spring of zero rest length to that point, k = m g / L = 7 × 9.8202 / 2.4 = 28.64 N/m (Tier 9's spring, here standing in for the tension's small-angle share). The scene is read from a frame riding the floor and turning with it (`set_frame(floor.id, turning=True)`, A6.13). The scene stops at 0.5 s.

### Look

The Frame tab lists the bob as the floor reads it; the Evidence panel sets its turning beside the four runs.

At t = 0.5 s, in the scene's frame the bob is at (0.0531249, 0) ± 0.0001 m, moving at (−0.171613, 0) ± 0.00021 m/s, on the line it started on. In the floor's frame it is at (0.0531249, 8.77 × 10⁻⁷) m and moving at (−0.171613, −1.079 × 10⁻⁶) m/s: the floor has turned 1.65 × 10⁻⁵ rad beneath it. The Coriolis force on it reads (5 × 10⁻¹⁰, −7.93228 × 10⁻⁵) N, 2 × 7 × 3.30159 × 10⁻⁵ × 0.171613. Its bearing turns at 3.30157 × 10⁻⁵ ± 4.6 × 10⁻⁷ rad/s: 6.81 ± 0.10 degrees an hour. Beside the four runs it agrees with each: 0.03σ from runs 1 and 2, 0.63σ from run 3 and 0.97σ from run 4.

### What it shows

The turning of Foucault's plane is the Earth's spin, read from its floor: the first law holds among the stars, and the floor's frame needs the Coriolis force to explain what it sees. The rate goes as sin λ: a full turn in a sidereal day at a pole, none at the equator, 52.9 hours at Blumenau. The verdict in the frame holds here too. Along the swing its range is 8.4 × 10⁻⁴ m/s², set by the place's range through the string's pull; across the swing, where the Coriolis force acts, it is far narrower, since nothing pushes the bob across its line among the stars. Foucault's own note of 1851 prints the sine law and no rate in degrees an hour; [Foucault's 11 m pendulum at the Paris Observatory](preset:FOUCAULT_PENDULUM_AT_THE_OBSERVATOIRE) sets the law at his latitude beside the one bound his cellar measured.

### Try

Untick "count the frame's forces": the verdict for the bob fails. Its unexplained acceleration reads (1.3 × 10⁻¹⁰, −1.13318 × 10⁻⁵) m/s², the Coriolis force over 7 kg, 1.1 × 10⁻⁵ m/s² across the swing: small, and outside the narrow range across it. Move the scene to the North Pole by giving the floor Ω itself, 7.292115 × 10⁻⁵ rad/s, anticlockwise seen from above: the bearing then turns clockwise at 15.04 degrees an hour, a full turn in 23.93 hours, a sidereal day.

### Build it yourself

```python
EARTH_SPIN = decimal("7.292115e-5", RADIAN_PER_SECOND)
BLUMENAU = decimal("-26.9208", DIMENSIONLESS)
scene.set_axes(2)
scene.set_step_size(decimal("0.001", SECOND))
vertical_spin = EARTH_SPIN * angles.sin(angles.degrees(BLUMENAU))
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
    mass=decimal("7", KILOGRAM),
)
pull = decimal("28.64", NEWTON / METRE)
scene.add_spring("String's pull", bob.id, pull, anchor=Vector2(0.0 * METRE, 0.0 * METRE),
                 rest_length=0.0 * METRE)
scene.set_frame(floor.id, turning=True)
scene.stop_at_time(decimal("0.5", SECOND))
```

### Sources

L. Foucault, "Démonstration physique du mouvement de rotation de la Terre au moyen du pendule", Comptes rendus de l'Académie des sciences 32, 135 (1851); E. Scatena and V. A. Cammarosano, "A short driven Foucault pendulum at 26.9 deg S latitude", Revista Brasileira de Ensino de Física 48, e20260135 (2026), Table 5; G. Petit and B. Luzum (eds.), IERS Conventions (2010), IERS Technical Note 36, Table 1.1, the Earth's nominal mean angular velocity; D. Kleppner and R. Kolenkow, An Introduction to Mechanics (2nd ed., 2014), chapter 9.
