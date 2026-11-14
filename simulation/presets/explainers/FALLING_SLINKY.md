### The question

A slinky of 0.25 kg and stiffness 1 N/m hangs from its top in the Earth's pull, stretched by its own weight, and the top is let go. Every body so far, Tier 8's chain of rigid links among them, would start to fall everywhere at once. What does the slinky's bottom do?

### The calculator's answer

Below any point the tension carries the weight of the turns beneath it. When the top is let go, the turns above collapse onto one another, but below the collapse front nothing has changed: each turn there still hangs in balance between the tension above it and its weight. The bottom stays where it is until the front reaches it. For an ideal slinky of zero rest length (Calkin's model) the lump at the front carries the momentum M g t of the whole weight's impulse, which gives (1 − ξ) ξ dξ = −(k/M) t dt for the mass fraction ξ below the front, and the front reaches the bottom at t_c = √(M/(3k)) = 0.2887 s. In that time a rigid body's bottom would have fallen ½ g t_c² = 0.409 m. The centre of mass falls at g throughout, since the weight is the only outside force.

### In the scene

A flat scene on the Earth, stepped every 1 ms by velocity Verlet. The slinky is 20 bodies of 12.5 g joined by 20 springs of 20 N/m and zero rest length in series (1 N/m end to end), hung from (0, 2) m and placed in balance in the pull at each body's place: its bottom hangs at y = 0.711096 m. The top spring is taken away at t = 0, which lets the slinky go. Neighbours that would pass each other meet and stick, by Tier 4's perfectly inelastic collision (A9.13). Beside it a single body of 12.5 g, "Rigid bottom", starts at the bottom's height and falls freely: where a rigid slinky's bottom would be. A watch asks when the bottom has moved 1 mm.

### Look


At t = 0.1 s. The top has fallen 0.411 m, to y = 1.46672 m, at 4.57 m/s. The bottom has not moved: y = 0.711096 m, its velocity zero within 6 × 10⁻⁹ m/s. The rigid bottom has fallen 49.1 mm.

At t = 0.2885 s. The watch fires: the bottom has moved 1 mm, in the window 0.2885 ± 0.0005 s, against the continuum's 0.2887 s.

At t = 0.289 s. The whole slinky is one lump at y = 0.709152 m, moving down at 2.838 m/s, the speed the rigid bottom has too: the lump's momentum is the weight's impulse, M g t. The meetings have turned 0.911 J into heat, and the energy account balances within its ranges.

### What it shows

A push, or the end of a pull, travels through a body at a finite speed. For the slinky the news of the release moves at about √(k/M) in mass fraction a second, slow enough to watch. Cross and Wheatland filmed real slinkies and found the bottom still for about 0.3 s. A rigid body is the limit in which this time shrinks to nothing.

### Try

Set the count to 10: the bottom still waits about 0.288 s, since each body below the front hangs in balance whatever the count. Add the top spring back and a sideways push at the top: the sideways wave travels with the release, since a zero-rest-length spring carries both at the same speed.

### Build it yourself


```python
scene.set_axes(2)
scene.set_step_size(decimal("0.001", SECOND))
scene.set_integrator("velocity verlet")
scene.set_planet("earth")
ids = scene.add_slinky(
    "Slinky",
    decimal("0.25", KILOGRAM),
    decimal("1", STIFFNESS),
    20,
    Vector2(0.0 * METRE, decimal("2", METRE)),
)
scene.remove_spring("Slinky top")
scene.add_body(
    "Rigid bottom",
    x=Vector2(decimal("0.3", METRE), scene.reading(ids[-1]).x[1]),
    v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
    mass=decimal("0.0125", KILOGRAM),
)
scene.watch_arrival(ids[-1], decimal("-0.001", METRE), axis=1)
scene.stop_at_time(decimal("0.35", SECOND))
```

### Sources

R. Cross and M. Wheatland, "Modeling a falling slinky", Am. J. Phys. 80, 1051 (2012); M. G. Calkin, "Motion of a falling spring", Am. J. Phys. 61, 261 (1993); MIT 8.03 (Walter Lewin), Lecture 7.
