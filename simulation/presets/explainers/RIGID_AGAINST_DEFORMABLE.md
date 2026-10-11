### The question

Tier 4 and Tier 7 treat a collision as an impulse at one instant: the velocities jump, and no time passes (A7.21). Real bodies yield. Two steel balls press into each other for some microseconds, and a bar that is struck carries the blow along itself as a wave. When does the instant impulse give the right answer, and when does it give the wrong one?

### The calculator's answer

Two balls first. Hertz found in 1882 that two elastic spheres pressed together by a depth d push apart with

F = (4/3) E* √(R* d) d = k d^(3/2),

where 1/E* = (1 − ν₁²)/E₁ + (1 − ν₂²)/E₂ and 1/R* = 1/R₁ + 1/R₂. For two equal steel balls with E = 200 GPa and ν = 0.3, E* = E / (2 (1 − ν²)) = 1.0989 × 10¹¹ Pa, and for radius 12.5 mm, R* = 6.25 mm, so k = 1.15834 × 10¹⁰ N/m^(3/2).

The balls' relative motion is that of one body of the reduced mass μ = m/2 on this spring. Its energy is kept, ½ μ ḋ² + (2/5) k d^(5/2) = ½ μ u², so the deepest press, where ḋ = 0, is

d_max = (5 μ u² / (4 k))^(2/5).

The time in contact is twice the time to reach it. Writing d = d_max x, the time is ∫ dd / ḋ = (d_max / u) ∫₀¹ dx / √(1 − x^(5/2)), and the integral is 1.47162, so

t_c = 2.94324 d_max / u,   F_max = k d_max^(3/2) = 5 μ u² / (4 d_max).

For m = 0.0642 kg (steel at 7850 kg/m³, 12.5 mm radius), μ = 0.0321 kg and u = 1 m/s: d_max = 26.05 µm, t_c = 76.7 µs and F_max = 1540 N. A rigid collision is the same impulse, m u = 0.0642 N s, delivered in no time with an infinite force; Hertz's mean force over the contact is 0.0642 / 76.7 × 10⁻⁶ = 837 N.

The two balls leave with the rigid velocities exactly. The contact force is conservative and acts along the line of centres, so the relative velocity turns from u to −u while the centre of mass keeps u/2: A leaves at 0 and B at u, the same exchange as the rigid one. The only difference is time. B starts later and gains its speed over t_c, so it trails a rigid B by a distance between 0 and u t_c, 77 µm here. That is the rigid limit and its bound: as E* grows, t_c falls as E*^(−2/5), and the trail with it.

Bars next. The rigid answer needs every part of a body to move at once, so it holds when the contact lasts much longer than sound takes to cross the body. Sound crosses a 25 mm steel ball in about 5 µs, fifteen times shorter than the 77 µs contact, and the balls behave as rigid. A bar struck end on by a bar of the same steel is the other case: the contact is as stiff as the bars, and the blow lasts exactly as long as sound takes to cross the striker and back. Saint-Venant's answer, for a short bar of length L striking a long bar of length 2L at rest, is that the compression wave runs back through the striker, reflects at its free end as a release, and returns to the contact face after 2L/c. The striker is then at rest everywhere, and the contact ends. The long bar has all the momentum, m u, with half the energy in its motion as a whole and half in a pulse of compression travelling along it.

Rigid bars predict something else. A body of mass m striking one of 2m elastically gives v_A = (m − 2m) u / 3m = −u/3 and v_B = 2u/3: the striker bounces back and no energy is left inside either body.

### In the scene

A flat scene with no pull, stepped every 0.2 µs by velocity Verlet. Three rows, each meeting 10 µs after the start, its striker 0.01 mm short of touching at 1 m/s:

- Rigid balls: two 25 mm steel balls of 0.0642 kg with a radius, colliding elastically at one instant (A4.6).
- Hertz balls: the same balls as points joined by a Hertz contact spring with E* and R* above, reach 25 mm (A9.12).
- Bars: a short bar of 5 masses of 0.01 kg, 25 mm apart, strikes a long bar of 10. The springs between the masses are k = m c² / s² = 4 × 10⁸ N/m, so the chain carries sound at c = s √(k/m) = 5000 m/s, a chosen speed near steel's. The contact between the bars is a Hooke contact spring of the same stiffness.

The scene stops at 160 µs.

### Look

At t = 10 µs. The rigid balls meet: Rigid ball A stops, 1.1 × 10⁻¹⁶ ± 10⁻¹⁴ m/s, and B moves at 1 m/s.

At t = 48.4 µs. The Hertz balls are at their deepest. Each moves at 0.5 m/s, 0.498515 and 0.501485 ± 5.6 × 10⁻⁶ m/s, the centre of mass's speed. Their centres are 24.97397 mm apart, a press of 26.03 µm, and Hertz's law gives 1538 N at that depth: half of t_c after the touch, as the calculator says, 10 + 38.4 µs. The struck end of the long bar moves at 0.540704 m/s and the striking end of the short bar at 0.445121 m/s, each ± 0.0006 m/s: the bars press and the wave is on its way.

At t = 160 µs. The Hertz balls have parted: A at −9.2 × 10⁻⁸ ± 1.5 × 10⁻⁷ m/s and B at 1 ± 1.5 × 10⁻⁷ m/s, the rigid exchange within the ranges. Hertz ball B is at 0.111662 mm and Rigid ball B at 0.1498 mm, 38.1 µm ahead, within the bound u t_c = 77 µm.

The bars have parted too: the short bar's last mass and the long bar's first are 25.0523 mm apart, beyond the contact's reach. The short bar's masses move at −0.047, 0.083, −0.124, −0.160 and 0.059 m/s, so its centre of mass moves at −0.038 m/s: nearly at rest, where rigid bars send it back at −0.333 m/s. The long bar's ten masses move between 0.252 and 0.706 m/s, its centre of mass at 0.519 m/s, where rigid bars give 0.667 m/s. The momenta, 0.01 kg × (−0.190) and 0.01 kg × 5.190, add to 0.05 kg m/s, as at the start.

The bars' energy was 0.025 J. The motion of each bar as a whole carries ½ × 0.05 × 0.038² + ½ × 0.1 × 0.519² = 0.01351 J. The rest, 0.01150 J, 46% of it, is vibration: the masses' motion about their bar's centre of mass and the springs' stored energy. The system's mechanical energy reads 0.089201 ± 0.00017 J against 0.0892 J at the start: none of it is lost, and the bars' share is in their vibration. Saint-Venant's continuous bars put exactly half there, with the striker at rest. Five masses are a coarse bar, and the difference is the chain's dispersion: its short waves run slower than c, and the release reaches the contact a little smeared.

### What it shows

The instant impulse is exact for what it promises, the velocities after a short blow between compact bodies, and the time spread is its only error: the Hertz balls leave with the rigid velocities and trail by less than u t_c. It is wrong whenever sound needs longer to cross a body than the contact lasts. Then the blow becomes a wave, energy stays inside the body as vibration, and the bodies part with velocities no coefficient of restitution between rigid bodies can give: the bars' centres of mass part at (0.519 + 0.038) / 1 = 0.557 of their meeting speed. A rigid pair with e = 0.557 loses ½ μ (1 − e²) u² = ½ × 0.0333 kg × 0.690 × 1 m²/s² = 0.0115 J, with μ = 0.05 × 0.1 / 0.15 kg: the same 0.0115 J. What a coefficient of restitution books as lost, these bars hold as vibration, and the bar's internal friction would later turn it to heat.

### Try

Set the bars' contact stiffness to 4 × 10⁶ N/m, a hundred times softer: the contact lasts about π √(μ/k) = 0.29 ms, with μ = 0.0333 kg, nearly six crossings of the long bar, and the bars part as rigid bars do. An engine run of that scene to 360 µs gives the bars' centres of mass −0.33247 and 0.66623 m/s, each ± 4 × 10⁻⁵ m/s, against the rigid −1/3 and 2/3 m/s: a soft contact lets each bar settle into moving as one while it is pressed. Raise the Hertz balls' speed to 4 m/s: t_c falls by 4^(1/5) to 58 µs and F_max rises by 4^(6/5) to 8.1 kN.

### Build it yourself

```python
def _steel_balls(scene, row, y, law):
    radius = decimal("0.0125", METRE)
    mass = decimal("0.0642", KILOGRAM)  # 7850 kg/m^3 x (4/3) pi (12.5 mm)^3
    ids = []
    for side, x, v in (("A", "-0.02501", "1"), ("B", "0", "0")):
        ball = scene.add_body(
            f"{row} {side}",
            x=Vector2(decimal(x, METRE), decimal(y, METRE)),
            v=Vector2(decimal(v, METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
            mass=mass,
            radius=radius if law == "rigid" else None,
        )
        ids.append(ball.id)
    if law == "hertz":
        scene.add_contact_spring(
            f"{row} contact",
            ids[0],
            radius * 2.0,
            second_id=ids[1],
            law="hertz",
            modulus=decimal("1.0989e11", PASCAL),  # E* = E / (2 (1 - nu^2)), steel on steel
            radius=radius * 0.5,  # R* = R / 2
        )
    return ids


def _bar(scene, name, count, start, speed, y, segment, stiffness, spacing):
    ids = []
    for j in range(count):
        ids.append(
            scene.add_body(
                f"{name} {j + 1}",
                x=Vector2(start + spacing * float(j), decimal(y, METRE)),
                v=Vector2(speed, 0.0 * METRE_PER_SECOND),
                mass=segment,
            ).id
        )
    for j in range(count - 1):
        scene.add_spring(f"{name} spring {j + 1}", ids[j], stiffness, second_id=ids[j + 1])
    return ids


scene.set_axes(2)
scene.set_step_size(decimal("0.0000002", SECOND))
scene.set_integrator("velocity verlet")
scene.set_collisions("elastic")
_steel_balls(scene, "Rigid ball", "0.1", "rigid")
_steel_balls(scene, "Hertz ball", "0.05", "hertz")
spacing = decimal("0.025", METRE)
segment = decimal("0.01", KILOGRAM)
sound = decimal("5000", METRE_PER_SECOND)  # a chosen speed of sound, near steel's
stiffness = segment * sound * sound / (spacing * spacing)  # c = s sqrt(k / m)
one = decimal("1", METRE_PER_SECOND)
short = _bar(scene, "Short bar", 5, decimal("-0.12501", METRE), one, "-0.05",
             segment, stiffness, spacing)
long = _bar(scene, "Long bar", 10, 0.0 * METRE, 0.0 * METRE_PER_SECOND, "-0.05",
            segment, stiffness, spacing)
scene.add_contact_spring("Bars' contact", short[-1], spacing, second_id=long[0],
                         stiffness=stiffness)
scene.stop_at_time(decimal("0.00016", SECOND))
```

### Sources

H. Hertz, "Über die Berührung fester elastischer Körper", J. reine angew. Math. 92, 156–171 (1882); K. L. Johnson, Contact Mechanics (1985), §11.4, the impact of spheres; A. J. C. B. de Saint-Venant, J. de Math. (Liouville) 12, 237 (1867), the longitudinal impact of bars; W. Goldsmith, Impact (1960), ch. 4; MIT 8.03 (Lewin), Lecture 7, travelling pulses. E = 200 GPa and ν = 0.3 for steel, and c = 5000 m/s, are chosen round figures; the measured speeds of sound in metals are Tier 9's dataset.
