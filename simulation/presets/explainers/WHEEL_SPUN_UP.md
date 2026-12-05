### The question

A bicycle wheel on a stand is spun up from rest at a steady 4 rad/s². How does the valve on its rim accelerate, along its path and across it, as the wheel gathers speed?

### The calculator's answer

The valve sits at $R = 0.336 m$, a 700×25c wheel's rim and tyre (ISO 5775's 622 mm bead seat plus about 25 mm each side). With $α = 4 rad/s²$:

$$
θ̇ = αt,   v = Rαt
dv/dt = Rα = 0.336 m × 4 rad/s² = 1.344 m/s²
v²/ρ = (Rαt)²/R = Rα²t²
$$

The part along is the same at every moment; the part across grows as $t²$:

| $t$, s | 1 | 2.5 | 5 |
|---|---|---|---|
| $v²/ρ$, m/s² | 5.376 | 33.6 | 134.4 |

The two are equal when

$$
Rα²t² = Rα,   t = 1/√α = 0.5 s
$$

where the acceleration points 45° off the hub.

::: figure plot
xlabel: time, s
ylabel: acceleration, m/s²
curve: along, dv/dt = Rα | 1.344 + 0*x | 0 | 5
curve: across, v²/ρ = Rα²t² | 5.376*x*x | 0 | 5 | 4 3
point: the run's readings | 1 | 5.376
point: the run's readings | 2.5 | 33.6
point: the run's readings | 5 | 134.4
caption: The two parts of the valve's acceleration against time, from the formulas: the along part flat at 1.344 m/s², the across part a parabola passing it at 0.5 s and reaching a hundred times it at 5 s.
:::

### In the scene

A prescribed path, the Valve, on a circle of 0.336 m about the hub, from rest. The readings split the acceleration along and across the path, and radially and transversely about the hub. The run stops at 5 s. The step is 10 ms.

### Look

At $t = 0 s$, the valve is at rest, accelerating at 1.344 m/s² along the way it will move. With no motion there is no direction of motion, and the sandbox refuses the split into $T$ and $N$ (A1.21); about the hub, $a_θ = 1.344 m/s²$ and $a_r = 0$.

At $t = 1 s$, the valve moves at 1.344 m/s; the across part, 5.376 m/s², is four times the along part.

At $t = 2.5 s$, at 3.36 m/s, the across part is 33.6 m/s²; about the hub $a_r = −33.6$ and $a_θ = 1.344 m/s²$, the same split, since on a circle $N = −ê_r$.

At $t = 5 s$, at 6.72 m/s, the across part is 134.4 m/s², a hundred times the along part, and the acceleration points almost at the hub.

### What it shows

dv/dt changes the speed and v²/ρ turns the velocity, independently. A wheel spun up at a steady rate has a constant along part and an across part that grows as t².

### Try

Spin it up at 1 rad/s²: at 5 s the valve moves at 1.68 m/s, with 0.336 m/s² along and 8.4 m/s² across.

### Where the model stops

The path is prescribed (A1.20); the torque that spins the wheel up is Tier 6's.

### Sources

MIT 8.01 Fall 1999 (Lewin), Lecture 5 (tangential and centripetal acceleration). The radius follows ISO 5775's 622 mm rim with a 25 mm tyre, an illustrative figure; the spin-up rate is chosen for the scene.
