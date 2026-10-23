### The question

GW150914's signal rose from 35 Hz to 150 Hz over 0.2 s (Abbott et al., PRL 116, 061102, 2016). The leading order of
the quadrupole formula is the first term of a series in x = (π T_⊙ M f)^(2/3). How far does each order of that series
hold for this binary, and does the detected band lie inside the range where the series is trusted?

### The calculator's answer

The binary's masses are the detector-frame 39.24 and 31.61 solar masses, a total of 70.85 and a symmetric mass ratio
η = 0.2471. Each order's first omitted term is compared with the terms it keeps, on the time to coalescence, by the
criterion of A15d.3: at most 10 %.

- The leading order, ḟ = (96/5) π^(8/3) (T_⊙𝓜)^(5/3) f^(11/3), holds to 3.8 Hz (x = 0.0259).
- The 1PN order, with the term −(743/336 + 11η/4) x, holds to 5.1 Hz, where its omitted 1.5PN tail, +4π x^(3/2),
  reaches 10 % of what it keeps.
- The 1.5PN order keeps the tail. Its omitted 2PN term is not in the code, so its 10 % limit is not known; it is
  refused from 6.4 Hz, where the tail's size in the time to coalescence reaches the 1PN term's and the series stops
  decreasing (docs/guides/data.md).

### In the scene

The scene is the binary at 35 Hz, as in the chirp preset. The track itself is the table below: the sweep at each order
is the leading value times the terms that order keeps, and the refusal is drawn where a track leaves its band.

### Where each order stops

At 35 Hz (x = 0.114) the 1PN term is −0.329 of the leading sweep and the tail is +0.482. At 150 Hz (x = 0.300) they are
−0.868 and +2.067. A leading-order fit that reads the 1PN sweep gives a chirp mass of 0.787 of the true value, and one
that reads the tail as well gives 1.089 at 35 Hz; at 150 Hz the readings are 0.297 and 1.604.

The post-Newtonian series cannot describe GW150914's detected band. Its terms do not fall there: at 150 Hz the tail is
twice the leading term. Every order the code holds is refused above 6.4 Hz, so the 35 to 150 Hz rise needs the full
theory: numerical relativity, which is Phase B of the plan.

### Light binaries

For GW170817 (source frame, total 2.74 solar masses, component masses 1.17 to 1.60 solar masses, from the abstract of
arXiv:1710.05832, read through its abstract only), the leading order holds to 98 Hz, the 1PN order to 131 Hz and the
1.5PN order is refused from 165 to 168 Hz, over the component masses in that range. The total's printed uncertainty,
+0.04 and −0.01 solar masses, moves these limits by −1.4 % to +0.4 % (96.7 to 98.5 Hz at leading order). The band
the detectors recorded is not printed in the abstract and is to read. The detector-frame correction for the
redshift is to read.

### Assumptions

A15d.4 is the 1PN track and its refusal. A15d.3 is the leading order and its criterion.
