### The question

Foucault's plane turns once in a day at a pole, and an hour of watching moves it a few degrees. A turntable spinning at 0.3 rad/s makes the same effect fast enough to follow in ten seconds. A 2.4 m pendulum with a 7 kg bob hangs over the middle of the turntable and is let go from 0.1 m off centre. Seen from the ground its plane stays where it was. What does the plane do for someone standing on the turntable, and what shape does the whole swing have when time is drawn as a third axis?

### The calculator's answer

On the ground the string's horizontal pull is −(m g / L) r, a force toward the point below the pivot, with k = m g / L = 7 × 9.8202 / 2.4 = 28.64 N/m. It never pushes the bob off its line, so the bob swings along the x axis, x(t) = 0.1 cos(ω₀ t) with ω₀ = √(k / m) = √(28.64 / 7) = 2.0227 rad/s, a period of 3.106 s. At 5 s the calculator reads x = 0.1 cos(10.114) = −0.07720 m.

The turntable turns at ω = 0.3 rad/s. Its axes stand at θ = ω t, and a rider reads x' = Rᵀ(θ) x, the scene's vector turned back by θ. A bob swinging through the centre, with x × v = 0, has its bearing turn at

φ̇' = (x' × v') / |x'|² = −ω = −0.3 rad/s,

so the plane's bearing turns clockwise by 0.3 × 10 = 3 rad, 171.9°, in the ten seconds, and a full turn takes 2π / 0.3 = 20.94 s. On the turntable the Coriolis force −2 m ω k × v' acts across every swing, to the right of the velocity, and the centrifugal force m ω² x' acts outward; both together keep the bob in a plane that turns.

### In the scene

A flat scene stepped every 5 ms by velocity Verlet, with no field: the string's pull is a spring of zero rest length to the point below the pivot, as in Foucault's pendulum on the turning Earth at Blumenau. The Turntable is a rigid disc of 1000 kg and radius 1 m at the origin, turning at 0.3 rad/s. The Bob, 7 kg, starts at rest at (0.1, 0) m. The scene is read from a frame riding the turntable and turning with it (`set_frame(floor.id, turning=True)`, A6.13), and the view opens stacked through time. The scene stops at 10 s.

### Look

The Frame tab lists the bob as the turntable reads it. The view draws x' and y' across the floor and time up; the blue line is the bob's world line and its dotted shadow on the floor is the path the plane view draws. The red lines are the ground's x axis at about 18 moments, and the dotted red line is the ground's origin.

At t = 0 s, the bob is at x' = (0.1, 0) m and reads v' = (0, −0.03) m/s: at rest on the ground, it moves on the turntable at −ω k × x'. Its acceleration reads (−0.418143, 0) m/s², the string's pull (−2.864, 0) N over 7 kg, plus the centrifugal force (0.063, 0) N and the Coriolis force (−0.126, 0) N over the mass.

At t = 2.5 s, on the ground the bob is at x = (0.0337681 ± 7 × 10⁻⁶, 0) m, the calculator's 0.0337661 m, moving at (0.190389, 0) m/s. The turntable has turned 0.75 rad. The bob reads x' = (0.0247078, −0.0230177) m and v' = (0.1324, −0.137189) m/s. The Coriolis force reads (−0.576193, −0.556081) N, 0.80 N in size, which is 2 × 7 × 0.3 × 0.1907, and across the velocity: its dot product with v' is zero.

At t = 5 s, the bob is at x = (−0.0771942 ± 1.3 × 10⁻⁵, 0) m on the ground, against the calculator's −0.077197 m. On the turntable it reads x' = (−0.0054605, 0.0770009) m and v' = (0.0321958, −0.126621) m/s. Its bearing is 94.06°, which is 180° − 0.3 × 5 rad (85.94°), and x' × v' / |x'|² = −0.30001 rad/s.

At t = 10 s, on the ground the bob is at x = (0.019179 ± 2.7 × 10⁻⁵, 0) m, the calculator's 0.0191875 m. On the turntable it reads x' = (−0.0189871 ± 2.6 × 10⁻⁵, −0.00270655) m: its bearing is 188.11°, the ground's 0° turned back by 3 rad, and x' × v' / |x'|² reads −0.3 ± 0.0064 rad/s. What the counted forces leave unexplained holds zero at every moment printed, (2.8 × 10⁻¹⁷ ± 2.3 × 10⁻⁴, 1.4 × 10⁻¹⁷ ± 9.6 × 10⁻⁵) m/s² at the last: the laws hold.

### In three axes

The sandbox opens this preset stacked through time, and dragging the view turns it. The view from the turntable stands at the right and the view from the ground at the left, on one scale (the Frame tab's "beside the scene's own frame" turns the ground's view off). The Top button looks straight down the time axis, where the plane view's rosette appears as the shadow on the floor.

Drawn from the turntable, the view opens on a sheet that twists. The bob's world line is a sine wave lying in a plane that turns at −0.3 rad/s about the time axis, and the red ribbon, the ground's x axis through time, winds the same way. Drawn from the ground, the same run is one flat sheet: the sine wave lies in the plane y = 0 stood up along time, and the red ribbon, now the turntable's x axis, winds once round the time axis in 20.94 s, through 3 rad at 10 s.

A change to a frame that turns is a twist of the whole stack about the rider's world line, the vertical line through the origin. A change to a frame that moves at constant velocity is a shear.

### What it shows

Foucault's turning plane is a twist in spacetime. Nothing turns the plane among the stars. The floor's axes turn about the rider's world line, and every world line read in them twists with them, with the Coriolis force as the name of that twist in the forces. On the Earth the twist is Ω sin λ, 3.3 × 10⁻⁵ rad/s at Blumenau, and a run of 0.5 s shows a floor turned by 1.65 × 10⁻⁵ rad, too little to see; a turntable's twist is 9000 times larger, and the sheet's turning is visible in the run's ten seconds. The Earth's rate is only a smaller one of the same law.

### Try

Untick "count the frame's forces": the bob's unexplained acceleration becomes its whole a', and the verdict says the laws fail for it. Give the turntable no spin in the Inspector, and the sheet stays flat from both frames. Reverse its spin, and the plane turns anticlockwise on it. Give the bob a sideways velocity in the Inspector: its world line winds an ellipse round the time axis, and since the spring is linear the ellipse's axes still turn at −ω on the turntable.

### Build it yourself

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.005", SECOND))
scene.set_integrator("velocity verlet")
floor = scene.add_rigid_body(
    "Turntable",
    x=Vector2(0.0 * METRE, 0.0 * METRE),
    v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
    mass=decimal("1000", KILOGRAM),
    shape=shapes.Disc(decimal("1", METRE)),
    omega=decimal("0.3", RADIAN_PER_SECOND),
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
scene.stop_at_time(decimal("10", SECOND))
```

### Sources

L. Foucault, "Démonstration physique du mouvement de rotation de la Terre au moyen du pendule", Comptes rendus de l'Académie des sciences 32, 135 (1851); G. Petit and B. Luzum (eds.), IERS Conventions (2010), IERS Technical Note 36, Table 1.1; D. Kleppner and R. Kolenkow, An Introduction to Mechanics (2nd ed., 2014), chapter 9; V. I. Arnold, Mathematical Methods of Classical Mechanics (2nd ed., 1989), chapter 1, section 3, Galilean spacetime.
