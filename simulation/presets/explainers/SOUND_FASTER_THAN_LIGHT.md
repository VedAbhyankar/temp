### The question

A rod reaches from the Earth to the Moon, 384,400 km. Strike the near end, and the far end moves: a message sent along the rod. In Tiers 6 to 8 a rigid body moves as one, so the message would arrive at once. In our universe the push travels at the rod's speed of sound, and no speed of sound reaches the speed of light, c = 299,792,458 m/s (A9.26). This universe lets sound go at any speed, and the rod carries it at 10 c. When does the far end move, and what is wrong with a world in which it can?

### The calculator's answer

A chain of beads of mass m, a apart, joined by springs of stiffness k, carries long waves at v = a √(k/m) (Tier 9's notes, "Waves, from Newton's second law"). The rod here is 20 beads of 1000 kg over L = 384,400 km, so a = L/19 = 20,231.6 km, and k = m (v/a)² is chosen to make v = 10 c = 2.99792458 × 10⁹ m/s. The blow's news should reach the far end at

t = L / v = 3.844 × 10⁸ m / 2.99792458 × 10⁹ m/s = 0.128222 s.

Light covers the same length in L / c = 1.28222 s. The rod of our universe is steel, whose bar speed is 5200 ± 50 m/s (CRC Handbook, "Steel, mild", V_ext): it would take L / 5200 m/s = 73,923 s, 20.5 hours, between 20.3 and 20.7 hours.

A chain of beads has no sharp front. Each spring pushes on its neighbour within the step, so the far bead moves from the first instant by an amount that starts as t³⁸, and the bulk of the push arrives near L / v. A 20-bead rod also spreads the blow: its short waves travel slower than its long ones (the group speed a √(k/m) cos(qa/2)), so the far end speeds up over some hundredths of a second.

Why our universe forbids it. Two events a distance L apart along x, the strike at (x, t) = (0, 0) and the far end moving at (L, L/u), are seen from a frame moving along x at speed w at the times t′ = γ (t − w x / c²), with γ = 1/√(1 − w²/c²) (Tier 13b, the Lorentz transformation). For the far end, t′ = γ L (1/u − w/c²), which is below zero whenever w > c²/u. With u = 10 c that is any frame faster than 0.1 c. At w = 0.5 c, γ = 1.1547 and t′ = 1.1547 × (0.128222 − 0.5 × 1.28222) s = −0.592 s: a traveller at half the speed of light sees the far end move 0.592 s before the rod is struck. A second rod at rest in the traveller's frame can carry a reply back the same way, and the reply arrives before the question was sent (Tolman's paradox). Causes would follow their effects. Relativity keeps cause before effect in every frame by keeping every signal at or below c, and sound, a signal carried by matter, with it.

### In the scene

A flat scene stepped every 1 ms by velocity Verlet, so that ω_max dt = 2 √(k/m) dt = 0.296, inside Verlet's stable limit of 2 (A9.7). The scene bends A9.26 to "any speed" before the chain is built: in our universe add_chain refuses a chain whose sound reaches c. The beads run from (0, 0) to (3.844 × 10⁸, 0) m, free at both ends. Bead "Rod 1" is struck: it starts at 1000 m/s along the rod. A body without a mass, "Light", starts 2 × 10⁷ m beside the near end and moves along the rod at c, a marker of where light from the strike has reached. A watch asks when "Rod 20" has moved 1 m. The run stops at 0.3 s.

### Look

At t = 0. The Universe panel shows A9.26 in purple. The rod's momentum is 10⁶ kg m/s and its energy 5 × 10⁸ J, all in the struck bead.

At t = 0.05 s. "Rod 20" moves at 4.9 × 10⁻⁶ ± 8.8 × 10⁻⁵ m/s, zero within its range. Light has crossed 1.5 × 10⁷ m, 3.9% of the way.

At t = 0.11 s. "Rod 20" moves at 17.6 ± 0.7 m/s: the leading edge of the push has come. Light is at 3.3 × 10⁷ m, under a tenth of the way.

At t = 0.1235 ± 0.0005 s. The watch fires: the far end has moved 1 m, 4 ms before L / v = 0.128222 s, the spread of a 20-bead chain.

At t = 0.13 and 0.15 s. "Rod 20" moves at 352 ± 3 m/s, then 507 ± 7 m/s, the push in full. Light is at 3.9 × 10⁷ m and 4.5 × 10⁷ m, about a tenth of the way.

At t = 0.3 s. Light has reached 8.99 × 10⁷ m, 23% of the way, and will reach the Moon at 1.28 s. Momentum reads 10⁶ ± 3.6 × 10⁵ kg m/s and energy 5.01 × 10⁸ ± 1.9 × 10⁸ J beside their starts, both kept. The ranges have widened step by step with the estimate of each step's error, over 300 steps on springs of 2.2 × 10⁷ N/m; Newton's laws have no objection to the run.

### What it shows

Every law of Newton's mechanics is kept in this universe; what breaks is the order of cause and effect, and that is broken only when relativity is added. A rigid body is the limit of this rod as v grows without bound (A9.14), and so the rigid bodies of Tiers 6 to 8 carry a message at infinite speed: in Newton's world that is harmless, and in Einstein's it is forbidden. The fastest sound in the engine's dataset, aluminium's bulk wave at 6420 m/s, is 2.1 × 10⁻⁵ c, so real bodies sit far inside the bound; relativity says the bound is there at all.

### Try

Unbend A9.26 with the rod in the scene: it is refused, naming the rod's speed. Build the rod at v = 0.5 c in our universe: k = m (0.5 c / a)², and the far end moves near 2.56 s, after light. Set the beads to 40: the far end's motion gathers closer to 0.128 s, the chain nearer its continuum.

### Build it yourself

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.001", SECOND))
scene.set_integrator("velocity verlet")
scene.bend("A9.26", "any speed")
length, bead = decimal("384400000", METRE), decimal("1000", KILOGRAM)
spacing = length * (1.0 / 19)
sound = LIGHT * 10.0
ids = scene.add_chain(
    "Rod",
    20,
    Vector2(0.0 * METRE, 0.0 * METRE),
    Vector2(length, 0.0 * METRE),
    bead,
    bead * (sound / spacing) * (sound / spacing),
    ends="free",
)
scene.set_velocity(ids[0], Vector2(decimal("1000", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND))
scene.add_object(
    "Light",
    x=Vector2(0.0 * METRE, decimal("-20000000", METRE)),
    v=Vector2(LIGHT, 0.0 * METRE_PER_SECOND),
    a=Vector2(0.0 * METRE_PER_SECOND_SQUARED, 0.0 * METRE_PER_SECOND_SQUARED),
)
scene.watch_arrival(ids[-1], decimal("1", METRE), axis=0)
scene.stop_at_time(decimal("0.3", SECOND))
```

### Sources

The length 384,400 km is the semi-major axis of the Moon's orbit (NASA Goddard, "Moon Fact Sheet"), used here as a chosen round figure. The steel's bar speed: D. R. Lide (ed.), CRC Handbook of Chemistry and Physics, "Speed of sound in various media", row "Steel, mild", V_ext. c is exact by the SI's definition of the metre (SI Brochure, 9th edition, 2019). A. Einstein, "Über das Relativitätsprinzip und die aus demselben gezogenen Folgerungen", Jahrbuch der Radioaktivität und Elektronik 4, 411 (1907), section 5; R. C. Tolman, The Theory of the Relativity of Motion (University of California Press, 1917), pp. 54 to 55. MIT 8.03 (Walter Lewin, Fall 2004): waves on a chain and the speed of sound. MIT 8.20 (Special Relativity): the Lorentz transformation and causality.
