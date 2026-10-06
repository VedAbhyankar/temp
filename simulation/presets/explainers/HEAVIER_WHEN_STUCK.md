### The question

Two balls of 1 kg each meet head-on at 0.6 c and stick. Tier 4's sticking collision leaves 2 kg at rest and loses the kinetic energy. Where does the energy go, and what does the pair weigh?

### The calculator's answer

Each ball has γ = 1.25, energy 1.25 m c² and momentum ±0.75 kg c. The total 4-momentum is (E/c, p) = (2.5 kg c, 0). It is kept (A13.9), so the pair is at rest with energy 2.5 kg c², and its rest mass is M = √((E/c)² − p²)/c = 2.5 kg (A13.8). The kinetic energy 2 × 0.25 c² J = 4.49378 × 10¹⁶ J becomes heat, and heat weighs: 0.5 kg.

### In the scene

A relativistic scene in a plane, stepped every 0.1 ns, whose bodies stick when they meet. The balls, radius 0.1 m, start at x = −1 m and +1 m, moving at +0.6 c and −0.6 c. The scene stops at 10 ns.

### Look

At t = 5.1 ns s, the collision, in the step after the calculator's meeting at 5.0035 ns, in the Collisions panel: each ball's velocity goes to 0, and each rest mass from 1 kg to 1.25 kg, the composite's 2.5 kg shared in proportion to the rest masses.

At t = 10 ns s, the system's momentum is 0 ± 6.5 × 10⁻⁷ kg m/s, as at the start. Its energy, rest energy included, is 2.24689 × 10¹⁷ J = 2.5 c² J, now and at the start: kept. The system's rest mass reads 2.5 kg. The balls' clocks read 8.98 ns, 1.02 ns behind the scene's: they ran slow while moving.

### What it shows

Mass is the energy of a body at rest: heat stays in the pair, and the pair is heavier. Kinetic energy is not kept by a sticking collision; the energy E = γ m c² is.

### Try

Load [A fast ball sticks to one at rest](preset:FAST_BALL_STICKS_TO_ONE_AT_REST). Set the collisions to elastic: the balls rebound at 0.6 c, each still 1 kg.

### Build it yourself

```python
scene.set_axes(2)
scene.set_step_size(decimal("1e-10", SECOND))
scene.set_relativity(True)
scene.set_collisions("stick")
one, radius = decimal("1", KILOGRAM), decimal("0.1", METRE)
scene.add_body("Left", Vector2(decimal("-1", METRE), ZERO), speed("0.6"), one, radius=radius)
scene.add_body("Right", Vector2(decimal("1", METRE), ZERO), speed("-0.6"), one, radius=radius)
scene.stop_at_time(decimal("10e-9", SECOND))
```

### Sources

MIT 8.20, 4-momentum and its conservation; Taylor and Wheeler, Spacetime Physics, chapter 8; A. Einstein, "Ist die Trägheit eines Körpers von seinem Energieinhalt abhängig?", Ann. Phys. 18, 639 (1905).
