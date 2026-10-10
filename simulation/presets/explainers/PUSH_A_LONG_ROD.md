**The question.** Tier 4 and Tier 7 push a rigid rod and every point of it moves at once. A real rod carries the push as a compression wave at the speed of sound. A rod of 5 m is struck at its near end. When does its far end hear of it, and how far from a rigid rod's does its far end stray before it does?

**The calculator's answer.** Tier 9's chain is the engine's model of the rod: fifty masses of 0.1 kg over 5 m, joined by springs of stiffness k = m c_s² / a² with the spacing a = 5 m / 49, so that the wave speed a √(k/m) is **c_s = 5 m/s** and the push crosses the rod in L / c_s = 1 s. The first mass is given 0.05 m/s, a momentum of 0.005 kg m/s. A rigid rod of the same 5 kg takes the same momentum at once, and moves at 0.005 / 5 = 0.001 m/s. The chain's centre of mass moves at that same speed, since the springs are internal. Until the news arrives the chain's far end stands still while the rigid rod's has gone 0.001 m/s × t, at most Δv L / c_s = 0.001 m/s × 5 m / (5 m/s) = **0.001 m** at t = 1 s. The bound is Tier 11c's `rigid_push_bound`: the far end of the chain waits L / c_s, and the rigid rod's moves Δv in each second of the wait.

**In the scene.** `add_chain` with 50 masses, free ends, from (0, 0.3) to (5, 0.3) m, velocity Verlet at 2 ms (the chain's highest frequency, 2 c_s / a = 98 rad/s, is stepped at 0.2 rad a step). The **Rigid rod** is one body of 5 kg at (2.5, −0.3) m, its far end 2.5 m from its centre, moving at 0.001 m/s. Tier 9's own presets use up to 25 masses; fifty keep the run to a few minutes. `readings.propagation` gives the chain a row (A7.21): its speed of sound, the centre of mass's speed and the bound above, and the crossing ratio, the time sound takes over the time the bodies change, flagged past the model tolerance.

**Look.**

*t = 0.* The row reads: c_s = 5 m/s, the centre of mass at 0.001 m/s, the bound 0.001 m; sound crosses 5 m in 1 s, 0.49 of the 2.041 s in which the first mass and its neighbour change, so A7.21 is flagged: the rod is not rigid for this blow. System momentum is 0.01 kg m/s, 0.005 for the chain and 0.005 for the rigid rod.

*t = 0.5 s.* The chain's far mass stands at 5 m (± 3 × 10⁻¹⁴ m); the rigid rod's far end, 2.5005 m + 2.5 m, is at 5.0005 m. The gap is 0.0005 m, half the bound. The front is half-way: the 25th mass moves at 0.0123 m/s, and the 49th and 50th are at rest.

*t = 0.9 s.* The far mass is still at 5 m (± 1.8 × 10⁻⁷); the rigid rod's far end is at 5.0009 m. The gap is **0.0009 m**, within 0.001 m. The 49th mass has just begun to move, at 0.00051 m/s.

*t = 1.0 s.* The push reaches the far end: the 49th mass moves at 0.0140 m/s and the 50th at 0.0126 m/s, the far mass at 5.00039 m, 0.0006 m behind the rigid rod's 5.0010 m.

*t = 1.1 s and 1.2 s.* A free end moves ahead on the push's arrival, since the wave reflects there with the end's velocity doubled: the far mass is at 5.00248 m at 1.1 s, 0.0014 m ahead of the rigid rod's 5.0011 m, and at 5.00186 m at 1.2 s. The bound limits the lag before the news arrives, and holds to 1 s; the chain's centre of mass stays with the rigid rod's, at 0.001 m/s, and the system's momentum is kept at 0.01 kg m/s throughout.

**Against a real rod.** A steel rod of 5 m carries the push at about 5200 m/s: the CRC Handbook's extensional speed for mild steel, V_ext = 5200 m/s (`simulation/datasets/sound.py`, row "mild steel, bar", read as a bound of 50 m/s from the figure's digits; the spread between alloys is wider and unstated). The same blow then lets the far end stray by at most 0.001 m/s × 5 m / (5200 m/s) = 9.6 × 10⁻⁷ m, between 9.52 × 10⁻⁷ and 9.71 × 10⁻⁷ m for the handbook's bound. That is why a rigid rod passed for rigid in every tier before this: the stray is far below any ruler's reading, and the crossing time, 1 ms, is below the time a hand moves.

**What it shows.** A rigid body moves at once: the limit of a body whose speed of sound is infinite (A7.21). The limit holds when the time sound takes to cross the body is small beside the time over which the push changes; here the ratio is 0.49 and the rod is far from rigid, and in steel it is about a thousandth of that. Tier 11c's look-back reads the same ratio for light across a scene, so that a push, a pull and a field each declare how late their news is.

**Try.** Raise the stiffness 100-fold: c_s rises 10-fold, the bound falls 10-fold, and the chain's far end follows the rigid rod's closely. See the same delay for a pull in [Gravitation as news at light's speed](preset:GRAVITY_AT_LIGHT_SPEED) and for a field in [The far charge hears late](preset:RETARDED_NEWS); Tier 9's [A pulse along a chain](preset:CHAIN_WAVE_SPEED) measures the speed itself.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.002", SECOND))
scene.set_integrator("velocity verlet")
spacing = decimal("5", METRE) * (1.0 / 49)
piece = decimal("0.1", KILOGRAM)
ids = scene.add_chain(
    "Rod of springs",
    50,
    Vector2(0.0 * METRE, decimal("0.3", METRE)),
    Vector2(decimal("5", METRE), decimal("0.3", METRE)),
    piece,
    piece * decimal("5", METRE_PER_SECOND) ** 2 / (spacing * spacing),
    ends="free",
)
scene.set_velocity(ids[0], Vector2(decimal("0.05", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND))
scene.add_body(
    "Rigid rod",
    x=Vector2(decimal("2.5", METRE), decimal("-0.3", METRE)),
    v=Vector2(decimal("0.001", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
    mass=piece * 50.0,
)
scene.stop_at_time(decimal("1.2", SECOND))
```

**Sources.** D. R. Lide (ed.), *CRC Handbook of Chemistry and Physics*, the table "Speed of sound in various media" (the figure for mild steel); `docs/tier_notes/tier9.md` for the chain's wave speed.
