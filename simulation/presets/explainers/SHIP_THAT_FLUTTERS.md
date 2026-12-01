### The question

Galileo wrote that the cabin shows nothing only while the ship moves uniformly ("pur che il moto sia uniforme e non fluttuante in qua e in là"). What does a cabin show if the ship's motion fluctuates, here as an acceleration of its deck?

### The calculator's answer

Let the deck accelerate at a = 0.5 m/s². The mark on the deck starts at 5 m/s. Against the deck, the forward jump is 2 t − a t² / 2 and the aft jump is −2 t − a t² / 2. Their sum is −a t² = −0.32 m at 0.8 s, which is the asymmetry.

### In the scene

The cabin of GALILEOS_SHIP_CABIN, with the mark on the deck given an acceleration of 0.5 m/s². A clock steps every 0.001 s and the scene stops at 0.8 s.

### Look

At t = 0.4 s the jumpers are at 2.8 m and 1.2 m, and the mark at 2.0399 ± 0.00011 m, moving at 5.2 m/s. Against the deck the forward jump is +0.76 m and the aft one −0.84 m.

At t = 0.8 s the jumpers are at 5.6 m and 2.4 m, and the mark at 4.1598 ± 0.00021 m, moving at 5.4 m/s. Against the deck the jumps are +1.44 m and −1.76 m. The aft jump is now the longer: the mirror symmetry is lost.

### What it shows

Uniform motion leaves every relative place unchanged, and an acceleration of the frame does not. The difference of the two jumps is −a t², a quantity a jumper can measure from inside the cabin. The deck is no longer an inertial frame, and its fictitious force is Tier 3's to treat.

### Try

Set the deck's acceleration to 0: the jumps are ±1.6 m again, which is GALILEOS_SHIP_CABIN.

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
