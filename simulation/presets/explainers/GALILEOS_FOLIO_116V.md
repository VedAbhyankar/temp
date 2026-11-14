### The question

On folio 116v of his working papers (Ms. Gal. 72, Florence, about 1608) Galileo drew a ball leaving a table's edge and falling to the floor along a curve, and wrote five pairs of numbers beside it. Each pair is a height in punti from which the ball was let go on a ramp standing on the table, and the distance in punti from the table's foot to where it struck the floor: 300 and 800, 600 and 1172, 800 and 1328, 828 and 1340, 1000 and 1500. The ramp sent the ball onto a short level shelf, and the shelf sent it off the edge level. The page prints no uncertainty and names neither the ball nor the wood.

Drake read the shelf's height above the floor as 828 punti. That figure is quoted here from the secondary accounts of his reading (Drake 1978; Drake and MacLachlan 1975); it has not been checked against his 1979 edition of the notes, nor against Naylor or Hill, and it stands in the scene as quoted and unverified, with no uncertainty. The punto is 0.94 mm on Drake's ruler (Drake 1990, p. 10); his other reading, 29/30 mm from folio 166r, differs from it by 0.027 mm. The table then stands 0.778 m high.

Does the energy law, with the share a rolling ball keeps in its turning, put the ball where Galileo found it?

### The calculator's answer

A ball of mass m and radius R rolling without slipping turns at ω = v/R, and its kinetic energy is ½ m v² + ½ I ω² with I = (2/5) m R², so (7/10) m v². A drop h of its centre gives

(7/10) m v² = m g h, v² = (10/7) g h.

A ball that slid without turning, as a block would, keeps ½ m v² = m g h, v² = 2 g h. The ball leaves the edge level at v. Its centre stood R above the shelf, and it strikes the floor with its centre R above it, so it falls H, in t = √(2H/g), and lands

d = v t = √(20 h H / 7) rolling, d = √(4 h H) sliding,

from the table's foot. Neither g nor the punto's length is left in d, so heights and distances in punti give distances in punti at any punto and on any planet. With H = 828: rolling, 842.45, 1191.40, 1375.71, 1399.58 and 1538.09 punti; sliding, 996.79, 1409.68, 1627.76, 1656.00 and 1819.89.

A 1 cm ball at these speeds, 2.0 to 3.6 m/s, cannot follow the edge round: the corner can push only while v² < g R cos θ, here below 0.1 m²/s², so it leaves at once (A8.25).

### In the scene

Ten lanes on one floor. Each lane is a table 828 punti high whose edge stands at x = 0, 3, 6, 9 and 12 m for the rolling balls and 16 to 28 m for the sliding ones. Each ball, 1 kg and 1 cm in radius, starts on its shelf 2 cm back from the edge, at the ramp's foot speed for its height, v = √(10 g h / 7) rolling with ω = −v/R, or √(2 g h) sliding without turning, g the Earth's pull at the shelf. The ramp is not modelled, and the kink where it meets the shelf is not either; a real ball loses some speed there. The rolling balls and the floor are mild steel (chosen; the folio names no material); the sliding balls have no surface, so their contacts are frictionless. The step is 0.2 ms.

### Look

At t = 0.006 s Rolls from 828 touches its table for the last time, at 3.30439 m/s and −330.439 rad/s, its centre 0.17 mm short of the edge; at the next step it is gone, and at t = 0.4046 s it strikes the floor with its centre 1401.01 punti beyond the edge. It lands rolling, so its rows at the rim (A8.23) give it no friction, and it rolls on at 3.30438 ± 4e-8 m/s and −330.438 rad/s. Slides from 828 leaves at 3.90979 m/s and strikes at 1657.44 punti.

| Height (punti) | Galileo | Rolling, run | Rolling, √(20hH/7) | Sliding, run | Sliding, √(4hH) |
|---|---|---|---|---|---|
| 300 | 800 | 843.30 | 842.45 | 997.70 | 996.79 |
| 600 | 1172 | 1192.45 | 1191.40 | 1411.28 | 1409.68 |
| 800 | 1328 | 1376.76 | 1375.71 | 1629.63 | 1627.76 |
| 828 | 1340 | 1401.01 | 1399.58 | 1657.44 | 1656.00 |
| 1000 | 1500 | 1539.46 | 1538.09 | 1821.75 | 1819.89 |

Each run reads 0.85 to 1.87 punti beyond the closed form. The step accounts for it: the ball leaves at the first step boundary after its centre passes the corner, at most v dt late, 0.8 punti at 3.6 m/s; the landing is read at the end of the step that reached the floor, at most v dt more; and Euler's step lags the parabola by ½ g dt t, met at v_y = g t, so at most ½ v dt. The sum, 2.5 v dt, is 1.06 punti at 1.99 m/s and 2.29 at 4.30 m/s, and every run lies within its own.

### What it shows

Galileo's distances carry no stated uncertainty. Their scatter about d = c h^½ with c fitted, 1.41 % with four degrees of freedom, gives σ = 11.3 punti at 800 and 21.1 at 1500 (DATA.md, rule 3). That σ cannot test the power ½ it was fitted with; it tests a coefficient set from elsewhere, the table's 828 punti and the 5/7 together.

Rolling, the predictions lie 1.18σ (600), 1.80σ (1000), 2.55σ (800), 3.16σ (828) and 3.77σ (300) beyond Galileo's distances: three agree and two are in tension. Every one lies beyond his figure, by 1.7 to 5.3 %, which the speed lost where the ramp meets the shelf and the ball's rolling resistance would explain; neither is in the scene. Sliding, they lie 14.4 to 17.5σ beyond: the energy law without the turning share disagrees with the folio. The power of the height fitted to the folio, 0.5152 ± 0.0148, lies 1.03σ from the ½ both laws give, and 33σ from the 1 of a speed in proportion to the height.

The five comparisons are not five independent tests. Their σ is the fit's residual scatter, an estimate from four degrees of freedom and itself uncertain by about 1/√8, 35 %, so a separation of k such σ is weaker than k standard uncertainties: 3.77 of them carry the two-sided chance of 2.3σ under Student's t with four degrees of freedom. The quantity the scatter can test is the coefficient c of d = c h^½, common to the five. Fitted, c = 46.994 punti^½, its σ estimated from the scatter as s/√5 = 0.63 %; the rolling law with H = 828 punti gives √(20 H / 7) = 48.639, 3.50 % above, 5.5 such σ (2.8σ under Student's t), and the sliding law √(4 H) = 57.550, 32 of them. With the table at 828 punti the rolling law matches the folio's shape, the power ½, and misses its scale by 3.5 %, the same on every lane. The scale asks for a table of 773 ± 10 punti, or a ball that reaches the shelf with 6.6 % less energy than the drop gives, a loss where the ramp meets the shelf; neither the table's height nor that loss is measured here.

Galileo's distances, set beside √(20 h H / 7), ask for a table of 773 punti, 55 below Drake's 828; beside √(4 h H), for one of 552.

### Try

- Set the step to 1 ms: the rolling balls from 1000 and 828 punti land 5.2 and 6.3 punti beyond the closed form, within 2.5 v dt at that step, 9.7 and 8.8 punti.
- Give a sliding ball a surface: friction on the shelf slows it before the edge, and on the floor it starts to turn.
- Change the table's height and watch d grow as √H.

### Build it yourself

Ten lanes, each a table 828 punti high and a 1 cm ball 2 cm back from its edge, rolling or sliding at the ramp's foot speed:

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.001", SECOND))
scene.set_planet("earth")
scene.set_collisions("contact")
scene.set_restitution(decimal("0", DIMENSIONLESS))
scene.set_step_size(decimal("0.0002", SECOND))
floor = scene.add_static_body("Floor", x=Vector2(decimal("15", METRE), decimal("-0.5", METRE)),
                              shape=shapes.Box(decimal("34", METRE), decimal("1", METRE)))
scene.set_surface(floor.id, "mild steel")
scene.set_friction("mild steel", "mild steel", FRICTION["Mild steel on mild steel, dry, static"],
                   FRICTION["Mild steel on mild steel, dry, sliding"])
top = decimal("828", DIMENSIONLESS) * PUNTO
radius = decimal("0.01", METRE)
half = decimal("0.5", DIMENSIONLESS)
for k, height in enumerate(("1000", "828", "800", "600", "300")):
    lane = decimal(str(k), DIMENSIONLESS) * decimal("3", METRE)
    for edge, name, rolls in ((lane, f"Rolls from {height}", True),
                              (decimal("16", METRE) + lane, f"Slides from {height}", False)):
        table = scene.add_static_body(f"Table, {name}", x=Vector2(edge - half * decimal("1", METRE),
                                      half * top), shape=shapes.Box(decimal("1", METRE), top))
        place = Vector2(edge - decimal("0.02", METRE), top + radius)
        g = scene.field_at(place).magnitude()
        share = decimal("10", DIMENSIONLESS) / 7 if rolls else decimal("2", DIMENSIONLESS)
        drop = decimal(height, DIMENSIONLESS) * PUNTO
        speed = sqrt(share * g * drop)
        ball = scene.add_rigid_body(name, x=place, v=Vector2(speed, 0.0 * METRE_PER_SECOND),
                                    mass=decimal("1", KILOGRAM), shape=shapes.Ball(radius),
                                    omega=(-1.0 * speed / radius) if rolls else None)
        if rolls:
            scene.set_surface(table.id, "mild steel")
            scene.set_surface(ball.id, "mild steel")
scene.stop_at_time(decimal("0.45", SECOND))
```

### Sources

- Galileo Galilei, Ms. Gal. 72, folio 116v, as read by S. Drake, *Galileo at Work* (Chicago, 1978); the five pairs as reprinted by D. A. Dickey and J. T. Arnold, *Journal of Statistics Education* 3, no. 1 (1995), Table 1b.
- The table's height, 828 punti: Drake's reading as quoted in the secondary accounts; not checked against S. Drake, *Annali dell'Istituto e Museo di Storia della Scienza* (1979), R. H. Naylor or D. K. Hill (*Isis*, 1988).
- The punto, 0.94 mm: S. Drake, *Galileo: Pioneer Scientist* (Toronto, 1990), chap. 1, p. 10.
