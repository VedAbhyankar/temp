### The question

Two trains run side by side at 10 m/s. From each a passenger tosses a ball straight up at 4.91 m/s, at the same instant, from hands level with each other. One train runs on steadily; the other is speeding up at 2 m/s². Each expects the ball back in the hand. Who gets it?

### The calculator's answer

At the toss both balls have the same ground velocity, and afterwards only the Earth's pull, so they move as one and the scene holds one ball:

$$
v = (10, 0) m/s + (0, 4.91) m/s = (10, 4.91) m/s
y = 4.91t − 4.91t² = 0   at t = 1 s
$$

At 1 s the ball is 10 m along, and the two hands are at

$$
x_{steady} = 10 m/s × 1 s = 10 m
x_{speeding} = 10 m/s × 1 s + ½ × 2 m/s² × (1 s)² = 11 m
$$

the speeding hand 1 m ahead. Seen from the speeding train the ball accelerates at

$$ (0, −9.82) m/s² − (2, 0) m/s² = (−2, −9.82) m/s² $$

pushed backward by nothing.

::: figure plot
xlabel: x, m
ylabel: y, m
path: the ball | 10*t | 4.91*t - 4.91*t*t | 0 | 1
path: the steady hand | 10*t | 0*t | 0 | 1 | 4 3
path: the speeding hand | 10*t + t*t | 0*t - 0.05 | 0 | 1 | 2 3
point: the hands at 1 s | 10 | 0
point: the hands at 1 s | 11 | -0.05
caption: The ball and the two hands seen from the ground, from the formulas: the ball lands at 10 m in the steady hand, while the speeding hand, drawn a little lower to keep it apart, has run on to 11 m.
:::

### In the scene

The Thrower on the steady train at 10 m/s; the Thrower on the speeding train at 10 m/s with 2 m/s²; the Ball tossed at $(10, 4.91) m/s$ with the Earth's pull. A watch stops the run when the ball is back at hand height. The step is 1 ms.

### Look

At $t = 0 s$, the ball leaves both hands at the origin, moving at 10 m/s along with the trains.

At $t = 0.5 s$, the ball is at its top, 1.23 m up, directly above the steady hand at 5 m. The speeding hand is ahead at 11 m/s:

$$ ½ × 2 m/s² × (0.5 s)² = 0.25 m $$

At $t = 1.001 s$, the ball lands in the steady hand at 10.01 m. The speeding hand is at 11.01 m, 1.00 m ahead of it.

### What it shows

Nothing acts on the ball along the track, so it keeps the velocity it had at the toss. A steady train shares that velocity and the ball returns to the hand; an accelerating train runs out from under it. From inside the speeding train the ball seems pushed backward at 2 m/s², the mark of an accelerating frame.

### Try

Set the speeding train's acceleration to 4 m/s²: the ball lands 2.0 m behind its hand, and still in the steady hand.

### Where the model stops

No air (A0.14): in a closed carriage the air moves with the train and carries the ball a little with it.

### Sources

Galileo Galilei, *Dialogue Concerning the Two Chief World Systems* (1632), Second Day (motion shared with a ship); MIT 8.01 Fall 1999 (Lewin), Lec. 4 (free-falling reference frames) and Lec. 6 (Newton's first law and inertial frames).
