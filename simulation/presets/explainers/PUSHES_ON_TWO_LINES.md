### The question

Newton's third law has two forms. The weak form says the two bodies push each other equally and oppositely. The strong form adds that the two pushes act along one line. A contact in our universe keeps both: the push on each body acts at the one contact point, along the normal (A7.5). This universe bends A7.5 and keeps the weak form alone. The push on the first body acts on a line moved 5 cm to one side of the contact, the push on the second on a line moved 5 cm to the other side. Two discs at rest and in motion meet head on. What comes out, and what would an observer notice?

### The calculator's answer

Let the push on the second body be j n and on the first −j n, on lines offset by +s for the first and −s for the second. Each push turns its body as a push at that offset would: its lever arm is r × n + s for the first and r × n − s for the second. For two discs, r × n = 0, so the lever arms are +s and −s.

The impulse is found as every Tier 7 impulse is, with these lever arms. The closing speed u changes by j K, with

K = 1/m_a + 1/m_b + s²/I_a + s²/I_b,

and j = −(1 + e) u / K. For two 1 kg discs of radius 0.1 m, I = ½ m r² = 0.005 kg m², s = 0.05 m and e = 1, K = 1 + 1 + 0.5 + 0.5 = 3 per kg; the striker closes at u = −1 m/s, so j = 2/3 N s. Then

- the striker goes on at 1 − 2/3 = 0.333333 m/s, the target leaves at 0.666667 m/s;
- each disc's spin changes by j (∓s)/I: the striker's by −(2/3)(0.05)/0.005 = −6.66667 rad/s, the target's by (2/3)(−0.05)/0.005 = −6.66667 rad/s. Both turn clockwise.

What is kept. The momentum, 1 kg m/s: the pushes are equal and opposite. The energy, 0.5 J at e = 1: the work of the two pushes is j times the mean of the closing speed before and after, ΔK = j (u + u')/2 = 0, as in our universe, since the closing speed is measured with the same lever arms. The energy is shared differently: ½ (0.111111 + 0.444444) = 0.277778 J in the sliding and 2 × ½ × 0.005 × 6.66667² = 0.222222 J in the spins.

What is lost. The two pushes form a couple: equal, opposite and parallel, 2 s = 0.1 m apart. Its moment is the same about every point, 2 s j = 0.0666667 N m s, clockwise. The pair's angular momentum changes by that much at every contact: from 0 to −0.0666667 kg m²/s. No outside body took it.

### In the scene

A flat scene with no pull, contacts between rigid discs stepped every 0.1 ms. A7.5 is bent to s = 0.05 m before the run, every pair meets with e = 1. The striker starts at x = −0.3 m at 1 m/s, the target at rest at the origin; both are 1 kg discs of radius 0.1 m with no spin. The scene stops at 0.3 s.

### Look

At t = 0. The Universe panel shows A7.5 bent. The Laws table no longer promises angular momentum, and its reason names A7.5.

At t = 0.1001 s. The contact: j = 0.666667 N s. The striker moves on at 0.333333 ± 0.0013 m/s and the target at 0.666667 ± 0.0013 m/s, both turning at −6.66667 ± 0.0067 rad/s. The contact log reads momentum (1, 0) kg m/s before and (1 ± 0.0027, 0 ± 0.0013) after, energy 0.5 J and 0.5 ± 0.0018 J, angular momentum 0 and −0.0666667 ± 0.0002 kg m²/s, which the log no longer requires to be kept.

At t = 0.3 s. The discs slide apart, still spinning. The system's momentum reads 1 ± 0.0027 kg m/s and its energy 0.5 ± 0.0018 J, both kept. Its angular momentum reads −0.0666667 ± 0.00038 kg m²/s against 0 at the start, and the Laws table shows it changing from 0.1001 s.

### What it shows

A pair of bodies whose pushes are equal and opposite keeps its momentum, whatever line the pushes act on. Its angular momentum is kept only when the two pushes act on one line: two parallel lines make a couple, and a couple turns the pair as a whole. An observer would see two discs that met head on, with no spin, leave spinning the same way; a cloud of such bodies would gain or lose angular momentum at every meeting, a jar of gas starting to turn on a table with nothing to turn it. The angular momentum of a closed system is kept because the forces between its parts act along the lines that join them, and that is a fact about forces beyond the third law's weak form (Tier 5's notes for gravitation; A7.5 for a contact).

### Try

Set s = −0.05 m: both discs spin counterclockwise at 6.66667 rad/s, and the angular momentum is +0.0666667 kg m²/s. Set e = 0.5: j = 1.5/3 = 0.5 N s, and the angular momentum changes by 2 s j = 0.05 kg m²/s. Set s = 0.1 m: K = 2 + 2 × 0.01/0.005 = 6 per kg, j = 1/3 N s, each spin −6.66667 rad/s again, and the angular momentum changes by 2 s j = 0.0666667 kg m²/s, as before: a wider couple with a smaller impulse.

### Build it yourself

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.0001", SECOND))
scene.set_collisions("contact")
scene.bend("A7.5", decimal("0.05", METRE))  # each push's line 5 cm off, to its own side
scene.set_restitution(decimal("1", DIMENSIONLESS))
for name, x, speed in (("Striker", "-0.3", "1"), ("Target", "0", "0")):
    scene.add_rigid_body(
        name,
        x=Vector2(decimal(x, METRE), 0.0 * METRE),
        v=Vector2(decimal(speed, METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
        mass=decimal("1", KILOGRAM),
        shape=shapes.Disc(decimal("0.1", METRE)),
    )
scene.stop_at_time(decimal("0.3", SECOND))
```

### Sources

I. Newton, *Principia*, the third law and its Scholium, as Tier 7's notes cite them; H. Goldstein, C. Poole and J. Safko, *Classical Mechanics*, 3rd ed. (2002), §1.2, the weak and strong forms of the law of action and reaction and the angular momentum they keep; MIT 8.01 Fall 1999 (Lewin), Lecture 20 (angular momentum); docs/notes/UNIVERSES.md for the bend.
