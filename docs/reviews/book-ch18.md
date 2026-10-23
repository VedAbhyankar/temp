# Review: book/ch18 (head ae1e2275), 2026-10-19

Verdict: fail. Not merged. The derivations and the runs hold; the copper pipe's history and data do not, because
the chapter was written without the paper's text, and the paper contradicts it. The same rung (the book's Opus lane)
with these notes will do, with a Haiku worker for the record and the preset (item 2).

## What holds

- k = 45 μ₀² p² σ w/(1024 a⁴), re-derived by hand: the slope of the flux squared, 9 μ₀² p² a⁴ z²/(4 (a² + z²)⁵);
  the substitution z = a tan θ giving a⁻⁷ sin²θ cos⁶θ; Wallis's 2 · 15/384 · π/2 = 5π/128; the factors
  2 · 4 · 128 = 1024. The thick wall's (a₁⁻³ − a₂⁻³)/3 and the terminal speed are right.
- The runs, from `tools/book_figures/ch18.py`: COPPER_PIPE_BRAKE 26.042 s at 0.0653 m/s; the stacks 26.04, 52.07 and
  78.11 s; the bar's heat 0.196442 J against 0.196337 J lost, a gap of 5.38 × 10⁻⁴, given as an estimate of the
  step's error beside dt/(2τ) = 5 × 10⁻⁴. The bar's heat integral, ½ m v₀² (1 − e^{−2t/τ}), is right.
- The stacks' failure is said plainly ("The model's time triples; the measured time does not"; "The failure is the
  point dipole's").

## Defects, each with its fix

I read the paper (arXiv physics/0603270v2, pp. 1 to 4).

1. "Levin's paper gives no moment for the magnets" (src/18-induction.md, the first `::: sim` block of the pipe
   section) is false. The paper measures the field at the centre of a flat face of the magnet with a Phywe teslameter
   and gives it in its Table I: 393 mT for one magnet, 501 mT for two stuck together, 516 mT for three. Its eq. (12)
   turns this into the pole strength, q_m = 2π B r² √(h² + r²)/(μ₀ h) with h = n d, and the moment is p = q_m h.
   For one magnet that gives p = 0.7115 A m², against the chapter's 0.8322 A m² from an assumed 1.3 T. Fix:
   - add the three fields to the record (item 2);
   - build the moment from the measured 393 mT by eq. (12) and drop the N42 remanence assumption;
   - rerun COPPER_PIPE_BRAKE. The time scales as p², so the point dipole should give about 26.04 × (0.7115/0.8322)²
     = 19.0 s, against Levin's 22.9 s. The text quotes the run's figure; this estimate is a check on it.
   - Rewrite the sentence on the remanence that would match; the comparison stays undecided as long as the times
     carry no uncertainty (A0.40).
2. The record `simulation/datasets/induction.py`, LEVIN_2006, says its figures come "as quoted by search summaries of
   the arXiv text". Fix:
   - set `where=` to the paper's section III and Table I, read in arXiv physics/0603270v2, and keep the seven
     figures that agree with the paper;
   - add the fields 393, 501 and 516 mT;
   - add the measured speeds v_exp = 7.4, 6.4 and 7.2 × 10⁻² m/s, and the paper's own model speeds
     v_theory = 7.3, 5.8 and 6.9 × 10⁻² m/s, labelled as the paper's model;
   - state that the paper gives no uncertainty for any of these, so the least count of each reading is its last
     digit (docs/guides/data.md).
   COPPER_PIPE_BRAKE (`simulation/presets/tier11b.py`, the REMANENCE literal) then reads the moment from the record.
3. "This chapter leaves the model of a stack of finite length undone" misstates the history. The paper's whole point
   is that the point dipole fails ("the time of passage varies non-monotonically with the number of magnets"), and
   it gives the finite-length model.
   - That model replaces the magnet by two monopoles ±q_m a height h apart. The flux through a ring is its eq. (2).
     The terminal speed is its eq. (13), v = 2 M g ρ a² h²/(π B² r⁴ w (h² + r²) f(h/a)), with the scaling function
     f of its eq. (7).
   - The point dipole is the limit f(x) ≈ (45π/128) x², which is the chapter's own 45/1024.
   - The model's speeds put the times at L/v = 23.3, 29.3 and 24.6 s, against 22.9, 26.7 and 23.7 s. The model
     predicts that two magnets fall slowest.
   Fix: tell this in the main text after the stacks' failure, with the paper's equations and Table I quoted and its
   numbers set beside the run's. Either derive f(x) and show its small-x limit in the text (a problem would serve as
   well), or state it as the paper's with its equation numbers. Strike "left undone" from the text and from the
   dossier's Untraced list.
4. The dossier, `docs/book/dossiers/ch18.md`: change the Levin row's "How read" to the arXiv v2 text, read in full,
   with the loci (section III; Table I; eqs. 2, 7 to 13). Remove Levin from the Untraced list. Correct the header
   ("first half"), since the chapter is whole.
5. After the text changes, run `python tools/build_book.py`, `pytest -q tests/test_book.py tests/test_style.py
   tests/test_architecture.py` and the tier 11b preset tests, and `python tools/style.py scan` (0 hits).

The Lenz quotation, Magie's Source Book pp. 511 to 513, reads as Magie's English text. Its dossier row and the
German original's place in the Untraced list are right.
