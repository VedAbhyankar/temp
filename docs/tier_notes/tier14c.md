# Tier 14c: spin, measurement and entanglement

This is the first section of Tier 14c's notes. It covers the trigger, the spin-one-half state and its Pauli operators, the measurement with the Born rule, the singlet's correlation, and the CHSH value with the local bound, followed by the data. The Scene's spin beam and pairs (`simulation/spin_beam.py`) and the presets STERN_GERLACH_SILVER and BELL_CHSH run them; the sandbox controls are a later slice.

## The trigger

The trigger is Stern and Gerlach's silver beam ([the preset](preset:STERN_GERLACH_SILVER) draws it from a seed). Silver atoms leave an oven, pass through an inhomogeneous magnetic field, and strike a plate. A magnetic moment $\mu$ in a field B has energy $U = -\mu \cdot B$. Where the field has a gradient, the force on the moment is $F = \nabla(\mu \cdot B)$, so each atom is pushed along z by

$$
F_z = \mu_z \partial B_z/\partial z,
$$

with $\mu_z$ set by its orientation. A classical moment has every orientation with equal weight, so $\mu_z$ runs continuously between $-|\mu|$ and $|\mu|$, and the beam should spread into a band on the plate. The plate shows two spots (Stern and Gerlach, Zeitschrift für Physik 9, 349 (1922)). The measured magnitude of the deflection is one unit, the atom's spin magnetic moment, and the two spots lie at the two values $\pm\mu_z$, with no band between them.

The classical band is the wrong answer, and the trigger is that difference: the beam splits into exactly two parts, however the atoms were oriented in the oven. Tier 14c's test `tests/test_tier14c_stern_gerlach.py::test_the_observed_beam_splits_into_exactly_two_spots` states it. The tier adds a two-amplitude state, a measurement that returns one of two outcomes with the Born probabilities, and, for two atoms, the correlations that Bell's inequality bounds.

## The spinor

A spin-one-half atom has no orbit in this tier (A14c.1). Its state is a column of two complex amplitudes,


$$
\psi = (\alpha, \beta)^T, |\alpha|^2 + |\beta|^2 = 1.
$$


`physics/quantum/spin/spinor.py` checks the norm to NORM_TOLERANCE = $10^{-12}$ on every state it builds, and refuses a state of norm two (`test_a_state_of_norm_two_is_refused`). Each state is a point on the unit sphere of the Bloch picture: a ray in the two-dimensional complex space, up to a phase, is the same physical state. The phase is therefore not a property of the atom. It shows only when two amplitudes interfere, as in the sequential filters below.

`from_uniform(u, v)` maps two numbers in [0, 1) to a state drawn uniformly over the sphere (Archimedes' theorem for the height and the azimuth), so that a seed fixes a state reproducibly.

## The Pauli operators as the theory's objects

The spin operator along the unit direction n is

$$
S_n = (\hbar/2) \sigma \cdot n,
$$

with

$$
\sigma \cdot n = n_x \sigma_x + n_y \sigma_y + n_z \sigma_z,
$$

and the Pauli matrices


$$
\sigma_x = [[0, 1], [1, 0]], \sigma_y = [[0, -i], [i, 0]], \sigma_z = [[1, 0], [0, -1]].
$$


They are Hermitian, square to the identity, and anticommute:

$$
\sigma_x \sigma_y = i \sigma_z
$$

and cyclically. The code writes them as the tuples in `physics/quantum/spin/pauli.py` (SIGMA_X, SIGMA_Y, SIGMA_Z), and the direction n as a Tier 1 `Vector3`, combined with the matrices by scalar times matrix. Its norm is checked to UNIT_TOLERANCE = $10^{-12}$ (`along`). The eigenvalues of $\sigma \cdot n$ are $\pm1$, so the possible results of measuring $S_n$ are $\pm\hbar/2$ and nothing else; this is why the two spots of the trigger sit at $\pm\mu$.

The operators are the theory's objects: the physical quantity is the operator, the number a measurement returns is one of its eigenvalues, and the state is what carries the probabilities.

## Measurement and the Born rule

For a direction n and an outcome $s = \pm1$, the projector onto the eigenvector of $\sigma \cdot n$ with eigenvalue s is


$$
P_s(n) = (1 + s \sigma \cdot n) / 2.
$$


It is Hermitian, $P_s^2 = P_s$, and $P_+ + P_- = 1$. The Born rule (Born, Zeitschrift für Physik 37, 863 (1926)) gives the probability of outcome s as

    p(s | n) = ⟨ψ| P_s(n) |ψ⟩,   and the state after an ideal, projective outcome s is P_s(n) ψ / √p.

For a state along z, $(\alpha, \beta)$, the probability of +1 along z is $|\alpha|^2$. The code computes p(s | n) in `measurement.probability` from the projector, and `measurement.measure` draws the outcome from a uniform number u in [0, 1): $s = +1$ if u < p(+1 | n), else −1. The draw is the only random step, and it is seeded, so a run is reproducible (A14c.1; the seed is recorded with the run). An outcome whose probability is below ZERO_PROBABILITY = $10^{-12}$ is refused with an error, so a forbidden outcome is never returned.

The sequential filters are the test of the state's phase. Along z, then x, then z, the first filter passes spin up along z, the second splits it along x with probability ½ each, and the third splits each of those along z with ½ each. The outcome after the x filter is not the state it was before, and a third measurement along z gives ½ for each sign. A classical particle that passed the first filter would keep its sign through the third. This is `tests/test_tier14c_three_filters.py::test_z_then_x_then_z_gives_one_half_each`.

## The singlet's correlation, derived

Two atoms share a state with a total spin of zero, the singlet


$$
\psi^{-} = (|\uparrow\downarrow\rangle - |\downarrow\uparrow\rangle) / √2,
$$


written in the product basis, where |↑⟩ and |↓⟩ are the z eigenstates of each atom. Measure the first along the unit direction a, the second along b. The product of the outcomes is +1 when they agree in sign and −1 when they differ, so the correlation


$$
E(a, b) = \Sigma_{s,t} s t p(s, t | a, b) = \langle\psi^{-}| (\sigma \cdot a) \otimes (\sigma \cdot b) |\psi^{-}\rangle
$$


follows from the projectors (the expectation of the product of the two observables). Its matrix elements are the nine expectations $\langle\sigma_i \otimes \sigma_j$⟩. Three of them are checked directly on the singlet:

- $\sigma_x \otimes \sigma_x$ maps |↑↓⟩ to |↓↑⟩ and |↓↑⟩ to |↑↓⟩, so it sends $\psi^{-}$ to $-\psi^{-}$, and $\langle\sigma_x \otimes \sigma_x\rangle = -1$.
- $\sigma_y \otimes \sigma_y$ gives $i\cdot(-i) = 1$ on $|\uparrow\downarrow\rangle \to |$↓↑⟩ and $(-i)\cdot i = 1$ on the other, so again $\psi^{-} \to -\psi^{-}$, and $\langle\sigma_y \otimes \sigma_y\rangle = -1$.
- $\sigma_z \otimes \sigma_z$ gives −1 on both product states, so $\langle\sigma_z \otimes \sigma_z\rangle = -1$.

The off-diagonal ones vanish: $\sigma_x \otimes \sigma_z$ sends $\psi^{-}$ to a combination of |↓↓⟩ and |↑↑⟩, which is orthogonal to $\psi^{-}$, so

$$
\langle\sigma_x \otimes \sigma_z\rangle = 0,
$$

and the same holds for every pair $i \ne j$. The matrix of expectations is therefore $-\delta$_ij, and


$$
E(a, b) = \Sigma_{\mathrm{ij}} a_i b_j (-\delta_{\mathrm{ij}}) = -a \cdot b.
$$


The correlation is minus the dot product of the two directions. It is the same whatever the directions' common orientation, since the singlet is unchanged by a rotation of both atoms together. The code computes E from the joint state (`two_spin.correlation`) and checks it against $-a \cdot b$ at several angles (`test_the_correlation_derived_from_the_singlet_is_minus_a_dot_b_at_several_angles`).

## CHSH and the local bound

Take two directions for each side, a and a′ at one side, b and b′ at the other. The CHSH combination (Clauser, Horne, Shimony and Holt, Physical Review Letters 23, 880 (1969)) is written here as


$$
S = E(a, b) - E(a, b') + E(a', b) + E(a', b').
$$


This is the form of `two_spin.chsh`, of `local.local_chsh` and of the Scene's readings. Hensen et al. write their equation (1) as

$$
S = \langle x \cdot y\rangle(0,0) + \langle x \cdot y\rangle(0,1) + \langle x \cdot y\rangle(1,0) - \langle x \cdot y\rangle(1,1),
$$

with input bits 0 and 1 at each side. The two forms are the same sum with the first side's labels exchanged: their input 0 at the first side is a′ here, their input 1 is a, and their inputs 0 and 1 at the second side are b and b′. Both carry the same local bound, $S \le 2$, and the measured S is positive in both.

The local bound. A local hidden-variable model gives each pair a hidden value $\lambda$, fixes each outcome by its own direction and $\lambda$, and so writes each side's outcome as A(a, $\lambda$) = ±1 and B(b, $\lambda$) = ±1. Then $E(a, b) = \int A(a, \lambda) B(b, \lambda) \, \mathrm{d}\rho(\lambda)$, and for each $\lambda$


$$
S(\lambda) = A(a)[B(b) - B(b')] + A(a')[B(b) + B(b')].
$$


Since B(b) and B(b′) are each $\pm1$, one bracket is 0 and the other is $\pm2$. So A(a) and A(a′) multiply a bracket that is 0 or $\pm2$, and $|S(\lambda)| = 2$ for every $\lambda$. Averaging over $\lambda$, $|S| \le 2$. This is the local bound, and `physics/quantum/spin/local.py` computes the same sum for a sampled set of hidden vectors (`local_chsh`), with `test_a_local_model_stays_at_or_below_two_within_its_sampling_sigma`. The local model there gives sign$(a \cdot \lambda)$ at the first side and −sign$(b \cdot \lambda)$ at the second, so its correlation is E(a, b) = −1 + 2θ/π, linear in the angle $\theta$ between a and b; at the standard angles below each of its four terms is ½, and its S is 2, on the bound.

The quantum value. Put the four directions in the x-y plane at the angles of `two_spin.standard_directions`: a at 0, a′ at $-\pi/2$, b at $3\pi/4$ and b′ at $\pi/4$. With $E = -a \cdot b = -\cos \theta$, the angles between the directions are $3\pi/4$ for (a, b), $\pi/4$ for (a, b′), $5\pi/4$ for (a′, b) and $3\pi/4$ for (a′, b′), so E(a, b) = E(a′, b) = E(a′, b′) = +1/$\sqrt{2}$ and E(a, b′) = −1/$\sqrt{2}$. The sum is $S = 1/\sqrt{2} + 1/\sqrt{2} + 1/\sqrt{2} + 1/\sqrt{2} = 2\sqrt{2} \approx 2.828$. Tsirelson (Letters in Mathematical Physics 4, 93 (1980)) showed that 2$\sqrt{2}$ is the largest |S| the quantum theory allows for any state and any choice of directions. The code checks the value at these angles (`test_chsh_at_the_standard_angles_reaches_two_root_two`).

The quantum value exceeds the local bound by the factor $\sqrt{2}$, and the two differ in a single number, which an experiment can measure: a figure above 2 with its uncertainty is evidence against every local model, given the loopholes are closed.

[The Bell test preset](preset:BELL_CHSH) runs both from 4000 pairs each, every pair at one of the four settings with a quarter's chance, so each correlation rests on about $N = 1000$ pairs. Each pair's product s t is $\pm1$, with mean E, so its variance is 1 − E², and the mean over N pairs has variance (1 − E²)/N. The four settings are sampled by different pairs, so the four variances add for S. For the singlet $E^2 = ½$ at every setting, and

$$
\sigma_S = \sqrt{4 \times ½ / 1000} = 0.045;
$$

for the local model $E^2 = ¼$, and

$$
\sigma_S = \sqrt{4 \times ¾ / 1000} = 0.055.
$$

The singlet run (seed 1964) reads $S = 2.873 \pm 0.044$, $1.0\sigma$ from 2$\sqrt{2}$; the local run (seed 1969) reads $S = 1.933 \pm 0.055$, $1.2\sigma$ below 2.

## Three spins and the GHZ state

Three spins in the state (|000⟩ + |111⟩)/√2 (Greenberger, Horne and Zeilinger 1989) carry a contradiction that needs no statistics: a single run of each setting suffices. The state is a vector of eight amplitudes, the 1/√2 at indices 0 and 7 (`ghz.ghz_state`). Its amplitude is the disc of the Quantity square root of 1/2, rounded outward (A14c.5), and its norm is checked to hold 1.

The four products are the expectation values of the tensor products of Pauli operators, built with M2's `tensor` and `expectation` (`ghz.expectation_of`). Each is a disc, and so a proven range. Read from the run of the trigger tests:

- XXX: centre 1.0000000000000002, radius 5.4 × 10⁻¹⁶; the range [0.9999999999999997, 1.0000000000000009] holds +1.
- XYY, YXY and YYX: centre −1.0000000000000002, radius 5.4 × 10⁻¹⁶; each range holds −1.

The values are exact on paper: X maps |0⟩ to |1⟩ and back, Y maps |0⟩ to i|1⟩ and |1⟩ to −i|0⟩, so XYY sends |000⟩ to −|111⟩ and |111⟩ to −|000⟩, and the GHZ state is an eigenvector with eigenvalue −1; XXX sends each basis state to its partner with no phase, so its eigenvalue is +1.

Mermin's argument (Mermin 1990). A local model gives each spin predetermined values x_j and y_j in {+1, −1} for σ_x and σ_y (A14c.4), the same in every run. The products of those values are XXX = x₁x₂x₃, XYY = x₁y₂y₃, YXY = y₁x₂y₃ and YYX = y₁y₂x₃, and

    XYY · YXY · YYX = x₁x₂x₃ · y₁² y₂² y₃² = x₁x₂x₃ = XXX,

because each y_j appears twice and y_j² = 1. Quantum mechanics gives the three −1 values, whose product is −1, against XXX = +1. No assignment of the six values matches all four: `ghz.local_assignments_fitting` enumerates the 2⁶ = 64 assignments and finds none (the test `test_no_local_assignment_matches_the_four_products_in_a_single_run`). Eight of the 64 match the three products XYY, YXY and YYX, so the failure is exactly the one product XXX.

Mermin's sum. M = XXX − XYY − YXY − YYX has quantum expectation 1 + 3 = 4, with the range [3.9999999999999987, 4.0000000000000036] read from the disc arithmetic. Locally, with a, b, c, d the four values, the sum a − b − c − d is even, because four terms of ±1 sum to an even number, so it lies in {−4, −2, 0, 2}. The value 4 needs a = 1 and b = c = d = −1, whose product is −1, and the identity bcd = a forbids it. So the local bound is 2, which `ghz.local_mermin_bound` attains by enumeration. Quantum 4 against local 2 is the same kind of gap as CHSH's 2√2 against 2, with no sampling: every number is exact. (Mermin's sum is the GHZ form of the Bell inequality; the CHSH section above has the statistical form.)

The slice's record. Pan, Bouwmeester, Daniell, Weinfurter and Zeilinger, Nature 403, 515 (2000), tested the three-photon GHZ state experimentally. Its measured fractions are not recorded here: the paper has not been read for this note. The arXiv identifier quant-ph/0003022 was checked and belongs to Deutsch, Brennen and Jessen's paper on neutral atoms, so the Pan et al. preprint's identifier is not confirmed. The record waits for the paper.

Literature cited from the original papers, none opened for this section: Greenberger, Horne and Zeilinger, "Going beyond Bell's theorem" (1989, in Bell's Theorem, Quantum Theory and Conceptions of the Universe, Kluwer, 1989); Mermin, "Extreme quantum entanglement in a superposition of macroscopically distinct states", Phys. Rev. Lett. 65, 1838 (1990), and "Quantum mysteries revisited", Am. J. Phys. 58, 731 (1990). The lecture numbers of the Literature Map are to be checked against these.

[Four settings of the GHZ state](preset:GHZ_FOUR_SETTINGS) runs 4000 triples, each measured in XXX, XYY, YXY or YYX, and its run prints only its stop, at t = 0.04 s. [The breakdown](preset:GHZ_LOCAL_BREAKDOWN) runs 4000 triples each carrying a local assignment of +1 and −1, and none of them matches all four products; its run also prints only its stop, at t = 0.04 s.

## The data

Hensen, Bernien et al., Nature 526, 682 (2015) (DOI 10.1038/nature15759; arXiv:1508.05949, read in full for this tier), section "Loophole-free Bell test results", report $S = 2.42 \pm 0.20$ from 245 trials. The $\pm 0.20$ is the standard deviation of their conventional analysis $(p = 0.019)$; their complete analysis rejects every local-realist model with $p = 0.039$. The record is `simulation/datasets/bell_tests.py` (key `BELL_TESTS`), and docs/guides/data.md states its convention.

Set beside the predictions in standard uncertainties:

- Quantum, 2$\sqrt{2} = 2.828$: the separation is $(2.828 - 2.42) / 0.20 = 2.0\sigma$. It agrees (within $3\sigma$).
- Local bound, 2: the separation is $(2.42 - 2) / 0.20 = 2.1\sigma$, with the measured value above the bound. By the $3\sigma$ and $5\sigma$ convention of docs/guides/data.md this separation alone does not exclude the bound: $2.1\sigma$ is inside $3\sigma$.

The paper's own test is not a separation in $\sigma$. Under its conventional analysis (independent trials, Gaussian statistics, unbiased random inputs), which gives the standard deviation 0.20, the null hypothesis of a Gaussian local-realist model is rejected with $p = 0.019$. Under its complete analysis (arbitrary memory in the devices, the measured predictability of the random inputs, no assumed distribution), the null hypothesis that any local-realist model of space-like separated sites produced the data is rejected with $p = 0.039$, from $k = 196$ of the 245 trials in which

$$
(-1)^{(a\cdot b)} x \cdot y = 1.
$$

A separation in $\sigma$ is not the probability that the local model is true, and the comparison here is labelled statistical.

Aspect, Grangier and Roger, Phys. Rev. Lett. 49, 91 (1982) is the earlier test. Its APS page was refused from this sandbox (HTTP 403), and no figure was read from it, so it is not in the record. Stern and Gerlach's figures are also not recorded: their source was not opened for this slice.

## Sources

Read for this section: Hensen et al., Nature 526, 682 (2015), through the Crossref record of its DOI and the arXiv text 1508.05949. Cited from the original papers, with none opened for this section: Stern and Gerlach, Zeitschrift für Physik 9, 349 (1922); Born, Zeitschrift für Physik 37, 863 (1926); Bell, Physics 1, 195 (1964); Clauser, Horne, Shimony and Holt, Physical Review Letters 23, 880 (1969); Tsirelson, Letters in Mathematical Physics 4, 93 (1980). The Literature Map of the spec, with its lecture numbers, is to be checked against these before the tier closes.
- Slice 12 (the GHZ section above): Greenberger, Horne and Zeilinger 1989 and Mermin 1990 are cited from the original papers, and neither was opened; Pan et al. 2000 (Nature 403, 515) is to read, and its figures are not recorded.
