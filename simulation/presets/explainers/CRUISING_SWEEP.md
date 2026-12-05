### The question

Five carts leave the same place at steady speeds of 2, 5, 10, 20 and 40 m/s. How long does each take to cover 100 m, and what does the time do as the speed doubles?

### The calculator's answer

With no acceleration,

$$ t = L/v,  L = 100 m $$

| $v$, m/s | 2 | 5 | 10 | 20 | 40 |
|---|---|---|---|---|---|
| $t$, s | 50 | 20 | 10 | 5 | 2.5 |

Speed times time is the same 100 m for every cart, $vt = L$, so doubling the speed halves the time.

### In the scene

Five carts on one line at $x = 0$ with their five speeds, each with a watch at 100 m where it comes to rest; the run stops when the slowest arrives. The step is 0.01 s.

### Look

::: figure run
mark: 2.5 | t = 2.5 s: the 40 m/s cart arrives
caption: The five carts' positions against time, read from the run: five straight lines from the origin, steeper for faster carts, each turning flat at 100 m at its arrival.
:::

At $t = 2.5 s$, the 40 m/s cart reaches 100 m and rests there; the others stand at 50, 25, 12.5 and 5 m, each in proportion to its speed.

At $t = 5 s$, the 20 m/s cart arrives; at 10 s the 10 m/s cart; at 20 s the 5 m/s cart.

At $t = 50.01 s$, the 2 m/s cart arrives and the run stops, the five carts side by side at the 100 m line.

### What it shows

::: figure plot
xlabel: speed, m/s
ylabel: time to 100 m, s
curve: t = 100 m / v | 100/x | 1.8 | 42
point: the run's arrivals | 2 | 50
point: the run's arrivals | 5 | 20
point: the run's arrivals | 10 | 10
point: the run's arrivals | 20 | 5
point: the run's arrivals | 40 | 2.5
caption: The arrival times against the speed: the five carts fall on the hyperbola $t = 100 m / v$, each doubling of the speed halving the time.
:::

The arrival times fall on the hyperbola $t = 100 m / v$.

### Try

Set one cart's speed to 0 m/s: it never arrives, and its watch fires no event. Set a cart to 80 m/s: it arrives at 1.25 s.

### Where the model stops

The carts start at full speed from the first instant (A0.13).

### Sources

Galileo, *Two New Sciences* (1638), the Third Day, on uniform motion: the time of a uniform motion is the distance over the speed. The step and the windows are the sandbox's own (A0.10, A0.19).
