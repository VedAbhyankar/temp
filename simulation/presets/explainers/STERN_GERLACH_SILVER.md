# Stern and Gerlach's silver beam

A magnet with a strong gradient pushes each silver atom up or down by an amount set by its
magnetic moment. The classical picture says the moments point every way with equal weight, so
the beam should spread into a band on the plate. The atoms land in two spots.

Press run. The scene draws 4000 unpolarised atoms, one batch of 100 per millisecond, and measures
each along the magnet's axis z. Each atom returns +1 (up) or −1 (down), in units of ħ/2.

The run, seed 1922:

- up: 1987 atoms, down: 2013 atoms, 4000 in all.
- Each count has the binomial standard uncertainty √(n p (1 − p)) = 31.6, with p = 0.497.
- The up count is 1987 ± 32, 0.4σ from the half of 2000 that an even split gives.
- No atom is found between the two spots: 1987 + 2013 = 4000.

The seed is recorded with the run. The same seed gives the same two counts on every run.

What the figures do not show. A beam measured along z returns one of two values, so the scene
cannot count atoms in a band between the spots. The band a classical moment would fill is not
drawn here, and the two spots are the whole of the recorded outcome.
