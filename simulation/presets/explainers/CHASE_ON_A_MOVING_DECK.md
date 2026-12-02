### The question

A ship glides past a quay at a steady 5 m/s. On its deck a mouse runs forward at 2 m/s, measured on the deck, past a cat at rest on the deck, and the cat sets off after it at 1 m/s². On the quay the same chase is run: a mouse at 2 m/s, a cat from rest at 1 m/s². Galileo held that no experiment inside a smoothly moving ship can tell whether the ship moves. Is the chase on the deck the same chase as the one on the quay?

### The calculator's answer

On the quay, the cat is at ½t² and the mouse at 2t (metres, seconds). They are level when ½t² = 2t, at t = 4 s, 8 m from the start.

Seen from the quay, everything on the deck moves 5 m/s faster: the cat is at 5t + ½t² and the mouse at 5t + 2t = 7t. They are level when 5t + ½t² = 7t. The term 5t appears on both sides and cancels, leaving ½t² = 2t: again t = 4 s. The place is 28 m along the quay, which is 8 m along the deck, since the mast has moved 20 m.

Subtracting the same u t from every position, x' = x − u t with u = 5 m/s, is the Galilean transformation from the quay to the deck. It changes no moment at which two bodies are level, no distance between them, and no acceleration: the velocity it adds is constant, and a constant has no rate of change.

### In the scene

One line, stepped every 0.01 s. The Mast moves at 5 m/s and marks the deck. The Cat on deck starts at the mast at 5 m/s with a = 1 m/s²; the Mouse on deck starts there at 7 m/s. The Cat on the quay starts at rest with a = 1 m/s²; the Mouse on the quay at 2 m/s. Two watches ask when each cat meets its mouse; the run stops at 5 s.

### Look

At t = 2 s, the mast is at 10 m. The cat on deck reads 11.99 m and its mouse 14 m: less the mast's 10 m, they are 1.99 m and 4 m along the deck. The cat on the quay reads 1.99 m and its mouse 4 m. The two chases agree to the last digit.

At t = 4.01 s, both cats draw level with their mice in the same step, each meeting placed between 3.99 s and 4.03 s, around the 4 s worked out above. The cat on the quay is at 8.02 m, the cat on deck at 28.07 m, 8.02 m ahead of the mast at 20.05 m.

At t = 5 s, both cats have passed their mice. On deck the cat is 12.5 m along the deck and its mouse 10 m; on the quay the same, 12.5 m and 10 m. Each cat moves at 5 m/s relative to the ground it runs on.

### What it shows

The principle of relativity on a line: give every body the same extra velocity, and every relative position, every relative velocity, every acceleration and every moment of meeting stays as it was. A sailor who watched only the deck could not tell from the chase whether the ship moved.

### Try

Set the mast and both deck animals 20 m/s faster. The deck meeting stays at 4 s and moves to 108 m along the quay. Then give the deck animals an extra 1 m/s² each, as if the ship were speeding up: the meeting still comes at 4 s, since both animals take the same extra acceleration. On a line a shared acceleration cancels from a meeting as a shared velocity does; in a plane, Tier 1's STONE_FROM_THE_MAST shows what it does to a falling stone.

### Where the model stops

The ship glides at an exactly steady velocity (A0.13); a real ship pitches and rolls, and Galileo's sailor would feel those accelerations.

### Build it yourself

```python
scene.set_step_size(decimal("0.01", SECOND))
scene.add_object(
    "Mast",
    x=0.0 * METRE,
    v=decimal("5", METRE_PER_SECOND),
    a=0.0 * METRE_PER_SECOND_SQUARED,
)
deck_cat = scene.add_object(
    "Cat on deck",
    x=0.0 * METRE,
    v=decimal("5", METRE_PER_SECOND),
    a=decimal("1", METRE_PER_SECOND_SQUARED),
)
deck_mouse = scene.add_object(
    "Mouse on deck",
    x=0.0 * METRE,
    v=decimal("7", METRE_PER_SECOND),
    a=0.0 * METRE_PER_SECOND_SQUARED,
)
quay_cat = scene.add_object(
    "Cat on the quay",
    x=0.0 * METRE,
    v=0.0 * METRE_PER_SECOND,
    a=decimal("1", METRE_PER_SECOND_SQUARED),
)
quay_mouse = scene.add_object(
    "Mouse on the quay",
    x=0.0 * METRE,
    v=decimal("2", METRE_PER_SECOND),
    a=0.0 * METRE_PER_SECOND_SQUARED,
)
scene.watch_meeting(deck_cat.id, deck_mouse.id)
scene.watch_meeting(quay_cat.id, quay_mouse.id)
scene.stop_at_time(decimal("5", SECOND))
```

### Sources

Galileo Galilei, *Dialogue Concerning the Two Chief World Systems* (1632), Second Day (Salviati's cabin below decks); MIT 8.01 Fall 1999 (Lewin), Lec. 2 (motion along a line, a meeting of two motions).
