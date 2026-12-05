### The question

A shot at 45° over level ground lands $R = v²/g$ away when the Earth's pull is the same everywhere. Shots to 1, 10 and 100 km: how far can that uniform field be trusted?

### The calculator's answer

For a 45° launch the speed and the time in the air are

$$
v = √(Rg),   T = √2 v / g
$$

| range | 1 km | 10 km | 100 km |
|---|---|---|---|
| $v$, m/s | 99.1 | 313.4 | 991.0 |
| $T$, s | 14.27 | 45.13 | 142.71 |

The true pull points at the Earth's centre, $R⊕ = 6371 km$ away, so over a ground distance $d$ its direction turns, and the uniform field misses a sideways part of it:

$$
Δθ = d / R⊕
δa_{turn} ≈ g Δθ = g d / R⊕
$$

Each shot's top, $h = R/4$ up, adds the pull's weakening with height:

$$ δa_{height} ≈ 2g h / R⊕ $$

| range | 1 km | 10 km | 100 km |
|---|---|---|---|
| $δa_{turn}$, m/s² | 0.0015 | 0.015 | 0.15 |
| as part of $g$ | 0.016 % | 0.16 % | 1.6 % |
| $δa_{height}$, m/s² | 0.0008 | 0.008 | 0.08 |

::: figure plot
xlabel: range d, km
ylabel: model error, m/s²
curve: turning of the pull, g d / R⊕ | 9.82*x/6371 | 0 | 105
curve: weakening at the top, 2g (d/4) / R⊕ | 2*9.82*(x/4)/6371 | 0 | 105 | 4 3
point: the three shots | 1 | 0.0015
point: the three shots | 10 | 0.015
point: the three shots | 100 | 0.15
caption: The uniform field's two model errors against the range: both straight lines through the origin, the turning twice the weakening, 0.15 m/s² at 100 km.
:::

### In the scene

Three shots leave the origin at their speeds and 45° with the Earth's surface pull, each carrying its two model errors. Watches mark the landings; the run stops when the 100 km shot lands. The step is 1 ms.

### Look

At $t = 14.27 s$, the 1 km shot lands 1000 m out. The 10 km shot is 2.16 km up, the 100 km shot 9 km up.

At $t = 45.13 s$, the 10 km shot lands 10 km out. The 100 km shot is still climbing, 21.6 km up.

At $t = 142.71 s$, the 100 km shot lands 100 km out, falling at 991 m/s. It rose to 25 km, a quarter of its range, where the air's pressure is about 2.5 kPa: above some 97 % of the atmosphere.

### What it shows

The model error of the uniform field grows in proportion to the distance: one part in 6000 of $g$ over 1 km, 1.6 % over 100 km. The landings above are the uniform field's by construction, since each speed was chosen from it; the carried error says how far the true Earth's pull would move them, and at 100 km that is no longer small.

### Try

Ask at what range the turning reaches 10 % of $g$:

$$ g d / R⊕ = 0.1 g,   d = 0.1 × 6371 km = 637 km $$

Launch the 100 km shot's speed at 30°: it lands $v² sin 60°/g = 86.6 km$ out, and the turning error, which goes with the ground covered, falls from 0.15 to 0.13 m/s².

### Where the model stops

The uniform field (A0.14) and no air: a 991 m/s shell in real air loses most of its range to drag; the planet's own pull, pointing at its centre, is Tier 5's.

### Sources

The turning error is g_R d / R and the height error is 2 g_R dh / R, the first omitted terms of the uniform field (`simulation/uniform_field.py`, A0.14 and A0.15). The Earth's radius and pull are the planet record's (A5.27). The ranges, 1 km, 10 km and 100 km, are choices made in the spec (`docs/project/stops/stop01_specs.md`, T1-04) and carry no measurement.
