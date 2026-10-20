### The question

Two scalars on a lattice are joined by a line of gauge links. Does the gauge-invariant correlator of the scalars through that line take a closed form when the plaquettes are switched off?

### The calculator's answer

With β = 0 the links carry no plaquette term, so each link has the weight e^(κ cos(θ + δ)) alone. Integrating one link's angle gives (I₁(κ)/I₀(κ)) e^(−iδ), and the phases telescope along the line. The correlator of two scalars r links apart is therefore (I₁(κ)/I₀(κ))^r, exactly, at every volume.

### In the scene

The Scene has no view of the scalar yet, so this world is the figures alone. The chains are on an 8 by 8 torus, a sweep of single-link and single-site Metropolis moves, 6 000 sweeps after 1 000 settling. At κ = 1 the line's correlator is 0.4469 ± 0.0022 at one link, against 0.4464 from the closed form; 0.2006 ± 0.0027 at two, against 0.1993; 0.0913 ± 0.0025 at three, against 0.0890; and 0.0416 ± 0.0023 at four, against 0.0397.

### What it shows

Every chain agrees with the closed form within 1.5 standard errors, at κ = 0.5, 1 and 2 and at every distance from one to four. The closed form is the check, and the chains are the test of the code's sampling.

### Try

Load [the decay length of the line and the plaquette channel at β = 1](preset:HIGGS_KAPPA_SWEEP). The closed form is a case of a line, and it is not the photon: at β = 0 the line decays at the rate ln(I₀/I₁), and that rate is not a mass.

### Build it yourself

`python tools/higgs_runs.py` writes the record that these figures are read from, with its code hash. `python tools/higgs_runs.py --analyse` prints its tables.

### Sources

Wilson, K. G. (1974), Phys. Rev. D 10, 2445, for the plaquette action (not opened for this slice). The Bessel functions I₀ and I₁ are the power series of u1_lattice's bessel module, checked against a 60-digit summation.
