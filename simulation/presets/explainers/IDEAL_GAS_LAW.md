**The question.** The ideal gas law says P V = N k T: the pressure of a gas depends on its count, its volume and its temperature, and on nothing about its molecules. Hard discs take room, so a gas of them cannot obey it exactly. How far from it is a gas of argon-like discs, and does the gap close as the gas thins?

**The calculator's answer.** Write the departure as the compressibility factor Z = P V / (N k T); the ideal gas has Z = 1. A disc's centre cannot come within one diameter σ of another's, so each pair excludes an area π σ² from the other's centre, half of it counted per disc. The first correction follows (MIT 8.333, lecture 9): Z = 1 + 2η + O(η²), with η = N π r² / V the share of the area the discs cover. Henderson's closed form, Z = (1 + η²/8)/(1 − η)², adds the terms beyond as an estimate (A12.19). Here V is the box the centres reach, a radius in from each wall (A12.33):

| Gas | Box | Centres' box | η | 1 + 2η | Henderson's Z |
|---|---|---|---|---|---|
| Dense | 13.5 nm | 13.16 nm | 0.0524 | 1.1048 | 1.1140 |
| Middling | 21.3 nm | 20.96 nm | 0.0207 | 1.0414 | 1.0427 |
| Dilute | 42.6 nm | 42.26 nm | 0.0051 | 1.0102 | 1.0102 |

**In the scene.** A plane holding three gases side by side, each of 100 discs of 6.6335 × 10⁻²⁶ kg and 0.34 nm, drawn from seed 3 with a Maxwellian spread scaled to 273.15 K exactly (A12.23). Their walls are specular, so each gas keeps its energy and its temperature is proven. The pressure is the momentum the four walls receive per second per metre of wall the centres reach, averaged from 0.2 ns on (A12.2).

**Look.**

*t = 1 ns.* The dense gas has had 170 meetings per disc, the dilute one 16. Z reads 1.109 ± 0.017 for the dense gas, 1.040 ± 0.023 for the middling and 1.011 ± 0.042 for the dilute: each agrees with Henderson's, and the dense gas already disagrees with the ideal 1, at 6σ.

*t = 3 ns.* The end. Dense: P = 2.4152 × 10⁻³ ± 0.012 × 10⁻³ N/m, Z = 1.1091 ± 0.0056, beside Henderson's 1.1140, **agrees**, and the ideal 1, **disagrees** (19σ). Middling: Z = 1.0410 ± 0.0085, Henderson **agrees**, the ideal 1 **in tension** (4.8σ). Dilute: Z = 1.0120 ± 0.0184, both **agree**. The virial theorem reads the same pressure from the meetings alone, P V = N k T + Σ σ |J| / (2τ) (A12.2): 1.1091, 1.0412 and 1.0101. Each energy has drifted by less than 2 × 10⁻¹⁵ of itself.

**What it shows.** The pressure is a hail of kicks, and its mean over a few nanoseconds is a law: N k T / V times a factor set by the room the discs take. The factor falls toward 1 as η falls, so the ideal gas law is the limit of a dilute gas, here at a twentieth of a percent of the area. The dilute gas cannot tell Henderson's Z from 1 within its error; the dense one tells them apart by 19 errors.

**Try.** Give the middling gas 25 discs: the pressure falls about fourfold, Z moves toward 1, and the error grows. Run longer: the error shrinks as one over the root of the run's length, so the middling gas's 4.8σ from the ideal 1 grows with the run. Raise the temperature to 546.3 K: the pressure doubles and Z stays put, for hard discs have no energy of their own to set against k T.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("20e-12", SECOND))
for name, side, corner in (
    ("Dense", "13.5e-9", "0"), ("Middling", "21.3e-9", "20e-9"), ("Dilute", "42.6e-9", "50e-9"),
):
    size = Vector(decimal(side, METRE), decimal(side, METRE))
    scene.add_gas(
        name, 100, size, decimal("273.15", KELVIN), decimal("6.6335e-26", KILOGRAM),
        decimal("0.34e-9", METRE), seed=3, low=Vector(decimal(corner, METRE), 0.0 * METRE),
        settle=decimal("0.2e-9", SECOND),
    )
scene.stop_at_time(decimal("3e-9", SECOND))
```

**Sources.** D. Henderson, "A simple equation of state for hard discs", *Mol. Phys.* 30, 971 (1975); B. J. Alder and T. E. Wainwright, *J. Chem. Phys.* 31, 459 (1959); R. Clausius, "Über die Art der Bewegung, welche wir Wärme nennen", *Ann. Phys.* 100, 353 (1857), the virial in his later paper of 1870; M. Kardar, MIT 8.333, lectures 7 to 9.
