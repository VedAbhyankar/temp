### The question

Salviati, in Galileo's *Dialogo* of 1632 (Second Day, pp. 180 to 182), says that a man shut in the cabin of a ship cannot tell by any experiment whether the ship moves, provided it moves uniformly. Can a jump with the feet together show it?

### The calculator's answer

A jumper's place on the deck is his place on the shore less the ship's: x_deck = x_shore − u t. A jump forward and a jump aft at the same speed relative to the deck cover equal distances on the deck, whatever u: the ship's u t is subtracted from both.

### In the scene

Three bodies on one line start together at 0 m: the Mark on the deck at 5 m/s, the ship's speed; "Jumper, forward" at 7 m/s and "Jumper, aft" at 3 m/s, jumps of 2 m/s relative to the deck. The run stops at 0.8 s, a jump's hang time. The step is 1 ms.

### Look

At t = 0.4 s, the forward jumper is at 2.8 m, the aft one at 1.2 m and the mark at 2.0 m: ±0.8 m from the mark.

At t = 0.8 s, the forward jumper is at 5.6 m, the aft one at 2.4 m and the mark at 4.0 m. On the deck the jumps are +1.6 m and −1.6 m, equal; from the shore they are 5.6 m and 2.4 m, unequal.

### What it shows

The ship's uniform motion is invisible in the cabin because it shifts every body in the cabin by the same u t: relative to the deck, the two jumps are mirror images (A1.13 subtracts the velocities). Only the shore sees the ship's share.

### Try

Set the ship to 20 m/s: the deck jumps stay ±1.6 m and the shore jumps become 17.6 and 14.4 m. Give the deck an acceleration of 0.5 m/s² (SHIP_THAT_FLUTTERS): the jumps stop being equal.

### Where the model stops

The ship moves at an exactly steady speed (A0.13); Galileo's text gives the speed only as "con quanta si voglia velocità", and the 5 m/s and the jump of 2 m/s are labelled choices.

### Build it yourself

```python
scene.set_step_size(decimal("0.001", SECOND))
scene.add_object("Jumper, forward", x=decimal("0.0", METRE), v=decimal("7.0", METRE_PER_SECOND),
                 a=decimal("0.0", METRE_PER_SECOND_SQUARED))
scene.add_object("Jumper, aft", x=decimal("0.0", METRE), v=decimal("3.0", METRE_PER_SECOND),
                 a=decimal("0.0", METRE_PER_SECOND_SQUARED))
scene.add_object("Mark on the deck", x=decimal("0.0", METRE), v=decimal("5.0", METRE_PER_SECOND),
                 a=decimal("0.0", METRE_PER_SECOND_SQUARED))
scene.stop_at_time(decimal("0.8", SECOND))
```

### Sources

Galileo, *Dialogo sopra i due massimi sistemi del mondo* (Florence, 1632), Second Day, pp. 180 to 182 (the cabin, the flies, the fish, the throw, the jump); Crew and de Salvio's translation (1914), and the first edition read as OCR (`docs/project/stops/stop01_specs.md`, section 1.3). The ship's 5 m/s and the jumper's 2 m/s are labelled assumptions.
