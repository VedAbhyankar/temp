### The question

Strike one end of a kilometre of steel. When does the far end move? A rigid body says at once; relativity says not before light could tell it, 3.336 μs; the steel says at its speed of sound.

### The calculator's answer

A push crosses a thin rod at its bar speed of sound c_s = √(E/ρ), since the rod's sides bulge freely as it is squeezed. For mild steel the CRC Handbook prints 5200 m/s in its thin-rod column, read as 5200 ± 50 m/s, a bound from the printed digits (the SOUND dataset); the bulk speed of 5960 m/s holds in a body much wider than the wave is long. The far end, 1000 m away, starts to move at L/c_s = 0.1923 s, between 0.1905 and 0.1942 s; light crosses the kilometre in 1000/299 792 458 = 3.336 μs, 57 650 times sooner. A rigid rod (A7.21) moves its far end in the step of the blow. Relativity asks c_s < c of every material, E/ρ < c², and steel meets it with c_s/c = 1.73 × 10⁻⁵ to spare.

### In the scene

A Newtonian scene in a plane, stepped every 1 ms by velocity Verlet, a tenth of the 10.1 ms the sound takes to cross one link. The rod is Tier 9's chain of 20 masses of 39.25 kg, 52.63 m apart (785 kg: 7850 kg/m³ over 1 cm² and 1 km, chosen), its links of stiffness k = m c_s²/a² so that its long waves run at a √(k/m) = 5200 m/s (A9.14). The first mass is struck to 1 m/s. Below it, a rigid rod of the same 785 kg takes the same momentum, 39.25 kg m/s, at once: 0.05 m/s. A relativistic scene refuses both: the rigid rod as the limit of infinite sound (A13.14), the chain because each of its massless links pushes both its ends at once (A13.15); a Newtonian scene keeps the chain, whose c_s/c sets Newton's model error far below the scene's tolerance. The scene stops at 0.3 s.

### Look

At t = 0. The rigid rod already moves at 0.05 m/s, every point of it.

At t = 0.1 s. The far end moves at 9.1 × 10⁻⁹ m/s. The pulse is still 480 m away; this trace runs ahead of it because each massless link of Newton's chain pushes its far end at once. The chain's equations couple each mass to the next with no delay, so in the exact solution the far end stirs at once, by an amount that falls steeply with the number of links between; the velocity Verlet step carries the trace one link a step, 52.6 km/s, itself a speed the step sets and not the steel. A relativistic scene refuses the links for this reason (A13.15).

At t = 0.147 s. The far end passes 1 mm/s, the front of the pulse arriving, spread over several links by the chain's dispersion.

At t = 0.18, 0.19 and 0.2 s. 0.103, 0.249 and 0.466 m/s: the pulse arrives at 0.1923 s, as the calculator said, and the far end swings out.

At t = 0.3 s. The far end has moved 0.02 m and swings back, the pulse reflected; the rigid rod has moved 0.015 m, steadily, since the blow. The propagation table names the chain's row A7.21: sound at 5200 m/s, the far end at most dv L/c_s = 0.00962 m from where a rigid rod moving with the chain's centre of mass would be.

### What it shows

No body is rigid: a push crosses it at its speed of sound, and a rigid body is that speed's infinite limit, which relativity forbids since a signal faster than light arrives, in some frame, before it is sent. A rigid body is still a good model when the sound crosses it in much less than the time its motion takes to change. The sandbox measures that ratio and flags it: the crossing, 0.1923 s, is 0.00365 of the 52.63 s the bodies take to move at the start (142 s at 0.1 s, 164 s at 0.19 s). At every reading the ratio, 0.00117 to 0.00365, is past the tolerance of 0.001, so the check A7.21 fails and the sandbox shows the failure (A11.52). The rigid rod is the limit this steel does not reach at this scale. The falling slinky ([Slinky on the Moon](preset:SLINKY_ON_THE_MOON)) shows the same delay with the slinky's sound much slower.

### Try

Raise the stop to 0.6 s: the pulse runs back and forth, 0.385 s a round trip. Strike the rod harder: every velocity scales with the blow, and the arrival time does not move.

### Build it yourself

```python
scene.set_axes(2)
scene.set_step_size(decimal("1e-3", SECOND))
scene.set_integrator("velocity verlet")
speed = find("SOUND")["mild steel, bar"].value
spacing = decimal("1000", METRE) * (1.0 / 19)
piece = decimal("39.25", KILOGRAM)
ids = scene.add_chain("Steel rod", 20, Vector2(ZERO, decimal("5", METRE)),
                      Vector2(decimal("1000", METRE), decimal("5", METRE)), piece,
                      piece * speed * speed / (spacing * spacing), ends="free")
scene.set_velocity(ids[0], Vector2(decimal("1", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND))
scene.add_body("Rigid rod", Vector2(decimal("500", METRE), decimal("-5", METRE)),
               Vector2(decimal("0.05", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
               piece * 20.0)
scene.stop_at_time(decimal("0.3", SECOND))
```

### Sources

D. R. Lide (ed.), CRC Handbook of Chemistry and Physics, "Speed of sound in various media" (the SOUND dataset). M. Born, Ann. Phys. 30, 1 (1909), on rigidity in relativity. L. Susskind, Special Relativity and Classical Field Theory, Lecture 1.
