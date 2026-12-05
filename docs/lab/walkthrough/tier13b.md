# Tier 13b in the sandbox: bodies near the speed of light

Up to Tier 12 every body moved on one clock, and a force could push a body to any speed. Tier
13b gives each body its own clock and keeps every body below c. This walkthrough takes Newton's
electron past c, then Einstein's below it, then Bertozzi's measured electrons, two kinds of
muons and their clocks, two collisions that weigh their heat, a year at one g, a GPS clock, and
Mr Tompkins's town, and ends with the clock Tier 13b cannot get right.

## Terms

The walkthroughs' fixed terms are defined in `docs/lab/walkthrough/tier0.md`. Tier 13b
adds these. *A relativistic scene* is one whose mechanics is Einstein's, chosen before a run.
*γ* is 1/√(1 − v²/c²) and *β* is v/c. *A body's own clock*, its proper time τ, advances by
dt/γ. *The proper velocity* u = γ v is the distance a body covers per second of its own clock.
*The rest mass* is the mass a body has in the frame where it is at rest; heat adds to it.
*Newton's model error* is the share by which Newton's speed exceeds relativity's for the same
momentum, γ − 1.

## Where relativity is shown

The numbers below are the sandbox's readings, printed by
`python tools/run_preset.py KEY` from `readings.relativity`, `readings.newtonian_domain` and
`readings.evidence`. Each body's line gives β, γ, its own clock, how far it lags the scene's
clock, its rest mass, and a population's surviving share. The Evidence rows set each theory's
prediction beside a measurement with its verdict.

## The path

1. Newton's electron passes c: [Galileo's universe](preset:GALILEOS_UNIVERSE)
2. Einstein's stays below: [An electron through a megavolt stays below c](preset:ELECTRON_THROUGH_A_MEGAVOLT)
3. Measured electrons: [Bertozzi's electrons never pass c](preset:ELECTRONS_AT_THE_ULTIMATE_SPEED)
4. A moving clock: [Muons at γ = 29.33 live 29 times longer](preset:MUONS_AT_GAMMA_29)
5. One fall, two frames: [Muons from Mount Washington reach the sea](preset:MOUNT_WASHINGTON_MUONS)
6. Heat weighs: [Two balls that stick weigh 2.5 kg](preset:HEAVIER_WHEN_STUCK) and [A fast ball sticks to one at rest](preset:FAST_BALL_STICKS_TO_ONE_AT_REST)
7. A steady push: [A year at one g](preset:ONE_G_FOR_A_YEAR)
8. A slower light: [Mr Tompkins's town](preset:MR_TOMPKINS_TOWN)
9. The limit: [A GPS clock loses 7.2 μs a day to its speed](preset:GPS_CLOCK)

## 1. Newton's electron passes c

Load Galileo's universe and run it. A force of e × 1 MV/m = 1.602177 × 10⁻¹³ N pushes an
electron of 9.10938 × 10⁻³¹ kg: a = F/m = 1.75882 × 10¹⁷ m/s². After 8 steps of 10 ps its
velocity is a × 80 ps = 1.40706 × 10⁷ m/s, β = 0.0469, and Newton's model error γ − 1 =
β²/2 + … = 1.10 × 10⁻³ has passed the tolerance of 10⁻³:

    Electron left Newton's domain at t = 8e-11 ± 6.5e-27 s, v = (1.40706e7 ± 0.013, 0) m/s

The velocity watch at c fires at 1.71 ns, validated against c/a = 1.70451 ns, and the electron
leaves the field at 5.94481 × 10⁸ m/s, 1.98 c. The Evidence rows:

    evidence: Galileo's ether: 4 D (γ^2 - γ): 0.4 ± 1.9e-8 beside fringe shift on turning through a right angle 0.02 ± 1.7e-18 -> excluded
    evidence: Lorentz's transformation: no shift: 0 beside fringe shift on turning through a right angle 0.02 ± 1.7e-18 -> allowed

By hand: 4 D (γ² − γ) ≈ 2 D β² = 2 × 2 × 10⁷ × 10⁻⁸ = 0.4.

## 2. Einstein's electron stays below c

Load An electron through a megavolt and run it. The same force now changes the momentum,
p = F t, and the speed is p/(γ m). The watch at 1 m fires at the step ending 4.75 ns, its
window holding the calculator's 4.74318 ns:

    Electron: beta 0.941234 ± 4.8e-9, gamma 2.96072 ± 4.8e-9, own clock 2.98077e-9 ± 1.2e-16 s, behind the scene's by 1.76923e-9 ± 1.2e-16 s

By hand at 1 m: γ = 1 + 1 MeV/0.51099895 MeV = 2.95695, β = 0.941079. The step ends 1.9 mm
past the plate, where γ is 2.96072.

## 3. Bertozzi's electrons

Load Bertozzi's electrons and run it to 33 ns. Five watches at 8.4 m fire, all validated. The
15 MeV electron arrives first, at 28.035 ns, the 0.5 MeV one last, at 32.473 ns. The readings
at 33 ns run from `beta 0.862862` (0.5 MeV) to `beta 0.999457 ± 0.00012` (15 MeV). The
Evidence rows set (v/c)² beside Bertozzi's readings: Einstein's 0.744531 beside 0.752 at
0.5 MeV, Newton's 1.95695 beside it. Each verdict reads `undecided`: Bertozzi's error bars are
still to be read from his figure.

## 4. A moving clock

Load Muons at γ = 29.33 and run it. A watch on the muon's own clock at its mean life, τ₀ =
2.1969803 μs, stops the scene at 64.5 μs:

    event Muon's clock reads 2.19698e-06 s: validated True
    evidence: Einstein: γ τ0: 6.44374e-5 ± 5.5e-12 s beside positive muon's mean life in the ring 6.4419e-5 ± 6.8e-21 s -> agrees

By hand: γ τ₀ = 29.33 × 2.1969803 μs = 64.4374 μs; (64.4374 − 64.419)/0.058 = 0.32σ. The
surviving share at 64.5 μs reads 0.367522, e^(−2.19911/2.19698).

## 5. One fall, two frames

Load Muons from Mount Washington and run it. The muon falls 1907 m at 0.9952 c and reaches the
sea at the step ending 6.40 μs, validated against 6.39176 μs. Its clock reads 0.626316 μs and
the surviving share 0.751954. By hand at the calculator's moment: τ = 6.39176/10.2185 =
0.62551 μs, and 563 an hour × e^(−0.62551/2.19698) = 423.5 an hour reach the sea, against
30.7 an hour on one clock. The Evidence rows: γ = 10.2185 beside Frisch and Smith's
8.8 ± 0.8, `agrees`; Newton's factor of 1, `disagrees`.

## 6. Heat weighs

Load Two balls that stick and run it. They meet at 5.0 ns and stop together:

    Left: beta 4.33158e-16 ± 4.3e-16, gamma 1 ± 7.5e-31, ... rest mass 1.25 ± 4.8e-15 kg
    system rest mass 2.5 ± 9.5e-15 kg
    system mechanical: 2.24689e+17 ± 8.6e2 J (start 2.24689e+17 ± 2.7e2 J, kept True)

By hand: 2 × 1.25 × c² = 2.24689 × 10¹⁷ J, the energy rest energy included; √(2.5² − 0²) =
2.5 kg. Load A fast ball sticks to one at rest: both move at 9.99308 × 10⁷ m/s, c/3, each of
rest mass 1.06066 kg, and the system's momentum reads 2.24844 × 10⁸ kg m/s before and after,
0.75 kg c.

## 7. A year at one g

Load A year at one g. The ship is a body without a mass whose given acceleration, 9.82022 m/s²,
is what its accelerometer reads. The watch on its clock at half a year fires at 0.52252 years
of the Earth's, validated. At one year:

    Ship: beta 0.718733 ± 9e-14, gamma 1.43826 ± 4.6e-14, own clock 2.76285e7 ± 1.7e-6 s, behind the scene's by 3.92908e6 ± 1.7e-6 s

By hand: τ = (c/g) asinh(g t/c) = 0.96737 years × asinh(1.03372) = 0.875495 years.

## 8. A slower light

Load Mr Tompkins's town, whose speed of light is 10 m/s. At 10 s the cyclist's watch reads
8.66025 s, the walker's 10 s, and the rider at 1 m/s² by her accelerometer moves at 7.07107 m/s
with her watch at 8.81374 s. By hand: 10 s × √(1 − 0.25) = 8.66025 s; 10 × asinh(1) = 8.81374 s.

## 9. The limit

Load A GPS clock and run it for a day. The satellite clock at 3873.83 m/s reads

    Satellite clock: beta 1.29217e-5 ± 1.6e-13, gamma 1 ± 1.5e-16, own clock 86400 ± 3.1e-9 s, behind the scene's by 7.2104e-6 ± 3.1e-9 s

a range that holds the calculator's v²/(2c²) × 1 day = 7.2131 μs. The satellites' clocks gain
38.6 μs a day on the ground's (Ashby, 2003): the clock's height in the Earth's potential gives
45.7 μs a day, which Tier 13b's clocks, set by speed alone, do not hold.
`tests/test_tier13b_gps_clock.py` records it as an expected failure: the trigger to clocks in
gravity, Tier 15a of `docs/project/plans/archive/beyond_tier_13.md`.
