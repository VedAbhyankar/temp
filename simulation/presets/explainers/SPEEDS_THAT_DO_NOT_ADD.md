### The question

Two ships pass, each at 60 m/s, one east and one west. Seen from either, how fast is the other going? Galileo's subtraction gives 120 m/s, for any speeds at all (A1.13). This world bends A1.13 to a universe with a limiting speed of 100 m/s, which no body reaches: a preview of Tier 13a's relativity, where the limit is the speed of light.

### The calculator's answer

With a limiting speed c', a body at u seen from a frame moving at v, along one line, moves at (u − v) / (1 − uv/c'²). For u = +60 and v = −60 m/s: 120 / (1 + 3600/10 000) = 88.24 m/s. For 6 m/s each: 12 / 1.0036 = 11.957 m/s, against Galileo's 12. The departure from the subtraction is a part in uv/c'².

### In the scene

A plane with A1.13 bent to a limit of 100 m/s. Ships A and B pass at 60 m/s east and west, C and D at 6 m/s. The ships move as in our universe; only what one reads of another differs. The run stops at 4 s. The step is 10 ms.

### Look

At t = 0 s, A seen from B moves at 88.24 m/s, against Galileo's 120 m/s; C seen from D at 11.957 m/s, against 12.

At t = 2 s, the ships have moved 120 m and 12 m, and every relative reading is the same: the velocities are constant.

At t = 4 s, the run stops with the readings as at the start.

### What it shows

The ratio of reading to subtraction is 0.735 for the fast pair and 0.996 for the slow one: what separates a world where velocities add from one where they do not is the size of the speeds against the limit. With the limit at the speed of light, uv/c² for two ships at 60 m/s is 4 × 10⁻¹⁴, and the subtraction is right to thirteen places: Galileo's ship could not tell. No pair reads a speed above c': two ships at 90 m/s read 180 / 1.81 = 99.45 m/s.

### Try

Set the limit to 1000 m/s: the fast pair reads 119.57 m/s. Set it to 70 m/s: 69.2 m/s, just under the limit. Give a ship 100 m/s: refused (A13.4). Set the limit to 0, ours: 120 and 12 m/s again.

### Where the model stops

An alternate universe (A1.13 bent): only the readings follow Lorentz's rule, and the ships' own clocks and lengths, which Tier 13a's relativity also changes, stay Galilean.

### Build it yourself

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.01", SECOND))
scene.bend("A1.13", decimal("100", METRE_PER_SECOND))  # a limiting speed of 100 m/s
ships = (("Ship A, 60 m/s east", "0", "0", "60"), ("Ship B, 60 m/s west", "500", "30", "-60"),
         ("Ship C, 6 m/s east", "0", "100", "6"), ("Ship D, 6 m/s west", "500", "130", "-6"))
for name, x, y, speed in ships:
    scene.add_object(name, x=Vector2(decimal(x, METRE), decimal(y, METRE)),
                     v=Vector2(decimal(speed, METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
                     a=Vector.zero(2, METRE_PER_SECOND_SQUARED))
scene.stop_at_time(decimal("4", SECOND))
```

### Sources

Galileo, *Dialogue Concerning the Two Chief World Systems*, Second Day (the ship), the subtraction of velocities (A1.13); Einstein's law of composition of velocities, as `physics/relativity/special/lorentz.py` states it (A13.11), which Tier 13a derives; the bend is logged in `docs/notes/tier_notes/tier1.md`, entry 35.
