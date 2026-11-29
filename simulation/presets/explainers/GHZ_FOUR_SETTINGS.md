# Three spins in the GHZ state, four settings run by run

Three spin-one-half atoms share the state (|000⟩ + |111⟩)/√2. Each triple is measured along x or y on each of its
three spins, in one of four settings: XXX, XYY, YXY or YYX. The product of a triple's three outcomes is the value of
its setting's observable in that run. Quantum mechanics gives +1 for XXX and −1 for the other three; their product,
−1, is the value that no local assignment of ±1 to the six values can reproduce (the next preset shows why).

Press run. The scene draws 4000 triples (seed 1989), each at one of the four settings, a quarter each.

The counts of the run:

- XXX: 974 triples, a fraction 0.2435 ± 0.0068.
- XYY: 1023 triples, a fraction 0.2557 ± 0.0069.
- YXY: 1007 triples, a fraction 0.2517 ± 0.0069.
- YYX: 996 triples, a fraction 0.2490 ± 0.0068.

Each fraction's uncertainty is √(p (1 − p) / N) with N = 4000: a model error of order 1/√N, here 0.0068 (about 0.43/√N).
The count of each setting is a binomial draw, so the fractions are the only part of the run that sampling spreads.

The running averages of the products:

- XXX: +1.000 ± 0.000, from the first triple on.
- XYY, YXY and YYX: −1.000 ± 0.000 each, from the first triple on.
- Mermin's sum M = XXX − XYY − YXY − YYX: 4.000 ± 0.000 (quantum value 4).

The ideal GHZ state gives the same product in every run, so each average is exact at once and its sigma is zero: the
approach to the value is immediate, and the sampling is in the counts alone. A real apparatus with imperfect
states would spread the products, and the spread would fall as 1/√n for n triples in a setting.

These are the ideal state's values, with ideal projective measurement; no apparatus error is carried here. The
published experiment is the subject of a record still to read (Pan et al., 2000; the ideal values are a prediction, and no measurement is read here). The sources of the argument, Greenberger, Horne, Shimony and Zeilinger (1990) and
Mermin (1990), are listed for reading in docs/project/sources/TO_READ.md.
