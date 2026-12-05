### The question

Five balls leave the ground together at 20 m/s, at 15°, 30°, 45°, 60° and 75°. Where does each land, and when?

### The calculator's answer

A ball launched at speed $v$ and angle $θ$, with $g = 9.820 m/s²$, is in the air for

$$ T = 2v sin θ / g $$

and lands

$$
R = v cos θ × T = 2v² sin θ cos θ / g
  = v² sin 2θ / g
$$

away. Since

$$ sin 2(90° − θ) = sin(180° − 2θ) = sin 2θ $$

the angles $θ$ and $90° − θ$ land at one place:

| angle | in the air | lands at |
|---|---|---|
| 15° | 1.054 s | 20.37 m |
| 30° | 2.037 s | 35.28 m |
| 45° | 2.880 s | 40.73 m, the farthest |
| 60° | 3.528 s | 35.28 m |
| 75° | 3.934 s | 20.37 m |

::: figure plot
xlabel: x, m
ylabel: y, m
path: 15° | 19.319*t | 5.176*t - 4.910*t*t | 0 | 1.054
path: 30° | 17.321*t | 10*t - 4.910*t*t | 0 | 2.037
path: 45° | 14.142*t | 14.142*t - 4.910*t*t | 0 | 2.880
path: 60° | 10*t | 17.321*t - 4.910*t*t | 0 | 3.528 | 4 3
path: 75° | 5.176*t | 19.319*t - 4.910*t*t | 0 | 3.934 | 4 3
caption: The five paths from the formulas: the dashed steep throws, 60° and 75°, land where the flat ones, 30° and 15°, do; 45° goes farthest.
:::

::: figure plot
xlabel: launch angle θ, degrees
ylabel: range R, m
curve: R = v² sin 2θ / g | 400*math.sin(2*math.radians(x))/9.820 | 0 | 90
point: the run's landings | 15 | 20.37
point: the run's landings | 30 | 35.28
point: the run's landings | 45 | 40.73
point: the run's landings | 60 | 35.28
point: the run's landings | 75 | 20.37
caption: The range against the angle, symmetric about 45°, with the run's five landings on it.
:::

### In the scene

Five balls named by their angles leave the origin at 20 m/s with the Earth's surface pull. Each has a watch at the ground; the run stops when the 75° ball lands. The step is 0.5 ms.

### Look

At $t = 0.5 s$, the 15° ball is 1.36 m up and already 9.66 m along; the 75° ball is 8.43 m up and only 2.59 m along.

At $t = 1.057 s$, the 15° ball lands 20.4 m out, while the 75° ball is still climbing at 8.94 m/s.

At $t = 3.935 s$, the 75° ball lands 20.37 m out, where the 15° ball landed 2.88 s earlier, and the run stops. The 30° and 60° balls landed at one place, 35.28 m out, at 2.04 s and 3.53 s; the 45° ball, at 2.88 s, went farthest, 40.73 m.

### What it shows

Galileo's result: the range is largest at 45° and equal for angles as far above 45° as below it. The steep throw stays up longer and moves along more slowly, and the two trade exactly. Nothing in Tier 1 stops a ball at the ground, so the program says where each flight ends: `rest` keeps a ball at the place its landing watch proves (A0.50), no floor, and the run stops at the last landing.

### Try

Change 15° and 75° to 20° and 70°: both land 26.18 m away, at 1.393 s and 3.828 s.

### Where the model stops

No air (A0.14): with drag the best angle falls below 45° and the pairs no longer land together (AIR_PREVIEW).

### Sources

Galileo, *Two New Sciences*, Fourth Day, Proposition VIII (ranges at angles equally above and below 45° are equal); MIT 8.01 Fall 1999 (Lewin), Lec. 3–4.
