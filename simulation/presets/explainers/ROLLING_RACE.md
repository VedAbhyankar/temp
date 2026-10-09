### The question

A ball, a disc and a ring of one mass and one radius are let go together on one slope. Which reaches the bottom first,
and by how much?

### The calculator's answer

A round body of mass m, radius R and moment of inertia I = k m R² rolls on a slope tilted θ. Along the slope the
weight's part m g sin θ pulls it down and the friction F at the contact holds it back; about the centre only the
friction turns it, with the arm R (the push across the slope passes through the centre, A7.5). Newton's second law and
Tier 6's torque law give

  m a = m g sin θ − F,   I α = F R.

Rolling without slipping, the contact point is at rest, v = ω R, so a = α R and F = I a / R² = k m a. Then

  a = g sin θ / (1 + k),   F = m g sin θ k / (1 + k).

Energy gives the same law. The contact point does not move, so the friction does no work, and a fall h = s sin θ
feeds both motions: m g h = ½ m v² + ½ I ω² = ½ m v² (1 + k), so v² = 2 (g sin θ / (1 + k)) s. The mass and the radius
cancel; the spread of the mass, k, decides. With the planet's pull at its surface, 9.82022 m/s², and sin 30° = ½:

- the ball, k = 2/5: a = 3.50722 m/s², 17.5361 m/s and 43.8403 m after 5 s;
- the disc, k = 1/2: a = 3.27341 m/s², 16.3671 m/s and 40.9176 m;
- the ring, k = 1: a = 2.45506 m/s², 12.2753 m/s and 30.6882 m.

Each needs F = m g sin θ k / (1 + k) of friction, 1.40289 N, 1.63670 N and 2.45506 N, and the steel can give up to
μ_s m g cos θ = 0.74 × 8.50457 N = 6.29338 N. All three roll. A ring would skid below μ_s = tan 30° / 2 = 0.289.

### In the scene

A flat scene on the Earth, stepped every 1 ms, e = 0. Three lanes, static steel boxes 100 m by 1 m turned 30°, their
centres 2 m apart across the slope, so the three rollers never meet. On each lies a 1 kg steel roller of radius
0.1 m, at rest, 45 m up its lane: the Ball (`shapes.Ball`, I = 2/5 m R²) at (38.6711, 23.0196) m, the Disc
(`shapes.Disc`, ½ m R²) at (37.6711, 24.7517) m and the Ring (`shapes.Ring`, m R²) at (36.6711, 26.4837) m. Steel on
steel grips at the handbook's 0.74 at rest and 0.57 sliding. The rollers are placed touching and at rest, so their
contacts begin before the first step (A8.6). The scene stops at 5 s.

### Look

At t = 0.001 s, the ball moves at (−0.00303735, −0.00175362) m/s, 0.00350722 m/s down the slope: a dt. The disc moves
at 0.00327341 m/s and the ring at 0.00245506 m/s, each a dt for its own a.

At t = 1 s, the ball's speed is 3.50722 m/s, the disc's 3.27341 m/s and the ring's 2.45506 m/s, each with a range
below 1e-7 m/s. Each spin is its speed over R: 35.0723, 32.7342 and 24.5506 rad/s.

At t = 5 s, the ball moves at (−15.1868, −8.76808) ± 5.3e-7 m/s, 17.5361 m/s, and spins at 175.362 ± 6.1e-6 rad/s;
the disc at 16.3671 m/s and 163.671 rad/s; the ring at 12.2753 m/s and 122.753 rad/s. The ball leads the disc by
2.92 m and the ring by 13.15 m. The disc's centre stands at (2.24248, 4.29692) ± (0.0071, 0.0041) m, 8.2 mm up the
slope from the calculator's (2.2354, 4.29283) m. The step moves each place by v dt with the velocity of the step's
start, so a body at constant acceleration falls behind by ½ a dt per unit of time, ½ × 3.27341 × 0.001 × 5 = 8.2 mm
by 5 s, a share of 2e-4 of the 40.9 m it rolled; the place's range holds it. The Laws table reads energy "kept":
729.314 ± 0.23 J against 729.201 J at the start, since rolling turns no work into heat.

### What it shows

The order of the race is set by k alone: the ball first, the disc second, the ring last, whatever their masses and
radii. A roller with its mass near the rim puts more of its fall into its spin and less into its motion.

The rolling contact keeps its ranges: at 5 s the speeds carry 5e-7 m/s. Each round body's arm from its centre to the
contact is the one vector −R n, so its range is R's and the normal's (A8.23); and the error the rows' geometry adds
lies along the direction the rows push, which the next step's solve takes back (A8.8).

### Try

Swap a lane's roller for a box: steel holds it, since tan 30° = 0.577 lies below μ_s = 0.74. Set the steel's
coefficients to 0.2: the ball and the disc still roll (0.165 and 0.192 needed), and the ring skids, its spin lagging
its speed over R.

### Build it yourself

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.001", SECOND))
scene.set_planet("earth")
scene.set_collisions("contact")
scene.set_restitution(decimal("0", DIMENSIONLESS))
tilt = angles.degrees(decimal("30", DIMENSIONLESS))
across = Vector2(-angles.sin(tilt), angles.cos(tilt))  # the ramp's outward normal
up = Vector2(angles.cos(tilt), angles.sin(tilt))  # up the ramp
steel = "mild steel"
scene.set_friction(steel, steel, FRICTION["Mild steel on mild steel, dry, static"],
                   FRICTION["Mild steel on mild steel, dry, sliding"])  # fmt: skip
lanes = (("Ball", shapes.Ball, "0"), ("Disc", shapes.Disc, "2"), ("Ring", shapes.Ring, "4"))
for name, shape, lane in lanes:
    offset = decimal(lane, METRE) * across
    ramp = scene.add_static_body(
        f"Lane of the {name.lower()}",
        x=offset,
        shape=shapes.Box(decimal("100", METRE), decimal("1", METRE)),
        orientation=tilt,
    )
    roller = scene.add_rigid_body(
        name,
        x=offset + decimal("0.6", METRE) * across + decimal("45", METRE) * up,
        v=STILL,
        mass=decimal("1", KILOGRAM),
        shape=shape(decimal("0.1", METRE)),
    )
    scene.set_surface(ramp.id, steel)
    scene.set_surface(roller.id, steel)
scene.stop_at_time(decimal("5", SECOND))
```
