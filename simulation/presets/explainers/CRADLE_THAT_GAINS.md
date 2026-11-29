### The question

In our universe a contact gives back at most the speed it met: the coefficient of restitution lies within 0 and 1 (A7.6). This universe bends A7.6 so that e may run up to 2, and every pair of discs meets with e = 1.1. Five 1 kg discs stand in a row, the four at rest 2 mm apart and the striker 0.1 m short of them, as in [A Newton's cradle of discs](preset:NEWTONS_CRADLE), and the first strikes at 1 m/s. What leaves the far end, and what is kept?

### The calculator's answer

Two equal discs, one at speed u striking one at rest, keep their momentum and part at e u:

v₁ = u (1 − e) / 2,   v₂ = u (1 + e) / 2.

At e = 1 the striker stops and the other takes u. At e = 1.1 the striker comes back at −0.05 u and the other leaves at 1.05 u. Each disc in the row passes the blow on multiplied by 1.05, and keeps −0.05 of what it received. After the four contacts the discs move at

−0.05, −0.0525, −0.055125, −0.0578813 and 1.05⁴ = 1.21551 m/s.

The momentum is 1 kg m/s throughout, since each contact's impulse is equal and opposite (A7.5): the bend changes how big the impulse is, and the third law still holds. The energy is ½ Σ v² = 0.744555 J, 49% more than the 0.5 J at the start. Each contact multiplies its pair's relative motion's energy by e² = 1.21.

The recoiling discs move left at speeds that grow along the row, 0.05 to 0.0579 m/s, so each catches the one to its left: disc 2 closes on disc 1 at 0.0025 m/s. Every such meeting is again at e = 1.1, and the row behind the leaving disc keeps colliding, each time with a little more energy.

### In the scene

A flat scene with no pull, stepped every 0.1 ms, contacts between rigid discs of radius 0.1 m. A7.6 is bent to the range 0 to 2 before the run, and the scene's restitution set to 1.1. The scene stops at 1 s.

### Look

At t = 0. The Universe panel shows A7.6 bent. The Laws table no longer promises energy, and its reason names A7.6.

At t = 0.1001 s. Discs 1 and 2 meet: disc 1 leaves at −0.05 ± 0.0021 m/s and disc 2 at 1.05 ± 0.0021 m/s.

At t = 0.1058 s. The blow reaches the end, through contacts at 0.1021 and 0.104 s. Disc 5 leaves at 1.21551 ± 0.02 m/s, and discs 2, 3 and 4 recoil at −0.0525, −0.055125 and −0.0578813 m/s, as the calculator gives.

At t = 0.8635 s. The recoiling discs meet again: discs 3 and 4 first, closing at 0.0028 m/s, then 2 and 3 at 0.8818 s, 1 and 2 at 0.9 s, and so on, five contacts by 0.9419 s. Each pair at e = 1.1 swaps and slightly widens its velocities. At 0.9419 s discs 1 to 4 move at −0.0587, −0.0554, −0.0522 and −0.0492 m/s, now slower to the right, and they spread apart.

At t = 1 s. The momentum reads 1 ± 0.24 kg m/s. The energy reads 0.744558 ± 0.042 J against 0.5 J at the start: the first four contacts gave 0.244555 J, and the slow meetings after them 3 µJ more. The ranges have grown with each contact found a step late, ± 0.05 m/s on the slow discs.

### What it shows

A cradle with e above 1 sends out more than it received: a striker at 1 m/s launches the last disc at 1.2155 m/s, carrying 0.739 J of the row's 0.745 J. Momentum is kept, so the extra energy cannot all leave in one disc: it goes out with the last disc and backwards with the rest. A row of twenty discs would launch the last at 1.05¹⁹ = 2.53 m/s. Nothing in a pair of passive bodies stores the energy each contact adds, which is why e in our universe never passes 1: such a contact, run backwards in time, would be a contact with e = 1/1.1 = 0.91, the heat of an ordinary blow gathering itself back into motion, which the second law of thermodynamics forbids (Tier 12).

### Try

Set e = 1 with A7.6 bent: the row behaves as our universe's cradle, one disc leaving at 1 m/s. Set e = 2: the second disc leaves at 1.5 m/s and the last at 1.5⁴ = 5.0625 m/s, carrying 25.6 times the striker's energy.

### Build it yourself

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.0001", SECOND))
scene.set_collisions("contact")
scene.bend("A7.6", (decimal("0", DIMENSIONLESS), decimal("2", DIMENSIONLESS)))
scene.set_restitution(decimal("1.1", DIMENSIONLESS))
for k, x in enumerate(("-0.3", "0", "0.202", "0.404", "0.606")):
    scene.add_rigid_body(
        f"Disc {k + 1}",
        x=Vector2(decimal(x, METRE), 0.0 * METRE),
        v=Vector2(decimal("1" if k == 0 else "0", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
        mass=decimal("1", KILOGRAM),
        shape=shapes.Disc(decimal("0.1", METRE)),
    )
scene.stop_at_time(decimal("1", SECOND))
```

### Sources

MIT 8.01 Fall 1999 (Lewin), Lecture 16 (elastic and inelastic collisions); F. Herrmann and M. Seitz, Am. J. Phys. 50, 977 (1982), the cradle; docs/notes/UNIVERSES.md for the bend.
