### The question

In 1903 Konstantin Tsiolkovsky asked how fast a rocket can go in space, far from any pull, if it throws out all its propellant at one speed relative to itself. His rocket has a mass M without propellant and carries a mass M₁ of it; the jet leaves at V₁. How does the final speed V grow with M₁/M?

### The calculator's answer

Tsiolkovsky's answer, in his own letters: V = V₁ ln(1 + M₁/M). In the modern form, with m₀ = M + M₁ at the start and m₁ = M at the end, Δv = c ln(m₀/m₁), c the exhaust speed. It follows from the conservation of momentum: a parcel dm leaving at the velocity u relative to the body gives m dv = u dm, and dv = −c dm/m summed from m₀ to m₁ is c ln(m₀/m₁) (docs/notes/tier_notes/tier4.md, "A body that sheds mass"). Tsiolkovsky took V₁ = 5 700 m/s for hydrogen burned with oxygen, the heat of the reaction turned wholly into the jet's motion. His formula then gives, for M₁/M = 1, 2, 5 and 10: 3 951, 6 262, 10 213 and 13 668 m/s. The speed grows only as the logarithm of the mass ratio: doubling the propellant from 5 to 10 times the rocket adds a third to the speed.

### In the scene

A plane with no field, stepped every 0.0005 s. Four rockets, each of 1 kg without propellant, carry 1, 2, 5 and 10 kg of it and burn it all in 2 s, a flow of M₁/2 per second, the exhaust leaving at 5 700 m/s along −x. Each step the rocket throws out a parcel ṁ h and carries the thrust (dm/h) c along +x for that step; after it, the rocket is lighter by dm (A4.13). The step's speed gain is (dm/m) c, the left sum of c dm/m, and the right sum, with the mass after each parcel, bounds the continuous rocket from above: the run carries both. The scene stops at 2 s.

### Look

At t = 1 s, half the propellant is gone. The rocket with M₁/M = 1 weighs 1.5 kg and moves at 1 639.67 m/s; 5 700 ln(2/1.5) = 1 639.78 m/s lies inside the run's bracket [1 639.67, 1 639.91] m/s. The rocket with M₁/M = 10 weighs 6 kg and moves at 3 454.43 m/s: half its propellant has given it a quarter of its final speed, since its heaviest stretch comes first.

At t = 2 s, every rocket is empty and coasts. M₁/M = 1 ends at 3 950.58 m/s, the bracket [3 950.58, 3 951.30] m/s holding 5 700 ln 2 = 3 950.94 m/s. M₁/M = 2: 6 261.14 m/s, bracket [6 261.14, 6 263.04], formula 6 262.09. M₁/M = 5: 10 210.06 m/s, bracket [10 210.06, 10 216.00], formula 10 213.03. M₁/M = 10: 13 661.53 m/s, bracket [13 661.53, 13 674.48], formula 13 668.00.

### What it shows

The run is a rocket of 4 000 parcels: each keeps the momentum of rocket and parcel exactly, and the rocket ends below the continuous one by the left sum's shortfall. The bracket's width is c dm (1/m₁ − 1/m₀) for equal parcels, 0.71 m/s for M₁/M = 1 and 12.95 m/s for M₁/M = 10; it halves with the step, and the continuous rocket is its limit. The formula's figures lie inside every bracket. The engine's own logarithm (Tier 9's log, a range) gives the formula's values to 13 digits; the bracket proves them from sums of parcels alone.

Tsiolkovsky's 5 700 m/s is the ideal of his time. The Saturn V's J-2 engine, the best hydrogen-oxygen engine of the Apollo flights, gave 4 204 N s/kg, an effective exhaust speed of 4 204 m/s (docs/project/plans/mission.md, DM.18): 74% of his ideal, so each of his speeds falls by the same 26%.

### Try

Halve the step to 0.00025 s: every bracket halves, and the stepped speeds rise toward the formula's by half their gap. Or give the M₁/M = 10 rocket a dry mass it drops after burnout: nothing changes in its speed, since a stage dropped at one velocity keeps that velocity (A4.14).

### Build it yourself

```python
FLOW = KILOGRAM / SECOND
REST = Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND)
ALONG_X = Vector2(decimal("1", DIMENSIONLESS), 0.0 * DIMENSIONLESS)
scene.set_axes(2)
scene.set_step_size(decimal("0.0005", SECOND))
for row, propellant in enumerate(("1", "2", "5", "10")):
    rocket = scene.add_rocket(
        f"M1/M = {propellant}",
        x=Vector2(0.0 * METRE, decimal(str(-2 * row), METRE)),
        v=REST,
        payload=decimal("1", KILOGRAM),
        direction=ALONG_X,
    )
    flow = decimal(propellant, KILOGRAM) / decimal("2", SECOND)
    scene.add_stage(
        rocket.id,
        dry_mass=0.0 * KILOGRAM,
        propellant=decimal(propellant, KILOGRAM),
        flow=flow,
        exhaust_speed=decimal("5700", METRE_PER_SECOND),
    )
scene.stop_at_time(decimal("2", SECOND))
```

### Sources

K. E. Tsiolkovsky, "Issledovanie mirovykh prostranstv reaktivnymi priborami" (Exploration of world spaces by reactive devices), Nauchnoe Obozrenie, 1903, no. 5, pp. 45 to 75. The formula and V₁ = 5 700 m/s are his; the four speeds above are computed from them, and the digits of his printed table are still to be read against the 1903 scan (TO_READ). A theoretical figure carries no measured σ. The J-2's 4 204 N s/kg: Saturn V flight evaluation report AS-506, via docs/project/plans/mission.md, DM.18.
