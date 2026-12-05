### The question

A ball thrown at 20 m/s and 45° flies 40.73 m in a vacuum (LAUNCH_45). Air pushes back against it with a drag that grows as the square of the speed. How much shorter is the flight?

### The calculator's answer

The drag on a fast ball, per unit mass, points back along the velocity:

$$
a_{drag} = −k|v|v
|a_{drag}| = 0.005/m × (20 m/s)² = 2.0 m/s²
$$

at launch with $k = 0.005$ per metre, against $g = 9.82 m/s²$. Tier 1 has no forces, so this preview fixes the drag in windows of 0.25 s, each taking its value from the vacuum velocity at the window's start. The preview lands at 34.1 m, 0.16 s before the vacuum ball. The full quadratic drag at the same $k$ gives 35.27 m: the preview overcounts the drag by

$$ 35.27 m − 34.1 m = 1.19 m $$

of range, since the vacuum velocity it uses is faster than the true one.

### In the scene

The Ball leaves the origin at 20 m/s and 45° with the Earth's surface pull. A second ball, Vacuum, leaves with it at the same velocity and feels the pull alone. Twelve scheduled accelerations on the Ball, one per 0.25 s window, add the preview's drag (A0.26). Watches mark the top and the landing; the run stops at the landing. The step is 1 ms.

### Look

::: figure vectors
unit: m/s²
vector: drag | -1.41 | -1.41
vector: g | 0 | -9.82
sum: a
caption: The ball's acceleration at launch, tip to tail: the drag, 2.0 m/s² straight back along the 45° velocity, then the pull, 9.82 m/s² down. On the way up both slow the rise.
:::

At $t = 0 s$, the drag is $(−1.41, −1.41) m/s²$, 2.0 m/s² straight back along the velocity.

At $t = 1.3342 s$, the ball reaches its top, 9.23 m up and 17.7 m out: earlier and lower than the vacuum ball's 1.44 s and 10.18 m, since on the way up the drag adds to gravity. Its horizontal speed is down from 14.14 to 12.54 m/s.

At $t = 1.5 s$, the ball is falling, and the drag's vertical part now pushes up against the weight.

At $t = 2.717 s$, the ball lands 34.1 m out, moving at $(11.0, −13.1) m/s$. It comes down steeper than it went up:

$$ arctan(13.1/11.0) = 50° $$

below the level against 45° on the way up. The Vacuum ball is still 2.17 m up at 38.45 m; it lands 0.16 s later, at 40.73 m.

### What it shows

Drag along the velocity takes away both the speed that carries the ball forward and the speed that holds it up, so the flight is shorter in range and in time, and the parabola is lost: the path falls more steeply than it rose. The preview's error, 1.19 m on the range, is carried beside the result as its model error.

### Try

Drag the Ball's start velocity to 30 m/s: the drag at launch would be $k|v|² = 4.5 m/s²$, while the twelve windows still add the 2.0 m/s² of the 20 m/s flight, so the preview no longer matches its own ball. A preview fixed in advance holds for the flight it was computed from; the drag that follows the ball's own velocity is Tier 9's.

### Where the model stops

The drag is a scheduled acceleration taken from the vacuum flight (A0.14); the drag that follows the ball's own velocity is Tier 9's.

### Sources

The drag's form, a = -k |v| v with k = 0.005 per metre, is a labelled choice: no source fixes k here, and Tier 9's datasets (a baseball's and a cannon ball's drag) will. The vacuum flight and the full quadratic drag (35.27 m) are the sprint's standard-library integration at step 1e-4 s (`docs/project/stops/stop01_specs.md`, T1-02). The model errors are `simulation/uniform_field.py` and the carried preview error of A0.40.
