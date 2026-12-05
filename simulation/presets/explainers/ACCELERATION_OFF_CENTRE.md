### The question

A point on a wheel spun up from rest goes round faster and faster. In uniform circular motion the acceleration points at the centre with size $v²/r$. Does it still point at the centre here?

### The calculator's answer

The rim, $R = 2 m$, turns through $θ = ½αt²$ with $α = 1 rad/s²$, so its speed is $v = Rαt$. Its acceleration has two parts:

$$
a_t = dv/dt = Rα = 2 m/s²
a_n = v²/R = Rα²t²
$$

the first along the rim, the second toward the centre. The total points off the centre line by $φ = arctan(a_t / a_n)$:

| $t$, s | 0.5 | 1 | 3 |
|---|---|---|---|
| $a_n$, m/s² | 0.5 | 2 | 18 |
| $φ$ | 76° | 45° | 6° |

::: figure vectors
unit: m/s²
vector: along | 2 | 0
vector: inward | 0 | 0.5
sum: a
components: yes
caption: The acceleration at 0.5 s as the sum of its two parts, tip to tail: along the rim $(dv/dt) T = 2 m/s²$, toward the centre $(v²/ρ) N = 0.5 m/s²$. Their sum is the diagonal of the rectangle they span, leaning nearly along the rim.
:::

### In the scene

A path of kind `circle` of radius 2 m about the origin, starting from rest with a rate change of 1 rad/s². The plane draws the two parts of its acceleration as dotted arrows from the rim, at one scale: $(dv/dt) T$ along the rim in green and $(v²/ρ) N$ toward the centre in purple, each named with its size. The acceleration is their sum, the diagonal of the rectangle they span. The readings also give the radial and transverse parts about the pole. The run stops at 3 s. The step is 1 ms.

### Look

At $t = 0.5 s$, the rim moves at 1 m/s. The green arrow reads $(dv/dt) T = 2 m/s²$ and the purple one $(v²/ρ) N = 0.5 m/s²$, a quarter of its length: their sum leans 76° off the centre line, nearly along the rim.

At $t = 1 s$, at 2 m/s, the two arrows are equal, 2 m/s² each, and their sum is 45° off the centre line.

At $t = 3 s$, at 6 m/s, the purple arrow reads 18 m/s² and the green one 2 m/s², a stub at the rim; the sum is 6° off the centre line. About the pole the readings give $a_r = −18 m/s²$ and $a_θ = 2 m/s²$, the same split.

::: figure vectors
unit: m/s²
vector: along | 2 | 0
vector: inward | 0 | 18
sum: a
components: yes
caption: The same sum at 3 s: the part toward the centre, 18 m/s², has grown as $t²$, and the acceleration has swung to within 6° of the centre line.
:::

### What it shows

$v²/r$ is the normal part of the acceleration only:

$$ a = (dv/dt) T + (v²/r) N $$

The tangential part changes the speed, the normal part the direction, and their ratio sets where the arrow points. As the wheel speeds up, the normal part grows as $t²$ and the arrow swings toward the centre.

### Try

Set the rate change to 0.1 rad/s²: at 3 s the tangential part is 0.2 m/s² and the normal 0.18 m/s², and the arrow is still $arctan(0.2/0.18) = 48°$ off the centre line. Set it to $−1 rad/s²$, a wheel slowing: the arrow leans to the other side of the centre line.

### Where the model stops

The path is prescribed (A1.20): the rim's motion is given, and the forces that would make it are Tier 2's and Tier 6's.

### Sources

The law a = v^2 / r is Huygens's kinematic form (Horologium Oscillatorium, 1673, Part V; the dossier in `docs/lab/experiments/HUYGENS_HOROLOGIUM.md`), and the split of the acceleration into its tangential and normal parts is the Tier 1 curvilinear statement in `docs/notes/tier_notes/tier1.md`, section 5. The spin-up rate of 1 rad/s^2 is a `[label]`: a wheel spun up from rest. The readings are the run's, with ranges as printed.
