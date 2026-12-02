### The question

A road swings left then right, y = 20 sin(πx/100) m, and a car drives it at a steady 15 m/s along x. Where does the road turn hardest, which way, and what happens to the normal and the radius of curvature where one turn becomes the other?

### The calculator's answer

With A = 20 m, k = π/100 per metre and u = 15 m/s, the car is at (ut, A sin kut), with a = (0, −Ak²u² sin kut). The signed curvature κ = (v × a)/v³. At the crests v = u, κ = ∓Ak² = ∓0.0197 /m, ρ = 50.66 m and the across part u²Ak² = 4.44 m/s². Where the road crosses its centre line κ = 0: the path is straight for an instant, N does not exist and ρ is infinite. The speed is greatest there, u√(1 + (Ak)²) = 17.72 m/s.

### In the scene

A prescribed path, the Car, on the sine road from the origin. The readings show T, N and the osculating circle. The run stops at 13.34 s, one full swing. The step is 10 ms.

### Look

At t = 0 s, the car crosses the centre line at 17.72 m/s with no acceleration: curvature zero, and the sandbox shows no N and no ρ (A1.22).

At t = 3.34 s, at the first crest, (50.1, 20.0) m: the car turns right with κ = −0.0197 /m, ρ = 50.66 m, and 4.44 m/s² across the road.

At t = 6.67 s, just past the crossing at x = 100 m, κ = +1.9 × 10⁻⁵ /m: ρ = 53 km, and the osculating circle has swung to the other side.

At t = 10 s, at the second crest, (150, −20) m: the car turns left, κ = +0.0197 /m, the same 4.44 m/s² across.

### What it shows

N points toward the centre of curvature, so it flips sides where the curvature changes sign and is undefined at that point. The signed curvature carries the turn's direction smoothly through the crossing; N and ρ = 1/|κ| do not. Road designers join a straight to a curve with a clothoid, whose curvature grows in proportion to the distance along it, so the across part grows steadily.

### Try

Halve the wavelength to 100 m: the crests' ρ falls to 12.66 m and the across part at 15 m/s grows four times, to 17.8 m/s².

### Where the model stops

The path is prescribed (A1.20); whether the tyres hold 4.44 m/s² is friction's question (Tier 7).

### Build it yourself

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.01", SECOND))
road = curvilinear.sine(
    Vector2(0.0 * METRE, 0.0 * METRE),
    decimal("15", METRE_PER_SECOND),
    decimal("20", METRE),
    PI / decimal("100", METRE),
)
scene.add_path("Car", road)
scene.stop_at_time(decimal("13.34", SECOND))
```

### Sources

MIT 8.01 Fall 1999 (Lewin), Lecture 5 (the acceleration across a curved path). Christiaan Huygens, *Horologium oscillatorium* (1673), Part III (the radius of curvature). The road's shape and speed are illustrative.
