# Research dossier: Interlude A, How a computer adds

Every attribution, date and figure in `docs/book/src/interlude-a-how-a-computer-adds.md`, with the source it rests on
and how the source was read (retrieved 2026-10-06). Sources not read are in `docs/sources/TO_READ.md`. Its figures
and its applet are in Chapter 1's modules, `tools/book_figures/ch01.py` (`ia_spacing`, `ia_summation`) and
`docs/book/applets/ch01.js` (`ch01.twosum`).

| Claim | Source | Locus | How read |
|---|---|---|---|
| The hidden bit first published in 1967; Knuth attributes the idea to Konrad Zuse | `goldberg1991floating` | the note on the hidden bit, in the section on formats | Read: docs.oracle.com/cd/E19957-01/806-3568/ncg_goldberg.html |
| Zuse's relay computers of 1938 to 1941 used binary floating point | `rojas1997zuse` | | Not read: TO_READ |
| Round to nearest, ties to even, as the default | `ieee754-2019` | | Not read (paywalled): TO_READ; the Kahan notes read for Chapter 1 state the default |
| The standard model, fl(x) = x(1 + δ), \|δ\| ≤ u | `higham2002accuracy` | chap. 2 | Not read: TO_READ. Proved in the text |
| Sterbenz's lemma, y/2 ≤ x ≤ 2y | `sterbenz1974floating`; `goldberg1991floating` | Goldberg, Theorem 11 | Goldberg read; Sterbenz not read: TO_READ |
| FastTwoSum, x + y = (x ⊕ y) + ((x ⊖ (x ⊕ y)) ⊕ y) for \|x\| ≥ \|y\|, after Dekker 1971 and Knuth's Theorem C, §4.2.2 | `dekker1971floating`; `goldberg1991floating` | Goldberg, the paragraph after Theorem 14 | Goldberg read; Dekker not read: TO_READ |
| The branch-free TwoSum, Knuth after Møller | `knuth1997seminumerical`; `moller1965quasi` | §4.2.2 | Not read: TO_READ. The locus "Theorem B" is Knuth's numbering as the Tier 0 notes and the literature cite it; to be checked |
| Machine-checked proofs of 2Sum and Fast2Sum | `boldo2017robustness` | | Not read: TO_READ |
| Veltkamp's split by 2²⁷ + 1 and Dekker's exact product | `dekker1971floating`; `goldberg1991floating` | Goldberg, Theorem 6 | Goldberg read |
| Kahan's compensated summation and its bound (2ε + O(nε²)) Σ\|x_j\| | `kahan1965remarks`; `goldberg1991floating` | Goldberg, Theorem 8 | Goldberg read; Kahan 1965 not read: TO_READ |
| Sunaga 1958; Moore 1966; Rump 1999 | `sunaga1958theory`; `moore1966interval`; `rump1999fast` | | Not read: TO_READ |
| The engine's `_two_sum`, `_two_product`, `_half_ulp`, `_up`, `_GROWTH = 1 + 2⁻⁵⁰`, `_TINY = 2⁻¹⁰⁷²`, the band 2⁻⁴⁵⁰ to 2⁴⁵⁰ | `engine/tier0_kinematics_scalar/quantity.py` | lines 46–51, 191–237 | Read in the code |
| 10¹⁶ + 1 − 10¹⁶ = 0; TwoSum's e = 1; 0.1 + 0.2: e = −2.78 × 10⁻¹⁷; 0.1 × 0.1: e = −8.3 × 10⁻¹⁹; 3 ÷ 7's radius 2.78 × 10⁻¹⁷ | Engine | `_two_sum`, `_two_product`, `Quantity.__truediv__` | Computed |
| Sums of 0.1: plain error 1.9 × 10⁻⁸ at 10⁵, Kahan's zero at every checkpoint, the engine's radius 2.4 × 10⁻⁸ holding n/10 | Engine | `ch01.ia_summation_rows` | Computed in exact fractions |
