### The question

Galileo's cabin, at five ship speeds: 0, 2, 5, 10 and 20 m/s. Does the deck jump depend on the ship's speed, and does the shore jump?

### The calculator's answer

A jumper who leaves the deck at 2 m/s relative to it goes 1.6 m fore or aft on the deck, for every ship speed u: the deck jump is 2 × 0.8 s. On the shore the forward jump is (u + 2) × 0.8 s and the aft jump is (u − 2) × 0.8 s, so the forward shore jump is 1.6 + 1.6 u and the aft one 1.6 u − 1.6 m: they change with the ship.

### In the scene

Five ships, each a mark on the deck at speed u with two jumpers at u + 2 and u − 2 m/s, all starting at 0 m. The speeds are 0, 2, 5, 10 and 20 m/s, from a ship at rest to a fast ferry. A clock steps every 0.001 s and the scene stops at 0.8 s.

### Look

At t = 0.8 s the deck jumps for each ship are ±1.6 m: the forward jumper stands 1.6 m ahead of the mark and the aft one 1.6 m behind, for u = 0, 2, 5, 10 and 20 m/s alike.

The shore forward jumps are 1.6, 3.2, 5.6, 9.6 and 17.6 m, and the shore aft jumps are −1.6, 0.0, 2.4, 6.4 and 14.4 m.

For u = 2 m/s the aft jumper stands still against the shore (0.0 m): the aft jump reaches zero there and turns forward above it.

### What it shows

The deck is a frame in which the ship's speed is subtracted from every body's velocity, so the jump on it does not depend on u. The shore is the frame of the ship's speed, and its jumps are the jumper's own speed times the time. The shore's aft jump changes sign at u = 2 m/s, where the jumper's speed relative to the shore is zero.

### Try

Set the ship to 1 m/s: the aft jump on the shore is −0.8 m, still against the ship. Set the jumpers' speed to 3 m/s: the deck jump becomes ±2.4 m, and the shore's aft jump changes sign at u = 3 m/s.

### Build it yourself

```python
scene.set_step_size(decimal("0.001", SECOND))
for ship, forward, aft in (("0", "2.0", "-2.0"), ("2", "4.0", "0.0"), ("5", "7.0", "3.0"),
                           ("10", "12.0", "8.0"), ("20", "22.0", "18.0")):
    scene.add_object(f"Mark, ship {ship} m/s", x=decimal("0.0", METRE),
                     v=decimal(ship, METRE_PER_SECOND), a=decimal("0.0", METRE_PER_SECOND_SQUARED))
    scene.add_object(f"Jumper forward, ship {ship} m/s", x=decimal("0.0", METRE),
                     v=decimal(forward, METRE_PER_SECOND), a=decimal("0.0", METRE_PER_SECOND_SQUARED))
    scene.add_object(f"Jumper aft, ship {ship} m/s", x=decimal("0.0", METRE),
                     v=decimal(aft, METRE_PER_SECOND), a=decimal("0.0", METRE_PER_SECOND_SQUARED))
scene.stop_at_time(decimal("0.8", SECOND))
```

### Sources

Galileo, *Dialogo* (1632), Second Day, as in GALILEOS_SHIP_CABIN; the five speeds are labelled (A1.13).
