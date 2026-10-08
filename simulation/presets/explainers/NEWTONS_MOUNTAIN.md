### The question

In *A Treatise of the System of the World* Newton argued that the pull of everyday bodies on one another is too small to see: "A mountain of an hemispherical figure, three miles high, and six broad, will not, by its attraction, draw the pendulum two minutes out of the true perpendicular." In 1772 Maskelyne quoted the sentence in his proposal to the Royal Society and answered: "It will appear, by a very easy calculation, that such a mountain would attract the plumb-line 1′ 18″ from the perpendicular" (Phil. Trans. 65, 1775, p. 496). What is that calculation, and does it hold?

### The calculator's answer

Take the mountain as half of a sphere of radius a = 3 miles = 4828.03 m, of rock as dense as the Earth on average, ρ, and a plumb bob on the rim of its base. A whole sphere of that rock pulls the bob, a point on its surface, with (4π/3) G ρ a toward its centre, which lies level with the bob. The plane of the base cuts the sphere into two halves that are mirror images of each other across that plane, so their pulls across, toward the centre, are equal, and each is half the whole: the hemisphere pulls the bob across with (2π/3) G ρ a, exactly. With ρ the Earth's mean density, 3 G M / (4π G R³), this is G M a / (2 R³), and G drops out: 0.0037209 m/s² against the Earth's G M / R² = 9.82022 m/s². The tangent of the tilt is a / 2R = 3.789 × 10⁻⁴, 78.15″. That is the easy calculation, and Maskelyne's 1′ 18″.

The mountain also pulls the bob upward, which lightens the Earth's pull a little. The column of rock above the point (s, φ) of the base, in polar coordinates about the bob, rises to z = √(2 a s cos φ − s²), and pulls up with G ρ (1/s − 1/√(s² + z²)) per unit area; over the area s ds dφ the integrand 1 − s / √(s² + z²) is bounded, and midpoint sums at 200 and 400 points a side agree to 2 parts in 10⁵: 0.0023688 m/s². The line then hangs at atan(0.0037209 / (9.82022 − 0.0023688)) = 78.17″.

The verdict. Newton's sentence is an upper limit, two minutes: 78.17″ lies below it, and the law is allowed by it (A0.40). Maskelyne's 1′ 18″ is printed without an uncertainty, and the row beside it is undecided; it agrees to the second he printed. Newton's bound holds for any rock up to 120 / 78.17 = 1.54 times the Earth's mean density.

### In the scene

A plane on the Earth's ground, the planet's real pull toward its centre (A5.27). One 1 kg bob at the foot of the mountain; the mountain's pull at that point is given as a uniform field, (−0.0037209, 0.0023688) m/s², toward the mountain's centre and up. The bob is a single point, so the field there is the whole of the mountain's pull on it. The run lasts 0.1 s; the view draws the bob's acceleration and the forces on it.

### Look

At t = 0 s, the bob's acceleration reads (−0.00372095, −9.81785) m/s²: the plumb line hangs along it, 78.17″ from the Earth's vertical, toward the mountain. The two forces on the bob, the planet's 9.82022 N down and the mountain's, drawn side by side, differ in size by a factor of 2640 across.

The evidence table:

| Theory | Prediction | Beside | Verdict |
|---|---|---|---|
| A hemisphere of the Earth's mean density | 78.17″ | Newton's bound, 120″ | allowed |
| the same | 78.17″ | Maskelyne's 1′ 18″ | undecided |

### What it shows

A mountain's pull is of the size of a / R of the Earth's, a ratio of lengths, because rock and planet are of comparable density: three miles over four thousand gives a tilt of about a minute and a quarter. Newton judged the effect beneath notice and was right that it is small; Maskelyne saw that a minute was within reach of a zenith sector, which reads to a second, and two years later he went to Schiehallion (the preset SCHIEHALLION). Real mountains are less dense than the Earth on average and not hemispheres, and Schiehallion turned the lines by about 5.1″ and 6.5″ at its two stations (Hutton's 70 to 89 of Maskelyne's 11.6″).

### Try

Halve the field: a mountain of rock half the Earth's density tilts the line 39.1″. Double the radius to six miles: the tilt doubles with a, to about 2′ 36″, and Newton's bound fails.

### Build it yourself

```python
across, up = hemisphere_pulls()
scene.set_axes(2)
scene.set_step_size(decimal("0.01", SECOND))
scene.set_integrator("velocity verlet")
scene.set_planet("earth")
scene.set_gravity(Vector2(-across, up))  # toward the mountain's centre, and up
scene.add_body(
    "Bob at the foot",
    x=Vector2(0.0 * METRE, 0.0 * METRE),
    v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
    mass=decimal("1", KILOGRAM),
)
scene.stop_at_time(decimal("0.1", SECOND))
```

### Sources

I. Newton, [*A Treatise of the System of the World*](https://en.wikisource.org/wiki/The_Mathematical_Principles_of_Natural_Philosophy_(1846)/The_System_of_the_World), in Motte's translation (New York, 1846), read on Wikisource; N. Maskelyne, ["A Proposal for Measuring the Attraction of Some Hill in This Kingdom"](https://archive.org/details/jstor-106219), Phil. Trans. 65, 495 to 499 (1775), p. 496, read in the OCR text of JSTOR's Early Journal Content (`simulation/datasets/schiehallion.py`).
