# head_on_refined

Runs of `worlds/numrel/head_on_refined.py` (two holes of bare mass 1/2 from rest at z = +-5, Brill-Lindquist data, BSSN with moving punctures, seven nested boxes, finest spacing h0/64) by `tools/numrel_head_on.py`.

## Radiated energy (l = 2 and l = 4, m = 0), E/M, retarded time 20 to 85

The spurious pulse of the conformally flat data passes before u = 10 (about 5 percent of the total if counted); the window starts after it, as the published runs do.

| h0 | finest | r = 20 | r = 30 | r = 40 | r = 40, fixed-frequency |
|---|---|---|---|---|---|
| 2.8 | 0.0437 | 4.816e-04 | 4.446e-04 | 4.435e-04 | 4.370e-04 |
| 2.4 | 0.0375 | 4.842e-04 | 4.606e-04 | 4.611e-04 | 4.568e-04 |
| 2.0 | 0.0312 | 5.418e-04 | 5.183e-04 | 5.185e-04 | 5.115e-04 |
| 1.6 | 0.0250 | 5.475e-04 | 5.240e-04 | 5.243e-04 | 5.190e-04 |

Convergence at r = 40 from the three finest runs: apparent order 12.8 (differences -5.74e-05, -5.76e-06); Richardson with the scheme's order 4 from the two finest: E = 5.283e-04, correction +4.00e-06 (the error estimate, a labelled estimate).


Published for the same data at d/M = 10.24 (this run: 10): 5.32e-04, uncertain by 1 to 4 percent (Sperhake et al. 2011, PRD 84 084038, arXiv:1105.5391, table I).

## Ringdown at r = 40

| h0 | M omega | M / tau | relative residual |
|---|---|---|---|
| 2.8 | 0.3742 | 0.0828 | 0.046 |
| 2.4 | 0.3818 | 0.0864 | 0.090 |
| 2.0 | 0.3728 | 0.0858 | 0.025 |
| 1.6 | 0.3722 | 0.0864 | 0.020 |

Schwarzschild l = 2, n = 0 (Leaver 1985): M omega = 0.3737, M / tau = 0.089; final mass M_f = M - E.

## Horizon

- h0 = 2.8: last apparent horizon at t = 120.4, M_irr = 0.9821
- h0 = 2.4: last apparent horizon at t = 130.2, M_irr = 0.9289
- h0 = 2.0: last apparent horizon at t = 134.0, M_irr = 0.9955
- h0 = 1.6: last apparent horizon at t = 134.0, M_irr = 0.9975
