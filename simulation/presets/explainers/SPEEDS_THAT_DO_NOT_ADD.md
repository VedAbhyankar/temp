### The question

Two ships pass, each at 60 m/s, one east and one west. Seen from either, how fast is the other going? Galileo's answer, the subtraction of the two velocities, gives 120 m/s, and says it for any speeds at all, with no limit on the result (A1.13). Nothing in Tier 1 tests that: the speeds of the ships and the trains are far too slow to show a difference. This world bends A1.13 to a universe with a limiting speed, 100 m/s here, which no body reaches, and asks what two ships read of one another, and why in our universe the subtraction looks exact. It is a preview of Tier 13a's relativity, said as such: the law used is that tier's Lorentz composition, and the limit stands for the speed of light, 299 792 458 m/s, which is why our ships at 60 m/s see nothing of it.

### The calculator's answer

With limiting speed c', the velocity of a body moving at u seen from a frame moving at v, along one line, is (u − v) / (1 − u v / c'²). For u = +60 m/s and v = −60 m/s, 120 / (1 + 3600 / 10 000) = 120 / 1.36 = 88.24 m/s. For 6 m/s each, 12 / (1 + 36 / 10 000) = 11.957 m/s, against Galileo's 12. The difference from the subtraction is the factor 1 / (1 − u v / c'²), so at speeds u and v well below c' it is a part in u v / c'² (3.6 parts in 1000 at 6 m/s here; at 60 m/s, 36 %). A speed at or above c' is refused (A13.4).

### In the scene

A plane of two axes, stepped every 10 ms, bent before the run to a limiting speed of 100 m/s. Four ships move along x with no acceleration: A at 60 m/s east and B at 60 m/s west, 500 m apart and 30 m across; C at 6 m/s east and D at 6 m/s west, a hundred metres further on. The bodies' own motion is the same as in our universe: only what one reads of another differs. The scene stops at 4 s. The sandbox's relative-motion row, and `readings.relative`, give the velocity of one body seen from another by the universe's rule.

### Look

At t = 0 s, A seen from B moves at 88.24 m/s east, against Galileo's 120 m/s; B seen from A moves at the same speed west. C seen from D moves at 11.957 m/s, against 12 m/s.

At t = 2 s the ships have moved 120 m and 12 m along x, and nothing in a reading has changed: the velocities are constant, and the relative velocities are too.

At t = 4 s the scene stops; A has gone 240 m, B 240 m the other way, and the readings at the stop are those at the start.

### What it shows

The two pairs read off the same law, and the ratio of reading to subtraction is 0.7353 for the fast pair and 0.9964 for the slow one. The ratio is 1 / (1 + u v / c'²), the factor of the calculator's answer, so what separates a world where velocities add from one where they do not is the size of the speeds against the limit. In our universe the limit is the speed of light, and u v / c² for two ships at 60 m/s is 4 × 10⁻¹⁴: the subtraction is right to thirteen places, which is why Galileo's ship, and the whole of Tier 1, could not tell. Two bodies cannot be made to read a speed of the other above c', however the velocities are chosen: add a ship at 60 m/s east and one at 60 m/s west to 90 m/s in each direction and the reading is 180 / 1.81 = 99.45 m/s, below 100. Galileo's subtraction would have read 180, and a ship at 100 m/s or more is refused by name.

### Try

Change the limiting speed to 1000 m/s: the fast pair reads 119.57 m/s, a 0.36 % change, and the slow pair reads 11.9996. Change it to 70 m/s: the fast pair reads 120 / (1 + 3600 / 4900) = 69.2 m/s, just under the limit, however fast the ships go. Give a ship 100 m/s: the reading is refused (A13.4). Unbend A1.13 (the limiting speed 0 m/s is ours): both pairs read 120 and 12 m/s again.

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
