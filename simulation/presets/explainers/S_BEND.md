**The question.** A road swings left then right, y = 20 sin(πx/100) m, and a car drives it at a steady 15 m/s along x. Where does the road turn hardest, which way, and what happens to the normal and to the radius of curvature where it changes from one turn to the other?

**The calculator's answer.** With A = 20 m, k = π/100 per metre and u = 15 m/s, the car is at r = (ut, A sin kut). Then v = (u, Aku cos kut) and a = (0, −Ak²u² sin kut). The signed curvature is κ = (v × a)/v³ = −Ak²u³ sin(kut) / v³. At the crests (x = 50 m and 150 m) v = u, κ = ∓Ak² = **∓0.019739 /m**, ρ = 1/(Ak²) = **50.66 m**, and the normal part is u²Ak² = **4.4413 m/s²**. At x = 100 m the road crosses its centre line: κ = 0, the path is straight for an instant: N does not exist there, and ρ = 1/|κ| is infinite, the osculating circle become the tangent line. The speed is greatest at the crossings: v = u√(1 + (Ak)²) = **17.7151 m/s**.

**In the scene.** A flat scene with one prescribed path, the **Car**, on the sine road from the origin, read every 10 ms. The scene stops at 13.34 s, at x = 200.1 m, one full swing. Its polar split is taken about the origin.

**Look.** Show T, N and the osculating circle; watch the circle swap sides.

*t = 0.* At the origin the road crosses its centre line. The car moves at (15, 9.42478) m/s, 17.7151 m/s; a = 0, so the curvature is 0 and ρ infinite; the readings give the curvature, and no N and no ρ (A1.22).

*t = 3.34.* Near the first crest, (50.1, 19.9999) m: v²/ρ = 4.44129 m/s², signed curvature −0.019739 /m (turning clockwise, to the right), ρ = 50.66 m. dv/dt = 0.0088 m/s²: just past the crest the car is speeding up again.

*t = 6.67.* At (100.05, −0.031) m, just past the crossing, the curvature is +1.88 × 10⁻⁵ /m, ρ = 53 km: the osculating circle has swung to the other side and is almost a straight line.

*t = 10.* At the second crest, (150, −20) m: signed curvature +0.0197392 /m (turning counterclockwise, to the left), v²/ρ = 4.44132 m/s².

**What it shows.** The unit normal N points toward the centre of curvature, so it flips from one side of the road to the other where the curvature changes sign, and at that point it is undefined. The signed curvature κ = (v × a)/v³ carries the turn's direction through the crossing smoothly; N and ρ = 1/|κ| do not. Road designers join a straight to a curve with a transition (a clothoid), whose curvature grows in proportion to the distance along it, so the normal part grows steadily.

**Try.** Halve the wavelength to 100 m (k = π/50): the crests' ρ is 12.66 m and the normal part at 15 m/s is 17.77 m/s², four times as large.

**Build it yourself.**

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

**Sources.** MIT 8.01 Fall 1999 (Lewin), Lecture 5 (the acceleration across a curved path). Christiaan Huygens, *Horologium oscillatorium* (1673), Part III (the radius of curvature). The road's shape and speed are illustrative.
