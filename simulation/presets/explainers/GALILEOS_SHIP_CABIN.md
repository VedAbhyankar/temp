### The question

Salviati, in Galileo's *Dialogo* of 1632 (Second Day, pp. 180 to 182), says that a man shut in the cabin of a ship cannot tell by any experiment whether the ship is moving or still, provided it moves uniformly. Can a jump with the feet together show it?

### The calculator's answer

A jumper's place on the deck is his place on the shore less the ship's: x_deck = x_shore − u t. The ship's share cancels in the deck's frame, so a jump forward and one aft of equal velocity relative to the deck cover equal distances on the deck, whatever the ship's speed u.

### In the scene

Three bodies on one line, starting together at 0 m. "Jumper, forward" at 7 m/s and "Jumper, aft" at 3 m/s, which is a jump of 2 m/s relative to a ship at 5 m/s; "Mark on the deck" at 5 m/s, the ship's speed. A clock steps every 0.001 s and the scene stops at 0.8 s, the hang time of such a jump.

### Look

At t = 0.4 s the forward jumper is at 2.8 m, the aft jumper at 1.2 m and the mark at 2.0 m. Against the deck, the forward jumper has gone +0.8 m and the aft one −0.8 m.

At t = 0.8 s the forward jumper is at 5.6 m, the aft jumper at 2.4 m and the mark at 4.0 m. On the deck the jumps are +1.6 m and −1.6 m: equal, as Salviati said. On the shore they are 5.6 m and 2.4 m: unequal, by a factor 2.33.

The passage prints no figure. Its list (flies, butterflies, fish, drops falling into a vessel, a throw to a friend) is quoted with its pages and speaker; the speed is Galileo's "con quanta si voglia velocità", with no number.

### What it shows

The uniform motion of the ship is invisible in the cabin because the cabin's own places shift by the same u t for every body in it. The deck frame shows the cancellation: the two jumps are mirror images. The shore frame shows the ship's share, which is what the subtraction of velocities (A1.13) removes.

### Try

Set the ship's speed to 20 m/s: the deck jumps stay at ±1.6 m and the shore jumps become 17.6 and 14.4 m. Set the deck's acceleration to 0.5 m/s² (see SHIP_THAT_FLUTTERS): the jumps stop being equal.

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
