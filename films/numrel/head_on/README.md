# head_on

Run of `worlds/numrel/head_on.py` by `tools/numrel_run.py`.

- Grid [215, 7, 215], 323575 points, finest spacing 0.0625, outer 120.0, dt 0.01562; wall time 55.6 min.
- Starting-data residual of the Hamiltonian constraint: 0.00e+00.
- Hamiltonian constraint (rms outside r = 1 of each puncture): first 3.55e-06, last 1.62e-02.
- Radiated energy in the l = 2, m = 0 wave through R = 20, to retarded time 60: 4.57e-04 (finite-radius error of order M/R; the run's resolution error is larger, see below).
- Radiated energy in the l = 2, m = 0 wave through R = 30, to retarded time 60: 4.36e-04 (finite-radius error of order M/R; the run's resolution error is larger, see below).
- Radiated energy in the l = 2, m = 0 wave through R = 40, to retarded time 60: 4.26e-04 (finite-radius error of order M/R; the run's resolution error is larger, see below).
- The horizon column follows the inner marginal surface after the merger (it shrinks); the finder now keeps the outermost surface, from the next run on.
- The ringdown is not a clean damped sinusoid at this resolution (spacing 1/16 for holes of mass 1/2): a fit after the peak gives angular frequency 0.29 to 0.35 and a slower decay than the Schwarzschild mode (0.3737, 0.0890), with 40 percent residual.
- Largest apparent horizon at the end: M_irr = 0.6253 (finder tolerance 1e-3 on the expansion, an estimate).

Files: film.mp4 (frames/), waves.svg, horizons.svg, summary.json, run.log.
