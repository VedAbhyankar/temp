### The question

GW150914 was the first gravitational wave ever observed. Two black holes, of 36 and 29 solar masses in the source
frame, spiralled together and merged 410 megaparsecs away. Its signal rose in pitch from 35 Hz to 150 Hz over
0.2 s (Abbott et al., PRL 116, 061102, 2016). Does the leading order of the quadrupole formula reproduce that rise,
and what chirp mass does the rise imply?

### The calculator's answer

The detector sees the masses stretched by 1 + z = 1.09: 39.24 and 31.61 solar masses. Their chirp mass is
𝓜 = (m₁m₂)^(3/5)/(m₁ + m₂)^(1/5) = 30.62 ± 1.84 solar masses (one standard uncertainty, from the masses' and the
redshift's intervals in Table I). The paper prints "M ≃ 30 M⊙".

The leading-order sweep, with G𝓜/c³ = T_⊙𝓜:

    ḟ = (96/5) π^(8/3) (T_⊙𝓜)^(5/3) f^(11/3)

At 35 Hz that is 79.7 Hz per second. Integrated, the time from frequency f to coalescence is

    τ(f) = (5/256) (T_⊙𝓜)^(−5/3) (π f)^(−8/3)

So τ(35 Hz) = 0.165 s, with one standard uncertainty of 0.016 s and a range of ± 0.049 s (three standard
uncertainties).

### In the scene

Two bodies of the detector masses circle each other at 17.5 Hz, which is half the gravitational-wave frequency:
the period is 57 ms, the separation about 920 km, and the relative speed 0.337 c. They run two orbits under Newton's
gravity. Newton's orbit keeps its radius, so the scene shows the binary at the sweep's start, at 35 Hz. The sweep
itself is the formula beside it, in the table below. The refusal point is not drawn in the scene.

### The sweep

The signal's frequency and its speed, from the sweep, at the times since 35 Hz:

| frequency | time since 35 Hz | time left to coalescence | v/c |
|---|---|---|---|
| 35 Hz | 0 s | 0.165 s | 0.337 |
| 50 Hz | 0.101 s | 0.064 s | 0.379 |
| 75 Hz | 0.143 s | 0.022 s | 0.434 |
| 100 Hz | 0.155 s | 0.010 s | 0.478 |
| 114.8 Hz | 0.158 s | 0.007 s | 0.500 |

The leading order refuses the sweep above v/c = 0.5, at 114.8 Hz (Tier 15d's assumption A15d.3). The refusal point
is where the first post-Newtonian correction becomes as large as the leading term, the reason for that bound.

### Look

The printed figure is "over 0.2 s" for the rise from 35 to 150 Hz. The leading order gives 0.158 s from 35 Hz to the
refusal point, and it gives no figure past it: at 150 Hz, v/c is 0.546. The row beside the printed 0.2 s is
undecided. The paper prints no uncertainty for it, and the two figures measure different intervals.

The leading-order τ(35 Hz) = 0.165 s lies 0.035 s below the printed 0.2 s: 2.1 of its standard uncertainties, inside
its 3σ range. That agreement is at leading order only, and the printed 0.2 s has no uncertainty of its own.

### Where the leading order stops

The expansion parameter is v = (π G M f / c³)^(1/3), with M the total mass. A sweep takes only the chirp mass, so
v is taken at equal masses, M = 4^(3/5) 𝓜 = 70.4 solar masses. For unequal masses the total is larger, so the
refusal point given here is too high.

From Blanchet's review (Living Reviews in Relativity 17, 2, 2014, eq. 484, read 2026-10-12), the time to
coalescence is the leading term times 1 + (743/252 + 11η/3) v² + ..., with η = 1/4 at equal masses. The
coefficient is 3.87, and its first correction equals the leading term at v = 1/√3.87 = 0.509: that is the origin of
the bound 0.5.

At 35 Hz, v² = 0.113, so the first post-Newtonian term is 0.44 of the leading term, and τ(35 Hz) is about 0.237 s.
The printed 0.2 s lies between the leading order, 0.165 s, and this estimate. The estimate uses the 1PN term alone:
the 1.5PN term and the higher ones, which are not small at v = 0.34, are not computed here.

### Try

The chirp mass scales the figures: τ goes as 𝓜^(−5/3), so a 1% change in the chirp mass changes τ by 1.7%. The
refusal point goes as 1/𝓜: the same bound is reached at a lower frequency for a heavier binary.

The source frame is the paper's: multiply the detector figures by 1/1.09. The source-frame chirp mass is 28.1 solar
masses.

### Build it yourself

    scene.set_axes(2)
    scene.set_step_size(decimal("0.0001", SECOND))
    scene.set_integrator("velocity verlet")
    scene.set_gravitation(True)
    scene.add_body("Primary", x=place_1, v=velocity_1, gm=SUN_GM * Quantity(39.24, DIMENSIONLESS))
    scene.add_body("Secondary", x=place_2, v=velocity_2, gm=SUN_GM * Quantity(31.61, DIMENSIONLESS))
    scene.stop_at_time(Quantity(2 * 2 / 35, SECOND))
