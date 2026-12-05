### The question

A valve on a wheel turns counterclockwise, seen from above. Which way does its turning point, and how is that direction got from the motion itself?

### The calculator's answer

The valve is $r = 0.5 m$ from the hub and turns at $ω = 2 rad/s$, so it moves at right angles to its place at

$$ |v| = ωr = 2 rad/s × 0.5 m = 1 m/s $$

The cross product $r × v$ is at right angles to both:

$$
|r × v| = |r| |v| sin 90° = 0.5 m × 1 m/s = 0.5 m²/s
r × v = (0.5, 0, 0) m × (0, 1, 0) m/s = (0, 0, 0.5) m²/s
$$

Curl the right hand's fingers from $r$ toward $v$ and the thumb gives its direction, $+z$, along the axle. Divided by $r²$:

$$ ω = r × v / r² = (0, 0, 0.5) / 0.25 rad/s = (0, 0, 2) rad/s $$

::: figure plot
xlabel: x, m
ylabel: y, m
path: the valve's circle | 0.5*math.cos(t) | 0.5*math.sin(t) | 0 | 6.2832 | 4 3
path: r at 0 s | 0.5*t | 0*t | 0 | 1
path: v at 0 s, 1 m/s drawn as 0.5 m | 0.5 + 0*t | 0.5*t | 0 | 1
point: the hub; r × v points out of the page here | 0 | 0
caption: The wheel seen from +z: r from the hub to the valve and v at right angles to it, counterclockwise. Fingers curled from r toward v leave the right thumb pointing out of the page, along +z.
:::

### In the scene

A prescribed circle, the Valve, of radius 0.5 m about the hub at 2 rad/s in the plane $z = 0$. The scene's own cross product reads $r × v$, and the frame's handedness is read from its axes (A1.27). The run stops at 3 s. The step is 1 ms.

### Look

At $t = 0 s$, the valve is at $(0.5, 0, 0) m$ moving at $(0, 1, 0) m/s$. $r × v = (0, 0, 0.5) m²/s$, out of the plane of the wheel.

At $t = 0.786 s$, a quarter turn on, the valve is at $(0, 0.5, 0) m$ moving at $(−1, 0, 0) m/s$, the velocity $ω × r$ gives:

$$ (0, 0, 2) rad/s × (0, 0.5, 0) m = (−1, 0, 0) m/s $$

Its acceleration, 2 m/s², points at the hub.

At $t = 3 s$, the valve has turned 6 rad, $6/2π = 0.955$ of a turn, to $(0.48, −0.14, 0) m$, and $r × v$ still reads $(0, 0, 0.5) m²/s$: a circle keeps $r × v$ at one value.

### What it shows

The cross product of a place and a velocity points along the axle of the turning, and the right-hand rule fixes which end: counterclockwise seen from +z gives +z. The sign is a convention of the frame, reversed in LEFT_HANDED_WORLD.

### Try

Turn the valve at −2 rad/s: at 3 s it is at (0.48, 0.14, 0) m and r × v = −0.5 m²/s, along −z.

### Where the model stops

The circle is prescribed (A1.20); r × v per unit mass becomes angular momentum in Tier 6.

### Sources

Maxwell, A Treatise on Electricity and Magnetism (1873), vol. 1, art. 23, on the right-handed and left-handed systems of axes. Gibbs, Elements of Vector Analysis (1881–84), on the vector product as a cross. MIT 8.01 Fall 1999 (Lewin), Lecture 5, on circular motion and the centripetal acceleration. The wheel's radius and rate are chosen for the scene.
