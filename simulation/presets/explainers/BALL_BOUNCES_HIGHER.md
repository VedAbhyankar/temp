### The question

In our universe a floor gives back at most the speed a ball meets it with: the coefficient of restitution e lies within 0 and 1 (A7.6). This universe bends A7.6 so that e may run up to 2, and the floor meets the ball with e = 1.2. A 0.5 kg ball, 0.1 m in radius, is dropped from 1 m on the Earth's real pull. How high does each bounce go, and where does the energy come from?

### The calculator's answer

The ball meets the floor at u = 4.43 m/s and leaves at e u. Rising, it turns its kinetic energy back into height, so h' = e² h on a uniform pull: 1.44 m after the first contact and 2.0736 m after the second. In the Earth's 1/r potential the heights are 1.44071 m and 2.07463 m, a fraction of a millimetre more. Each contact multiplies the kinetic energy by e² = 1.44: 44% more, from nowhere.

The contacts multiply the leaving speed by 1.2 each time, and the flight between two contacts gives back the speed it took, since the planet's pull keeps the ball's energy in flight. After n contacts the ball leaves at 1.2ⁿ × 4.43285 m/s. The Earth's escape speed is √(2GM / R) = 11186.1 m/s, with GM = 3.986004418 × 10¹⁴ m³/s² and R = 6371.0088 km. The least n with 1.2ⁿ × 4.43285 ≥ 11186.1 is n = 43: after its 43rd contact the ball leaves at 11258 m/s, faster than escape, and is gone for good.

### In the scene

As in [Each bounce a quarter as high](preset:BALL_BOUNCES_LOWER), with A7.6 bent to the range 0 to 2 before the run and e = 1.2. The scene stops at 2.2 s, just after the second top.

### Look

At t = 0. The Universe panel shows A7.6 in purple: e lies within 0 and 2; above 1 a contact gives the pair more kinetic energy than it met with. The Laws table no longer promises energy, and its reason names A7.6.

At t = 0.4514 s. The first contact. The ball meets the floor at 4.43285 m/s and leaves at 5.31942 ± 0.0043 m/s, 1.2 times faster. The impulse is j = (1 + e) m u = 2.2 × 0.5 kg × 4.43285 m/s = 4.87613 kg m/s, as printed. The kinetic energy goes from 4.91253 J to 7.07405 ± 0.011 J, 1.44 times as much. The Laws row for energy reads changes, as the environment allows, from this moment.

At t = 0.9931 s. The first top, validated: the window 0.9931 ± 0.0005 s holds the calculator's 0.99308 s. The centre is at 1.54119 ± 0.0053 m, so the bottom is 1.4412 ± 0.0053 m up, which holds 1.44071 m.

At t = 1.535 s. The second contact. The ball meets the floor at 5.32177 ± 0.0043 m/s, a little more than it left at, since the contact is found at the end of a step, and leaves at 6.38613 ± 0.0095 m/s. Its kinetic energy goes from 7.08032 J to 10.1957 ± 0.03 J.

At t = 2.1853 s. The second top, validated: the window 2.1853 ± 0.0011 s holds the calculator's 2.18530 s. The bottom is 2.0768 ± 0.017 m up, which holds 2.07463 m. The system's mechanical energy has gone from 5.40112 J to 10.6886 ± 0.17 J.

### What it shows

A floor with e above 1 is a source of energy. The ball gains 44% of its kinetic energy at every contact, and after 43 contacts it leaves the Earth. Nothing in the bend breaks momentum or the third law at the contact: the floor still pushes the ball and the planet still pulls it. What breaks is the account of energy.

Our universe's bound on e comes from that account. Two bodies that meet have no store of energy to give the pair, so the kinetic energy after a contact is at most the energy before, and along the normal that is e ≤ 1. A bounce with e = 1.2 is also what a film of a bounce with e = 1 / 1.2 = 0.83 shows when it runs backwards. Our universe forbids the backward film by the second law of thermodynamics (Tier 12): the heat a real bounce leaves in the ball and the floor would have to gather itself back into the ball's motion. Measured restitutions all lie within 0 and 1: Newton found about 5/9 for balls of wound wool and 15/16 for glass, hung as pendulums and let swing into each other.

### Try

Bend A7.6 to the range 0 to 1 and set e = 1: the ball returns to 1 m at every bounce, as in [A ball bounces back to its height](preset:BALL_BOUNCES_BACK). Set e = 2 in this universe: the first top is 4 m up, and the ball escapes after 12 contacts.

### Build it yourself

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.0002", SECOND))
scene.set_planet("earth")
scene.set_collisions("contact")
scene.bend("A7.6", (decimal("0", DIMENSIONLESS), decimal("2", DIMENSIONLESS)))
scene.set_restitution(decimal("1.2", DIMENSIONLESS))
scene.add_static_body(
    "Floor",
    x=Vector2(0.0 * METRE, decimal("-0.5", METRE)),
    shape=shapes.Box(decimal("4", METRE), decimal("1", METRE)),
)
ball = scene.add_rigid_body(
    "Ball",
    x=Vector2(0.0 * METRE, decimal("1.1", METRE)),
    v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
    mass=decimal("0.5", KILOGRAM),
    shape=shapes.Disc(decimal("0.1", METRE)),
)
scene.watch_velocity(ball.id, 0.0 * METRE_PER_SECOND, axis=1)
scene.stop_at_time(decimal("2.2", SECOND))
```

### Sources

MIT 8.01 Fall 1999 (Lewin), Lecture 16 (elastic and inelastic collisions); Isaac Newton, Philosophiae Naturalis Principia Mathematica (1687), the Scholium to the Laws of Motion (the ratios 5 to 9 and 15 to 16); IERS Conventions (2010), table 1.1, for GM; docs/notes/UNIVERSES.md for the bend.
