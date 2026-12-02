### The question

Galileo's cabin at five ship speeds, 0, 2, 5, 10 and 20 m/s: a jumper leaves a mark on the deck at 2 m/s forward or aft, relative to the deck, and lands 0.8 s later. Does the jump measured on the deck depend on the ship's speed? Does the jump measured from the shore?

### The calculator's answer

Relative to the deck the jumper moves at ±2 m/s whatever the ship's speed u, so the deck jump is ±2 × 0.8 = ±1.6 m for every ship. Relative to the shore the jumper moves at u ± 2 m/s, so the shore jumps are (u + 2) × 0.8 s forward and (u − 2) × 0.8 s for the aft jumper: 0.8u ± 1.6 m, changing with the ship.

### In the scene

Five ships, each a Mark at speed u with two jumpers at u + 2 and u − 2 m/s, all starting at 0 m. The run stops at 0.8 s. The step is 1 ms.

### Look

At t = 0.8 s, on every ship the forward jumper stands 1.6 m ahead of its mark and the aft one 1.6 m behind. Measured from the shore, the forward jumps are 1.6, 3.2, 5.6, 9.6 and 17.6 m, and the aft jumps −1.6, 0, 2.4, 6.4 and 14.4 m. On the ship at 2 m/s the aft jumper has stood still against the shore.

### What it shows

The deck is a frame moving with the ship: every velocity in it is the shore velocity less u, and the jump measured there is the same on all five ships. The shore sees the same jumps carried along by the ship, 0.8u m each; the aft jump changes sign at u = 2 m/s, where the jumper's velocity relative to the shore is zero.

### Try

Set the jumpers' speed to 3 m/s: the deck jumps become ±2.4 m on every ship, and the shore's aft jump changes sign at u = 3 m/s.

### Where the model stops

The jumpers move at steady speeds on a line, with no rise and fall (A0.13); the jump through the air in a plane is Tier 1's GALILEOS_SHIP_CABIN.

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
