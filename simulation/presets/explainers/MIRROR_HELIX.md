### The question

A helix that climbs as it turns can be right-handed, like a screw, or left-handed, like its reflection in a mirror. Both turn the same way and climb at the same speed. What number tells them apart?

### The calculator's answer

The helix and its first three derivatives:

$$
r = (R cos ωt, R sin ωt, ct)
v = (−Rω sin ωt, Rω cos ωt, c)
a = (−Rω² cos ωt, −Rω² sin ωt, 0)
j = (Rω³ sin ωt, −Rω³ cos ωt, 0)
$$

The cross product of $a$ and $j$ points along the axle, and the triple product is the same at every moment:

$$
a × j = (0, 0, R²ω⁵ (cos² ωt + sin² ωt)) = (0, 0, R²ω⁵)
v · (a × j) = cR²ω⁵
$$

With $R = 0.5 m$ and $ω = 2 rad/s$:

$$
v · (a × j) = +0.6 × 0.25 × 32 m³/s⁶ = +4.8 m³/s⁶   for c = +0.6 m/s
v · (a × j) = −4.8 m³/s⁶   for c = −0.6 m/s
$$

the right-handed screw and its mirror image. A reflection through $z = 0$ has determinant −1 and changes the triple product's sign; it leaves every length and speed alone.

::: figure plot
xlabel: x, m
ylabel: z, along the axle, m
path: right helix, c = +0.6 m/s | 0.5*math.cos(2*t) | 0.6*t | 0 | 3
path: mirror helix, c = −0.6 m/s | 0.5*math.cos(2*t) | -0.6*t | 0 | 3 | 4 3
point: at 3 s | 0.480 | 1.8
point: at 3 s | 0.480 | -1.8
caption: The two helices seen from the side, x across and z along the axle: each the other's reflection in the plane z = 0, the same turning in x and opposite climbs, ending at z = ±1.8 m.
:::

### In the scene

Two prescribed helices of radius 0.5 m turning at 2 rad/s about $z$: the Right helix climbs at +0.6 m/s, the Mirror helix at −0.6 m/s. The run stops at 3 s. The step is 1 ms.

### Look

At $t = 0 s$, both stand at $(0.5, 0, 0) m$ with the same speed, the right helix moving at $(0, 1, 0.6) m/s$, the mirror image at $(0, 1, −0.6) m/s$:

$$ |v| = √(1² + 0.6²) m/s = 1.166 m/s $$

At $t = 3 s$, both are at $x = 0.480 m$, $y = −0.140 m$, moving at the same 1.166 m/s with the same radius of curvature:

$$ ρ = |v|² / (Rω²) = 1.36 / 2 m = 0.68 m $$

The climb runs along $z$: the right helix is at $z = +1.8 m$, the mirror image at $z = −1.8 m$, and the $y$ axis, which a side view draws upward, reads $−0.140 m$ for both. The $ω$ the view draws, $r × v / r²$ about the helix's axle at the body's height, reads 2 rad/s for each: the turning rate, with the climb along $z$ left out.

### What it shows

Every length, speed and curvature of the two helices agrees; only the triple product's sign, ±4.8 m³/s⁶, tells the screw from its reflection. A mirror reverses handedness, and a triple product is the quantity that records it.

### Try

Set the climb to 0: the helix becomes a circle in z = 0, the triple product falls to 0, and the circle and its mirror image are the same curve.

### Where the model stops

The paths are prescribed (A1.20); a frame read left-handed (A1.27 bent) would flip the sign of both triple products together.

### Sources

Maxwell, A Treatise on Electricity and Magnetism (1873), vol. 1, art. 23, on the right-handed and left-handed systems. Gibbs, Elements of Vector Analysis (1881–84), on the triple product of three vectors. Heaviside, Electromagnetic Theory (1893), vol. 1, on the vector product. The radius, rate and climb are chosen for the scene, and the triple product's value is the closed form c R² ω⁵ of the engine's helix, checked against the run to 1e-14 m³/s⁶.
