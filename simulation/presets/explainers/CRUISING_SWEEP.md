### The question

Five carts leave the same place at steady speeds of 2, 5, 10, 20 and 40 m/s. How long does each take to cover 100 m, and what does the time do as the speed doubles?

### The calculator's answer

With no acceleration, t = L / v: for L = 100 m the times are 50, 20, 10, 5 and 2.5 s. Speed times time is the same 100 m for every cart, so doubling the speed halves the time.

### In the scene

Five carts on one line at 0 m with their five speeds, each with a watch at 100 m; the run stops when the slowest arrives. The step is 0.01 s.

### Look

At t = 2.5 s, the 40 m/s cart reaches 100 m; the others stand at 50, 25, 12.5 and 5 m, each in proportion to its speed.

At t = 5 s, the 20 m/s cart arrives; at 10 s the 10 m/s cart; at 20 s the 5 m/s cart.

At t = 50.01 s, the 2 m/s cart arrives and the run stops.

### What it shows

The arrival times fall on the hyperbola t = 100 m / v. On the x–t graph the five carts are five straight lines through the origin, steeper for faster carts, and the line x = 100 m cuts each at its arrival.

### Try

Set one cart's speed to 0 m/s: it never arrives, and its watch fires no event. Set a cart to 80 m/s: it arrives at 1.25 s.

### Where the model stops

The carts start at full speed from the first instant (A0.13).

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
