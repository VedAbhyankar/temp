### The question

Henderson's Z for hard discs is a law of a gas with no walls: a pressure P = ρ k T Z(η) at a density ρ that is the same everywhere. A box has walls, and a dense gas of hard discs piles up against them. With 100 discs that cover 0.400 of a box 4.76 nm across, how many discs does the wall hold, and at which density does the pressure meet Henderson's Z?

### The calculator's answer

A disc's centre stays a radius r from each wall, so the centres move in a box L' = L − 2r a side (A12.33), and N / L'² is the mean density there. Near a wall that density is higher. A disc at height z above the plane its centres reach has, on the wall's side, a cap of its excluded disc (radius σ, one diameter) where no other centre can stand, so its neighbours strike it more often from the side away from the wall and push it toward the wall. To first order in the density, the density at height z is ρ (1 + ρ A_out(z)), with A_out the cap's area, and the excess the wall holds per metre of its length is

Γ = ρ² ∫₀^σ A_out(z) dz = (2/3) ρ² σ³,

the first moment of a half-disc of radius σ (A. Bellemans, 1962, for the expansion near a wall). At the wall itself the density is ρ (1 + 2η), and P = k T ρ(contact) gives back Z = 1 + 2η: the contact theorem (D. Henderson, L. Blum and J. L. Lebowitz, 1979). Counting the discs, N = ρ_b L'² + 4 L' Γ, so the middle's density ρ_b is short of N / L'² by the share

s = (2/3) ρ σ³ · 4 / L' = (32 / 3π) η σ / L'

(A12.35). The wall's share grows with the packing and with the walls' length beside the area, as σ / L' ∝ 1/√N:

| Gas | Box | Centres' box | η on N / L'² | s, first order | η in the middle, first order | Henderson at N / L'² | (1 − s) Z(η (1 − s)) |
|---|---|---|---|---|---|---|---|
| 100 discs | 4.76 nm | 4.42 nm | 0.4647 | 0.121 | 0.408 | 3.5845 | 2.5621 |
| 400 discs | 9.53 nm | 9.19 nm | 0.4300 | 0.054 | 0.407 | 3.1491 | 2.7438 |

The first order is an estimate; past η 0.4 the terms beyond it weigh. The scene counts the middle directly.

### In the scene

Two gases in a plane, 100 and 400 argon-like discs of 6.6335 × 10⁻²⁶ kg and 0.34 nm at 273.15 K, drawn from seed 1 (A12.23), each in a box sized so the discs cover 0.400 of it. The walls are specular, so each temperature is proven. From 20 ps on, the walls' pressure is averaged, and every 1 ps (three meetings a disc) a snapshot counts the centres in the middle of the box, four diameters in from each wall, block-averaged for its standard error (A12.6).

### Look

At t = 0.1 ns, 300 meetings per disc. The 400-disc gas reads Z = 2.853 ± 0.046 on N / L'², six standard errors below Henderson's 3.149 at 0.4300. The middle holds packing 0.4107 ± 0.0013, and P / (ρ k T) there is 2.987 ± 0.053 beside Henderson's 2.940 at 0.4107: agrees.

At t = 0.3 ns, the end, 890 meetings per disc. 100 discs: Z = 2.904 ± 0.016 on N / L'², 43 errors below Henderson's 3.585; the middle's packing is 0.4303 ± 0.0036, a share 0.074 ± 0.008 of the discs held at the walls, 0.61 of the first order's 0.121; there P / (ρ k T) = 3.137 ± 0.070 beside Henderson's 3.152: agrees. 400 discs: Z = 2.866 ± 0.017 on N / L'², 17 errors below 3.149; the middle at 0.4126 ± 0.0015, a share 0.040 ± 0.004, 0.75 of the first order's 0.054; P / (ρ k T) = 2.986 ± 0.032 beside Henderson's 2.960: agrees. The virial theorem gives the same pressure from the meetings: Z = 2.900 and 2.870 on N / L'². Each energy has drifted by less than 10⁻¹⁵ of itself.

### What it shows

The pressure is right and the density it was set beside was wrong. Each wall holds a layer of discs denser than the middle, and the middle, the gas Henderson's Z describes, is thinner than N / V. The gap is a share of order η σ / L', 7 % of the discs with 100 of them and 4 % with 400; it falls as 1/√N and vanishes for a gas without walls, where the simulations Henderson's formula is judged against were run (periodic boxes: B. J. Alder and T. E. Wainwright, 1962; J. Kolafa and M. Rottner, 2006). At the middle's density the walls' pressure agrees with Henderson's Z within one standard error, and Henderson's own model error, 0.14 % at η 0.40 against the virial series, is far below the run's.

### Try

Set the 400 discs in a box of 19.06 nm with 1600 discs: σ / L' halves, and so does the share the walls hold. Thin both gases to cover 0.05: the share falls eightfold, below the run's error, as in the ideal gas preset.

### Build it yourself

```python
scene.set_axes(2)
scene.set_step_size(decimal("10e-12", SECOND))
for name, count, side, corner in (
    ("100 discs", 100, "4.76e-9", "0"), ("400 discs", 400, "9.53e-9", "8e-9"),
):
    size = Vector(decimal(side, METRE), decimal(side, METRE))
    scene.add_gas(
        name, count, size, decimal("273.15", KELVIN), decimal("6.6335e-26", KILOGRAM),
        decimal("0.34e-9", METRE), seed=1, low=Vector(decimal(corner, METRE), 0.0 * METRE),
        settle=decimal("20e-12", SECOND),
    )
    scene.set_gas_snapshots(name, decimal("1e-12", SECOND))
scene.stop_at_time(decimal("0.3e-9", SECOND))
```

### Sources

A. Bellemans, "Statistical mechanics of surface phenomena. II. A cluster expansion of the local properties of the surface layer", Physica 28, 617 (1962); D. Henderson, L. Blum and J. L. Lebowitz, J. Electroanal. Chem. 102, 315 (1979), the contact theorem; D. Henderson, Mol. Phys. 30, 971 (1975); J. Kolafa and M. Rottner, Mol. Phys. 104, 3435 (2006); N. Clisby and B. M. McCoy, J. Stat. Phys. 122, 15 (2006), the virial coefficients B₂ to B₁₀ and estimates to B₁₈.
