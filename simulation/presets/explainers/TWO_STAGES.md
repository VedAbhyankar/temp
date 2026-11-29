### The question

A rocket carries 9 000 kg of propellant in tanks and engines of 900 kg, a tenth of the propellant, to lift a payload of 1 000 kg; its exhaust leaves at 3 000 m/s. Built as one stage, it carries its empty 900 kg to the end. Built as two, 720 kg of structure with 7 200 kg of propellant below and 180 kg with 1 800 kg above, it drops the lower 720 kg as soon as that stage is empty. How much faster does the payload go?

### The calculator's answer

Each burn gives c ln(m_start/m_end) (TSIOLKOVSKY_1903). One stage: m₀ = 10 900 kg, m₁ = 1 900 kg, Δv = 3 000 ln(10 900/1 900) = 5 240.7 m/s. Two stages: the first burns 10 900 kg down to 3 700 kg, 3 000 ln(10 900/3 700) = 3 241.2 m/s; it drops 720 kg, leaving 2 980 kg; the second burns that down to 1 180 kg, 3 000 ln(2 980/1 180) = 2 779.3 m/s. Together 6 020.5 m/s, 779.8 m/s more.

The gain, derived: with m₀ the full mass, P₁ and P the first stage's and the whole propellant, S₁ the first stage's structure, the difference of the two sums of logarithms is

  Δv₂ − Δv₁ = c ln[(m₀ − P)(m₀ − P₁ − S₁) / ((m₀ − P₁)(m₀ − P − S₁))].

Write a = m₀ − P and b = m₀ − P₁: the ratio is a(b − S₁)/(b(a − S₁)), above 1 exactly when a S₁ < b S₁, that is when P₁ < P, whenever the second stage has any propellant. Here the ratio is (1 900 × 2 980)/(3 700 × 1 180) = 1.29684 and c ln 1.29684 = 779.9 m/s. The gain comes from not accelerating the empty 720 kg through the second burn.

### In the scene

A plane with no field, stepped every 0.05 s. The two rockets start at rest 20 km apart, each pointed along +x. Both burn 90 kg/s; the one-stage rocket burns 100 s, the two-stage one 80 s and then 20 s. At each burnout the empty stage's dry mass drops at the rocket's place and velocity, its momentum booked with the exhaust's (A4.14); the next stage lights on the next step. The scene stops at 100 s.

### Look

At t = 40 s, the two rockets are the same: 7 300 kg each, at 1 202.36 m/s.

At t = 80 s, the lower stage is empty and dropped: the two-stage rocket weighs 2 980 kg against the single stage's 3 700 kg, both at 3 240.09 m/s. The drop changed no velocity.

At t = 80.05 s, the same thrust, 270 kN, now pushes 2 975.5 kg against 3 695.5 kg: the two-stage rocket gains 4.53 m/s in the step, the one-stage rocket 3.65 m/s.

At t = 100 s, both are empty: the one-stage rocket at 5 237.79 m/s (its bracket [5 237.79, 5 243.66] m/s holds 5 240.73), the two-stage one at 6 015.86 m/s (bracket [6 015.86, 6 025.18], holding 6 020.52). The two-stage rocket's payload goes 778.07 m/s faster in the run, 779.8 m/s in the limit.

### What it shows

Staging is a choice of which mass the propellant pushes. A rocket equation has no term for structure: every kilogram aboard at a moment divides the thrust then, and a stage dropped stops dividing it. Momentum is kept through every drop: the Laws table keeps it, the exhaust and both dropped stages booked. The bracket's width, c dm (1/m_end − 1/m_start), is 5.87 m/s for the single stage and 9.32 m/s for the pair at this step; it halves with the step.

### Try

Split the structure differently, 450 kg below and 450 kg above with the same propellants: the second burn carries more dead mass and the gain falls. Or make the second stage's exhaust faster, 4 200 m/s as a hydrogen upper stage: the upper burn alone gives 4 200 ln(2 980/1 180) = 3 891 m/s.

### Build it yourself

```python
FLOW = KILOGRAM / SECOND
REST = Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND)
ALONG_X = Vector2(decimal("1", DIMENSIONLESS), 0.0 * DIMENSIONLESS)
scene.set_axes(2)
scene.set_step_size(decimal("0.05", SECOND))
single = scene.add_rocket(
    "One stage",
    x=Vector2(0.0 * METRE, 0.0 * METRE),
    v=REST,
    payload=decimal("1000", KILOGRAM),
    direction=ALONG_X,
)
scene.add_stage(
    single.id,
    dry_mass=decimal("900", KILOGRAM),
    propellant=decimal("9000", KILOGRAM),
    flow=decimal("90", FLOW),
    exhaust_speed=decimal("3000", METRE_PER_SECOND),
)
double = scene.add_rocket(
    "Two stages",
    x=Vector2(0.0 * METRE, decimal("-20000", METRE)),
    v=REST,
    payload=decimal("1000", KILOGRAM),
    direction=ALONG_X,
)
scene.add_stage(
    double.id,
    dry_mass=decimal("720", KILOGRAM),
    propellant=decimal("7200", KILOGRAM),
    flow=decimal("90", FLOW),
    exhaust_speed=decimal("3000", METRE_PER_SECOND),
)
scene.add_stage(
    double.id,
    dry_mass=decimal("180", KILOGRAM),
    propellant=decimal("1800", KILOGRAM),
    flow=decimal("90", FLOW),
    exhaust_speed=decimal("3000", METRE_PER_SECOND),
)
scene.stop_at_time(decimal("100", SECOND))
```

### Sources

The masses and speeds are chosen; the structure of a tenth of the propellant is the order of real stages (the Saturn V's S-II carried about 450 t of propellant in about 36 t of structure, docs/project/plans/mission.md, TO_READ for its σ). Staging as a principle: K. E. Tsiolkovsky, "Kosmicheskie raketnye poezda" (Cosmic rocket trains), Kaluga, 1929.
