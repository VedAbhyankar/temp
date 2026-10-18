# Thomson's cross-section breaks down by half at the electron's rest energy

### The question

Thomson's classical cross-section, 8 pi r_e² / 3, treats the electron as a classical oscillator. At what photon energy does it stop describing the scattering from a free electron, and by how much at the energy of a gamma ray?

### The calculator's answer

The Klein-Nishina cross-section is Thomson's value times the ratio sigma_KN / sigma_T. At a photon energy of 0.5 MeV, k = E / m_e c² = 0.97848, and the ratio is 0.43468 (klein_nishina.py). The low-energy expansion 1 - 2k + (26/5) k² gives 4.0216 at that k: the series in k is no longer a usable form near k = 1.

### In the scene

The scene holds one body at rest, Photon of 0.5 MeV on an electron, and stops after one second. The cross-section is a closed form, and the body's motion plays no part in it.

### Look

Thomson's value is the low-energy limit. At 1 keV the ratio is 0.99611, at 10 keV 0.96276, at 100 keV 0.74070, and at 0.5 MeV 0.43468. The breakdown is gradual: the classical value is good to 4 per cent at 10 keV and is off by a factor of two at the electron's rest energy.

### What it shows

Thomson's value is the first term of an expansion in the photon's energy over the electron's rest energy, and the expansion is not uniform: the photon's recoil, which Thomson's classical theory leaves out, is of the order of the photon's energy over m_e c², so the classical limit holds only while the recoil is negligible. Klein and Nishina's formula is the quantum cross-section, and it is the one a gamma-ray detector measures.

### Build it yourself

    scene.set_step_size(decimal("1", SECOND))
    scene.add_object("Photon of 0.5 MeV on an electron", decimal("0", METRE), decimal("0", METRE_PER_SECOND),
                     decimal("0", METRE_PER_SECOND / SECOND))
    scene.stop_at_time(decimal("1", SECOND))
