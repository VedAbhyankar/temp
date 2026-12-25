# Notation and terms (editor's table)

This table is for the editor. It keeps one symbol for each quantity and one term for each concept across the book.
It is never a writing device: the prose does not refer to it, recite it or follow its order. A chapter defines a
symbol or a term where it first needs it (`docs/book/STYLE.md`); the editor checks the chapter against this table in
review.

Chapter numbers are those of `docs/book/OUTLINE.md`. "Original forms" gives how the source wrote the quantity, for
the toggle between the historical and the modern form. Paper ids are those of `docs/book/papers.json`.

## Conventions

| Item | Convention |
|---|---|
| Vectors | bold upright: **r**, **v**, **F**, **E**, **B**; components r_x, r_y, r_z in a stated basis |
| Unit vectors | **ê** with a subscript: **ê**_x, **ê**_r |
| Four-vectors | italic with an upper Greek index: x^μ, p^μ; metric signature (−, +, +, +) |
| Operators (quantum) | hat: x̂, p̂, Ĥ; bra-ket ⟨ψ|φ⟩ from Ch 52 (Dirac's notation), wave functions ψ(x, t) before |
| Time derivative | dx/dt; the dot ẋ from Ch 11 (Newton's dot), used for generalized coordinates from Ch 18 |
| Partial derivative | ∂f/∂x; ∂_μ for ∂/∂x^μ from Ch 40 |
| Units | SI throughout; a historical unit is converted with the error of the conversion where first met |
| Uncertainty | 9.80 ± 0.02 m/s² for a standard uncertainty; [9.78, 9.82] m/s² for a proven enclosure; never mixed |
| Constants | CODATA 2018 values; exact SI constants marked exact |

## Symbols

### Number, space and motion (Prologue, Part I)

| Quantity | Symbol | SI unit | Original forms | First |
|---|---|---|---|---|
| length, distance | s, d, L | m | Galileo: spatium, in punti (≈ 0.94 mm, folio 107v); Newton: "spatium descriptum" | 2 |
| time | t | s | Galileo: tempus, in "tempi" of a water clock; Newton: "tempus" | 2 |
| position | **r** | m | Descartes: (x, y) as line segments (descartes1637) | 6 |
| displacement | Δ**r** | m | — | 6 |
| velocity, speed | **v**, v = \|**v**\| | m/s | Galileo: velocitas, "gradus velocitatis"; Newton: velocitas | 5 |
| acceleration | **a** | m/s² | Galileo: "motus naturaliter acceleratus" (no symbol) | 5 |
| acceleration of free fall | g | m/s² | Huygens: the fall in the first second, 15 Paris feet 1 inch (A6) | 8 |
| angle | θ, φ | rad | degrees and arcminutes (Ptolemy, Tycho) | 3 |
| period | T | s | Kepler: "tempora periodica" (A3) | 4 |
| semi-major axis | a | m | Kepler: "distantia media" (A3) | 4 |
| radius of curvature | ρ | m | Huygens: radius of the evolute (A6) | 8 |

### Mechanics (Parts I and II)

| Quantity | Symbol | SI unit | Original forms | First |
|---|---|---|---|---|
| mass | m | kg | Newton: "quantitas materiae" (A7, Def. I) | 9 |
| momentum | **p** = m**v** | kg m/s | Buridan: impetus; Descartes: quantitas motus, size × speed; Newton: "quantitas motus" (Def. II) | 7, 9 |
| force | **F** | N | Newton: "vis impressa" (Def. IV), measured by the change of motion | 9 |
| kinetic energy | K = ½mv² | J | Leibniz: vis viva mv² (leibniz1686); Coriolis' ½mv² ("travail") | 13 |
| work | W = ∫**F**·d**r** | J | Coriolis: travail; Carnot: "puissance motrice" | 13 |
| potential energy | U | J | Lagrange's and Laplace's potential function (lagrange1773potential); Helmholtz: Spannkraft (helmholtz1847) | 13, 19 |
| gravitational potential | Φ | J/kg | Laplace: V (laplace1785); Green: "potential function" (green1828) | 19 |
| gravitational constant | G | m³/(kg s²) | Cavendish: mean density of the Earth, 5.48 (cavendish1798) | 19 |
| angular momentum | **L** | kg m²/s | Kepler's area law; Euler: moment of the quantity of motion | 10, 14 |
| torque | **τ** | N m | Archimedes: weight × arm (archimedes_planes) | 14 |
| moment of inertia, inertia tensor | I, **I** | kg m² | Euler: "momentum inertiae" (euler1765theoria) | 14 |
| angular velocity | **ω** | rad/s | Euler: the instantaneous axis and speed of rotation | 14 |
| coefficient of friction | μ | 1 | Amontons: one third of the load (amontons1699); Coulomb's tables | 15 |
| coefficient of restitution | e | 1 | Newton: ratio of rebound (A7, Scholium to the Laws) | 15 |
| spring constant | k | N/m | Hooke: "ut tensio, sic vis" (hooke1678potentia) | 17 |
| angular frequency | ω | rad/s | — | 17 |
| frequency | ν (physics), f (oscillators and engineering only) | Hz | Mersenne, Taylor: vibrations per second | 17 |
| wavelength | λ | m | Young: "length of an undulation" (D1) | 17, 32 |
| wave speed | c_s (sound), v (other waves) | m/s | Newton: velocity of pulses (A7, II.49) | 17 |
| density | ρ | kg/m³ | — | 16 |
| pressure | p | Pa | Boyle: "spring of the air", inches of mercury | 16, 23 |
| generalized coordinate | q | varies | Lagrange: ξ, ψ, φ (B5) | 18 |
| generalized velocity | q̇ | varies | Lagrange: dξ/dt | 18 |
| Lagrangian | L = K − U | J | Lagrange: T − V written as separate terms (B5) | 18 |
| action | S = ∫L dt | J s | Maupertuis: mass × speed × distance (maupertuis1744); Euler: ∫mv ds | 18 |
| canonical momentum | p = ∂L/∂q̇ | varies | Hamilton: p (B7); Lagrange: ∂T/∂ξ̇ | 21 |
| Hamiltonian | H | J | Hamilton: H (B7) | 21 |
| Poisson bracket | {f, g} | varies | Poisson: (a, b) (poisson1809) | 21 |
| Hamilton's principal function | S(q, t) | J s | Hamilton: S (B7); his characteristic function V | 21 |
| action variable | J = ∮p dq | J s | Delaunay; Sommerfeld's phase integral (E4) | 46 |

### Heat and molecules (Parts III and IV)

| Quantity | Symbol | SI unit | Original forms | First |
|---|---|---|---|---|
| temperature | T | K | Fahrenheit and Celsius degrees; Kelvin's absolute scale (kelvin1848) | 23 |
| heat | Q | J | calorie; Carnot: "calorique" (C2) | 23 |
| internal energy | U | J | Clausius: U (C7) | 24 |
| entropy | S | J/K | Clausius: S, "Verwandlungsinhalt" (C7) | 25 |
| heat capacity, specific heat | C, c | J/K, J/(kg K) | Dulong and Petit: "capacité pour la chaleur" (dulongpetit1819) | 24, 45 |
| ratio of specific heats | γ | 1 | Laplace: k (laplace1816vitesse) | 17, 24 |
| Boltzmann constant | k_B | J/K | Planck: k (E1) | 28 |
| Avogadro constant | N_A | 1/mol | Loschmidt's number per cm³ (loschmidt1865) | 30 |
| number of particles | N | 1 | — | 26 |
| number of microstates | W | 1 | Boltzmann: W, "Complexionen" (boltzmann1877) | 28 |
| Boltzmann's H | H | 1 | Boltzmann: E in 1872 (C10), H from 1895 | 28 |
| partition function | Z | 1 | Gibbs: e^{−ψ/Θ} with modulus Θ (C11) | 29 |
| mean free path | ℓ | m | Clausius: l (clausius1858) | 26 |
| diffusion coefficient | D | m²/s | Fick: k (fick1855ueber) | 22, 30 |
| thermal diffusivity | α | m²/s | Fourier: K/(CD) (C1) | 22 |

### Fields and matter (Part V)

| Quantity | Symbol | SI unit | Original forms | First |
|---|---|---|---|---|
| electric charge | q, Q | C | Coulomb: "masse électrique" (D3); esu | 31 |
| elementary charge | e | C | Millikan: e in esu (millikan1913) | 37 |
| electric field | **E** | V/m | Faraday: lines of force; Maxwell: (P, Q, R), electromotive intensity (D10) | 31, 34 |
| magnetic field | **B** | T | Maxwell: (a, b, c), magnetic induction (D10) | 33 |
| magnetic field strength | **H** | A/m | Maxwell: (α, β, γ) (D10) | 35 |
| electric potential | φ | V | Green: V (green1828); Maxwell: Ψ | 31 |
| vector potential | **A** | T m | Maxwell: (F, G, H), electrokinetic momentum (D10) | 35 |
| current | I | A | Ampère: i (D5) | 33 |
| current density | **J** | A/m² | Maxwell: (p, q, r) (D10) | 35 |
| charge density | ρ_e | C/m³ | Maxwell: e | 31 |
| resistance | R | Ω | Ohm: l (length of the reduced wire) (D6) | 33 |
| vacuum permittivity, permeability | ε₀, μ₀ | F/m, H/m | Weber and Kohlrausch's ratio c (weber1856) | 35 |
| speed of light | c | m/s (exact) | Weber's c (= √2 × today's c, weber1856); Maxwell: V (D10) | 32, 35 |
| refractive index | n | 1 | Snell, Descartes: ratio of sines | 32 |
| Poynting vector | **S** | W/m² | Poynting: product of E and H (poynting1884) | 35 |
| atomic number | Z | 1 | Moseley: N (D21) | 37 |
| Rydberg constant | R_∞ | 1/m | Rydberg: N₀ (rydberg1890); Balmer's h = 3645.6 Å (balmer1885) | 36 |

### Relativity (Part VI)

| Quantity | Symbol | SI unit | Original forms | First |
|---|---|---|---|---|
| speed as a fraction of c | β = v/c | 1 | — | 38 |
| Lorentz factor | γ = 1/√(1 − β²) | 1 | Einstein: β (R5); Lorentz: k (R3, lorentz1904) | 38, 39 |
| proper time | τ | s | Minkowski: Eigenzeit (R6) | 40 |
| spacetime interval | s² = −c²Δt² + Δx² | m² | Poincaré: x² + y² + z² − t² with c = 1 (poincare1906) | 40 |
| four-momentum | p^μ = (E/c, **p**) | kg m/s | Minkowski's "Bewegungsvektor" times m | 40 |
| relativistic momentum | **p** = γm**v** | kg m/s | Planck: γmv (planck1906); "transverse and longitudinal mass" (R5) | 39 |
| rest energy | E₀ = mc² | J | Einstein: L/V² (einstein1905traegheit) | 39 |
| metric | g_μν | 1 | Einstein–Grossmann: g_μν (einsteingrossmann1913); Riemann: ds² as a quadratic form | 41 |
| Christoffel symbol | Γ^λ_μν | 1/m | Christoffel: {gh, k} (christoffel1869transformation) | 41 |
| Riemann, Ricci tensors | R^ρ_σμν, R_μν | 1/m² | Christoffel's (gh, ki); Einstein 1915: G_im (R7) | 41 |
| stress-energy tensor | T^μν | J/m³ | Laue: T (laue1911); Einstein: T_μν | 40 |
| Schwarzschild radius | r_s = 2GM/c² | m | Schwarzschild: α (schwarzschild1916) | 41 |

### Quanta (Parts VI to IX)

| Quantity | Symbol | SI unit | Original forms | First |
|---|---|---|---|---|
| Planck constant | h, ħ = h/2π | J s | Planck: h, "elementares Wirkungsquantum" (E1); Bohr: h/2π written out (E3) | 44 |
| energy of a quantum | E = hν | J | Planck: ε = hν (E1); Einstein: R β ν / N (E2) | 44 |
| spectral energy density | u_ν(T) | J s/m³ | Planck: u; Wien: φ(λ, T) (wien1896) | 44 |
| Einstein coefficients | A, B | 1/s, m³/(J s²) | Einstein: A_m^n, B_m^n (einstein1916strahlung) | 47 |
| fine-structure constant | α ≈ 1/137 | 1 | Sommerfeld: α (E4) | 46 |
| principal, orbital, magnetic quantum numbers | n, l, m_l | 1 | Sommerfeld: n, n_φ (azimuthal) (E4); Bohr: τ | 46 |
| spin | **S**, s, m_s | J s, 1 | Pauli: "Zweideutigkeit" (Q7); Uhlenbeck–Goudsmit: spin (uhlenbeck1925) | 51 |
| wave function | ψ | varies | Schrödinger: ψ (Q4); de Broglie: phase wave | 50 |
| state vector | \|ψ⟩ | — | Dirac: ket (1939); von Neumann: φ in Hilbert space (Q11) | 52 |
| position, momentum operators | x̂, p̂ = −iħ∇ | m, kg m/s | Born–Jordan: matrices q, p (Q2); Schrödinger: (h/2πi) ∂/∂q (Q4) | 49, 50 |
| commutator | [Â, B̂] | varies | Born–Jordan: pq − qp = (h/2πi)·1 (Q2); Dirac: (iħ)⁻¹[,] as the quantum Poisson bracket (dirac1925) | 49 |
| Pauli matrices | σ_x, σ_y, σ_z | 1 | Pauli: s_x, s_y, s_z (pauli1927) | 51 |
| Dirac matrices | γ^μ | 1 | Dirac: α_1, α_2, α_3, α_4 = β (Q10) | 54 |
| density operator | ρ̂ | 1 | von Neumann: U (Q11) | 52 |
| Fermi energy | E_F | J | Sommerfeld: W_0 (sommerfeld1928) | 53 |
| coupling constants | e, g, g′, g_s | 1 | Fermi: g (M1); Yang–Mills: ε (M8) | 56, 58 |
| gauge field | A_μ, A^a_μ | varies | Weyl: φ_μ (weyl1929); Yang–Mills: b_μ (M8) | 58 |
| field strength tensor | F_μν, F^a_μν | varies | Yang–Mills: f_μν (M8) | 58 |
| Higgs field and its vacuum value | ϕ, v ≈ 246 GeV | GeV | Higgs: φ₁, φ₂ (M13) | 60 |
| lattice spacing | a | m | Wilson: a (wilson1974) | 61 |
| Hubble constant | H₀ | km/(s Mpc) | Hubble: K (hubble1929); Lemaître: v/r | 64 |

## Terms

One term per concept. The term on the left is the book's; the words on the right are not used for it, except where
the history is quoted.

| Term | First chapter | Not used for it |
|---|---|---|
| quantity (a number with a unit) | 2 | "magnitude" (kept for the size of a vector) |
| standard uncertainty | 2 | "error" (an error is the difference from the true value), "accuracy" |
| enclosure (an interval proven to hold the true value) | 2 | "error bar", "range" alone |
| least count | 2 | "precision" alone |
| ratio, proportion | 1 | — |
| vector, magnitude of a vector, component | 6 | "size" for the magnitude |
| velocity (a vector), speed (its magnitude) | 5, 6 | the two used interchangeably |
| uniformly accelerated motion | 5 | "constant acceleration" in Galileo's passages |
| inertial frame | 9 | "rest frame" for any inertial frame |
| mass (inertial, gravitational: named when the difference matters) | 9 | "weight" for mass |
| weight (a force) | 9 | — |
| momentum | 9 | "quantity of motion" except in Descartes' and Newton's passages |
| kinetic energy | 13 | "vis viva" except in the dispute |
| potential energy, potential (per unit mass or charge) | 13, 19 | the two used interchangeably |
| conservative force | 13 | — |
| moment of inertia, inertia tensor | 14 | "rotational mass" |
| constraint force | 15 | — |
| normal mode | 17 | "eigenmode" before Ch 50 |
| generalized coordinate | 18 | — |
| action (S) | 18 | "least action" for the principle of stationary action, after Ch 18 |
| phase space, configuration space | 21, 18 | the two used interchangeably |
| canonical momentum | 21 | "generalized momentum" (once, as its synonym, then not) |
| heat, work, internal energy | 23, 24 | "heat content" |
| reversible, quasi-static | 23 | the two used interchangeably |
| entropy | 25 | "disorder" |
| microstate, macrostate | 28 | "configuration" for a microstate |
| ensemble | 29 | — |
| thermodynamic limit | 29 | — |
| field | 31 | "force field" |
| line of force (in Faraday's passages), field line | 34 | — |
| displacement current | 35 | — |
| ether (in its period's passages) | 32 | "aether" except in titles |
| proper time, coordinate time | 40 | "local time" except in Lorentz's passages |
| spacetime | 40 | "space-time" except in titles |
| four-vector | 40 | — |
| equivalence principle | 41 | — |
| geodesic | 41 | — |
| curvature (Riemann, Ricci, scalar: named) | 41 | — |
| quantum (of energy), photon (from Ch 47) | 44 | "light quantum" except in Einstein's passages |
| stationary state | 46 | "orbit" for a quantum state after Ch 50 |
| wave function, state vector | 50, 52 | — |
| observable | 52 | "measurable" |
| eigenvalue, eigenstate | 50 | "allowed value" |
| spin | 51 | "intrinsic rotation" |
| entanglement | 52 | — |
| antiparticle | 54 | "hole" except in Dirac's passages |
| renormalization | 57 | — |
| gauge invariance, gauge field | 58 | — |
| spontaneous symmetry breaking | 60 | "hidden symmetry" |
| confinement, asymptotic freedom | 59, 61 | — |
