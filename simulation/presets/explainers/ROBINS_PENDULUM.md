### The question

In 1742 Benjamin Robins wanted the speed of a musket ball, hundreds of metres a second, with no clock that could time it. He fired the ball into a heavy wooden block hung as a pendulum and measured how far the block swung. How does a swing of a few centimetres give a speed of five hundred metres a second?

### The calculator's answer

The ball buries itself in the block: a collision in which the two stick (A4.7). Kinetic energy is lost to splintered wood and heat, and no energy rule connects the ball's speed to the swing. Momentum is kept through the blow, since the blow lasts a fraction of a millisecond and the suspension's pull is vertical while the motion is level:

m v = (m + M) V,   so   V = m v / (m + M).

After the blow the block and ball swing up, and now energy is kept: the pendulum rises to h = V² / (2 g). As for Newton's pendulums ([Newton's pendulum collisions](preset:NEWTONS_PENDULUMS)), the chord of the arc measures the speed at the bottom, V = c √(g / L). Robins measured the chord with a ribbon drawn out through a clamp by the swinging block. Put together,

v = ((m + M) / m) c √(g / L).

The momentum step multiplies the chord's reading by the mass ratio, 667.67 here, which is how a slow swing reports a fast ball.

The energy the blow takes is the relative motion's, ½ μ v², with μ = m M / (m + M) (see [Elastic, inelastic, perfectly inelastic](preset:THREE_RESTITUTIONS)): a share M / (m + M) = 99.85% of the ball's energy. An energy argument, ½ m v² = (m + M) g h, would give v = 19.4 m/s from this swing, 25.8 times too slow.

### In the scene

A flat scene with no pull, stepped every 10 µs, bodies sticking when they meet. A 30 g ball of radius 6 mm at 500 m/s, 5 cm short of a 20 kg block of radius 0.15 m at rest. The figures are chosen near a musket's; Robins's own are listed in docs/sources/TO_READ.md, untraced. The scene runs the 1 ms of the blow. The swing on its 2 m suspension follows from V, computed beside it with g = GM / R² = 9.82022 m/s².

### Look

At t = 0. The ball's momentum is 15 kg m/s and its energy 3750 J.

At t = 0.0001 s. The ball reaches the block, and the two stick. The Laws table shows energy changing from this moment.

At t = 0.001 s. Ball and block move together at 0.748877 m/s, 15 / 20.03 m/s. The momentum reads 15 kg m/s, as at the start, and the energy 5.61658 J: 3744.38 J, 99.85%, is gone. The imbalance of the two changes of motion is 2.6 × 10⁻¹⁶ beside Newton's bound of 1/32: allowed.

The swing that follows: h = 0.748877² / (2 × 9.82022) = 0.028554 m, and on a 2 m suspension the chord c = 0.748877 × √(2 / 9.82022) = 0.33796 m. Robins, reading the chord off his ribbon, recovers v = 667.67 × 0.33796 × √(9.82022 / 2) = 500.0 m/s.

### The precision of the method

The chord carries the reading's error into the speed in proportion: a ribbon read to ±1 mm gives v within ±500 × 0.001 / 0.338 = ±1.5 m/s, 0.3%. The masses enter as their ratio, and the 30 g ball weighed to 0.1 g adds ±0.33%. The suspension's length and g enter under a square root: a millimetre in 2 m adds 0.025%, a part in a thousand of g 0.05%. The chord is the method's weak point, and a longer suspension or a lighter block lengthens it.

### What it shows

A collision that destroys 99.85% of the energy still keeps all the momentum, and momentum alone carries the ball's speed into the block. Energy enters only after the blow, in the swing, where nothing is lost. The method works because the two laws are used each where it holds.

### Try

Make the block 10 kg: V rises to 15 / 10.03 = 1.49551 m/s, and the swing's chord to 0.674904 m. Set the collisions to "elastic": a ball that rebounds from the block at e = 1 gives the block 2 m v / (m + M) = 1.4978 m/s, twice as much, which is why a block that the ball does not enter overstates the speed by two.

### Build it yourself

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.00001", SECOND))
scene.set_collisions("stick")
scene.add_body(
    "Ball",
    x=Vector2(decimal("-0.206", METRE), 0.0 * METRE),
    v=Vector2(decimal("500", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
    mass=decimal("0.03", KILOGRAM),
    radius=decimal("0.006", METRE),
)
scene.add_body(
    "Pendulum block",
    x=Vector2(0.0 * METRE, 0.0 * METRE),
    v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
    mass=decimal("20", KILOGRAM),
    radius=decimal("0.15", METRE),
)
scene.stop_at_time(decimal("0.001", SECOND))
```

### Sources

B. Robins, New Principles of Gunnery (London, 1742), the ballistic pendulum and its ribbon, his figures unread here; MIT 8.01 Fall 1999 (Lewin), Lecture 16 (inelastic collisions and the ballistic pendulum); IERS Conventions (2010), table 1.1, for GM.
