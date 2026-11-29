### The question

Hold a tennis ball on top of a basketball and drop the pair from 1 m. The basketball nearly stops, and the tennis ball flies up to the ceiling. Rigid balls give a striking number for how high. Real balls give less, and how much less depends on something the rigid answer has no word for. What is it?

### The calculator's answer

The rigid answer takes the blows one at a time. Both balls fall 1 m and arrive at u = √(2 g h) = 4.43175 m/s, with g = GM / R² = 9.82022 m/s² for the Earth without its turning. The basketball, m₁ = 0.6 kg, bounces elastically off the floor and goes up at u. It then meets the tennis ball, m₂ = 0.057 kg, still coming down at u: a closing speed of 2u. In the frame of the basketball the tennis ball arrives at 2u and leaves at 2u when the basketball is much the heavier, so in the ground's frame it leaves at about 3u (A4.6). Exactly, for an elastic collision of m₁ at +u and m₂ at −u:

v₂ = u (3 m₁ − m₂) / (m₁ + m₂) = 2.65297 u = 11.7573 m/s,   v₁ = u (m₁ − 3 m₂) / (m₁ + m₂) = 0.652968 u = 2.89379 m/s.

The tennis ball rises (2.65297)² × 1 m = 7.0383 m above the place they meet, and the basketball (0.652968)² × 1 m = 0.42637 m. The energy adds up: the tennis ball's 1 m of drop has become 7.04 m because the basketball gave it most of its own energy, ½ × 0.6 × (u² − v₁²) = 3.3799 J.

That answer needs the floor's blow to be over before the balls' blow begins. Real balls are springs, and each contact lasts half a swing, π √(m/k). With a contact stiffness k_f = 6 × 10⁴ N/m between the basketball and the floor, its bounce lasts π √(0.6 / 60000) = 9.93 ms. With k_b = 2 × 10⁴ N/m between the balls and the reduced mass μ = m₁ m₂ / (m₁ + m₂) = 0.052055 kg, the balls' contact lasts π √(μ / k_b) = 5.07 ms. Touching, the two contacts overlap, and the outcome depends on the ratio of the two contact times. When the balls' contact is much shorter than the floor's, the tennis ball rides the basketball's slowing and leaves with it, and the stack bounces as one body. Cross (2007) measured this dependence with real balls.

### In the scene

The Earth's pull, stepped every 20 µs by velocity Verlet. Three stacks side by side, each starting with the basketball 0.1 mm above the floor and both balls falling at u, computed in the build as √(2 g × 1 m). The balls are points with Hooke contact springs (A9.12): the floor's at the basketball's radius, 0.12 m, the balls' at 0.12 + 0.033 m. The stiffnesses are chosen to give contact times of the order a basketball shows; the balls' energy losses are left out, so every contact is elastic.

- Apart: the tennis ball 5 cm above the basketball, so they meet after the floor's bounce, the rigid order.
- Touching: the balls touching, k_b = 2 × 10⁴ N/m.
- Stiff top: touching, with k_b a hundred times stiffer, 2 × 10⁶ N/m, a balls' contact of 0.51 ms.

The scene stops at 40 ms, after every contact has ended.

### Look

At t = 0.005 s. Every basketball is pressed into the floor. The apart tennis ball still falls at 4.48086 m/s, faster than u by the pull of 5 ms. The touching tennis ball has already slowed to −1.82737 m/s: the balls press while the floor presses.

At t = 0.01 s. The apart basketball has left the floor at 4.43198 m/s, and its tennis ball arrives at −4.52996 m/s. The stiff stack moves up as one, 4.39071 and 4.40897 m/s.

At t = 0.04 s. Every contact has ended. The heights the tennis balls' centres will reach follow from h = y + v² / (2g), the energy of flight in a uniform pull, which differs from the Earth's 1/r over 7 m by a share 2h/R = 2 × 10⁻⁶:

| Stack | Tennis ball y, v | Its peak | Basketball v |
| --- | --- | --- | --- |
| Apart | 0.577878 m, 11.5441 m/s | 7.3632 m | 2.58235 m/s |
| Touching | 0.473738 m, 6.66216 m/s | 2.7336 m | 3.82479 m/s |
| Stiff top | 0.399942 m, 4.15340 m/s | 1.2783 m | 4.14089 m/s |

Each speed carries a range below 7 × 10⁻⁴ m/s. The mechanical energy reads 21.9651 ± 0.00071 J against 21.9652 J at the start: the contacts lose nothing, and only how the energy is shared differs.

The apart tennis ball's centre started at 1.3231 m, and its peak of 7.3632 m is 6.04 m above it. The rigid answer puts the peak 7.0383 m above the meeting place, at about 0.28 m, near 7.32 m: an estimate, the pull acting through the contacts' 10 ms making up most of the 4 cm. The touching tennis ball, released at 1.2731 m, gains 1.46 m. The stiff stack's tennis ball peaks 5.2 mm above where it was let go: the two balls bounced as one body of 0.657 kg.

### What it shows

The rigid stack is a limit: the floor's blow over before the balls' begins. Two touching elastic balls give anything between that limit and no gain at all, set by the ratio of the contact times, and this run's balls give a gain of 1.46 m where the rigid order gives 6.04 m, with no energy lost in either. A real basketball and tennis ball also lose energy in every contact; drops of real stacks rise far less than 7 m.

### Try

Make the balls' contact softer, k_b = 2 × 10³ N/m: its contact lasts 16 ms, longer than the floor's, and the basketball's bounce is over while the balls still press: the touching stack moves toward the rigid order, by an amount the run gives. Swap the masses' roles with a 0.6 kg ball on a 0.057 kg one: (3 m₁ − m₂) / (m₁ + m₂) with m₁ = 0.057 kg is negative, and the top ball goes down.

### Build it yourself

```python
def _stack(scene, row, x, gap, speed, floor_stiffness, ball_stiffness):
    big, small = decimal("0.12", METRE), decimal("0.033", METRE)
    low = big + decimal("0.0001", METRE)
    down = Vector2(0.0 * METRE_PER_SECOND, speed * -1.0)
    basketball = scene.add_body(
        f"{row} basketball", x=Vector2(decimal(x, METRE), low), v=down,
        mass=decimal("0.6", KILOGRAM),
    )
    tennis = scene.add_body(
        f"{row} tennis ball", x=Vector2(decimal(x, METRE), low + big + small + gap), v=down,
        mass=decimal("0.057", KILOGRAM),
    )
    reach = decimal("1", METRE)
    scene.add_contact_spring(
        f"{row} floor", basketball.id, reach,
        anchor=Vector2(decimal(x, METRE), big - reach), stiffness=floor_stiffness,
    )
    scene.add_contact_spring(
        f"{row} between", basketball.id, big + small, second_id=tennis.id,
        stiffness=ball_stiffness,
    )
    return tennis


scene.set_axes(2)
scene.set_step_size(decimal("0.00002", SECOND))
scene.set_integrator("velocity verlet")
scene.set_planet("earth")
g = EARTH_GM / (EARTH_RADIUS * EARTH_RADIUS)
speed = sqrt(g * decimal("2", METRE))  # sqrt(2 g h) after a drop of h = 1 m
floor = decimal("60000", STIFFNESS)
between = decimal("20000", STIFFNESS)
_stack(scene, "Apart", "-0.4", decimal("0.05", METRE), speed, floor, between)
_stack(scene, "Touching", "0", 0.0 * METRE, speed, floor, between)
_stack(scene, "Stiff top", "0.4", 0.0 * METRE, speed, floor, between * 100.0)
scene.stop_at_time(decimal("0.04", SECOND))
```

### Sources

R. Cross, "Vertical bounce of two vertically aligned balls", Am. J. Phys. 75, 1009–1016 (2007), the measured stacks, unread here (docs/project/sources/TO_READ.md); W. G. Harter, "Velocity amplification in collision experiments involving superballs", Am. J. Phys. 39, 656 (1971); MIT 8.01 Fall 1999 (Lewin), Lecture 16; IERS Conventions (2010), table 1.1, for GM.
