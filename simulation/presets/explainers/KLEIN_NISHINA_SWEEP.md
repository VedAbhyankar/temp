# The Klein-Nishina cross-section against the photon's energy

### The question

A photon scatters from a free electron. Its cross-section is Thomson's classical value 8 pi r_e² / 3 at low energy. How does it change as the photon's energy rises, and when does the classical value stop being the right one?

### The calculator's answer

With k = E / m_e c², the Klein-Nishina cross-section is sigma / r_e² = 2 pi [ (1 + k) / k² B(k) + ln(1 + 2k) / (2k) - (1 + 3k) / (1 + 2k)² ], with B(k) = 2 (1 + k) / (1 + 2k) - ln(1 + 2k) / k (Klein and Nishina 1929). At low energy sigma / sigma_T = 1 - 2k + (26/5) k² (klein_nishina.py).

### In the scene

The scene holds one body at rest, Photon on a free electron, energy swept, and stops after one second. The cross-sections are closed forms, computed by the engine at each energy below; the body's motion plays no part in them.

### Look

The ratio sigma_KN / sigma_T at each photon energy:

1 keV: 0.99611. The low-energy expansion gives the same to the fourth figure.

10 keV: 0.96276.

100 keV: 0.74070. Here the expansion to k² gives 0.80775, which is 9 per cent high: the second-order term is no longer small.

0.5 MeV: 0.43468.

1 MeV: 0.31749.

10 MeV: 0.07665, where the cross-section is some 8 per cent of Thomson's.

### What it shows

The cross-section falls with energy, from the classical value at low energy to a value that falls as ln(2k) / k at high energy. The electron's recoil, which is what the closed form adds to Thomson's classical scattering, grows with the photon's energy: it is negligible at 1 keV and dominant above a few hundred keV.

### Build it yourself

    scene.set_step_size(decimal("1", SECOND))
    scene.add_object("Photon on a free electron, energy swept", decimal("0", METRE), decimal("0", METRE_PER_SECOND),
                     decimal("0", METRE_PER_SECOND / SECOND))
    scene.stop_at_time(decimal("1", SECOND))
