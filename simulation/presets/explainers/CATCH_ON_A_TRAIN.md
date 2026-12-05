### The question

Two friends play catch in a train running at a steady 30 m/s. The thrower lobs the ball to a catcher 4 m ahead at 4 m/s forward and 4.91 m/s up, measured in the train. On the platform two others make the same throw. Seen from the platform, the train's ball crosses 34 m of track in the air. Does the catch on the train go any differently?

### The calculator's answer

On the platform, with $g = 9.82 m/s²$, the ball leaves at $u = (4, 4.91) m/s$ and is back at hand height when

$$
y(t) = 4.91t − 4.91t² = 4.91t (1 − t) = 0
t = 1 s,   x(1 s) = 4 m/s × 1 s = 4 m
$$

in the catcher's hands. On the train the ground velocity is the throw plus the train's:

$$ v = (30, 0) m/s + (4, 4.91) m/s = (34, 4.91) m/s $$

::: figure vectors
unit: m/s
vector: train | 30 | 0
vector: throw | 4 | 4.91
sum: v
caption: The train ball's velocity over the platform as the train's velocity plus the throw's, tip to tail; the vertical part, 4.91 m/s, is the platform ball's.
:::

The height is the platform ball's, so the train ball too is at hand height at 1 s. Along the track:

$$
x_{ball}(1 s) = 34 m/s × 1 s = 34 m
x_{catcher}(1 s) = 4 m + 30 m/s × 1 s = 34 m
$$

From the train's thrower the ball is at

$$
r(t) = (34t, 4.91t − 4.91t²) − (30t, 0)
     = (4t, 4.91t − 4.91t²)
$$

the platform's lob.

::: figure plot
xlabel: x, m
ylabel: y, m
path: platform ball | 4*t | 4.91*t - 4.91*t*t | 0 | 1
path: train ball, seen from the platform | 34*t | 4.91*t - 4.91*t*t | 0 | 1 | 4 3
point: the catchers at 1 s | 4 | 0
point: the catchers at 1 s | 34 | 0
caption: The two paths over the platform, from the formulas above: the lob of 4 m and the long flat arc of 34 m, both 1.23 m high at the top and both ending in a catcher's hands at 1 s.
:::

### In the scene

On the platform, a Thrower at the origin, a Catcher at 4 m and a Ball thrown at $(4, 4.91) m/s$. On the train the same three, all carried at 30 m/s along $x$. Each ball falls with the Earth's surface pull, 9.82 m/s². The plane draws $y$ five times taller than $x$, so the 1.23 m lob shows beside the 34 m of track. Watches mark when each ball is level with its catcher; the run stops when the train ball reaches its catcher. The step is 1 ms.

### Look

At $t = 0 s$, both balls leave hands at the origin, the platform ball at $(4, 4.91) m/s$ and the train ball at $(34, 4.91) m/s$, with the same vertical velocity.

At $t = 1 s$, both balls reach their catchers at hand height: the platform ball 4 m from the throw, the train ball 34 m along the track, where the train's catcher now stands. Both are falling at 4.91 m/s, and the run stops.

### What it shows

Velocities add. The catch on the train is the catch on the platform carried along the track at 30 m/s, with the catcher carried too, so the catch holds. The vertical motion is the same in both frames, as the train moves only along $x$.

### Try

Set the train to 10 m/s for its thrower, catcher and ball: both catches still come at 1 s, the train's now 14 m along the track.

### Where the model stops

The train runs at an exactly steady velocity (A0.13) and the balls meet no air (A0.14); a train braking during the throw sends its ball ahead of the catcher.

### Sources

Galileo Galilei, *Dialogue Concerning the Two Chief World Systems* (1632), Second Day (the cabin below decks, and things thrown to a friend); MIT 8.01 Fall 1999 (Lewin), Lec. 4 (projectiles; free-falling reference frames).
