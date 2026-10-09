**The question.** A hot solid touches a cold one, and heat flows from hot to cold until their temperatures are equal. Nothing in the laws of motion points from hot to cold: every exchange of energy can run either way. Why does the heat go one way?

**The calculator's answer.** Einstein's model of a solid is N oscillators, each holding a whole number of quanta of energy ε. The number of ways to share q quanta among N oscillators is the number of ways to set q dots and N − 1 bars in a row:

    Ω(N, q) = C(q + N − 1, q).

Two solids of N_A = 300 and N_B = 200 oscillators share q = 100 quanta. If every arrangement of the pair is equally likely (A12.77), the share of the time the first solid holds q_A quanta is Ω_A(q_A) Ω_B(100 − q_A) divided by the total, C(599, 100) = 9.26 × 10¹¹⁵ arrangements, ln W = 267.02. The exact table peaks at **q_A = 60**, where ln(Ω_A Ω_B) = 264.42, and its mean is 60 to the rounding of the division. The start, all 100 quanta in the first solid, has ln W = 221.57: its share is 1.8 × 10⁻²⁰, and the peak has e^(264.42 − 221.57) = 4 × 10¹⁸ times as many arrangements.

Temperature follows from the count: 1/T = dS/dU with S = k ln Ω. Adding one quantum multiplies Ω by (q + N)/(q + 1), so kT/ε = 1/ln((q + N)/(q + 1)). At the start the first solid reads kT/ε = 0.727 and the empty one 0.189. At the peak both read 0.56 to 0.57: the most probable share is the one at which the temperatures are equal.

**In the scene.** One pair of solids, seed 1. Each tick offers 50 hops: an oscillator chosen at random gives a quantum, if it has one, to an oscillator chosen at random. A hop and its reverse are offered with the same chance, so the run visits every arrangement equally often. The scene stops after 2000 ticks.

**Look.**

*t = 10.* q_A = 79 and ln W = 257.68: heat has flowed from the first solid to the second. The temperatures read 0.643 and 0.433.

*t = 50.* q_A = 63, ln W = 264.28, within 0.14 of the peak's 264.42. The temperatures read 0.576 and 0.546.

*t = 2000.* q_A = 66. Over the second half of the run q_A averages **60.96 ± 1.0**, 0.96 standard errors from the exact 60. ln W has stayed within a few units of its peak since tick 50.

**What it shows.** Heat flows from hot to cold because there are more ways for the energy to be shared than to be held. No rule pushes quanta toward the second solid; the hops are as likely one way as the other. The macrostate wanders, and it spends almost all its time where the arrangements are. The second law is that tendency: entropy, the logarithm of the count, rises to its largest value and stays near it. For a solid of 10²³ oscillators the peak is so narrow that the wandering is never seen.

**Try.** Start with the quanta in the second solid: q_A rises to 60 instead. Make the solids 30 and 20 oscillators with 10 quanta: the peak is at q_A = 6, broader, and the run wanders farther from it.

**Build it yourself.**

```python
scene.set_step_size(decimal("1", SECOND))
scene.add_einstein_solids("Solids A and B", 300, 200, 100, 0, seed=1, hops=50)
scene.stop_at_time(decimal("2000", SECOND))
```

**Sources.** A. Einstein, *Annalen der Physik* 22, 180 (1907). D. V. Schroeder, *An Introduction to Thermal Physics* (2000), sections 2.2 to 2.3 and 3.1. Stanford Statistical Mechanics (Susskind), Lec. 1 to 3; MIT 8.333 Statistical Mechanics I (Kardar), Lec. 13.
