### The question

Five carts start from the same place and move at constant speeds: 2, 5, 10, 20 and 40 m/s. How long does each take to cover 100 m, and what does the time do as the speed doubles?

### The calculator's answer

With no acceleration, x = v t, so the time to cover a distance L is t = L / v. For L = 100 m the times are 50, 20, 10, 5 and 2.5 s. Each speed doubling halves the time, because the product v t is always the distance: 100 m for every cart.

### In the scene

Five bodies on one line, all at x = 0 m, with speeds 2, 5, 10, 20 and 40 m/s and a = 0 m/s². A clock steps every 0.01 s. Each cart has a watch for the arrival at 100 m, and the scene stops when the slowest cart arrives, at 50 s. Each watch's window is the time interval in which the event can have happened, its width set by the step: 0.011 s here.

### Look

At t = 2.5 s the 40 m/s cart stands at 100 m, the 20 m/s cart at 50 m, the 10 m/s cart at 25 m, the 5 m/s cart at 12.5 m and the 2 m/s cart at 5 m. The arrival at 100 m is the first event, with window 2.5 ± 0.011 s.

At t = 5 s the 20 m/s cart reaches 100 m (window 5 ± 0.011 s), and the 40 m/s cart is at 200 m. At t = 10 s the 10 m/s cart reaches 100 m (window 10 ± 0.011 s). At t = 20 s the 5 m/s cart reaches 100 m (window 20 ± 0.011 s).

At t = 50.01 s the 2 m/s cart reaches 100 m; the scene stops there, at the window 50 ± 0.011 s.

### What it shows

The five times, read in a column, are 2.5, 5, 10, 20 and 50 s: each is 100 divided by its speed. Doubling the speed halves the time, and the arrivals fall on one hyperbola t = 100 / v. The x-t graph is five straight lines through the origin, and the 100 m line crosses each of them at its arrival.

### Try

Set one cart's speed to 0 m/s: it never arrives, and its watch has no moment. Set the step to 0.1 s: the windows widen to 0.11 s, and the readings stay the calculator's.

### Build it yourself

```python
scene.set_step_size(decimal("0.01", SECOND))
watches = []
for name, speed in (("Cart 2 m/s", "2.0"), ("Cart 5 m/s", "5.0"), ("Cart 10 m/s", "10.0"),
                    ("Cart 20 m/s", "20.0"), ("Cart 40 m/s", "40.0")):
    cart = scene.add_object(name, x=decimal("0.0", METRE), v=decimal(speed, METRE_PER_SECOND),
                            a=decimal("0.0", METRE_PER_SECOND_SQUARED))
    watches.append(scene.watch_position(cart.id, decimal("100.0", METRE)))
scene.stop_when(watches[0])
```

### Sources

Galileo, *Two New Sciences* (1638), the Third Day, on uniform motion: the time of a uniform motion is the distance over the speed. The step and the windows are the sandbox's own (A0.10, A0.19).
