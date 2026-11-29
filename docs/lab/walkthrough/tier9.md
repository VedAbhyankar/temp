# Tier 9 in the sandbox: springs, swings and a push that takes time

Tier 8 held a block on a joint, rigidly, and every body so far passed a push across itself within the step. Tier 9 hangs the block on a spring. This walkthrough takes the oscillator from a plain swing to damping, a drive and the self-feeding sway of two bridges; then the exact period of a wide swing; then chains of masses, which carry a push at the speed of sound, a slinky whose bottom waits, the same slinky on the Moon, and a steel bar beside a rigid one; then contacts that take time and a string; then two universes whose laws are bent; and it ends with what Tier 9 cannot do, a double pendulum built from joints. At each moment it sets the number the sandbox prints beside the number worked by hand.

Terms. The walkthroughs' fixed terms are defined in docs/lab/walkthrough/tier0.md and used here as there. Tier 9 adds these. A spring pulls its two ends together along the line between them with a tension k (ℓ − ℓ₀), ℓ its length and ℓ₀ its rest length. A dashpot resists the rate at which its ends part, with b times that rate. A normal mode is a shape in which every mass of a chain swings at one frequency. The crossing time τ = L/c is how long sound takes to cross a body of length L. The Courant number r = c Δt/Δx compares the distance a wave covers in a step with the grid's spacing.

Where it is shown. The Readings drawer's Springs page lists every spring's stiffness, rest length, length, stretch, tension, stored energy and source ("chosen" or a dataset row), the heat the dashpots and meetings have made, the drives' work, each chain's lowest modes and each string's Courant number and energy. Its controls add a spring between two bodies, at a stiffness typed in N/m, and take the chosen spring away. The plane view and the solid view draw each spring as a coil, blue while it pulls and red while it pushes, a contact spring dashed, and each string through its nodes; the Show menu's "Springs and strings" switches them. The Universe panel lists Tier 9's two bends, A9.1 and A9.26.

The path.

1. A swing: [A block bounces on a spring](preset:SPRING_AND_MASS)
2. Damping: [Damped three ways](preset:DAMPED_THREE_WAYS)
3. A drive: [Driven at its own frequency](preset:RESONANCE)
4. A crowd: [The Millennium Bridge sways](preset:MILLENNIUM_BRIDGE_CROWD)
5. A wind: [Tacoma Narrows twists](preset:TACOMA_TWIST)
6. A wide swing: [Galileo's pendulums at 80 and 2 degrees](preset:GALILEO_AT_EIGHTY_DEGREES)
7. A chain: [A pulse along a chain](preset:CHAIN_WAVE_SPEED)
8. Its modes: [How many beads make a bar](preset:A_MILLION_BEADS)
9. A release: [The falling slinky](preset:FALLING_SLINKY)
10. On the Moon: [A slinky dropped on the Moon](preset:SLINKY_ON_THE_MOON)
11. The rigid limit: [A steel bar pushed at one end](preset:STEEL_ROD_PUSHED)
12. A contact that takes time: [A ball on a soft floor](preset:SOFT_FLOOR)
13. Contacts in a row: [A Newton's cradle on springs](preset:SPRINGY_NEWTONS_CRADLE)
14. A string: [A string plucked at a fifth](preset:PLUCKED_AT_A_FIFTH)
15. A universe bent: [Springs that push away](preset:NEGATIVE_STIFFNESS)
16. Another: [A rod to the Moon, its sound faster than light](preset:SOUND_FASTER_THAN_LIGHT)

## 1. A swing

Load SPRING_AND_MASS. A 1 kg block hangs from a 100 N/m spring of rest length 1 m, its anchor at (0, 1) m, in the Earth's pull. The block starts at y = −0.1982022 m, 0.1 m below its balance. By hand: the balance stretches the spring by m g/k = 9.82022/100 = 0.0982 m, so it lies at y = 1 − 1 − 0.0982 = −0.0982 m, and the swing is x = −0.1 cos 10t m about it, with the period 2π/10 = 0.62832 s.

Open the Springs page: the stretch reads 0.198202 m and the tension 19.8202 N at t = 0, the block's weight of 9.82 N and 10 N more for the 0.1 m below the balance. The coil is drawn blue: it pulls. Press Run. The Inspector shows the calculator's place beside the block's, the two agreeing at every step (A9.25); the run stops at 0.7 s, past one period. The velocity watch fires each time the block turns, half a period apart.

## 2. Damping

Load DAMPED_THREE_WAYS. Three copies of the block, with dashpots of 4, 20 and 50 kg/s. By hand: γ = b/(2m) = 2, 10 and 25 per second against ω₀ = 10 rad/s, so the first is under-damped, ω_d = √(100 − 4) = 9.798 rad/s inside the envelope e^(−2t); the second critical; the third over-damped, its slow root −25 + √(625 − 100) = −2.087 per second. Run. The Springs page's account line gives the heat; the Laws table reads energy "changes", and the ledger, the energy now plus the heat, agrees with the start (A9.18).

## 3. A drive

Load RESONANCE. Two blocks on 100 N/m, each driven by 1 N along its spring, at 10 and 8 rad/s. By hand: the resonant swing's envelope is F₀ t/(2mω₀) = 0.05 t m, 0.04 m at 0.8 s and 0.08 m at 1.6 s; the other beats within 2/36 = 0.0556 m, every π s. At 0.8 s the sandbox prints the resonant block at x = 0.0395748 ± 2.8 × 10⁻⁶ m against the calculator's 0.0395743 m. At 1.6 s the drives have done 0.483542 J and the blocks hold 0.483546 ± 0.00019 J.

## 4. and 5. A crowd and a wind

Load MILLENNIUM_BRIDGE_CROWD. Two decks of a lateral mode near the south span's, 0.77 Hz against the 0.80 Hz Dallard et al. measured, each with a dashpot below zero for its walkers, −300 N s/m each. By hand: the deck's own damping 48,381 kg/s (a ratio of 1%, chosen; the bridge's was measured at 0.6 to 0.8%) over 300 kg/s per walker gives a threshold of 161.3 walkers, with every walker at the antinode; Dallard's N_L = 8πfMζ/k, for walkers spread over a sinusoidal mode, gives twice that, 322.5. At 60 s the 120-walker deck sways within 4.76 mm = e^(−0.01238 × 60) × 10 mm, and the 200-walker deck within 20.1 mm = e^(0.01162 × 60) × 10 mm. The Laws table names the walkers as the energy's outside source. The Evidence panel sets 0.770001 Hz beside Dallard's measured 0.80 Hz: undecided, since the figure is printed without an uncertainty. No row sets the threshold beside a measured crowd; the 165 is untraced.

Load TACOMA_TWIST. A twisting mode at 0.2 Hz, three ways. The deck driven at 1 Hz by vortices stays within 1/24 of its static twist plus a transient: 4.760 mm at 0.5 s against the closed form's 4.758 mm. The wind-fed deck grows by e^(0.0187 t): 14.54 mm at 20 s, 21.14 mm at 40 s. The damped one falls to 3.64 mm by 40 s.

## 6. A wide swing

Load GALILEO_AT_EIGHTY_DEGREES. Two 1 kg bobs on stiff cords of 1 m, let go at 80° and at 2°. Open the Events tab and run. By hand, with g = 9.82022 m/s²: T₀ = 2π√(1/9.82022) = 2.00502 s, and the arithmetic-geometric mean gives T/T₀ = 1/M(1, cos 40°) = 1.13749 at 80°, a period of 2.28070 s, and 1.00008 at 2°, 2.00518 s. The Events tab lists each crossing of the vertical with its window: the wide bob at 0.57025, 1.71075 and 2.85125 s, each ± 0.00025 s, so its period is 2.2810 ± 0.0005 s; the narrow bob at 0.50125, 1.50375 and 2.50675 s, a period of 2.0055 ± 0.0005 s. The cord of 10⁵ N/m stretches 0.26 mm at the bottom of the wide swing, which can lengthen the period by at most 0.0003 s.

## 7. and 8. A chain and its modes

Load CHAIN_WAVE_SPEED. Chains of 10 and 25 masses over 5 m, k a = 25 N and μ = 1 kg/m, so the continuum's speed is √(25/1) = 5 m/s. The first mass of each is pushed. The arrival watches fire at 0.194 ± 0.002 s and 0.818 s for the coarse chain, a front at 5.34 m/s, and at 0.214 and 0.834 s for the fine one, 5.04 m/s.

Load A_MILLION_BEADS. A 1 m steel bar as 6 beads and as 24, its first bead struck at 1 m/s. Open the Springs page: its modes table lists each chain's lowest four modes. By hand, f₁ = (N c/(π L)) sin(π/(2N)): 2570.40 Hz for 6 and 2598.14 Hz for 24, against c/(2L) = 2600 Hz. The page prints the same, each ± 2 × 10⁻¹² Hz, and the energy in each mode stays as it was at the start, 0.0259172 ± 0.00029 J in the coarse chain's lowest, since a linear chain's modes trade no energy.

## 9. and 10. A slinky let go

Load FALLING_SLINKY. Twenty bodies of 12.5 g on springs of 20 N/m in series, 1 N/m end to end, hung in balance in the Earth's pull, with the top spring taken away at t = 0. By hand: t_c = √(M/(3k)) = √(0.25/3) = 0.2887 s. Run, watching the plane view: the coils above the front close up onto the falling top; those below stay where they hung. The watch on the bottom fires at 0.2885 ± 0.0005 s, and the free body beside it, the rigid bottom, has fallen 0.409 m.

Load SLINKY_ON_THE_MOON. Cross and Wheatland's plastic slinky, M = 48.7 g and T₀ = 1.77 s from the PENDULUMS dataset, k = 16 M/T₀² = 0.248715 N/m. The preset's build reads both figures from the dataset, so its explainer's code names their source. By hand: t_c = T₀/√48 = 0.255477 s, on any planet. The slinky hangs 0.166967 m on the Moon. The watch fires at 0.25525 ± 0.00025 s. The Evidence panel sets 0.255477 s beside the filmed 0.27 ± 0.01 s: 1.45 σ, agrees.

## 11. The rigid limit

Load STEEL_ROD_PUSHED. A 1 m, 1 kg bar of mild steel as 20 cells of 5 cm, a 50 g mass at each cell's centre, pushed at one end with 1000 N, beside a rigid bar pushed the same way. By hand: τ = 1 m / 5200 m/s = 192.31 µs, and the proven band (2/3) a τ² = (2/3) × 1000 × (192.31 × 10⁻⁶)² = 24.65 µm. The far mass, at 0.975 m, is reached by sound at 187.5 µs, and its watch fires at 188.5 ± 1.9 µs. At 0.6 ms the rigid bar has moved 180.0 µm, the pushed mass 197.2 µm and the far mass 164.2 µm; read at every step, no mass strays more than 17.68 µm from the rigid motion.

## 12. and 13. Contacts that take time

Load SOFT_FLOOR. A 1 kg ball dropped 0.5 m onto a floor of 1000 N/m. By hand: it arrives at √(2 g h) = 3.134 m/s, and with ω = √(k/m) = 31.62 rad/s the contact lasts (π + 2 atan(g/(ω v)))/ω = 0.1056 s, against π/ω = 0.0993 s without the pull. The contact spring is drawn dashed, red while it pushes.

Load SPRINGY_NEWTONS_CRADLE. A pair and two rows of three, the first ball of each at 1 m/s. The pair exchanges exactly. The rows of three part at (−0.130, 0.150, 0.980) m/s under Hooke's law and (−0.071, 0.076, 0.995) m/s under Hertz's: read them from the Inspector at the end.

## 14. A string

Load PLUCKED_AT_A_FIFTH. A 0.65 m string on 65 cells, plucked 3 mm at 0.13 m, stepped at r = 1. The Springs page's string line reads r = 1 and a rounding radius of 0, and the plane view draws the two halves of the pluck running apart, one node a step. Each harmonic's weight is sin(nπ/5)/n², zero for n = 5, 10, 15.

## 15. and 16. Universes bent

Load NEGATIVE_STIFFNESS. The Universe panel shows A9.1 bent to "either sign". The −100 N/m spring is drawn red: it pushes. By hand, 1 mm cosh 10t: 6.13229 mm at 0.25 s and 74.2099 mm at 0.5 s. The sandbox prints 1.00613 m and 1.07421 m for the block. Try to unbend A9.1 in the Universe panel: refused, naming the spring.

Load SOUND_FASTER_THAN_LIGHT. A9.26 is bent to "any speed". By hand: L/(10 c) = 0.128222 s, and light's L/c = 1.28222 s. The far end's watch fires at 0.1235 ± 0.0005 s, while the Light marker has crossed under a tenth of the way.

## Build one by hand

File > New scene, a plane. Add two bodies of 1 kg at (0, 0) and (1, 0) m. In the Springs page choose the first and the second, type 50 and press Add spring: the spring joins them at the rest length 1 m, the distance between them now. Give the second a velocity of 0.1 m/s along x and run: the two swing against each other at √(2k/m) = 10 rad/s, the reduced mass ½ kg on 50 N/m, while their centre drifts at 0.05 m/s. Type 0 and press Add spring again: refused, naming A9.1.

## What Tier 9 cannot do

tests/test_tier9_double_pendulum.py hangs two 1 kg bobs on Tier 8's distance joints in the slow normal mode at 2°. The joints keep their lengths by correcting the velocities and moving the bodies back, and each correction changes the energy: the test asks for the energy within 10⁻⁹ of its 0.023928 J above rest and fails, as expected. Writing the double pendulum's equations by hand needs both rods' tensions as unknowns. Tier 10 derives the equations of any such system from one function, L = T − U.

Next: Tier 10, analytical mechanics.
