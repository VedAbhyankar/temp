### The question

A road swings left then right, $y = 20 sin(πx/100) m$, and a car drives it at a steady 15 m/s along $x$. Where does the road turn hardest, which way, and what happens to the normal and the radius of curvature where one turn becomes the other?

### The calculator's answer

With $A = 20 m$, $k = π/100$ per metre and $u = 15 m/s$:

$$
r = (ut, A sin kut)
v = (u, Aku cos kut)
a = (0, −Ak²u² sin kut)
$$

The signed curvature, from the flat cross product:

$$
κ = (v × a) / |v|³ = −Ak²u³ sin kut / |v|³
$$

At the crests $cos kut = 0$ and $|v| = u$:

$$
κ = ∓Ak² = ∓20 × (π/100)² m⁻¹ = ∓0.0197 m⁻¹
ρ = 1/|κ| = 50.66 m
a_n = u²Ak² = 225 × 0.0197 m/s² = 4.44 m/s²
$$

Where the road crosses its centre line $sin kut = 0$, so $κ = 0$: the path is straight for an instant, $N$ does not exist and $ρ$ is infinite. The speed is greatest there:

$$ |v| = u √(1 + (Ak)²) = 15 √(1 + 0.395) m/s = 17.72 m/s $$

::: figure plot
xlabel: x, m
ylabel: y, m
curve: the road, y = 20 sin(πx/100) | 20*math.sin(math.pi*x/100) | 0 | 200
path: circle of curvature at the first crest, turning right | 50 + 50.66*math.sin(t) | -30.66 + 50.66*math.cos(t) | -1.0 | 1.0 | 4 3
path: circle of curvature at the second crest, turning left | 150 + 50.66*math.sin(t) | 30.66 - 50.66*math.cos(t) | -1.0 | 1.0 | 4 3
point: the crossings, κ = 0 | 0 | 0
point: the crossings, κ = 0 | 100 | 0
point: the crossings, κ = 0 | 200 | 0
caption: The road with arcs of its osculating circles at the two crests, radius 50.66 m, the first centred below the road and the second above it. At each crossing the circle grows without bound and swings to the other side.
:::

### In the scene

A prescribed path, the Car, on the sine road from the origin. The readings show $T$, $N$ and the osculating circle. The run stops at 13.34 s, one full swing. The step is 10 ms.

### Look

At $t = 0 s$, the car crosses the centre line at 17.72 m/s with no acceleration: curvature zero, and the sandbox shows no $N$ and no $ρ$ (A1.22).

At $t = 3.34 s$, at the first crest, $(50.1, 20.0) m$: the car turns right with $κ = −0.0197 m⁻¹$, $ρ = 50.66 m$, and 4.44 m/s² across the road.

At $t = 6.67 s$, just past the crossing at $x = 100 m$, $κ = +1.9 × 10⁻⁵ m⁻¹$: $ρ = 53 km$, and the osculating circle has swung to the other side.

At $t = 10 s$, at the second crest, $(150, −20) m$: the car turns left, $κ = +0.0197 m⁻¹$, the same 4.44 m/s² across.

At $t = 13.34 s$, the car is back on the centre line at $x = 200 m$, one whole wave from the start, at 17.72 m/s; just past the crossing the acceleration is nearly gone, 0.012 m/s² across and $−0.007 m/s²$ along, and the run stops.

### What it shows

N points toward the centre of curvature, so it flips sides where the curvature changes sign and is undefined at that point. The signed curvature carries the turn's direction smoothly through the crossing; N and ρ = 1/|κ| do not. Road designers join a straight to a curve with a clothoid, whose curvature grows in proportion to the distance along it, so the across part grows steadily.

### Try

Halve the wavelength to 100 m: the crests' ρ falls to 12.66 m and the across part at 15 m/s grows four times, to 17.8 m/s².

### Where the model stops

The path is prescribed (A1.20); whether the tyres hold 4.44 m/s² is friction's question (Tier 7).

### Sources

MIT 8.01 Fall 1999 (Lewin), Lecture 5 (the acceleration across a curved path). Christiaan Huygens, *Horologium oscillatorium* (1673), Part III (the radius of curvature). The road's shape and speed are illustrative.
