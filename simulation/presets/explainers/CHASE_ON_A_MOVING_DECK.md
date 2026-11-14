### The question

A ship glides past a quay at a steady 5 m/s. On its deck a mouse runs forward at 2 m/s, measured on the deck, past a cat at rest on the deck, and the cat sets off after it at 1 m/s². On the quay the same chase is run: a mouse at 2 m/s, a cat from rest at 1 m/s². Galileo said that no experiment inside a smoothly moving ship's cabin can tell whether the ship moves. Is the chase on the deck the same chase as the one on the quay?

### The calculator's answer

On the quay, the cat is at ½t² and the mouse at 2t: they are level when ½t² = 2t, at t = 4 s, 8 m from the start. On the deck everything moves 5 m/s faster as seen from the quay: the cat is at 5t + ½t² and the mouse at 5t + 2t = 7t. Level when 5t + ½t² = 7t: the 5t cancels from both sides, and again t = 4 s, now at 28 m along the quay, which is 8 m from where the chase began on the deck, since the deck itself has moved 20 m. Subtracting the same 5t from every position (the Galilean transformation, x' = x − u t with u = 5 m/s) changes no moment at which two bodies are level, and the cat's acceleration is 1 m/s² in both, since a steady velocity added to every body adds nothing to an acceleration.

### In the scene

A line, stepped every 0.01 s. The Mast of the ship, at 0 m moving at 5 m/s, marks the deck. The Cat on deck at 0 m, moving at 5 m/s with a = 1 m/s²; the Mouse on deck at 0 m, moving at 7 m/s. The Cat on the quay at 0 m, at rest, a = 1 m/s²; the Mouse on the quay at 0 m, moving at 2 m/s. Two watches ask when each cat meets its mouse; the scene stops at 5 s.

### Look

At t = 2 s, the mast is at 10 m. The cat on deck is at 11.99 ± 0.011 m and its mouse at 14 m; less the mast's 10 m, they are 1.99 m and 4 m along the deck. The cat on the quay is at 1.99 ± 0.011 m and its mouse at 4 m. The same numbers, to the last digit: the ± 0.011 m is the declared range: Euler's lag, ½ a t dt = ½ × 1 × 2 × 0.01 m = 0.01 m, and rounding, the same for both cats.

At t = 4.01 s, both meetings are noticed in one step, each with the window 4.01 ± 0.021 s. Euler's nominal gap between cat and mouse is exactly zero at 4.01 s in both chases, and rounding decides on which side of zero it falls. Both windows run from 3.989 to 4.031 s, both hold the calculator's 4 s, and both events are validated. At the noticed step, 4.01 s, the cat on the quay is at 8.02 ± 0.021 m and the cat on deck at 28.07 ± 0.021 m; at 4 s the calculator puts them at 8 m and 28 m.

At t = 5 s, the cats have passed their mice: on deck the cat is at 37.475 ± 0.026 m and its mouse at 35 m, 12.475 m and 10 m along the deck from the mast's 25 m; on the quay, 12.475 ± 0.026 m and 10 m. Each cat moves at 5 m/s relative to where it runs.

### What it shows

The principle of relativity on a line: give every body the same extra velocity, and every relative position, every relative velocity, every acceleration and every moment at which two bodies meet stays as it was. A sailor who watched only the deck could not tell from the chase whether the ship moved. The positions measured from the quay differ by 5t; the physics on the deck does not. The proof is one line, 5t + ½t² = 7t has the roots of ½t² = 2t, and the scene checks it at 500 steps.

### Try

Set the mast and both deck animals 20 m/s faster: the deck meeting stays at 4 s and moves to 108 m along the quay. Give the deck animals an extra 1 m/s² each, as if the ship were speeding up: the meeting still comes at 4 s, since both accelerate alike. A shared acceleration on a line cancels from a meeting as a shared velocity does; Tier 1 shows what an accelerating frame does to a ball thrown straight up.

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
