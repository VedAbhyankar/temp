### The question

A ship glides past a quay at a steady 5 m/s. On its deck a mouse runs forward at 2 m/s, measured on the deck, and a cat sets off after it from rest at 1 m/s². On the quay the same chase is run. Galileo held that nothing done inside a smoothly moving ship shows whether it moves. Is the chase on the deck the same chase as the one on the quay?

### The calculator's answer

On the quay the cat is at ½t² and the mouse at 2t: level at t = 4 s, 8 m on. Seen from the quay, the deck adds 5t to both: 5t + ½t² = 7t, the 5t cancels, and again t = 4 s, now at 28 m along the quay, 8 m from the mast. The Galilean transformation x' = x − u t changes no meeting time, no separation and no acceleration.

### In the scene

The Mast moves at 5 m/s and marks the deck. The Cat on deck and the Mouse on deck start at the mast, at 5 and 7 m/s, the cat with a = 1 m/s²; the Cat on the quay and the Mouse on the quay start at rest and at 2 m/s. Two watches mark the meetings; the run stops at 5 s. The step is 0.01 s.

### Look

At t = 2 s, the mast is at 10 m. Less the mast, the deck cat is 1.99 m and its mouse 4 m along the deck; on the quay the cat reads 1.99 m and its mouse 4 m. The two chases agree to the last digit.

At t = 4.01 s, both cats draw level in the same step, each meeting placed between 3.99 s and 4.03 s: the quay cat at 8.02 m, the deck cat at 28.07 m, 8.02 m ahead of the mast.

At t = 5 s, both cats have passed: 12.5 m against their mice's 10 m, on the deck as on the quay.

### What it shows

The principle of relativity on a line: a shared extra velocity changes every position seen from the quay and nothing in the chase itself. A sailor watching only the deck cannot tell that the ship moves.

### Try

Make the mast and the deck animals 20 m/s faster: the deck meeting stays at 4 s and moves to 108 m along the quay. Give both deck animals an extra 1 m/s²: the meeting still comes at 4 s, since the extra acceleration is shared.

### Where the model stops

The ship's velocity is exactly steady (A0.13); a real ship pitches and rolls.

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
