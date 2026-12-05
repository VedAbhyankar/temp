# Review of build/phase-a-s11 (16c, the Wigner rotation, Thomas precession and the spin-orbit doublet), 2026-10-19

Verdict: fail on one defect, the units of the doublet. Re-run at the same rung (Haiku `worker`) with these notes.

## What holds (re-derived by the reviewer)

- The Wigner angle of perpendicular boosts, tan(theta/2) = gamma1 beta1 gamma2 beta2 / ((gamma1 + 1)(gamma2 + 1)), and its
  small-epsilon limit gamma beta epsilon / (gamma + 1) with epsilon the rest-frame increment, delta w = gamma a dt.
- omega_T = (gamma^2/(gamma + 1)) (a x v)/c^2, retrograde on a circular orbit; the half at low speed.
- The doublet f alpha^4 mu c^2 / (2 n^3), alpha^4 mu c^2 / 32 with f = 1/2; <1/r^3> = 1/(24 a^3) for 2p.

## Fixed by the reviewer (on the branch)

- The constants: alpha from Tier 0's CODATA 2022 record, R_inf and m_p/m_e from CODATA 2022, each with three standard
  uncertainties either side (the records' convention), in place of CODATA 2018 values with one sigma as the radius.
- The model error (docs/guides/data.md): each truncation carries its first omitted term, computed. Without the anomaly, the
  anomaly's part (8.457e-4 cm^-1); with it, Dirac's next order (1.215e-5 cm^-1). The first version used alpha^2 of the
  leading term for every row.
- The refusal: check_leading_order refused a residual beyond the model error, against docs/guides/data.md (a truncated theory is
  refused only where its expansion breaks down). Replaced by check_expansion, which refuses an omitted term not below the
  term before it. The comparisons now read: plain sum +431 combined sigma (disagrees), Thomas half -1.01, with the anomaly
  -1.02 (both agree).
- The preset's evidence rows, the explainer THOMAS_DOUBLET, the notes, A16c.3 and the tests follow.

## The defect, with the exact fix

`physics/quantum/thomas/spin_orbit.py` holds wavenumbers in cm^-1 inside Quantities whose dimension is m^-1
(`INVERSE_LENGTH = Dimension(length=-1)`; `reduced_mass_rest` multiplies by 0.01 and keeps the dimension). A Quantity that
prints "0.365 1/m" while it means 0.365 cm^-1 = 36.5 m^-1 is a dimensional error by a factor 100, which the dimension
checks cannot catch. docs/guides/data.md (line 122) holds printed cm^-1 as m^-1, times 100.

Fix:
1. In spin_orbit.py keep every Quantity in SI, m^-1: remove the `* 0.01` in `reduced_mass_rest` (2 R_inf/alpha^2 is then in
   m^-1), and convert the floats it takes from 16b (`anomaly_splitting_cm`, `splitting_3_2_minus_1_2`, which are cm^-1) by
   `* 100.0` where they enter a Quantity, with a comment naming the conversion.
2. `residual(nist_cm, ...)` and `sigma_units(nist_cm, sigma_cm, ...)` take NIST's cm^-1 figures and convert them to m^-1
   (`* 100.0`) on entry; or rename them to take m^-1 and convert in the callers.
3. Give the module two readers for display, `doublet_cm(...)` and `model_error_cm(...)`, which return `.value / 100` as floats
   for the texts; the explainer and the tests that print cm^-1 use them.
4. The preset: hertz = (m^-1) x c (m/s, `C_SI` of thomas.py), in place of the cm figures times LIGHT_CM_PER_S.
5. Tests: every assertion on a doublet in cm^-1 reads the cm reader; add one test that `doublet(thomas=True)` has dimension
   m^-1 and value 36.50 (= 100 x 0.36503).

Then: `python tools/assumptions_table.py --check`, `python tools/style.py scan` (0 hits), tests/test_tier16c_*.py, the
architecture, style and registry-discovery tests after merging origin/main.
