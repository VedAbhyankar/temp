# Tier 14b: the atom

## The trigger

The classical electron of Tier 11c spirals into the proton in about 1.6 x 10^-11 s
(`tests/test_tier11c_classical_atom.py`, kept as a strict xfail: the record of the failure). A
standing wave has a lowest energy, so a bound electron keeps a finite radius. Tier 14b's test is
`tests/test_tier14b_atom.py`: the ground state's <r> = 1.5 a0, and levels 1, 2, 3 against
-1/(2n^2) hartree.

## The radial equation

For l = 0 in atomic units (hbar = m_e = e = 1, lengths in bohr radii, energies in hartree), with
u = r R:

    u'' = [-2/r - 2 eps] u,   u(0) = 0,  u(r) -> 0 as r -> infinity.

The Frobenius start u = r - r^2 + (1 - eps) r^3 / 3 + ... follows from the equation's Taylor
series. Literature: Schrodinger, Phys. Rev. 28, 1049 (1926); MIT 8.04 Spring 2013 (Adams),
hydrogen lectures.

## Numerov's method and its error

With f(r) = -2/r - 2 eps, the Numerov step is

    u_{j+1} (1 - h^2 f_{j+1} / 12) = 2 u_j (1 + 5 h^2 f_j / 12) - u_{j-1} (1 - h^2 f_{j-1} / 12).

Its local error is O(h^6), its global error O(h^4). Literature: Numerov, Mon. Not. R. Astron. Soc.
84, 592 (1924); Numerov's method is in Press et al., Numerical Recipes, section 17.4 (verify the
section number).

## Shooting and its error

The outward solution's value at r_max, u(r_max; eps), is a polynomial in eps at each grid point, so
it is continuous. A sign change on [a, b] holds an eigenvalue by the intermediate value theorem.
The level is fixed by the nodes (Sturm oscillation): the level with n - 1 nodes is the n-th, so the
bracket's ends have n - 1 and n nodes. Bisection on the sign narrows the bracket to 1e-11 hartree.

Declared error: the bracket's final width plus |E(h/2) - E(h)|, the difference of the runs at h =
0.005 bohr and h/2. For a method of order p >= 1 the finer run's error is at most the difference
divided by 2^p - 1, so the declared error bounds it.

## Results (h = 0.005 bohr, r_max = 60 bohr)

| level | computed (hartree) | -1/(2n^2) | declared error | eV | -13.6/n^2 eV |
|---|---|---|---|---|---|
| 1 | -0.4999979 | -0.5 | 6.2e-6 | -13.60564 | -13.6 |
| 2 | -0.1249997 | -0.125 | 7.8e-7 | -3.40142 | -3.4 |
| 3 | -0.0555555 | -0.0555556 | 2.3e-7 | -1.51174 | -1.5111 |

The ground state's <r> = 1.50016 a0 (the wave is matched at 5 bohr so the growing tail stays out
of the normalisation).

## Conversion

The hartree in eV is CODATA 2018, E_h = 27.211 386 245 988(53) eV (Tiesinga et al., Rev. Mod.
Phys. 93, 025010, 2021). 13.6 eV is the rounded Rydberg energy, R_inf h c = 13.605 693 eV, half the
hartree.
