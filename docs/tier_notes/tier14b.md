# Tier 14b: the atom

## The trigger

The classical electron of Tier 11c spirals into the proton in about 1.6 x $10^{-11}$ s
(`tests/test_tier11c_classical_atom.py`, kept as a strict xfail: the record of the failure). A
standing wave has a lowest energy, so a bound electron keeps a finite radius. Tier 14b's test is
`tests/test_tier14b_atom.py`: the ground state's <r> = 1.5 a0, and levels 1, 2, 3 against
-1/(2$n^2$) hartree.

## The radial equation

For $l = 0$ in atomic units (hbar = $m_e = e = 1$, lengths in bohr radii, energies in hartree), with
$u = r R$:


$$
u'' = [-2/r - 2 \text{eps}] u, u(0) = 0, u(r) -> 0 \text{as} r -> \text{infinity}.
$$


The Frobenius start $u = r - r^2$ + (1 - eps) $r^3 / 3$ + ... follows from the equation's Taylor
series. Literature: Schrodinger, Phys. Rev. 28, 1049 (1926); MIT 8.04 Spring 2013 (Adams),
hydrogen lectures.

## Numerov's method and its error

With $f(r) = -2/r - 2$ eps, the Numerov step is


$$
u_{j+1} (1 - h^2 f_{j+1} / 12) = 2 u_j (1 + 5 h^2 f_j / 12) - u_{j-1} (1 - h^2 f_{j-1} / 12).
$$


Its local error is O($h^6$), its global error O($h^4$). The first step, $j = 1$, needs $u_0$ (1 - $h^2$ $f_0 / 12$) with
$u_0 = 0$ and $f_0$ infinite at the origin; its limit is $u_0$ - $(h^2/12)(f u)_0 = 2$ $h^2/12$, since $(f u)_0 = u'$'$(0) = -2$
from the Frobenius series $u = r - r^2$ + .... Taken as zero, the term costs two orders: the branch's first runs had
that defect and converged at order 2 (audit D1, `docs/rigor/tier14b_audit.md`). With it, the ground state's error is
-1.5e-9 hartree at $h = 0.02$ and -9.8e-11 at $h = 0.01$, a ratio of 15.2, the order 4 the method claims. Literature: Numerov, Mon. Not. R. Astron. Soc.
84, 592 (1924); Numerov's method is in Press et al., Numerical Recipes, section 17.4 (verify the
section number).

## Shooting and its error

The outward solution's value at $r_{\max}$, u(r_max; eps), is a rational function of eps at each grid point (each
step divides by 1 - $h^2$ f_{j+1}/12), continuous where those divisors stay positive. A sign change on [a, b] then
holds a root of the discrete problem, at that h, with a wall at $r_{\max}$. That root is not the eigenvalue of the radial
equation on the half line, and the signs are those of floats with no rounding bound, so the interval the scan returns
is no proven enclosure of the level (audit D2). The level is fixed by the nodes (Sturm oscillation): the level with
n - 1 nodes is the n-th, so the interval's ends have n - 1 and n nodes. Bisection on the sign narrows it to 1e-11
hartree.

Declared error: the bracket's final width plus |E(h/2) - E(h)|, the difference of the runs at h =
0.005 bohr and h/2. This is an estimate: in the asymptotic regime of a method of order
p >= 1 the finer run's error is about the difference divided by $2^p$ - 1, below the difference itself,
but nothing here proves the grid is in that regime. At $h = 0.005$ the grid's error is below the bisection's width,
so the declared error is the width, 9.3e-12 hartree, and the true errors lie within it (4.7e-12 at level 1). The
value and its declared error are a labelled estimate (`Eigen.estimate`).

## Results (h = 0.005 bohr, r_max = 60 bohr)

| level | computed (hartree) | -1/(2$n^2$) | declared error | eV | -13.6/$n^2$ eV |
|---|---|---|---|---|---|
| 1 | -0.5000000000 | -0.5 | 9.3e-12 | -13.60569 | -13.6 |
| 2 | -0.1250000000 | -0.125 | 9.3e-12 | -3.40142 | -3.4 |
| 3 | -0.0555555556 | -0.0555556 | 9.3e-12 | -1.51174 | -1.5111 |

Every figure in the table is an estimate computed in floats. The ground state's <r> = 1.50000 a0 (the wave is matched at 5 bohr so the growing tail stays out
of the normalisation).

## Conversion

The hartree in eV is CODATA 2018, $E_h = 27.211$ 386 245 988(53) eV (Tiesinga et al., Rev. Mod.
Phys. 93, 025010, 2021). 13.6 eV is the rounded Rydberg energy, $R_{\inf} h c = 13.605$ 693 eV, half the
hartree.

## The Balmer lines

With the run's levels eps_n (hartree, infinite nucleus), the reduced mass scales them by mu/$m_e$, mu/$m_e = 1/(1 + m_e/m_p)$, $m_p/m_e = 1836.152$ 673 43 (CODATA 2018, Rev. Mod. Phys. 93, 025010). The line from n to 2 has 1/lambda_vac = 2 $R_M$ (eps_n - eps_2), $R_M = R_{\inf}$ mu/$m_e$, $R_{\inf} = 10$ 973 731.568 160 $m^{-1}$ (CODATA 2018). Air: Edlen (1966), Metrologia 2, 71, as NIST ASD gives air wavelengths.
NIST comparison: the observed air wavelengths 656.279(3), 486.135(5) and 434.0472(6) nm are read from the record `BALMER_AIR` (`simulation/datasets/hydrogen_lines.py`), retrieved from the ASD on 2026-10-12 and saved with it. Residuals in wavenumbers, air, estimates: H-alpha -0.216, H-beta -0.126, H-gamma -0.201 cm^-1, the same to 0.001 cm^-1 as the exact levels -1/(2$n^2$) give, so the grid's share is below that; the rounding of the NIST values to 0.001 nm is about 0.02 to 0.05 cm^-1. The sign is the
one the fine structure gives: Dirac's correction binds level 2 more than level 3 (by about 0.09 to 0.46 cm^-1
over the 2s, 2p sublevels against 0.02 to 0.05 cm^-1 at $n = 3$, an estimate from E_nj = $E_n$ [1 + alpha^2/$n^2$
(n/(j + 1/2) - 3/4)]), so the measured lines lie above the Schrodinger ones. The 2p splitting is 0.366 cm^-1
(10.969 GHz). The remainder is the fine structure and the Lamb shift, which Tier 14b's Schrodinger levels do not
contain and Tier 16 supplies. Source cited for the comparison: NIST Atomic Spectra Database, version 5.12
(Kramida, Ralchenko, Reader and the NIST ASD Team, 2024), https://physics.nist.gov/asd; its help names Peck and
Reeder, J. Opt. Soc. Am. 62, 958 (1972), for the air conversion, which differs from Edlen's 1966 index by about
1e-8 in n - 1 in the visible (an estimate, 2e-4 cm^-1 here, to verify).
