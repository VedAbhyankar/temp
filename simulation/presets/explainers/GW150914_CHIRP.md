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
uncertainties). That range holds the masses' and the redshift's uncertainty only. It holds nothing of the terms the
leading order leaves out, and at 35 Hz those terms are large (below).

### In the scene

Two bodies of the detector masses circle each other at 17.5 Hz, which is half the gravitational-wave frequency:
the period is 57 ms, the separation about 920 km, and the relative speed 0.337 c. They run two orbits under Newton's
gravity. Newton's orbit keeps its radius, so the scene shows the binary at the sweep's start, at 35 Hz. The sweep
itself is the formula beside it, in the table below. The refusal points are not drawn in the scene.

### Where the leading order stops

The expansion parameter is v = (π G M f / c³)^(1/3), with M the total mass. A sweep takes only the chirp mass, so
v is taken at equal masses, M = 4^(3/5) 𝓜 = 70.4 solar masses. For unequal masses the total is larger, so the
refusal points given here are too high.

Blanchet's review of post-Newtonian theory (arXiv:1310.1528v5, 2024, a revision of Living Reviews in Relativity 17,
2, 2014, read 2026-10-12) gives the frequency as a series in the time to coalescence. Inverted, the time to
coalescence is the leading term times

    1 + (743/252 + 11η/3) v² − (32π/5) v³ + ...

with η = 1/4 at equal masses, so the first coefficient is 3.865. The engine admits the leading order while the
first correction is at most 10 % of it, v/c ≤ 0.161 (assumption A15d.3). For GW150914's chirp mass that is below
3.8 Hz, far below the 35 Hz where the detectors first see the signal. The widest bound a caller may pass is
v/c = 0.509, where the first correction equals the leading term: 120.9 Hz here. The preset passes that bound, by
name, to show the leading order outside its controlled range.

At 35 Hz, v/c = 0.337. The first (1PN) correction is +0.44 of the leading term and the next (1.5PN, the tail)
is -0.77 of it. The partial sums are

| terms kept | τ(35 Hz) |
|---|---|
| leading order | 0.165 s |
| and the 1PN term | 0.237 s |
| and the 1.5PN term | 0.111 s |

The series has not settled by its third term: each correction is as large as the leading term. GW150914's signal
lies outside the leading order's controlled range, and outside the reach of its first two corrections.

### The sweep

The signal's frequency and its speed, from the leading-order sweep, at the times since 35 Hz:

| frequency | time since 35 Hz | time left to coalescence | v/c |
|---|---|---|---|
| 35 Hz | 0 s | 0.165 s | 0.337 |
| 50 Hz | 0.101 s | 0.064 s | 0.379 |
| 75 Hz | 0.143 s | 0.022 s | 0.434 |
| 100 Hz | 0.155 s | 0.010 s | 0.477 |
| 120.9 Hz | 0.159 s | 0.006 s | 0.509 |

Every row lies above the controlled bound of 3.8 Hz. At 150 Hz, v/c is 0.547, and the engine gives no figure.

### Look

The paper's figure is "over 0.2 s, the signal increases in frequency and amplitude in about 8 cycles from 35 to
150 Hz". It is a rounded figure with no interval, and it spans 35 to 150 Hz, where τ runs from 35 Hz to
coalescence. The paper's masses come from fits of full waveform models to the data; this formula plays no part in them. No σ
verdict can be drawn: the printed figure has no standard uncertainty, and the leading order's range omits its own
truncation, which is of the size of the figure itself. The row is undecided.

That the leading order's 0.165 s falls near 0.2 s is not agreement. The 1PN sum gives 0.237 s and the 1.5PN sum
0.111 s, so a figure near 0.2 s says nothing about which order is right. At 35 Hz the leading order sets a scale and makes no prediction.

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
