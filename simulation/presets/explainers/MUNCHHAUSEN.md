**The question.** Baron Munchhausen, in the tale, sank into a swamp on his horse and pulled himself and the horse out by his own pigtail. Here the Baron, beneath his horse as both fall, heaves it up with 6000 N for 0.2 s. The horse rises. Can the pair of them climb, or slow their fall, by a push between them?

**The calculator's answer.** No. The heave is a pair of forces inside the system, 6000 N up on the horse and 6000 N down on the Baron (A2.18), and a pair changes the two momenta by equal and opposite amounts. Only the planet's pull acts from outside, so the centre of mass falls as a stone does, M a_cm = M g. Each body's motion is worked from its own forces with the pull at the ground, g = 9.82022 m/s². During the heave the horse, 500 kg, accelerates at 6000/500 − 9.82 = 2.18 m/s² upward and the Baron, 80 kg, at 6000/80 + 9.82 = 84.82 m/s² downward. Their centre of mass starts at (500 × 3 + 80 × 1.55)/580 = **2.8 m**, the height of the stone beside them, and at 0.6 s both are at 2.8 − ½ × 9.82022 × 0.6² = **1.0324 m**, falling at 9.82022 × 0.6 = **5.8921 m/s**.

**In the scene.** A flat scene in the Earth's real pull, stepped every millisecond. The **Horse**, 500 kg, starts at rest at (0, 3) m; the **Baron**, 80 kg, at rest at (0, 1.55) m beneath it; the **Stone**, 10 kg, at rest at (2, 2.8) m, level with the pair's centre of mass. A pair of forces *heave*, (0, 6000) N on the horse and (0, −6000) N on the Baron, acts until 0.2 s. The scene stops at 0.6 s.

**Look.**

*t = 0.001.* The Laws table reads momentum *changes, as the environment allows*, its reason "the planet's pull pulls from outside the bodies": nothing promises the system's momentum here, and the heave does not change it.

*t = 0.2.* The heave ends. The horse moves up at 2.17978 × 0.2 = 0.436 m/s; the Baron down at 84.82022 × 0.2 = 16.96 m/s.

*t = 0.6.* The horse is at (0, 2.43411 ± 0.0022) m, falling again at 3.49213 m/s; the Baron, hurled down, at (0, −7.70719 ± 0.01) m, falling at 20.8921 m/s; the stone at (2, 1.03531 ± 0.0029) m, falling at 5.89213 m/s. Their centre of mass: (500 × 2.43411 + 80 × (−7.70719))/580 = **1.03531 m**, and its velocity (500 × −3.49213 + 80 × −20.8921)/580 = **−5.89213 m/s**: exactly the stone's. The hand-worked 1.0324 m lies within the stone's range: forward Euler moves each body at the velocity its step begins with, so the bodies lag the true fall by ½ g t dt = ½ × 9.82 × 0.6 × 0.001 = 0.0029 m, an error it declares (A1.7). The stone's level drift, −1.8 × 10⁻⁶ m/s, is the slant of the pull toward the Earth's centre, 2 m to the side of the pair: 9.82 × 2 / 6 371 008.8 × 0.6 = 1.85 × 10⁻⁶ m/s.

**What it shows.** No push inside a system moves its centre of mass. The Baron can throw his horse up only by throwing himself down, and their centre of mass keeps falling as though the heave had never been. A rocket in flight obeys the same law: its centre of mass, exhaust included, moves as the outside forces alone decide.

**Try.** Heave with 12 000 N, `scene.set_force_pair(horse.id, baron.id, "heave", Vector2(0.0 * NEWTON, decimal("12000", NEWTON)))`: the horse rises higher and the Baron falls faster, and their centre of mass is still at the stone's 1.03531 m at 0.6 s.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.001", SECOND))
scene.set_planet("earth")
at_rest = Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND)
horse = scene.add_body(
    "Horse",
    x=Vector2(0.0 * METRE, decimal("3", METRE)),
    v=at_rest,
    mass=decimal("500", KILOGRAM),
)
baron = scene.add_body(
    "Baron",
    x=Vector2(0.0 * METRE, decimal("1.55", METRE)),
    v=at_rest,
    mass=decimal("80", KILOGRAM),
)
scene.add_body(
    "Stone",
    x=Vector2(decimal("2", METRE), decimal("2.8", METRE)),
    v=at_rest,
    mass=decimal("10", KILOGRAM),
)
heave = Vector2(0.0 * NEWTON, decimal("6000", NEWTON))
scene.set_force_pair(horse.id, baron.id, "heave", heave)
scene.schedule_force_pair(horse.id, baron.id, decimal("0.2", SECOND), "heave", None)
scene.stop_at_time(decimal("0.6", SECOND))
```

**Sources.** R. E. Raspe, *Baron Munchausen's Narrative of his Marvellous Travels and Campaigns in Russia* (1785) (the swamp and the pigtail); MIT 8.01 Fall 1999 (Lewin), Lecture 15 (the centre of mass, moved by outside forces alone).
