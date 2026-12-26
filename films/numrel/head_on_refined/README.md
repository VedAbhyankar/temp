# head_on_refined

Runs of `worlds/numrel/head_on_refined.py` (two holes of bare mass 1/2 from rest at z = +-5, Brill-Lindquist data, BSSN with moving punctures, seven nested boxes, finest spacing h0/64) by `tools/numrel_head_on.py`.

## Radiated energy (l = 2 and l = 4, m = 0), E/M, retarded time -15 to 85

| h0 | finest | r = 20 | r = 30 | r = 40 | r = 40, fixed-frequency |
|---|---|---|---|---|---|
| 2.8 | 0.0437 | 5.019e-04 | 4.752e-04 | 4.769e-04 | 4.632e-04 |
| 2.4 | 0.0375 | 4.971e-04 | 4.851e-04 | 4.871e-04 | 4.768e-04 |
| 2.0 | 0.0312 | 5.546e-04 | 5.427e-04 | 5.444e-04 | 5.319e-04 |

Published for the same data at d/M = 10.24 (this run: 10): 5.32e-04, uncertain by 1 to 4 percent (Sperhake et al. 2011, PRD 84 084038, arXiv:1105.5391, table I).

## Ringdown at r = 40

| h0 | M omega | M / tau | relative residual |
|---|---|---|---|
| 2.8 | 0.3742 | 0.0828 | 0.046 |
| 2.4 | 0.3818 | 0.0864 | 0.090 |
| 2.0 | 0.3728 | 0.0858 | 0.025 |

Schwarzschild l = 2, n = 0 (Leaver 1985): M omega = 0.3737, M / tau = 0.089; final mass M_f = M - E.

## Horizon

- h0 = 2.8: last apparent horizon at t = 120.4, M_irr = 0.9821
- h0 = 2.4: last apparent horizon at t = 130.2, M_irr = 0.9289
- h0 = 2.0: last apparent horizon at t = 134.0, M_irr = 0.9955

## Reading

The two finer runs agree in phase to about 0.5 M through the burst; the energies (4.77e-4, 4.87e-4, 5.44e-4 at r = 40)
are not yet in the convergent regime (the change from h0 = 2.4 to 2.0 exceeds the change from 2.8 to 2.4), so the
run's own error is of order 10 percent, a labelled estimate. The finest run is 2.3 percent above the published value.
