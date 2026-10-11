### The question

Boltzmann's H-theorem (1872) says a gas left to itself spreads and its entropy rises. Loschmidt (1876) answered that the laws of motion run backwards as well as forwards: reverse every velocity of a gas that has spread, and it gathers again. Each disc's path is a straight flight and an elastic meeting at a time, and each is its own reverse. Can the gas be turned round, and how far back does it come?

### The calculator's answer

In exact arithmetic it comes back exactly. A straight flight x(t) = x₀ + (t − t₀)v run with −v retraces itself. An elastic meeting of equal discs exchanges the velocities' parts along the line of centres n, v₁' = v₁ − ((v₁ − v₂)·n) n; reverse both outgoing velocities and the same formula, at the same contact, gives back −v₁ and −v₂ (A12.3). So a gas turned at time τ is at its start at 2τ, every disc on its own place.

The engine's arithmetic is binary64, and every rounding is a small error that a meeting magnifies. An error δ in a disc's place shifts the point where it strikes its next partner across the partner's face. The line of centres turns by about δ/σ (σ = 0.34 nm, the sum of two radii). The relative velocity is reflected in that line, so it turns by twice as much, 2δ/σ, and over a free flight of length ℓ the pair's relative place moves by about 2ℓ δ/σ. With ℓ at its mean λ = 1/(2√2 n σ) = 4.72 nm, a meeting multiplies the error by about 2λ/σ = 27.8. Krylov (1950) made this estimate for a gas; Sinai's billiards (1970) gave it its proof for a point among fixed discs, where a beam reflected from a disc of radius R spreads by 1 + 2ℓ/(R cos φ). In a gas the error, once in two discs, goes on with whichever of the two meets first, at twice a single disc's rate of meeting, so the leading error grows by about (2λ/σ)² = 770 for each collision per disc. A rounding of 10⁻¹⁴ diameters reaches a diameter after about 32.4/6.6 ≈ 4.9 collisions per disc: the horizon of the reversal.

### In the scene

Six copies of one gas: 100 argon-like discs of 6.6335 × 10⁻²⁶ kg and 0.34 nm at 273.15 K in a square 21.3 nm a side (packing 0.020), drawn from seed 1, run in Tier 0's ranges. Each is turned round at its own moment, 10, 20, 30, 40, 60 and 80 ps, and read when it should be back, at twice that. A disc stays proven while its range decides every event; at its first undecided event it runs on in binary64, counted as lost with its reason (A12.5).

### Look

Read by `tools/run_preset.py REVERSED_GAS`:

| Turned at | Meetings per disc | Proven at the turn | Miss at the return, rms | Largest | Proven back at their start |
|---|---|---|---|---|---|
| 10 ps | 0.58 | 100 % | 8.2 × 10⁻¹³ σ | 5.7 × 10⁻¹² σ | 93 |
| 20 ps | 1.06 | 100 % | 1.9 × 10⁻¹¹ σ | 1.0 × 10⁻¹⁰ σ | 58 |
| 30 ps | 1.70 | 77 % | 1.6 × 10⁻⁹ σ | 1.2 × 10⁻⁸ σ | 23 |
| 40 ps | 2.34 | 54 % | 3.9 × 10⁻⁷ σ | 2.9 × 10⁻⁶ σ | 21 |
| 60 ps | 3.58 | 21 % | 2.1 × 10⁻³ σ | 1.4 × 10⁻² σ | 10 |
| 80 ps | 4.82 | 5 % | 2.78 σ | 11.9 σ | 1 |

At t = 160 ps, the gas turned at 80 ps is read back at its start: after 4.82 meetings per disc, its rms miss is 2.78 σ, its largest 11.9 σ, and one disc is still proven back at its start.

Every disc still proven at the return holds its start inside its range: the engine proves that disc came back. Half the places are lost by about 2.4 meetings per disc on the way out. A disc's proof ends after 0 to 5 meetings of the round trip, 2 or 3 in the median. The discs no longer proven run on in binary64, and they miss by as much as the same gas run wholly in binary64: 1.86 × 10⁻¹¹ σ against 1.84 × 10⁻¹¹ σ for the turn at 20 ps.

The miss grows by a factor e^(6.99 ± 0.32) = 1081 (784 to 1490) for each collision per disc, the slope of ln(rms) against the meetings in the binary64 reversals of the book's figure (12 turns, the 8 short of a hundredth of a diameter fitted). The estimate (2λ/σ)² = 770, ln 6.65, lies 1.05 standard errors below it. The estimate leaves out factors of order one (the relative speed √2 times the mean, the angle of impact, the spread of free paths). The miss reaches a diameter at 32.38/6.99 = 4.6 meetings per disc, and the gas turned at 80 ps, 4.82 meetings per disc, misses by 2.78 diameters.

### What it shows

Loschmidt is right about the laws: in exact arithmetic the gas returns, and every disc the ranges still hold proves it. Boltzmann is right about the gas. He replied (1877) that a start which gathers the gas is one of very few among all starts, and wrote in 1895 that "if the initial state is not specially arranged for a certain purpose, but haphazard governs freely, the probability that H decreases is always greater than that it increases" (quoted in Uffink's translation). The reversed state is specially arranged to sixteen digits, and each meeting spends about three of them (ln 1081 / ln 10 = 3.0). Past five meetings per disc no arithmetic of sixteen digits can turn the gas round, and no hand can set the velocities of a real gas to that precision. The arrow of the gas is the arrow of its start, guarded by this multiplication.

### Try

Turn a gas at 100 ps, 6.2 meetings per disc: the book's binary64 run of the same gas misses by 14.2 diameters rms, the spread of a gas that has forgotten its start. Pack the gas four times denser (side 10.65 nm): λ falls fourfold and 2λ/σ to about 7, so the estimate gives a factor near 50 for each collision per disc, and a horizon near eight meetings per disc.

### Build it yourself

```python
scene.set_axes(2)
scene.set_step_size(decimal("2e-12", SECOND))
side = decimal("21.3e-9", METRE)
for k, turn in enumerate(("10", "20", "30", "40", "60", "80")):
    name = f"Turned at {turn} ps"
    corner = Vector(decimal(f"{25 * (k % 3)}e-9", METRE), decimal(f"{25 * (k // 3)}e-9", METRE))
    scene.add_gas(name, 100, Vector(side, side), decimal("273.15", KELVIN),
                  decimal("6.6335e-26", KILOGRAM), decimal("0.34e-9", METRE), seed=1,
                  low=corner, arithmetic="ranges")
    scene.reverse_gas(name, at=decimal(f"{turn}e-12", SECOND))
scene.stop_at_time(decimal("160e-12", SECOND))
```

### Sources

J. Loschmidt, *Sitzungsberichte der Akademie der Wissenschaften Wien* 73 (1876), the reversal on p. 139; Boltzmann's reply of 1877 in the same *Sitzungsberichte*; L. Boltzmann, *Nature* 51 (1895). All three read in the translations of J. Uffink, 'Boltzmann's Work in Statistical Physics', *Stanford Encyclopedia of Philosophy* (revision of 10 October 2024), §3.3 and §5.3, as recorded in docs/book/dossiers/22.md; the originals are untraced. The estimate of the growth after N. S. Krylov, *Works on the Foundations of Statistical Physics* (written 1950; Princeton, 1979), and Ya. G. Sinai, 'Dynamical systems with elastic reflections', *Russian Mathematical Surveys* 25, 137 (1970), both cited from the literature and unread here. The run's numbers: `tools/run_preset.py REVERSED_GAS`; the binary64 slope: `tools/book_figures/ch22.py`, `growth()`. MIT 8.333 Statistical Mechanics I (Kardar), Lec. 7; Stanford Statistical Mechanics (Susskind), Lec. 7.
