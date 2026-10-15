# What the sweep hands to the book

Kept by the coordinating session (`rigor_sweep.md`, section 3, item 4): each change the rigour sweep makes to
mathematics the book states, for the book's next pass. The book session owns `docs/book/`; an entry leaves this list
when its chapter carries the change.

| Date | Change on `main` | Where the book states the old form | What the book needs |
| --- | --- | --- | --- |
| 2026-10-15 | A quantity holds its value and both proven ends (F12b, item 75); products and quotients from the four corners, each rounded outward (F12c) | `docs/book/src/01-numbers.md`, the product's and the quotient's radius equations; the guide's propagation applet | the representation by ends, the corner rule for × and ÷ with its proof (bilinearity; monotonicity of 1/y off zero), the one-step outward rounding by TwoProduct's error sign, the derived radius, a worked example where the old radius lost a lower end |
| 2026-10-15 | The arithmetic-geometric mean stops at its narrowest step (Tier 6 sprint 5) | the chapters that compute elliptic periods (Tier 6, Tier 9) | the bracket b_n ≤ M ≤ a_n and why the narrowest computed hull is returned |
| 2026-10-15 | A carried magnet's field is −v × B (Tier 11b sprint 2) | Chapter 17 and any passage on Einstein's magnet and conductor | the electric dipole v × m/c² and the field −v × B to first order in v/c |
| 2026-10-15 | The engine's constants come from one CODATA 2022 record (`engine/tier0_kinematics_scalar/records.py`, Tier 0's re-opening 20; Mohr, Newell, Taylor and Tiesinga, *Rev. Mod. Phys.* 97, 025002 (2025)): μ₀ = 1.25663706127(20) × 10⁻⁶ N/A², m_e = 9.1093837139(28) × 10⁻³¹ kg, m_p = 1.67262192595(52) × 10⁻²⁷ kg, u = 1.66053906892(52) × 10⁻²⁷ kg, α = 7.2973525643(11) × 10⁻³; ε₀ = 1/(μ₀ c²) = 8.8541878188 × 10⁻¹² F/m and k = (μ₀/4π) c² = 8.98755178618 × 10⁹ N m²/C² follow from μ₀ | `docs/book/src/17-charges-at-rest-and-in-motion.md` and `docs/book/src/19-maxwells-equations-and-light.md`, which quote CODATA 2018's μ₀, ε₀, k and masses | the 2022 figures with their standard uncertainties and the edition named; CODATA 2018's μ₀, 1.25663706212(19) × 10⁻⁶ N/A², kept where a passage cites that edition; μ₀ against 4π × 10⁻⁷ N/A² told with both editions: 3.6σ above it in 2018, 0.8σ below it in 2022, if the chapter tells μ₀'s departure from 4π × 10⁻⁷ |
