### The question

A ball thrown at 20 m/s and 45° has the same acceleration everywhere, 9.82 m/s² down, yet its path is curved, most sharply at the top. How does one constant acceleration split along a curving path, and what is the radius of curvature at the apex?

### The calculator's answer

With $θ$ the velocity's angle above level, the unit vectors along and across the path, and the two parts of $a = (0, −g)$:

$$
T = (cos θ, sin θ),   N = (sin θ, −cos θ)
dv/dt = a · T = −g sin θ
v²/ρ = a · N = g cos θ
$$

At launch, $θ = 45°$, $v = 20 m/s$:

$$
dv/dt = −9.820 m/s² × sin 45° = −6.944 m/s²
ρ = v² / (g cos θ) = 400/6.944 m = 57.60 m
$$

At the apex, $θ = 0$ and $v = v_x$:

$$
dv/dt = 0,   v²/ρ = g
ρ = v_x²/g = 200/9.820 m = 20.37 m
$$

the smallest on the path. Huygens's form on the parabola $y = x − (g/2v_x²)x²$ gives the same, as $y′ = 0$ at the apex:

$$
ρ = (1 + y′²)^{3/2} / |y″|
  = 1 / (g/v_x²) = v_x²/g
$$

::: figure plot
xlabel: x, m
ylabel: y, m
path: the path | 14.142*t | 14.142*t - 4.910*t*t | 0 | 2.880
path: osculating circle at the apex, ρ = 20.37 m | 20.37 + 20.37*math.sin(t) | -10.19 + 20.37*math.cos(t) | 0 | 6.2832 | 4 3
path: osculating circle at launch, ρ = 57.60 m, in part | 40.73 + 57.60*math.cos(t) | -40.73 + 57.60*math.sin(t) | 1.95 | 2.75 | 2 3
point: the centres of curvature | 20.37 | -10.19
caption: The path and two of its osculating circles: at the apex the circle of 20.37 m, centred 20.37 m below the top; at launch an arc of the circle of 57.60 m, whose centre lies far off along the inward normal at (40.73, −40.73) m.
:::

### In the scene

A prescribed path, the Ball, $r = v₀t + ½at²$ with $v₀ = (14.14, 14.14) m/s$ and $a = (0, −9.820) m/s²$. The readings show $T$, $N$, the two parts and the osculating circle. The run stops at 2.880 s, the last step before the landing at 2.8802 s. The step is 1 ms.

### Look

At $t = 0 s$, the ball leaves at 20 m/s. The 9.82 m/s² of gravity splits into $−6.94 m/s²$ along the path, slowing the ball, and 6.94 m/s² across it, bending the path; $ρ = 57.60 m$.

At $t = 1.44 s$, the ball is at the top, 10.18 m up, moving level at 14.14 m/s. The along part is zero, the across part all of $g$, and $ρ = 20.37 m$: the tightest bend of the flight.

At $t = 2.880 s$, the ball is 3 mm above the ground, 0.2 ms before it lands at 40.73 m, moving at 20.00 m/s; the along part is +6.94 m/s², now speeding it up, and $ρ = 57.59 m$, the launch's figures mirrored about the apex.

### What it shows

One vector reads differently in the two frames, and the frame of the path turns with the velocity:

$$ (0, −g)  in x, y   ⇔   (−g sin θ, g cos θ)  in T, N $$

The bend is tightest at the top, where the speed is least and the whole of gravity is across the path.

### Try

Throw at 60°: the horizontal speed falls to 10 m/s and the apex's radius to 10.18 m, half the 45° value.

### Where the model stops

The path is prescribed (A1.20) with no air (A0.14).

### Sources

MIT 8.01 Fall 1999 (Lewin), Lectures 4 and 5. Christiaan Huygens, *Horologium oscillatorium* (1673), Part III, on evolutes and the radius of curvature. The acceleration is the Earth's pull at the preset's place, 9.820223 m/s² (the planet record, A5.27).
