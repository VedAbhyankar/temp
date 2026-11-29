### The question

Lift one ball of a Newton's cradle and let it go: one ball leaves the far end, and the rest seem to stand still. Watch a real cradle for a minute and the middle balls start to shiver, the motion spreads, and soon the whole row swings together. Rigid balls cannot spread a blow. What in a steel ball does, and how much?

### The calculator's answer

Rigid balls a little apart meet one pair at a time. Equal masses at e = 1 exchange their velocities, so the blow passes down the row unchanged and the last ball leaves at the striker's speed, u. Momentum, m u, and energy, ½ m u², allow other answers for five balls, but one blow at a time allows only this one.

Steel balls are stiff springs. Two of them pressed together push by Hertz's law, F = (4/3) E* √(R* d) d (A9.12), and a contact lasts t_c = 2.94324 d_max / u, with d_max = (5 μ u² / (4 k))^(2/5), k = (4/3) E* √R* and μ = m/2 ([Rigid against deformable](preset:RIGID_AGAINST_DEFORMABLE)). For two 25 mm balls of 0.0642 kg at u = 0.5 m/s, d_max = 26.05 µm × 0.5^(4/5) = 14.96 µm and t_c = 88.1 µs.

If the balls hang a little apart, wider than d_max, each contact ends before the next ball is touched, and each is a clean exchange: two equal balls on a contact force that conserves energy exchange their velocities exactly, whatever the law. A row with gaps behaves as a rigid row.

If the balls touch, the second ball presses the third while the first still presses the second. The blow travels as a wave through the row, and every contact shares it. No closed form gives the outcome; the run does. It depends on the law alone: under Hertz's law a change of speed, modulus or radius scales time and depth together, and the share of velocity each ball leaves with stays the same ([A Newton's cradle on springs](preset:SPRINGY_NEWTONS_CRADLE)).

### In the scene

A flat scene with no pull, stepped every 0.5 µs by velocity Verlet, so the 88 µs contact takes 176 steps. Three rows of five 25 mm steel balls of 0.0642 kg, E* = 1.0989 × 10¹¹ Pa and R* = 6.25 mm, the first ball at 0.5 m/s, the speed of a ball let fall from 1.27 cm:

- Rigid: balls with a radius, 0.1 mm apart, colliding at once (A4.6).
- Gaps: the same 0.1 mm apart, each pair joined by a Hertz contact.
- Touching: Hertz contacts, the balls just touching, the striker 0.01 mm short of the second.

The threads and the pull are left out. They act over the swing, which lasts about a second for a cradle's 0.2 m threads, ten thousand times the 1.4 ms the scene runs.

### Look

At t = 0. Each row's momentum is 0.0321 kg m/s and its energy 8.025 mJ. The system's are 0.0963 kg m/s and 0.024075 J.

At t = 1.4 ms. Every contact has ended: in the touching row the neighbours are 25.0285, 25.0108, 25.0833 and 25.4987 mm apart, each beyond the 25 mm reach.

The rigid row's last ball leaves at 0.5 ± 2.4 × 10⁻¹³ m/s, and the rest stand at 0.

The row with gaps does the same through four contacts of 88 µs: ball 5 leaves at 0.499999 ± 1.4 × 10⁻⁶ m/s, and balls 1 to 4 keep at most 2 × 10⁻⁷ m/s, each zero within its range.

The touching row spreads the blow. Its balls leave at −0.0355371, −0.0151343, −0.00723088, 0.0635116 and 0.494391 m/s, each within 2 × 10⁻⁵ m/s, or (−0.0711, −0.0303, −0.0145, 0.127, 0.9888) u. Ball 5 carries 97.77% of the energy, ball 4 1.61%, and balls 1 to 3 the remaining 0.62%. The momentum, 0.0963 ± 2.6 × 10⁻⁶ kg m/s, and the energy, 0.024075 ± 2.5 × 10⁻⁷ J, are kept: the spread loses nothing, it shares.

### What it shows

The textbook cradle is the rigid limit, and steel reaches it only when the balls hang apart. Touching balls send out a little of the blow backwards and keep some in ball 4: with every swing the row's motion spreads a little more, and the friction of the threads and the air turns it into the whole row swinging together, the end of every real cradle's display. Hertz's stiffening law keeps the spread small; under a linear spring the same row sends out ball 5 at 0.942 u.

Herrmann and Seitz (1982) explained the cradle by this dispersion of the wave in the row, and Hutzler, Delaney, Weaire and MacLeod (2004) measured the balls' motion and set a model of Hertz contacts with dissipation beside it. Their measured velocities are not traced here (`docs/project/sources/TO_READ.md`), so the scene sets none beside its run.

### Try

Halve the gaps to 0.05 mm: still wider than d_max = 15 µm, and the last ball still leaves alone. Close them to 0.01 mm, less than d_max: the second contact begins while the first still presses, and the run shows how much of the touching row's spread returns. Strike at 2 m/s: the touching row leaves with the same shares of u, since Hertz's law has no speed of its own.

### Build it yourself

```python
def _cradle(scene, row, y, gap, law):
    radius = decimal("0.0125", METRE)
    pitch = radius * 2.0 + gap
    early = decimal("0.00001", METRE)  # the striker 0.01 mm short of its gap
    ids = []
    for j in range(5):
        speed = decimal("0.5", METRE_PER_SECOND) if j == 0 else 0.0 * METRE_PER_SECOND
        ball = scene.add_body(
            f"{row} {j + 1}",
            x=Vector2(pitch * float(j) - early * float(j == 0), decimal(y, METRE)),
            v=Vector2(speed, 0.0 * METRE_PER_SECOND),
            mass=decimal("0.0642", KILOGRAM),
            radius=radius if law == "rigid" else None,
        )
        ids.append(ball.id)
    for j in range(4 if law == "hertz" else 0):
        scene.add_contact_spring(
            f"{row} contact {j + 1}",
            ids[j],
            radius * 2.0,
            second_id=ids[j + 1],
            law="hertz",
            modulus=decimal("1.0989e11", PASCAL),
            radius=radius * 0.5,
        )


scene.set_axes(2)
scene.set_step_size(decimal("0.0000005", SECOND))
scene.set_integrator("velocity verlet")
scene.set_collisions("elastic")
_cradle(scene, "Rigid", "0.06", decimal("0.0001", METRE), "rigid")
_cradle(scene, "Gaps", "0.03", decimal("0.0001", METRE), "hertz")
_cradle(scene, "Touching", "0", 0.0 * METRE, "hertz")
scene.stop_at_time(decimal("0.0014", SECOND))
```

### Sources

F. Herrmann and M. Seitz, "How does the ball-chain work?", Am. J. Phys. 50, 977–981 (1982); S. Hutzler, G. Delaney, D. Weaire and F. MacLeod, "Rocking Newton's cradle", Am. J. Phys. 72, 1508–1516 (2004); H. Hertz, J. reine angew. Math. 92, 156 (1882); MIT 8.03 (Lewin), Lecture 7, travelling pulses.
