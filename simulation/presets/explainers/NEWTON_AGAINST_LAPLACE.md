### The question

In 1687 Newton worked out the speed of sound from two figures any reader could check: how heavy air is, and how hard it pushes back. He found 979 feet a second. Gunners timing the flash and the boom of a cannon some miles off found about 1142. In the second edition of 1713 Newton closed the gap of 17 percent with two corrections, the room the particles of air take and the vapours mixed with it, sized to fit. Laplace closed it in 1816 with one idea: a sound squeezes the air too fast for the heat of the squeeze to leave. Here a piston pushes a gas of discs, and a wall at the far end feels the push arrive. Which of the two speeds does it arrive at?

### The calculator's answer

A pulse in a gas runs at c with c² = ∂P/∂ρ, the stiffness of the gas against squeezing (Euler, 1759). Newton took the stiffness at a fixed temperature: for an ideal gas P = ρkT/m, so c_T² = P/ρ = kT/m. Laplace took it with no heat let in or out, along the adiabat P ∝ ρ^γ: c² = γP/ρ, γ = c_p/c_v.

For hard discs the equation of state is P = nkT Z(η), η the packing, and the adiabat is T V^(2/d) Z-corrected (A12.95). Differentiating P along it gives

c² = (kT/m) [d(ηZ)/dη + 2Z²/d],

which for points, Z = 1, is (kT/m)(1 + 2/d) = γkT/m with γ = (d + 2)/d: 2 in a plane, 5/3 in space. Newton's is c_T² = (kT/m) d(ηZ)/dη. For the channels' gas, 264 discs at a packing of 0.0524 and 273.15 K, Henderson's Z = 1.114 gives c = 375.46 m/s and c_T = 265.32 m/s; points would give 337.20 and 238.44 m/s.

The piston moves at u = 100 m/s, 27 percent of c, so it drives a front that runs faster than c. Across a steady front, mass, momentum and energy are kept (Rankine 1870, Hugoniot 1887): ρ₀s = ρ₁(s − u), P₁ = P₀ + ρ₀su, and the energy per mass rises by ½(P₀ + P₁)(1/ρ₀ − 1/ρ₁). Solved with Henderson's Z, the front runs at s = 467.90 m/s, Laplace's; with the temperature held fixed in place of the energy, at 326.41 m/s, Newton's (A12.96). To first order in u, s = c + βu/2 with β = 1.667 here, 458.8 m/s. The walls' thinning of the gas beside them shifts each prediction by 0.2 m/s, its range (A12.35). The front's middle reaches the far wall, 59.66 nm off, at L/s.

### In the scene

Twelve channels 60 nm long and 8 nm wide, each of 264 discs of argon's mass, 0.34 nm across, at 273.15 K, alike but for their seeds. Each channel's left wall moves in at 100 m/s from the start. The right wall's pressure is summed over the twelve in windows of 5 ps; the moment the front's step arrives is read by the impulse balance, its standard error by leaving out each channel in turn (A12.97). The run stops at 0.24 ns.

### Look

At t = 0.24 ns. The far wall's pressure, averaged, steps from 0.00230 N/m to 0.00727 N/m. The step's middle arrives at 0.1318 ns: the front ran at 452.7 ± 16.6 m/s. In eight stretches of 30 ps the step's share reads 0.01, −0.01, −0.03, 0.13, 0.72, 0.81, 1.02, 0.96: flat until 90 ps, then most of the step within one stretch.

| Theory | Front's speed | Run against it |
|---|---|---|
| Laplace, adiabatic | 467.90 ± 0.23 m/s | 0.9 σ beyond the range: agrees |
| Newton, isothermal | 326.43 ± 0.16 m/s | 7.6 σ beyond the range: disagrees |

Take away the push's share that Rankine and Hugoniot compute, s − c = 92.4 m/s, and the run's speed of a small pulse is 360 ± 17 m/s, against c = 375.46 m/s and c_T = 265.32 m/s. Each disc took part in some 65 meetings; every channel's books of work against energy are kept to 5 × 10⁻³¹ J.

Beside the run, the air and the argon of the laboratory. Newton's own figures (air 1/870 of water, quicksilver 13⅔ times water, the barometer at 30 inches, the pendulum of two seconds 39⅕ inches long) give c_T = π√(HL) per second with H the height of a uniform air: 978.96 feet a second, Newton's 979 (A12.98). His sound measured, 1142 feet a second, came to him without an uncertainty: the comparison is undecided.

With dry air at 0 °C, P/ρ = 101325 Pa / 1.2929 kg/m³ (A12.98):

| Theory | Prediction | Moll and van Beek, 1823: 332.05 ± 0.33 m/s | Hardy and others, 1942: 331.44 ± 0.05 m/s |
|---|---|---|---|
| Newton, γ = 1 | 279.95 m/s | 158 σ: disagrees | 1030 σ: disagrees |
| Laplace 1816, γ = 1.4954 (Delaroche and Bérard) | 342.34 m/s | 31 σ: disagrees | 218 σ: disagrees |
| Laplace, γ = 1.3748 (Gay-Lussac and Welter) | 328.24 m/s | 11.5 σ: disagrees | 64 σ: disagrees |
| Kinetic theory, γ = 7/5 | 331.24 ± 0.34 m/s | 2.5 σ: agrees | 4.0 σ at the centre, within the range: agrees |

The Bureau des longitudes' 331.05 m/s of 1822 came without an uncertainty, so every comparison with it is undecided. Argon, Moldover's resonator at 273.16 K: 307.82491 ± 0.00023 m/s. Laplace's √(5kT/3m) gives 307.8251 m/s, 0.7 σ: agrees. Newton's √(kT/m) gives 238.44 m/s, 3 × 10⁵ σ: disagrees.

### What it shows

The push crosses the gas at Laplace's speed. Between two meetings of a disc the front has moved on, so the heat of the squeeze stays where the squeeze is: the gas behind the front is hotter, 362 K by Rankine and Hugoniot, and a hotter gas is stiffer. Newton's speed leaves out that stiffening, and in air the true speed exceeds his by the factor √1.40 = 1.18; his own figures put it at 1142/979 = 1.17.

Laplace was right in 1816 and his numbers were wrong. His γ of 1.4954, from Delaroche and Bérard's heats, gives 342 m/s, which the cannon of 1823 put 31 σ away; Gay-Lussac and Welter's 1.3748 gives 328 m/s, 11.5 σ away the other side. The theory waited for its input: γ = 7/5 follows from kinetic theory once a diatomic molecule is counted as five ways of holding energy (Boltzmann, 1876), and it lands within 0.1 percent of the speed Hardy's interferometer measured. In argon, whose atoms hold energy in three ways alone, γ = 5/3 meets a resonator measured to 0.8 parts per million. That last agreement is partly by construction: Boltzmann's constant was fixed in 2019 from measurements of this kind, acoustic resonators filled with argon and helium, so the agreement tests the agreement of argon's measurements with one another to that precision, and tests γ = 5/3 against γ = 1 decisively.

### Try

[Sound in a narrow tube](preset:SOUND_IN_A_NARROW_TUBE) lets the channel's long walls draw the heat away, Newton's assumption made true. [Sound where molecules never meet](preset:SOUND_WITHOUT_MEETINGS) removes the meetings that carry the push. [A piston slow and slammed](preset:PISTON_SLOW_AND_SLAMMED) follows the adiabat itself.

### Build it yourself

```python
scene.set_axes(2)
scene.set_step_size(decimal("10e-12", SECOND))
length, width = decimal("60e-9", METRE), decimal("8e-9", METRE)
for seed in range(1, 13):
    name = f"Seed {seed}"
    scene.add_gas(
        name, 264, Vector(length, width), decimal("273.15", KELVIN),
        decimal("6.6335e-26", KILOGRAM), decimal("0.34e-9", METRE), seed=seed,
        low=Vector(0.0 * METRE, decimal(f"{10 * (seed - 1)}e-9", METRE)),
    )
    push = decimal("100", METRE_PER_SECOND)
    scene.set_gas_piston(name, "left wall", [(decimal("0.3e-9", SECOND), push)])
scene.stop_at_time(decimal("0.24e-9", SECOND))
```

### Sources

I. Newton, Principia, 3rd ed. (1726), Book II, Proposition 50, Scholium. P.-S. Laplace, 'Sur la vitesse du son dans l'air et dans l'eau', Annales de chimie et de physique 3, 238 (1816). G. Moll and A. van Beek, Phil. Trans. R. Soc. 114 (1824). H. C. Hardy, D. Telfair and W. H. Pielemeier, J. Acoust. Soc. Am. 13, 226 (1942). M. R. Moldover and others, J. Res. NBS 93, 85 (1988). W. J. M. Rankine, Phil. Trans. 160, 277 (1870); H. Hugoniot, J. de l'École polytechnique 57, 3 (1887). B. S. Finn, 'Laplace and the speed of sound', Isis 55, 7 (1964).
