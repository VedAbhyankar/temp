# The correspondence principle and Franck–Hertz excitation

Episodes 8 and 9 connect the discrete quantum world back to classical mechanics in the limit of large quantum numbers, and present the first direct non-optical experimental confirmation of discrete atomic energy levels via inelastic electron collisions in mercury vapor.

## Bohr's correspondence principle {#sec:qm04-corresp}

For a circular Bohr orbit of principal quantum number n, the classical orbital frequency is
ν_orb(n) = v_n / (2π r_n) = (2 R_∞ c Z²) / n³.  (4.1)
The quantum radiation frequency for a jump from n to n − Δn (with Δn ≪ n) is

ν_q(n → n − Δn) = R_∞ c Z² (1 / (n − Δn)² − 1 / n²) = R_∞ c Z² (2 n Δn − Δn²) / (n² (n − Δn)²).

Expanding for large n yields
lim_{n → ∞} ν_q(n → n − Δn) = (2 R_∞ c Z² / n³) Δn = Δn · ν_orb(n).  (4.2)
Bohr elevated this match into a guiding constraint: in the limit of large quantum numbers, quantum transition frequencies, polarizations, and intensities must asymptotically reproduce the Fourier harmonics of the classical trajectory. Selection rules follow directly: a pure harmonic oscillator possesses only the Δn = ±1 Fourier component, explaining why quantum harmonic transitions obey Δn = ±1.

## The Franck–Hertz experiment {#sec:qm04-fh}

In 1914 James Franck and Gustav Hertz accelerated electrons across an adjustable potential V through dilute mercury vapor toward a collecting plate biased slightly below V. Below 4.9 V, electrons scatter elastically off heavy mercury atoms (m_e / M_Hg ≈ 2.7 × 10⁻⁶), losing negligible kinetic energy, so the anode current rises smoothly with V.

At V ≈ 4.9 V, the current drops sharply. Electrons have reached the exact threshold energy ΔE = 4.9 eV required to excite mercury from its ground state to its first excited state (6¹S₀ → 6³P₁). After inelastic energy transfer, the scattered electrons cannot overcome the retarding potential and vanish from the collector current. Repeating the process produces regular current dips at 4.9 V, 9.8 V, 14.7 V, …, and optical spectroscopy of the glowing vapor reveals the ultraviolet emission line λ = hc / ΔE ≈ 253.7 nm!

::: proof Elastic recoil bound in electron–mercury collisions
Consider a head-on elastic collision of an electron (mass m, initial kinetic energy K₀) with a stationary atom (mass M ≫ m). Conservation of momentum and kinetic energy yields the final electron speed v_f = ((m − M) / (m + M)) v₀, so the maximum fractional energy transferred elastically is

ΔK_max / K₀ = 4 m M / (m + M)² ≈ 4 m / M.

For mercury (M ≈ 200.59 u), 4 m_e / M_Hg ≈ 1.09 × 10⁻⁵. Hence an electron below 4.9 eV loses less than 0.00005 eV per collision, proving that the sudden 4.9 eV energy loss cannot be elastic recoil and must be an internal discrete quantum jump of the atom.
:::

::: figure qm04-fh
{{svg:qm04.franck_hertz_modes}}
Pure-Python EigenSolver1D solution for discrete harmonic bound states and orthogonal wavefunctions.
:::

::: sim
Run `worlds/qm_series/QM_08_CORRESPONDENCE_HIGH_N.scene` and `worlds/qm_series/QM_09_FRANCK_HERTZ_WELL.scene`:
`python3 tools/world.py exec worlds/qm_series/QM_08_CORRESPONDENCE_HIGH_N.scene --out artifacts/qm04 --no-video`
:::


Direct electron-impact thresholds confirmed stationary states, while high-resolution spectrographs split single Balmer lines into close doublets. Chapter 5 generalizes Bohr’s circles to relativistic ellipses.

## Problems

1. *(★, derivation)* Show that for a particle in a 1D infinite box of width L, the quantum transition frequency between n and n − 1 approaches the classical bounce frequency v / (2L) as n → ∞.
2. *(★★, estimate)* Verify λ = hc / (4.9 eV) and explain why Hg vapor emits 253.7 nm radiation as soon as the accelerating voltage passes 4.9 V.
3. *(★★★, computational)* Inspect the ratio of ground-state energy to first excited energy across `harmonic` and `anharmonic` potentials using `EigenSolver1D`.
