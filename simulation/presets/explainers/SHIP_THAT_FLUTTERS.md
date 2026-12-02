### The question

Galileo wrote that the cabin shows nothing only while the ship moves uniformly ("pur che il moto sia uniforme e non fluttuante in qua e in là"). What does the cabin show if the ship speeds up?

### The calculator's answer

Let the deck accelerate at a = 0.5 m/s² from 5 m/s. Measured from the mark on the deck, the forward jump is 2t − ½at² and the aft jump −2t − ½at². Their sum, −at², is no longer zero: −0.32 m at 0.8 s.

### In the scene

The cabin of GALILEOS_SHIP_CABIN, with the Mark on the deck given 0.5 m/s². The jumpers leave at 7 and 3 m/s; the run stops at 0.8 s. The step is 1 ms.

### Look

At t = 0.4 s, the mark has reached 2.04 m and 5.2 m/s. From the mark, the forward jumper is +0.76 m away and the aft one −0.84 m.

At t = 0.8 s, the mark is at 4.16 m and 5.4 m/s. On the deck the jumps are +1.44 m and −1.76 m: the aft jump is the longer, and the mirror symmetry of the steady ship is gone.

### What it shows

A steady velocity of the frame leaves every relative place unchanged; an acceleration of the frame does not. The difference of the two jumps, −at², is measurable from inside the cabin: an accelerating deck is no inertial frame.

### Try

Set the deck's acceleration to 0: the jumps are ±1.6 m again (GALILEOS_SHIP_CABIN). Set it to −0.5 m/s², a ship slowing: the forward jump becomes the longer.

### Where the model stops

The jumpers fly at steady speeds on a line (A0.13); the force a passenger feels on an accelerating deck is Tier 2's.

### Build it yourself

```python
scene.set_step_size(decimal("0.001", SECOND))
scene.add_object("Jumper, forward", x=decimal("0.0", METRE), v=decimal("7.0", METRE_PER_SECOND),
                 a=decimal("0.0", METRE_PER_SECOND_SQUARED))
scene.add_object("Jumper, aft", x=decimal("0.0", METRE), v=decimal("3.0", METRE_PER_SECOND),
                 a=decimal("0.0", METRE_PER_SECOND_SQUARED))
scene.add_object("Mark on the deck", x=decimal("0.0", METRE), v=decimal("5.0", METRE_PER_SECOND),
                 a=decimal("0.5", METRE_PER_SECOND_SQUARED))
scene.stop_at_time(decimal("0.8", SECOND))
```

### Sources

Galileo, *Dialogo* (1632), Second Day, p. 180 ("non fluttuante"); the 0.5 m/s² is a labelled assumption for a ship in a swell (its sandbox control is the deck's acceleration).
