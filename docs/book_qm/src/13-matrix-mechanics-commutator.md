# Matrix mechanics and the canonical commutator

Episode 26 follows Max Born, Pascual Jordan, and Werner Heisenberg as they recognized Heisenberg's multiplication table as infinite-dimensional linear algebra, proved the canonical commutation relation [q, p] = iħ I, derived energy conservation from the matrix equation of motion, and watched Wolfgang Pauli solve the entire hydrogen spectrum purely algebraically.

## The canonical commutator [q, p] = iħ I {#sec:qm13-comm}

Born noticed immediately that Heisenberg's product rule (12.2) was ordinary matrix multiplication, where q p − p q need not vanish. Evaluating the diagonal entries of q p − p q using Heisenberg's quantization rule (12.3) yielded

(p q − q p)_{nn} = −iħ.

Born and Jordan proved in September 1925 that every off-diagonal element vanishes identically as well, establishing the foundational algebra of quantum mechanics:
[q, p] = q p − p q = iħ I.  (13.1)
::: proof Why [q, p] = iħ I requires infinite-dimensional Hilbert spaces
Suppose q and p were finite N × N matrices satisfying q p − p q = iħ I. Take the trace of both sides:
Tr(q p − p q) = Tr(q p) − Tr(p q) = 0,
by cyclicity of the finite trace. On the right-hand side:
Tr(iħ I) = iħ N ≠ 0.
Contradiction! Therefore no finite-dimensional matrix representation of the canonical commutator exists; quantum mechanics intrinsically demands infinite-dimensional operators.
:::

## Heisenberg equations of motion and energy conservation {#sec:qm13-heis}

For any matrix function H(q, p) with no explicit time dependence, the time derivative of an operator A obeys Heisenberg's equation of motion:
dA / dt = (1 / (iħ)) [A, H].  (13.2)
Setting A = H yields dH / dt = (1 / (iħ)) [H, H] = 0 identically: energy is conserved for every matrix element, and diagonalizing H yields stationary energy eigenvalues E_n with zero time dependence while off-diagonal matrix elements oscillate strictly at Bohr's transition frequencies ω_{nm} = (E_n − E_m) / ħ.

::: figure qm13-levels
{{svg:qm13.anharmonic_spectrum}}
Pure-Python EigenSolver1D spectrum contrasting equally spaced harmonic levels against rising quartic anharmonic levels.
:::

::: sim
Execute `worlds/qm_series/QM_26_MATRIX_MECHANICS_GPE.scene`:
`python3 tools/world.py exec worlds/qm_series/QM_26_MATRIX_MECHANICS_GPE.scene --out artifacts/qm13 --no-video`
:::


With the canonical commutator established, physics needed to understand why old Bohr–Sommerfeld rules worked where they did and collapsed on multi-electron atoms. Chapter 14 revisits action–angle variables and chaos.

## Problems

1. *(★, derivation)* From (13.1) and [A, B C] = [A, B] C + B [A, C], prove [q, pⁿ] = iħ n pⁿ⁻¹ by induction.
2. *(★★, estimate)* Show that defining ladder operators a = √(mω / (2ħ)) (q + i p / (mω)) gives [a, a†] = 1 and H = ħω (a† a + ½).
3. *(★★★, computational)* Compute the discrete energy gap ΔE_n = E_{n+1} − E_n for the anharmonic oscillator using `EigenSolver1D` and confirm ΔE_n increases with n.
