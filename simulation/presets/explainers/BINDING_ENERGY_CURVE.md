### The question

How much of a nucleus's mass is its binding, and where along the nuclides is that share largest? The nucleus weighs less than its protons and neutrons, and the missing mass, B = Δm c², is the energy that holds it together. The curve of B/A against A rises from deuterium to iron and nickel and falls after. Which nuclei sit at its top, and by how much does the five-term formula miss them?

### The calculator's answer

Each binding comes from the mass excesses in the AME 2020 table (Wang et al., 2021): B = Z·Δ(H) + N·Δ(n) − Δ(atom), with the electrons counted on both sides (A14e.1). The uncertainties are combined in quadrature. In MeV, and per nucleon in MeV:

- ²H: B = 2.2246 MeV, B/A = 1.112283 MeV
- ⁴He: B = 28.2957 MeV, B/A = 7.073916 MeV
- ¹²C: B = 92.1617 MeV, B/A = 7.680145 MeV
- ⁵⁶Fe: B = 492.2600 MeV, B/A = 8.790356 ± 0.000005 MeV
- ⁶²Ni: B = 545.2624 MeV, B/A = 8.794556 ± 0.000007 MeV, the largest of the eight
- ²⁰⁸Pb: B = 1636.4302 MeV, B/A = 7.867453 ± 0.000006 MeV
- ²³⁵U: B = 1783.8650 MeV, B/A = 7.590915 ± 0.000005 MeV
- ²³⁸U: B = 1801.6900 MeV, B/A = 7.570126 ± 0.000006 MeV

The fitted formula, at A of 16 and up, gives B/A = 8.8115 MeV for ⁵⁶Fe, 8.8259 for ⁶²Ni, 7.8184 for ²⁰⁸Pb, 7.6083 for ²³⁵U and 7.5919 for ²³⁸U. Its own peak is at A = 58, Z = 26, with B/A = 8.8317 MeV. The measured ⁶²Ni stands 0.0042 MeV above ⁵⁶Fe, about five hundred of their combined standard uncertainties.

### In the scene

A calculator: a plane of two axes, one step of a second, stopped at one second. One body, ⁶²Ni, stands at rest at the origin with the mass of 62 u; nothing moves, and the readings are the numbers. Each of the five heavy nuclei has a row: the formula's B/A as the theory, the AME 2020 B/A as the measurement. ²H, ⁴He and ¹²C are below A = 16, outside the range the formula is fitted on (A14e.2), so they have no formula row.

### What it shows

The curve rises steeply from deuterium's 1.11 MeV to the 8.79 MeV of iron and nickel, and falls slowly to uranium's 7.57 MeV. A nucleus of mass number near 60 is the most tightly bound per nucleon, and every other nucleus can gain binding by moving toward that peak.

That is the reason for the energy of both fusion and fission. Two deuterons fuse into a helium-4 nucleus and release 28.2957 − 2 × 2.2246 = 23.8465 MeV of binding, far more per nucleon than the fuel had. Uranium-235 splits into two fragments whose mass numbers sum to 236, each nearer the peak than uranium, so the fragments are more tightly bound than the parent.

The formula reproduces the curve's shape, but its misses are 0.017 to 0.049 MeV per nucleon, far above the AME's uncertainties of a few parts in a million. The readings mark all five heavy nuclei "disagrees": the formula is a model of the bulk, and the measurement is far finer than the model. Its fitted residual RMS over the 2484 measured nuclides with A of 16 and up is 3.313 MeV in the binding itself. The five terms are a model of the bulk of the nucleus; the shell structure, which the table reveals as the difference, is what the model leaves out.

### Try

Load [Alpha decay by tunnelling](preset:ALPHA_DECAY_GAMOW) to see the same nuclei's other route to stability: the alpha particle that escapes from uranium-238 and polonium-212 tunnels through a Coulomb barrier.

### Build it yourself

```python
from engine.tier14e_nuclei.binding import binding_energy_mev
from engine.tier14e_nuclei.semf import FITTED, peak, semf_binding_mev
from simulation.datasets.nuclei import NUCLEI


def pair(label):
    measurement = NUCLEI[label]
    return measurement.value.value, measurement.sigma.value


H = pair("H-1 mass excess, keV")
n = pair("neutron mass excess, keV")
for Z, A, name in [(26, 56, "Fe-56"), (28, 62, "Ni-62")]:
    B, sigma = binding_energy_mev(Z, A - Z, pair(f"{name} mass excess, keV"), H, n)
    print(name, round(B / A, 6), round(semf_binding_mev(Z, A) / A, 4))
print("formula peak", peak(FITTED))
```

### Sources

- W. J. Wang et al., "The AME 2020 atomic mass evaluation (II)", Chinese Physics C 45, 030003 (2021), doi:10.1088/1674-1137/abddaf: the mass excesses, read from mass_1.mas20.txt (retrieved 2026-10-12).
- C. F. von Weizsäcker, "Zur Theorie der Kernmassen", Zeitschrift für Physik 96, 431 (1935), doi:10.1007/BF01337700: the liquid-drop form of the binding.
- H. A. Bethe and R. F. Bacher, "Nuclear physics A: stationary states of nuclei", Reviews of Modern Physics 8, 82 (1936), doi:10.1103/RevModPhys.8.82: the same formula's Fermi-gas and pairing terms.
- M. G. Mayer, "On closed shells in nuclei", Physical Review 74, 235 (1948), doi:10.1103/PhysRev.74.235; O. Haxel, J. H. D. Jensen and H. E. Suess, "On the 'magic numbers' in nuclear structure", Physical Review 75, 1766 (1949), doi:10.1103/PhysRev.75.1766.2: the shell effects the formula leaves out.
