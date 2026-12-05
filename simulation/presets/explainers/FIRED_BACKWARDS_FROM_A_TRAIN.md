### The question

A cannon rides on a flat car of a train running at 25 m/s. It fires two balls at once, each at 25 m/s along the track and 9.82 m/s up, measured on the train: one backwards, one forwards. To the gunner the two shots are mirror images. What does someone beside the track see?

### The calculator's answer

Over the ground each ball moves at the train's velocity plus its shot:

$$
v_{back} = (25, 0) m/s + (−25, 9.82) m/s = (0, 9.82) m/s
v_{fore} = (25, 0) m/s + (25, 9.82) m/s = (50, 9.82) m/s
$$

::: figure vectors
unit: m/s
vector: train | 25 | 0
vector: shot backwards | -25 | 9.82
sum: backward ball over the ground
caption: The backward ball's velocity over the ground: the train's 25 m/s and the shot's −25 m/s along the track cancel, leaving 9.82 m/s straight up.
:::

Both have the same vertical motion and are back at muzzle height at

$$ t = 2 × 9.82 m/s / 9.82 m/s² = 2 s $$

where

$$
x_{back} = 0 × 2 s = 0
x_{fore} = 50 m/s × 2 s = 100 m
x_{cannon} = 25 m/s × 2 s = 50 m
$$

The cannon is halfway: to the gunner each ball landed 50 m away, one behind and one ahead.

::: figure plot
xlabel: x, m
ylabel: height above the muzzle, m
path: backward ball | 0*t | 9.82*t - 4.91*t*t | 0 | 2
path: forward ball | 50*t | 9.82*t - 4.91*t*t | 0 | 2
path: cannon | 25*t | 0*t | 0 | 2 | 4 3
point: at 2 s | 0 | 0
point: at 2 s | 50 | 0
point: at 2 s | 100 | 0
caption: The paths seen from beside the track, from the formulas: the backward ball goes straight up and down at x = 0, the forward ball arcs to 100 m, and the cannon rolls to 50 m between them.
:::

### In the scene

The Cannon on the train moves at $(25, 0) m/s$. The Ball fired backwards and the Ball fired forwards leave the muzzle at the train's velocity plus their shots, each with $(0, −9.82) m/s²$. Watches mark each ball's return to muzzle height; the run stops when the forward ball is back at muzzle height. The step is 1 ms.

### Look

At $t = 0 s$, both balls leave the muzzle. The backward ball's 25 m/s cancels the train's, and from the track it rises straight up at 9.82 m/s.

At $t = 2.001 s$, both balls are back at muzzle height together: the backward ball at $x = 0$, where it was fired, the forward ball at 100 m, the cannon at 50 m between them, and the run stops.

### What it shows

Velocities add, for either sign: a ball fired backward at the train's own speed stands still along the track for the watcher beside it, and falls straight back down. The vertical motion is the same for both balls, since the shots differ only along the track.

### Try

Fire the backward ball at 10 m/s relative to the train: over the ground it moves at (15, 9.82) m/s, still returns at 2 s, and lands 30 m along, ahead of where it was fired.

### Where the model stops

No air (A0.14), and the cannon feels no recoil: momentum is Tier 3's.

### Sources

Galileo Galilei, *Dialogue Concerning the Two Chief World Systems* (1632), Second Day (the stone let fall from a moving ship's mast); MIT 8.01 Fall 1999 (Lewin), Lec. 4 (projectiles; relative motion).
