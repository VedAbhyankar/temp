### The question

Newton's law gives the Earth's pull on a body as G M / R², and the fall of a stone measures that product. It does not give M. To weigh the Earth one must set its pull beside the pull of a mass one has weighed. In 1798 Henry Cavendish hung two small leaden balls on a six-foot arm from a fine wire, brought two leaden weights of 2 439 000 grains each up to them, their centres 8.85 inches apart, and read how far the weights drew the arm aside and how fast it swung. From 29 such results he found the Earth's mean density "5.48 times greater than that of water" (Phil. Trans. 88, 1798). How far does the modern Earth stand from his figure?

### The calculator's answer

A grain is 64.79891 mg and an inch 25.4 mm, so each weight is 158.04 kg and the centres 0.22479 m apart. The weight draws a ball toward it at a = G M_w / d² = 6.6743 × 10⁻¹¹ × 158.04 / 0.22479² = 2.0875 × 10⁻⁷ m/s². The Earth pulls the same ball down at g = G M_E / R², about 9.82 m/s², 47 million times as hard. The ratio is the whole measurement:

a / g = (M_w / d²) / (M_E / R²),  so  M_E = M_w R² g / (a d²),

and with the Earth's volume V the mean density is ρ = M_E / V. The constant G cancels, and Cavendish's paper works with ratios of attractions alone. Today G M_E = 3.986004418 × 10¹⁴ m³/s² (IERS 2010), G = 6.67430 × 10⁻¹¹ (CODATA 2018), and the GRS80 ellipsoid, a = 6 378 137 m and b = 6 356 752.3141 m, has V = (4/3) π a² b; so ρ = G M_E / (G V) = 5513.4 kg/m³, 5.513 times water.

### In the scene

No planet: Cavendish's torsion balance does what the empty scene does. Its wire carries the balls' weight, so the Earth's pull, straight down, does not move the arm, and only the sideways pull of the weights turns it. The leaden weight, 158.04 kg, sits 0.22479 m along x from a 1 kg ball (a stand-in; the ball's own mass does not change its acceleration). Both start at rest, are stepped every second under velocity Verlet with gravitation, and the scene stops at 120 s.

### Look

At t = 60 s. The ball has moved 3.7597 × 10⁻⁴ m toward the weight, against ½ a t² = 3.7575 × 10⁻⁴ m at the starting distance: the pull grows as the gap closes, by 0.3 % over the minute. The weight has moved toward the ball by 1/158 of that.

At t = 120 s. The ball is 1.5064 mm along, moving at 2.5164 × 10⁻⁵ m/s, against a t = 2.5050 × 10⁻⁵ m/s at the start's pull. The momentum stays zero and the energy, −4.69254 × 10⁻⁸ J, stays at its start within its ranges.

The evidence. Newton's law with today's figures gives 5.51341, its range from G's. Cavendish printed no uncertainty, so each σ below is his results' scatter over √n. Beside the mean of his 23 results with the second, stiffer wire, 5.4835 ± 0.040, it lies 0.75 σ away: it agrees. Beside the mean of all 29 as his averaging took them, 5.4824 ± 0.038, 0.81 σ: it agrees. Beside the mean of all 29 as printed, 5.4479 ± 0.041, 1.60 σ: it agrees. His stated 5.48 carries no uncertainty of its own, and that verdict is undecided.

### What it shows

A pull of 2 × 10⁻⁷ m/s², a fiftieth of a millionth of the Earth's, measured with a wire, a wooden arm and an ivory vernier read through telescopes from outside the room, weighed the Earth to half a percent. Cavendish's 23 later results agree with today's figure within one of their standard uncertainties; his 29 within two. His text gives 5.48 for the mean of each wire's results. The first wire's six as printed average 5.31; read with the third, 4.88, as 5.88, they average 5.478, his figure, so his averaging took 5.88. The row itself gives 4.88: his density is D = N² / (10683 B) before small corrections, and the next row, with the same time of swing, prints 5.07 for a deflection of 14.14 divisions against this row's 14.69, and 5.07 × 14.14 / 14.69 = 4.880. Both readings are compared above; the stiffer wire's 23, untouched by the question, carry his conclusion.

The density settled a question older than the measurement: the common rocks of the surface are far lighter than 5.5 times water, so the deep Earth must be denser than its crust, long before seismology found its core. And the same ratio, read the other way, is a measurement of G: G = a d² / M_w. Modern measurements of G still use torsion balances like his, and G, known to 22 parts per million (CODATA 2018), remains the least well known of the fundamental constants.

Two figures in the comparison are estimates. Water's density at a room's temperature in 1798 was about a thousandth below 1000 kg/m³, which would raise Cavendish's ratio by about 0.006, a seventh of its σ; and his grain is taken as today's.

### Try

Move the ball to twice the distance, 0.44958 m: its pull falls to a quarter, and after 120 s it has moved 0.376 mm, a quarter of 1.506 mm. Or change the weight's mass to 1 kg: the ball barely moves, and the weight moves toward it at the ball's own pull, G × 1 kg / d², the same both ways.

### Build it yourself

```python
scene.set_axes(2)
scene.set_step_size(decimal("1", SECOND))
scene.set_integrator("velocity verlet")
scene.set_gravitation(True)
scene.add_body(
    "Leaden weight",
    x=Vector2(cavendish.DISTANCE, 0.0 * METRE),
    v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
    mass=cavendish.WEIGHT,
)
scene.add_body(
    "Ball",
    x=Vector2(0.0 * METRE, 0.0 * METRE),
    v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
    mass=decimal("1", KILOGRAM),
)
scene.stop_at_time(decimal("120", SECOND))
```

### Sources

H. Cavendish, "Experiments to determine the density of the earth", Phil. Trans. 88, 469 to 526 (1798), read in the Philosophical Transactions archive's OCR; H. Moritz, "Geodetic Reference System 1980", Journal of Geodesy 74, 128 to 133 (2000); IERS Conventions (2010), table 1.1; CODATA 2018 (Tiesinga et al., Rev. Mod. Phys. 93, 025010, 2021); MIT 8.01 Fall 1999 (Lewin), Lecture 11 (Newton's law of universal gravitation).
