# Assumptions of Tier 18

The assumptions the registries hold for this tier, engine and simulation, written by `tools/assumptions_table.py` from the registries (`simulation/epistemic/registry.py`). Do not edit by hand.

| Id | Tier | Layer | Title | Former id |
|---|---|---|---|---|
| A18.1 | 18a | engine | The universe is homogeneous and isotropic (FLRW), flat unless stated | - |
| A18.2 | 18a | engine | The supernova distance errors are diagonal | - |
| A18.3 | 18c | engine | Hydrogen is the only species Saha's equation tracks: X = 1 - Y_p, with Y_p = 0.2449 +- 0.0040 | - |
| A18.4 | 18c | engine | Hydrogen is in ionisation equilibrium at T = T0 (1 + z), with no Lyman-alpha re-excitation | - |
| A18.5 | 18c | engine | The redshift of half-ionisation is monotone in Omega_b h^2, T0 and Y_p, so its range is the corner union | - |
| A18.6 | 18c | engine | The optical depth is Thomson scattering by hydrogen's free electrons in flat LambdaCDM with Omega_Lambda >= 0 | - |
| A18.7 | 18d | engine | The overdensity is linear, sub-horizon and Newtonian, and starts in matter domination as the growing mode | - |
| A18.8 | 18d | engine | The growth rate is approximated by f = Omega_m(a)^0.55 (Linder 2005), carried with its residual as its model error | - |
| A18.9 | 18d | engine | The baryons are a continuum fluid where the Jeans length exceeds the particle spacing, with the sound speeds of the photon-baryon fluid before decoupling and the adiabatic gas after it | - |
| A18.10 | 18d | engine | The integrator's error is declared: RK4 of order 4, its step-doubling estimate refused above 1e-6 relative | - |
| A18b.1 | 18b | engine | Radiation through the e+ e- annihilation: g_rho(T) and g_s(T) from the pairs' integrals, T_nu a constant, the age by entropy | - |
| A18b.2 | 18b | engine | The n <-> p rate is Fermi's, K T^5 S(q) (1 + e^-q), with K = G_F^2 V_ud^2 (1 + 3 g_A^2) / (2 pi^3) and the electron mass kept | - |
| A18b.3 | 18b | engine | eta = 273.9 Omega_b h^2 x 10^-10: the baryon-to-photon ratio from the Planck baryon density | - |
| A18b.4 | 18b | engine | The deuterium bottleneck: T_D where the photons above B_D equal the baryons, e^-x (x^2 + 2x + 2) = 2 zeta(3) eta | - |
| A18b.5 | 18b | engine | All surviving neutrons are bound into He-4 at T_D: Y_p = 2 X_n, in the sudden estimate with n/p decayed by tau_n = 879.4 s | - |
| A18b.6 | 18b | engine | The ranges: g_A, |V_ud|, G_F and alpha carry their records' ranges (three standard uncertainties) through a monotone chain | - |
| A18b.7 | 18b | engine | The rate equation for X_n from 3 MeV to T_D: the weak rates of A18b.2 at the photon temperature, the age of A18b.1 | - |
