# Specification, part 4: the mathematical types, from vectors to tensors, operators and groups

Written 2026-12-02 on branch `language/part4-types`, from `origin/main` at `987a9105`, for the owner's question of
that day: whether the scene language has the forethought for vectors and tensors, operators and group theory. It
extends the specification (`docs/project/plans/language_spec.md`, cited as "the specification" with its rule ids) and
part 3 (`language_part3_kernel.md`, "the kernel's part", rules K-n; `language_part3_solving.md`, "the solving part",
rules U-n). It is a design and adds no code. Under the owner's note 163 the language has one version at a time, so
each type, keyword and production below enters the one language when its build row lands, with the migration note
163 asks of a change (section 5.1).

Rules carry the ids T-1, T-2, ... with a hyphen; the tools' rules of part 2b are T1 to T10, without one. Error codes
new here are E450 to E466 (types), E313 and E314 (names), E507 (tiers) and E860 to E863 (the run); section 5.4 lists
them. Build rows carry the prefix BM and run after part 3's rows (section 6).

The sources read for this part: the specification's sections 1.2, 1.3, 2.1 to 2.10, 3.3 and 3.4, and its rulings of
section 12.5 (note 163's among them); the kernel's part, sections P1, P2, P5 and P6; the solving part, sections 2, 3,
5 and 6; `docs/project/plans/mathematics_advanced.md`; `docs/project/mathematics_map.md`, sections 3 to 6 and 8 and
its list of what is missing; the docstrings and signatures of `mathematics/` (`quantity`, `vector`, `matrix`,
`metric`, `linear`, `calculus`, `complex_numbers`, `complex_disc`, `complex_vector`, `operators`, `spectrum`, `fft`,
`spacetime`); the physics modules the programs of section 4 need (`physics/electromagnetism/fields_that_move/retarded.py`,
`physics/quantum/atom/radial.py` and `orbital.py`, `physics/quantum/spin/spinor.py` and `pauli.py`,
`physics/quantum/thomas/groups.py`, `physics/analytical/noether.py`, `physics/relativity/general/metric.py`,
`schwarzschild.py` and `orbit.py`, `physics/relativity/special/lorentz.py`, `physics/fields/lattice/u1_lattice.py`,
`physics/fields/standard_model/ckm.py`); the registries of Tiers 1, 6, 10, 11a, 11c, 13b, 14a to 14c, 15a, 15b, 16a,
16c, 17a, 17c and 17d, listed on 2026-12-02; the bends of `simulation/bends.py`; the records `CODATA_2022`
(`physics/kinematics/records.py`), `HYDROGEN_SERIES`, `BELL_TESTS` and `MERCURY_PERIHELION`; the owner's notes 159,
163 and 164 and the coordinator's note 160.

Every number of section 4 is exact, or printed with its range as the specification's printer writes it (K3), or a
binary64 estimate labelled so. The field tensor's numbers were computed in the engine's arithmetic
(`mathematics.quantity` with `physics.electromagnetism.charge.units`) on `987a9105`; the hydrogen, spin and Mercury
numbers were computed in binary64 from the cited figures, and each build row's test reproduces its program's numbers
with their ranges.

## Contents

0. The rule for mathematics
1. The type lattice
2. Units and dimensions through tensors
3. Symmetry in programs
4. The forethought test
5. Fit with today's language
6. Build rows
7. The open decisions for the owner

## 0. The rule for mathematics

T-1. The kernel's rule (K-1) holds for mathematics as it holds for physics. A mathematical type or operation is a
primitive where its proven enclosure needs a method the language cannot state: outward rounding (A0.8), a pivot whose
range must exclude zero (A1.30, A0.11), eigenvalues counted by Sylvester's law of inertia (A14a.10), an exponential
with a remainder bound (A14a.11), a quadrature with its remainder (A15a.4). It is buildable where a definition states
it with primitives: the field tensor from E and B, a Hamiltonian from the Laplacian and a potential, the Christoffel
symbols from a metric, the representation of spin 1 from the ladder operators. A buildable object enters the prelude
as a definition (K-13), and the compiler may lower it by an intrinsic where the intrinsic's test passes (K-21).

| Object | Kind | Why |
|---|---|---|
| real quantity, angle | primitive, the kernel's type (S10) | outward rounding of every operation (A0.8) |
| complex quantity | primitive | circular arithmetic's radius (I. Gargantini and P. Henrici, *Numerische Mathematik* 18, 305 (1972)) is a method |
| space: its field, dimension, metric and the groups it carries | primitive | a declaration the checker reads |
| tensor; contraction, outer product, raising and lowering | primitive | each sum rounds outward; a symmetric tensor stores one range per pair (A1.31) |
| linear map; product, adjoint, determinant, inverse | primitive | a pivot's range must exclude zero (A1.30, A0.11) |
| spectrum of a Hermitian map; exponential of a map | primitive | Sylvester's inertia and a Taylor remainder (A14a.10, A14a.11) |
| field: a function on a space or on spacetime | primitive, the solving part's function type (U-24) | each value evaluated in the engine's arithmetic |
| gradient, divergence, curl, partial derivative | primitive | dual numbers, exact within their ranges (A5.18) |
| differential operator on a function space, with its domain | primitive | a domain and its boundary condition are a declaration |
| group, element, Lie algebra, exponential map, representation | primitive | matrices with ranges; membership proven on the ranges |
| field tensor and its dual; Hamiltonian of a particle in a potential; Pauli matrices; spin 1; the singlet; Christoffel symbols; the geodesic law | buildable | a definition over the primitives (section 1.13) |

T-2. The ladder holds for types. A type, each operation on it and each group enter at the tier whose physics first
needs them, read from the registry of the assumption the type rests on (S30). A program that uses a type above its
stated tier is refused at the type's first span (E502, the help naming the type's tier and its assumption). Where the
engine holds a type earlier than the physics of section 4 needs it (complex numbers at Tier 11d, for phasors), the
type's tier is the engine's.

T-3. A type belongs to the checker: it fixes which operations an expression admits and the dimension of every value
before the run, found bottom-up from the leaves (S10). The checker gains no inference by unification. A value whose
type its leaves do not fix (a nested literal, a function's parameter) takes its type from an annotation (T-9) or from
the slot it fills; with neither, it is refused (E451).

## 1. The type lattice

### 1.1 The order

T-4. The types are ordered by embedding: a value of a lower type stands where a higher one is wanted, and the
checker inserts the embedding and records it in the intermediate form (I1). The embeddings are these, and the
checker inserts no others:

- a count into Q(1, 0) (S14);
- Q(D, k) into C(D, k): a real quantity is a complex one whose imaginary part is exactly zero;
- V(S, D, k) is T(S; (^); D, k): a vector of the space S is a tensor of one upper index on S, the same value;
- Q(D, k) is T(S; (); D, k): a quantity is a tensor of rank 0 on any space;
- T(S; (^, _); D, k) is Lin(S → S; D, k) for a space of finite dimension, by the canonical isomorphism of S ⊗ S*
  with the linear maps of S into itself (P. R. Halmos, *Finite-Dimensional Vector Spaces*, 2nd edition, 1958);
- a spinor of spin one half is a vector of its space, C², on which SU(2) acts (section 1.8).

The join of two types is the least type both embed into; it is the type of `a + b` where a and b differ, and a sum
with no join is refused (E409, as now).

```
Count ──► Q(D, k) ──► C(D, k)                               the scalars
            ║
          T(S; (); D, k)                                     rank 0
V(S, D, k) ═ T(S; (^); D, k)        T(S; σ; D, k; sym)       any index pattern σ, declared symmetries
                 Lin(S → S′; D, k),   Lin(S → S; D, k) ═ T(S; (^, _); D, k)
Field(M, τ)            a function on the space or spacetime M with values of type τ
L2(M, μ; U) ⊂ Field(M, C(U))       Op(H → H′; D, k; domain)
Group G      Elt(G)      Alg(G)      Rep(G, S)
Error        absorbs every operation, so one fault is reported once (S10)
```

`═` joins two names of one type; `──►` is an embedding.

T-5. Every change of type that is no embedding of T-4 is a named function (`re`, `im`, `abs`, `components`,
`as_map`, `cover`, `lift`, `on_grid`), so a program shows each change of representation where it makes it (the
owner's directive: every change of representation is said explicitly).

### 1.2 Spaces

T-6. A space is a value of the kernel: a vector space with its field (real or complex), its dimension, its metric or
inner product where it has one, its charts where it is a manifold, and the groups that act on it with their
representations.

| Space | Field and dimension | Metric or inner product | Groups it carries | Tier | Assumptions |
|---|---|---|---|---|---|
| `E`, the scene's space | real, the scene's axis count N (S34) | Euclid's (A1.26), or the metric A1.3's bend gives | E(N) on places, O(N) on vectors | 1 | A1.14, A1.26 |
| `spacetime` (U-35) | real, N + 1 | Minkowski's, signature (−, +, +, +) (A13.2); under Tiers 15a to 18a the metric field of a chart (section 2) | the Poincaré group on events, the Lorentz group on vectors | 13b | A13.2, A13.4 |
| `space NAME = complex n` | complex, n | Hermitian: ⟨u, w⟩ = Σ conj(u_i) w_i (A14a.8) | the groups its `carrying` clause names | 14a | A14a.8 |
| `space NAME = L2(M, value = U)` | complex, infinite | ⟨f, g⟩ = ∫ conj(f) g dμ over M | those of M that preserve μ | 14a | A14a.1 |
| `dual(S)`, `product(S, S′)` | S's; dim S · dim S′ | S's, and the product of the two | S's (contragredient); the product of the two | S's | S's |

`E` and `spacetime` are reserved names of the scene (S2), with the scene's own frame `lab` (U-28) as their chart.
Version 1's V(n, D, k) is V(E, D, k) with n = N, and the specification's rules S13, S17 and S34 read unchanged.

T-7. A space's metric decides the products it admits. `dot(u, w)` is the space's inner product: Euclid's on `E`;
Minkowski's on `spacetime`, where the Euclidean product of two 4-vectors is refused, as
`mathematics.spacetime.minkowski` refuses it (A13.2); the Hermitian product, conjugate-linear in its first argument,
on a complex space (A14a.8). Under a bend of A1.3 to a norm with no inner product (the taxicab norm, whose unit ball is
a square), `dot`, `angle`, the raising and the lowering of an index are refused (E450), while `norm` and the distance
remain, measured by the bent metric.

```
...
axes 2
bend A1.3 taxicab
let p = (3, 4) m
let d = norm(p)
```

accepted: d is 7 m. Refused:

```
...
axes 2
bend A1.3 taxicab
let p = (3, 4) m
let c = dot(p, p)
```

```
p.scene:6:9-17: error E450: E has the taxicab metric under the bend of A1.3, and that metric has no inner product.
  help: norm(p) gives the taxicab length; a dot product needs Euclid's metric (leave the bend out).
```

### 1.3 The types, each with its syntax, operations, ranges, module and tier

The type text is the one I6 and K-14 write (`quantity N/m`, `vector m`), extended by section 5.2. The column "Module"
names the module that implements the type today, or the one planned, with the build row that writes it.

| Type | Type text | Literal and construction | Operations | Ranges proven by | Module, today or planned | Tier |
|---|---|---|---|---|---|---|
| Q(D, k), a real quantity | `quantity U` | `20 m`, `45 deg`, `2 m +- 1 mm` | S11; `sqrt`, `sin`, `exp`, ... (S17) | outward rounding (A0.8) | `mathematics/quantity.py` | 0 |
| C(D, k), a complex quantity | `complex U` | `3 V + 4i V`, `complex(3 V, 4 V)`, `phasor(5 V, 30 deg)` | `+ − * /`, `conj`, `re`, `im`, `abs`, `arg`, `expi`, `exp` | rectangles at 11d (A11.58); discs at 14a, circular arithmetic (A14a.7) | `mathematics/complex_numbers.py`, `complex_disc.py` | 11d |
| V(S, D, k), a vector | `vector in S U` | `(3, 4) m` in E; in another space by annotation (T-9) | S13; `dot`, `norm`, `cross` (n = 3), `angle`, `outer`, the group action | each component a range; `dot` and `norm` by the space's metric (T-7) | `mathematics/vector.py`; `spacetime.FourVector`; `complex_vector.ComplexVector` | 1 (E), 13b (spacetime), 14a (complex) |
| T(S; σ; D, k; sym), a tensor | `tensor (^, _) on S U [symmetric] [antisymmetric]` | an annotated nested literal; `outer(u, w)`; `delta(S)`; `metric(S)`; `levi_civita(S)`; a definition (`field_tensor`) | index expressions with summation (T-14); `contract`, `outer`, `raise`, `lower`, `trace`, `sym`, `antisym`, `hodge`, `transform` | each component a range; a symmetric pair stored once (A1.31); an antisymmetric diagonal exactly zero | `mathematics/tensor.py` (BM3); `physics/rotation/space.py` `InertiaTensor` today | 6 (rank 2 on E, A6.15); 13b (variance with a metric); 15b (charts of mixed units) |
| Lin(S → S′; D, k), a linear map | `map S to S′ U` | `matrix((1, 0), (0, 1)) kg m^2`; `identity(S)`; `diag(...)`; `outer(u, w)` | apply `M * v`; compose `M * N`; `transpose`, `adjoint`, `det`, `inverse`, `trace`, `commutator`, `anticommutator`, `kron`, `exp`, `spectrum`, `is_hermitian`, `is_unitary` | entries ranges or discs; pivots excluding zero (A1.30); spectrum by inertia (A14a.10); exponential with its remainder (A14a.11) | `mathematics/matrix.py` (real, A1.29); `mathematics/operators.py`, `spectrum.py` (complex) | 1 (real, on E); 14a (complex) |
| Spinor of spin one half | `vector in Spin` with `Spin` carrying `spin(1/2) of SU(2)` | `spinor(1, 0)`, `spin_up(along = n)` | the SU(2) action; `inner`, `probability`, `expectation`; `kron` for two spins | discs (A14a.8); the norm's range holding one | `physics/quantum/spin/spinor.py` (floats, NORM_TOLERANCE) moved onto `complex_vector` (BM15) | 14c |
| Dirac spinor | `vector in Dirac` with `Dirac` carrying `dirac of SL2C` | `dirac_spinor(...)` | the SL(2, C) action; the gamma matrices as maps | discs | `physics/quantum/relativistic/dirac.py` (one axis); the Clifford algebra planned (BM17) | 16a |
| Field(M, τ), a field | `field of τ on M` | part 3's `function` with a parameter of M's places (U-24); `grid_field(G, ...)` from a grid | evaluation `f(x)`; `grad`, `div`, `curl`, `laplacian`, `partial[_mu]`, `nabla[_mu]`; pointwise algebra | closed form: each value in the engine's arithmetic; grid: the grid's declared error (A11.35 to A11.39, A14a.1) | `mathematics/calculus.py` (`gradient`, `divergence`, `curl`, Tier 5); grid fields in `physics/` (yee.py, waves/grid.py), a shared type planned (BM13) | 5 (closed form on E); 11c (grids); 13b (on spacetime); 15b (on a chart) |
| L2(M, μ; U), a function space | `space NAME = L2(M, value = U)` | its elements are fields of complex value U with a finite norm | `inner`, `norm`, `on_grid`, `expectation` | the norm by quadrature with its remainder, or the grid's sum (A14a.1) | `mathematics/complex_vector.py` (the grid's finite space); the infinite space planned (BM13) | 14a |
| Op(H → H′; D, k; domain), an operator | `map H to H′ U`, the domain the boundary of H's block | `laplacian`, `partial(axis)`, `multiply(f)`, `-i hbar grad`; sums and products of these | apply; compose; `adjoint`; `commutator`; `spectrum(A, sector =, above =, below =)`; `eigenstate` | the matrix of the grid or basis: inertia counts (A14a.10); the continuum: the grid's error, estimated (A14b.5, A14b.11) | `physics/quantum/waves/grid.py` (`hamiltonian`), `physics/quantum/atom/radial_l.py`; differential operators as objects planned (BM14) | 14a |
| Group G | `group` | `SO(3)`, `SU(2)`, `U(1)`, `Lorentz`, `SL2C`, `SU(3)`, `Euclidean(N)`, `Galilei`, `Poincare`, `cyclic(n)`, `dihedral(n)`, `parity`, `time_reversal` | `dim`, `generators`, `cover` | exact (a group is a name with a table) | `physics/quantum/thomas/groups.py` (`SO3`, `Lorentz`) moved to `mathematics/groups.py` (BM5) | 6 (SO(2), SO(3)); 10 (the scene's symmetries, finite groups); 13b (Lorentz); 14c (SU(2)); 16a (SL(2, C)); 17c (U(1) links); 17d (SU(3)) |
| Elt(G), a group element | `element of G` | `rotation(60 deg, about = (0, 1, 0))`, `boost(v)`, `translation(d)`, `time_shift(t)`, `phase(a)`, `exp(X)` | `g * h`, `inverse(g)`, `g * x` (the action), `cover(g)`, `lift(R, sign = 1)` | its matrix in a representation, membership proven: RᵀR = 1 and det R = 1 within their ranges | `groups.py`; `physics/rotation/space.py` `Quaternion` (Tier 6) | the group's |
| Alg(G), a Lie algebra element | `algebra of G` | `generator(SU(2), 3)`, `theta * J[3]` | `+`, scaling, `bracket(X, Y)`, `exp(X)` | matrices with ranges; the exponential with its remainder (A14a.11) | planned (BM15) | 14c |
| Rep(G, S), a representation | `rep of G on S` | `spin(1/2)`, `spin(1)`, `defining(G)`, `adjoint(G)`, `vector_rep(Lorentz)`, `dirac`, `trivial` | `dim`, `character`, `kron` of two, `decompose` (Clebsch and Gordan) | exact rationals for the coefficients of SU(2) | planned (BM15, BM16) | 14c |

### 1.4 Scalars, real and complex

T-8. A complex quantity C(D, k) has one dimension and one angle exponent for both parts: `3 V + 4i V` is C(V, 0), and
`3 V + 4i A` is refused (E409). The imaginary literal is a number followed at once by `i` (`4i`, `0.5i`, section
5.1). Its operations:

| Expression | Requires | Type |
|---|---|---|
| z + w, z − w | z, w : C(D, k) | C(D, k) |
| z · w, z / w | z : C(D₁, k₁), w : C(D₂, k₂); w's range excludes 0 for `/` (A14a.7) | C(D₁D₂, k₁ + k₂), C(D₁/D₂, k₁ − k₂) |
| `conj(z)`, `re(z)`, `im(z)`, `abs(z)` | z : C(D, k) | C(D, k), Q(D, k), Q(D, k), Q(D, k) |
| `arg(z)` | z : C(D, k), its range excluding 0 (E406) | Q(1, 1) |
| `expi(θ)` | θ : Q(1, 1) | C(1, 0) |
| `exp(z)` | z : C(1, 0) | C(1, 0) |

`expi` takes an angle and `exp` a dimensionless number, as `sin` and `exp` do (S17, D6): `expi(omega * t)` with ω in
rad/s is accepted, and `exp(i * omega * t)` is refused at the product (E405), with the help naming `expi`.

The engine holds a complex range two ways: a rectangle of two quantities (`mathematics.complex_numbers.Complex`, Tier
11d, A11.58) and a disc (`mathematics.complex_disc.ComplexDisc`, Tier 14a, A14a.7). The language has one complex type.
From Tier 14a a value is held as a disc; a rectangle becomes the disc that circumscribes it, and the change is
recorded with its widening, a factor of at most √2 in the radius (the half-diagonal of a square against its half-side).

### 1.5 Vectors of any space

T-9. A typed `let` states its type: `let NAME : TYPE = EXPR` (section 5.2). The annotation is a claim the checker
proves from the expression's synthesised type (E452 where the two differ), and it is the one way a nested literal or
a literal of a space other than E gets its type. Version 1's `(3, 4) m` is V(E, m, 0), as now. In another space:

```
...
tier 13b
axes 3
spacetime minkowski
let u: vector in spacetime m/s = (374740572.5, 224844343.5, 0, 0) m/s
let speed_check = dot(u, u)
```

u is the 4-velocity γ(c, v) of a body at 0.6 c, γ = 1.25 exact; its components are exact. `dot(u, u)` is
Minkowski's: −(374 740 572.5)² + 224 844 343.5² = −89 875 517 873 681 764 m²/s², which is −c² exactly (c = 299 792
458 m/s, A13.1), and the checker's evaluation gives it with the range of one rounding.

S13's operations hold for every space; two vectors of different spaces in one operation are refused (E453, naming
both spaces), as two counts of axes are (E410). S34's axis count N is read from the vectors of E alone; a vector of
spacetime has N + 1 components, and one of a declared space the dimension its declaration gives.

### 1.6 Tensors

T-10. A tensor T(S; σ; D, k; sym) has a space S, an index pattern σ (a sequence of `^` for an upper index and `_` for
a lower one; its length is the rank r), a base unit (D, k) (section 2) and a set of declared symmetries over pairs of
its indices. Its components are n^r ranges, n the dimension of S, each with the unit section 2's factor rule gives.
The type text is `tensor (_, _) on spacetime T antisymmetric`.

T-11. A symmetric pair of indices is stored once, so the tensor is symmetric exactly and needs no check at the run: a
literal or a computed value whose (i, j) and (j, i) ranges overlap is stored as their common range (A1.31's agreed
range, `mathematics.matrix._agreed`), and one whose ranges do not overlap is refused (E454). An antisymmetric pair
stores the components above the diagonal; its diagonal is exactly zero, and a literal whose diagonal range excludes
zero, or whose (i, j) and −(j, i) ranges do not overlap, is refused (E454).

T-12. A tensor is built by a nested literal under an annotation, by a function of the table or by a definition:

| Construction | Gives | Tier |
|---|---|---|
| `let I: tensor (_, _) on E kg m^2 symmetric = ((2, 0, 0), (0, 2, 0), (0, 0, 1)) kg m^2` | a literal; the unit after the outer parenthesis multiplies every component, as G12's does | 6 |
| `outer(u, w)` | u ⊗ w, pattern the concatenation of the two | 6 |
| `delta(S)` | the identity, pattern (^, _), exact | 6 |
| `metric(S)`, `inverse_metric(S)` | g, pattern (_, _), and g⁻¹, pattern (^, ^), symmetric | 6 on E (δ), 13b on spacetime (η), 15b on a chart |
| `levi_civita(S)` | ε, rank n, antisymmetric in every pair; a pseudo-tensor, changing sign under a reflection (A1.27) | 6 |
| `inertia(shape, mass = m, about = p)` in three axes | the inertia tensor of the solving part's U-23 | 6 |
| `field_tensor(E, B)` | the electromagnetic field tensor, a prelude definition (section 4.1) | 13b |

T-13. The named operations on tensors, each with its check:

| Operation | Requires | Gives |
|---|---|---|
| `contract(T, i, j)` | index i upper and index j lower, both of S (E455 for two lower or two upper, E453 for two spaces) | rank r − 2 |
| `outer(T, W)` | T and W of one space | pattern σ_T σ_W, unit U_T U_W |
| `raise(T, i)`, `lower(T, i)` | S has a metric (T-7, E450) | the pattern with index i changed; the base unit divided or multiplied by the metric's unit (T-26) |
| `trace(T)` | pattern (^, _) | rank 0 |
| `sym(T)`, `antisym(T)` | rank 2, both indices of one variance | the symmetric or antisymmetric part, declared |
| `hodge(T)` | S has a metric and an orientation (A1.27); T antisymmetric of rank p | antisymmetric of rank n − p |
| `transform(T, by = g)` | g : Elt(G), with G acting on S (T-22) | T with ρ(g) on each upper index and ρ(g⁻¹)ᵀ on each lower one |
| `T[_0, _1]` | integer indices below n | the component, a quantity with its unit (T-17) |

T-14. An index expression writes a tensor by its components, in the notation of the theory. An index list follows a
name: `F[_mu, _nu]`, `F[^mu, ^nu]`, `u[^mu]`. A name after `^` or `_` that is no integer is an index variable, bound in
the statement where it stands. The rules:

1. A product of indexed factors sums over each index variable that appears twice, once upper and once lower
   (Einstein's convention: A. Einstein, *Annalen der Physik* 49, 769 (1916), section 5). The pair must belong to one
   space (E453).
2. A variable that appears twice with one variance is raised or lowered by the space's metric, and the checker
   records each metric it inserts: `F[_mu, _nu] * F[^mu, ^nu]` reads F's stored pattern (_, _) at its second
   occurrence through two factors of g⁻¹. Where the space has no metric, the expression is refused (E450).
3. A variable may appear at most twice in one product (E455), and one that shadows a declared name is refused
   (E313).
4. The free variables of each term of a sum, with their variances, are the same (E456), and they are the free
   variables of the statement's left-hand side, in its order: `let G[_mu, _nu] = ...`.
5. A derivative operator takes an index: `partial[_mu](A[_nu])`, `nabla[_mu](V[^nu])`. `partial` adds a lower index
   and divides each component's unit by the coordinate's unit; `nabla` does the same with the chart's connection
   (section 2.4).

```
...
tier 6
axes 3
let I: tensor (_, _) on E kg m^2 symmetric = ((2, 0, 0), (0, 2, 0), (0, 0, 1)) kg m^2
let omega: vector in E rad/s = (0, 0, 3) rad/s
let L[_i] = I[_i, _j] * omega[^j]
```

accepted: L = (0, 0, 3) kg m² rad/s, the matrix product of the inertia tensor and ω. Refused, a repeated index of one
variance in a space whose metric the checker would insert, written where the program means a matrix product of two
lower indices:

```
...
let L[_i] = I[_i, _j] * I[_j, _k]
```

```
l.scene:3:13-33: error E456: the free indices of the right-hand side are _i, _k, and the left-hand side names _i.
  help: write let L[_i, _k] = ..., or contract _k with another factor.
```

### 1.7 Linear maps and matrices

T-15. A linear map Lin(S → S′; D, k) maps a vector of S with unit D₀ to a vector of S′ with unit D·D₀ (the unit of a
map multiplies). A matrix literal `matrix((1, 0), (0, 1)) kg m^2` is a map of E to E, each row a vector of S′'s
components, every entry of one dimension (A1.29). A map's product with a vector, `M * v`, is the action; S13's refusal
of a product of two vectors stands (E404), and the map stands on the left. `M * N` is composition, where N's target is
M's source (E453). The map's operations:

| Operation | Requires | Gives |
|---|---|---|
| `M * v` | v : V(S, D₀, k₀) | V(S′, D·D₀, k + k₀) |
| `M * N` | N : Lin(S″ → S), M : Lin(S → S′) | Lin(S″ → S′), units multiplied |
| `transpose(M)`, `adjoint(M)` | real; complex with an inner product | Lin(S′ → S) |
| `det(M)`, `trace(M)` | S = S′ | Q(Dⁿ, nk), Q(D, k) (A1.30) |
| `inverse(M)` | S = S′, each pivot's range excluding zero (A0.11) | Lin(S → S; D⁻¹, −k) |
| `commutator(A, B)`, `anticommutator(A, B)` | A, B : Lin(S → S) | Lin(S → S; D_A D_B, k_A + k_B) |
| `kron(A, B)` | maps of S₁ and S₂ | a map of `product(S₁, S₂)` |
| `exp(A)` | A dimensionless, k = 0 (A14a.11) | Lin(S → S; 1, 0), with its remainder bound |
| `spectrum(A, above = a, below = b)` | A Hermitian (`is_hermitian`, A14a.10); a and b of A's unit | a list of eigenvalue enclosures, each with its multiplicity, counted by inertia |
| `is_hermitian(A)`, `is_unitary(A)` | A : Lin(S → S) on a space with an inner product | proven, refused, or undecided where a range holds the boundary (E406) |

The engine holds real maps as `mathematics.matrix.Matrix` (Tier 1, A1.29) and complex ones as
`mathematics.operators.Operator` (Tier 14a, A14a.9), with `spectrum.eigenvalue_enclosures` and `spectrum.evolution`
for the spectrum and the exponential. A tensor of pattern (^, _) and a map of S into S are one value (T-4); the
inertia tensor of section 1.6 maps ω to L by either spelling, `I * omega` or `I[_i, _j] * omega[^j]`, and on E with
Euclid's metric the two give the same components.

### 1.8 Spinors

T-16. A spinor of spin one half is a vector of a complex space of dimension 2 that carries the representation
`spin(1/2)` of SU(2): `space Spin = complex 2 carrying spin(1/2) of SU(2)`. A rotation of SO(3) does not act on it;
an element of SU(2) does, and its image in SO(3) under the two-to-one map `cover` is the rotation of space it
represents (section 1.11). A Dirac spinor is a vector of a complex space of dimension 4 that carries the
representation `dirac` of SL(2, C), the double cover of the Lorentz group (Tier 16a; the group and its action are
missing from the engine today, `mathematics_map.md` rows 25 and 26). A spin state's amplitudes are dimensionless; a
spinor field of a particle in three axes has the unit m^(−3/2) of section 1.10.

### 1.9 Fields

T-17. A field Field(M, τ) is a function from the places of M (E, or spacetime's events in a chart) to values of type
τ: a quantity, a vector, a tensor or a spinor. A closed-form field is the solving part's `function` with a parameter of
M's place type (U-24). A grid field is the engine's array on a grid with the grid's declared error (A11.35 to A11.39 for
the Yee grid, A14a.1 for the wave function's grid), built by `grid_field(G, ...)`; the language has one field type, and
the representation (closed form or grid) is recorded in the type, so that a reading of a grid field carries the grid's
error and the record labels it.

The derivative operators of a field, each a named function (the owner's rule: the operators the theory uses are named
functions, used wherever they apply):

| Operator | Takes | Gives | Unit of each component |
|---|---|---|---|
| `grad(f)` | a scalar field Q(D, k) | a field of covectors, pattern (_) | D/u_μ (section 2) |
| `div(F)`, `curl(F)` | a vector field on E; `curl` needs N = 3 | a scalar field; a vector field | D/m |
| `laplacian(f)` | a scalar field on E | a scalar field | D/m² |
| `partial[_mu](T)` | a tensor field on a chart | one lower index more | [T]/u_μ |
| `nabla[_mu](T)` | a tensor field on a chart with a metric | one lower index more | [T]/u_μ |

`grad`, `div` and `curl` of a closed form are taken by dual numbers in `mathematics.calculus` (Tier 5, A5.18), exact
within their ranges; on a grid by the grid's differences, with the truncation the grid declares.

### 1.10 Function spaces and operators

T-18. A function space `space H = L2(M, value = U)` is the space of fields of complex value U on M whose norm is
finite, with ⟨f, g⟩ = ∫ conj(f) g dμ, μ the volume of M (m^N on E). The value unit is stated, and the checker computes
the unit of ⟨f, f⟩, U² m^N; a state that the program calls normalised (`normalised` in the space's block) needs U² m^N
= 1, so U = m^(−N/2): m^(−3/2) in three axes and m^(−1/2) on a line (E457 otherwise). The half-integer exponent is the
checker's (section 2.6).

An operator Op(H → H′; D, k; domain) is a linear map between function spaces with a stated domain. The domain is part
of the operator: a differential operator is unbounded, and its adjoint, its Hermitian property and its spectrum depend
on the boundary condition (M. Reed and B. Simon, *Methods of Modern Mathematical Physics*, volume I, 1972, chapter
VIII). The domain is the function space's: its block states one boundary condition, of those the engine holds, and
every operator on the space takes it:

| Boundary | Meaning | Assumption |
|---|---|---|
| `boundary wall at L` | ψ = 0 one spacing beyond the box of half-width L | A14a.3 |
| `boundary periodic over L` | ψ periodic with period L | A14a.12, A16a.3 |
| `boundary decays beyond R` | the bound state truncated at R, its tail bounded or estimated | A14b.4 |

The operators of the table: `laplacian` (on L2 of E), `partial(axis)`, `multiply(f)` for a field f (a multiplication
operator), and the prelude's `momentum = -1i * hbar * grad`. Their sums, products by quantities and compositions are
operators on the same space, with its domain. The checker proves an operator Hermitian from its parts: `laplacian` and
`partial(axis)` times `1i` are symmetric on each domain of the table, since the boundary terms of the integration by
parts vanish there; `multiply(f)` is symmetric for a real f; a real multiple of a symmetric operator and a sum of two
are symmetric. A Hermitian claim or a spectrum of an operator on a space with no boundary is refused (E458).

`spectrum(H, above = a, below = b)` returns the eigenvalues of H in [a, b] with their multiplicities, as a list of
ranges in increasing order, read by an index, `[1]` the lowest (G14). `spectrum(H, sector = spin(l), above = a, below
= b)` restricts H to the part of H's space that carries the representation `spin(l)` of a group H commutes with
(section 3.2; E466 where no `symmetry` statement proves one), by Schur's lemma; for a particle in a central potential
this is the radial equation for the angular momentum l (A14b.5). `eigenstate(H, level = k, sector = ...)` returns the k-th
eigenvector, normalised, with its sign fixed by the convention its row states (the radial function positive near the
origin, `physics/quantum/atom/orbital.py`).

The engine computes the spectrum of a matrix with proven enclosures (A14a.10, `mathematics.spectrum`), and the
continuum operator's spectrum through a grid or a basis. The map from the continuum to the grid is named, `on_grid(H,
G)`, and its error is recorded beside each eigenvalue: proven where the grid's error has a proven bound, labelled
estimated where it is a Richardson estimate (A14b.11) or a node-counting shoot (A14b.5). An answer read from a
spectrum carries both labels: the matrix's eigenvalue proven, the continuum's estimated.

### 1.11 Groups, their algebras and representations

T-19. A group is a value with a name and a table: its dimension, its generators, its multiplication, its
representations and the spaces it acts on. Elements are built by the group's constructors and composed by `*`:

```
...
tier 14c
let R = rotation(90 deg, about = (0, 0, 1), group = SO(3))
let U = rotation(90 deg, about = (0, 0, 1), group = SU(2))
let X = 90 deg / 1 rad * generator(SU(2), 3)
compare exp(X) with U
compare cover(U) with R
```

`rotation(θ, about = n, group = G)` builds the element of G that turns by θ about the unit vector n (A1.28: n away
from zero); G defaults to SO(N), N the scene's axes. In SO(3) it is Rodrigues's matrix; in SU(2) it is exp(−iθ n·σ/2), with σ the Pauli matrices and θ read in
radians. `generator(SU(2), k)` is −iσ_k/2, an element of the Lie algebra su(2), and `exp` maps the algebra to the
group with its remainder bound (A14a.11). `cover` is the two-to-one map SU(2) → SO(3), R_ij = ½ tr(σ_i U σ_j U†).
`lift(R, sign = 1)` chooses one of the two elements of SU(2) over R; the sign is the program's choice, since the
map has two values.

T-20. A group element's membership is proven on its ranges: an element of SO(3) has RᵀR − 1 and det R − 1 holding
zero, as `physics/quantum/thomas/groups.py` checks them against LORENTZ_TOLERANCE (A16c.1); an element of SU(2) has
U†U − 1 and det U − 1 holding zero. A construction whose ranges exclude one of these is refused (E459). The groups and
the tiers that introduce them:

| Group | Elements built by | Acts on | Tier | Assumption |
|---|---|---|---|---|
| SO(2), SO(3), O(N) | `rotation`, `reflection` | E's vectors | 6 | A6.17, A1.27 |
| Euclidean(N), Galilei | `translation`, `rotation`, `time_shift`, `galilean_boost` | E's places; the scene's laws | 10 | A10.6 |
| cyclic(n), dihedral(n), parity, time_reversal, hyperoctahedral(N) | `rotation` by 360°/n, `reflection`, `parity`, `time_reversal` | E's places and vectors | 10 | A10.6 |
| Lorentz, Poincaré | `boost`, `rotation`, `translation` | spacetime's vectors and events | 13b | A13.4 |
| SU(2) | `rotation(..., group = SU(2))`, `exp` | spin spaces, through `spin(j)` | 14c | A14c.1 |
| SL(2, C) | `boost(..., group = SL2C)`, `exp` | Dirac spinors | 16a | A16c.1 for the composition of boosts |
| U(1) | `phase(a)` | a complex space; the lattice's links | 14a (a state's phase), 17c (links) | A14a.8, A17c.2 |
| SU(3) | `exp` of its eight generators | flavour and colour spaces | 17d | A17d.12 |

T-21. A representation Rep(G, S) is a homomorphism of G into the invertible maps of S. The representations of the
table: `trivial`; `defining(G)`; `adjoint(G)`; `spin(j)` of SU(2) for j a half-integer, of dimension 2j + 1 (j is written as an
integer or an integer over 2, `spin(1/2)`, `spin(1)`, `spin(3/2)`, and read exactly; a slot of this kind refuses a
decimal, E412); `vector_rep(Lorentz)`; `dirac` of SL(2, C). A space
declares the representations it carries with `carrying`. `kron(ρ₁, ρ₂)` is the representation on the product space,
and `decompose(kron(spin(1/2), spin(1/2)))` gives `spin(0) + spin(1)` with the Clebsch–Gordan coefficients as exact
rationals under a square root (the addition of spins; `mathematics_map.md` row 27, missing today).

### 1.12 The action of a group on a type

T-22. `g * x` is the action of the element g on the value x, typed by this table; the checker finds the representation
from x's space, and refuses an action of a group the space does not carry (E460):

| x | g * x | Units |
|---|---|---|
| a place of E (an affine point) | R x + d for g = (R, d) in Euclidean(N) | unchanged |
| a vector of E | R x: a translation leaves a velocity unchanged | unchanged |
| a tensor of S | ρ(g) on each upper index, ρ(g⁻¹)ᵀ on each lower index | unchanged (g is dimensionless) |
| a field f on M | (g · f)(p) = ρ(g) f(g⁻¹ p) | unchanged |
| a vector of a space carrying ρ of G | ρ(g) x | unchanged |
| a pseudo-tensor (ε, the cross product, B) | as a tensor, times det R | unchanged |

Every element of the table's groups is dimensionless, so an action keeps units; the checker proves it once per
group. A rotation of SO(3) acting on a spinor is refused:

```
...
tier 14c
space Spin = complex 2 carrying spin(1/2) of SU(2)
let up: vector in Spin = spinor(1, 0)
let R = rotation(360 deg, about = (0, 1, 0), group = SO(3))
let turned = R * up
```

```
spin.scene:7:14-19: error E460: Spin carries SU(2), and R is an element of SO(3); SO(3) has no representation of
  spin one half.
  help: lift the rotation to SU(2): lift(R, sign = 1) * up; the two lifts differ by the sign of the state.
```

### 1.13 The prelude's mathematics

The buildable objects of T-1 are definitions in the form of K-13. Two of them, to show the form at work on types:

```
define field_tensor "field_tensor(<E>, <B>)"
  slot E: vector in E V/m
  slot B: vector in E T
  as
    let result: tensor (_, _) on spacetime T antisymmetric = ((0, -E.x / c, -E.y / c, -E.z / c), (E.x / c, 0, B.z, -B.y), (E.y / c, -B.z, 0, B.x), (E.z / c, B.y, -B.x, 0))

define christoffel "christoffel(<g>)"
  slot g: metric
  as
    let result[^l, _m, _n] = 1/2 * inverse_metric(g)[^l, ^s] * (partial[_m](g[_s, _n]) + partial[_n](g[_s, _m]) - partial[_s](g[_m, _n]))
```

The first fixes the sign convention: x⁰ = ct, the signature (−, +, +, +), A_μ = (−φ/c, A), so F_{0i} = −E_i/c and
F_ij = ε_ijk B_k. Its components are all in teslas, since E/c is (V/m)/(m/s) = V s/m² = T; a definition that wrote E.x
in place of E.x / c is refused at its own check (K-16) with E461, section 2.2. The second is the Levi-Civita
connection of a metric (Misner, Thorne and Wheeler, *Gravitation*, 1973, equation 8.24b); the result is no tensor, and
section 2.4 gives its type. A definition whose form is a call, `"name(<a>, <b>)"`, defines a function of the function
table; its body ends with `let result`, the value the call returns. The slot type `metric` is the metric of
whatever chart a use passes, and the body is checked once with that chart's coordinate units as symbols (T-40).

## 2. Units and dimensions through tensors

### 2.1 Charts and the units of their coordinates

T-23. A chart of a space names its coordinates, each with a unit. E's chart `lab` has (x, y, z) in m. Spacetime's
`lab` has (ct, x, y, z), every component in metres, as `mathematics.spacetime` holds an event. A chart the program
declares states each coordinate's unit:

```
chart Sch on spacetime = (ct: m, r: m, theta: rad, phi: rad)
```

Write u_μ for the unit of the coordinate x^μ, an element (D_μ, k_μ) of the checker's group of dimensions and angle
exponents: (m, 0) for ct and r, (1, 1) for θ and φ. A coordinate's name is bound inside the chart's block and in the
index expressions that read the chart; a coordinate that shadows a declared name is refused (E314).

### 2.2 The factor rule

T-24. A tensor has one base unit U, the same in every chart, and the unit of its component with upper indices μ₁ ...
μ_p and lower indices ν₁ ... ν_q is

    [T^{μ₁...μ_p}_{ν₁...ν_q}] = U · u_{μ₁} ··· u_{μ_p} · u_{ν₁}⁻¹ ··· u_{ν_q}⁻¹.

The derivation. A tensor is one geometric object, T = T^{μ...}_{ν...} ∂_μ ⊗ ... ⊗ dx^ν ⊗ ..., and the coordinate
differential dx^ν carries the unit u_ν while the derivative ∂_μ carries u_μ⁻¹. Giving the object the unit U, each
term's unit is [T^{μ...}_{ν...}] · Π u_μ⁻¹ · Π u_ν = U, which is the rule. It holds in every chart with one U: under
a change of chart x → x′, T′^α_β = (∂x′^α/∂x^μ)(∂x^ν/∂x′^β) T^μ_ν; the factor ∂x′^α/∂x^μ has the unit u′_α/u_μ and
∂x^ν/∂x′^β has u_ν/u′_β, so each term of the sum over μ and ν has the unit (u′_α/u_μ)(u_ν/u′_β) · U u_μ u_ν⁻¹ =
U u′_α u′_β⁻¹. Every term of the sum has that one unit, so the sum is well typed by S11's rule, and the new
components obey the rule with the same U. The argument for any rank repeats it index by index.

The checker therefore stores a tensor's base unit and pattern, and computes any component's unit in a number of steps
proportional to the rank. The unit written in a tensor's type text is the unit of its components in the space's own
chart, where every coordinate has the one unit u₀ (m, in E and in spacetime's `lab`); the base unit is that unit times
u₀^(q − p). The field tensor's type text `tensor (_, _) on spacetime T` gives the base unit T m², the weber: F is a
2-form, and its integral over a surface is a magnetic flux, measured in webers. The checker reads the units of a
literal's components against the rule, and refuses a component whose unit differs (E461):

```
...
tier 13b
spacetime minkowski
let F: tensor (_, _) on spacetime T antisymmetric = ((0, -1 V/m, 0, 0), (1 V/m, 0, 0, 0), (0, 0, 0, 0), (0, 0, 0, 0))
```

```
f.scene:5:58-63: error E461: the component F[_0, _1] is in V/m, and the factor rule asks T: the base unit T m^2
  times m^-1 for each of the two lower indices, the chart lab giving ct and x in m.
  help: divide the electric field by c: -1 V/m / c is -3.3356409519815204e-9 T.
```

### 2.3 Contraction, raising and lowering

T-25. A contraction pairs one upper and one lower index of one space. In each term of its sum the factors u_μ and
u_μ⁻¹ cancel, so every term has one unit. A pair of two lower indices has terms of unit u_μ⁻², which differ from term
to term in a chart of mixed units, so S11's rule refuses the sum; in a chart of one unit the sum is typed and its
value changes with the chart. The checker refuses it in every chart (E455), and an index expression inserts the
metric where it can (T-14). The variance rule is the unit rule's consequence in a chart of mixed units: the trace
g_μμ summed with two lower indices in Sch would add 1 + 1 + m² rad⁻² + m² rad⁻².

T-26. The metric g is a symmetric tensor of pattern (_, _) whose base unit U_g is the unit of the line element:
ds² = g_μν dx^μ dx^ν is in U_g, m² by default (a proper length squared); a program may state another, s² for a
proper time squared, in the chart's `metric` property (section 5.2). Lowering an index multiplies a tensor's base unit
by U_g, and raising divides it by U_g. In a space's own chart, where each coordinate has the unit u₀ and U_g = u₀²,
each component of g is dimensionless and a component keeps its unit when its index is raised or lowered: Euclid's δ in
E, Minkowski's η = diag(−1, 1, 1, 1) in spacetime's `lab`, so the vectors of version 1 keep their units. In a chart of
mixed units the components change unit one by one. In Sch, for the 4-velocity u^μ = dx^μ/dτ (base unit s⁻¹):

| μ | x^μ | u_μ | [g_μμ] | [u^μ] | [u_μ] = [g_μμ][u^μ] |
|---|---|---|---|---|---|
| 0 | ct | m | 1 | m/s | m/s |
| 1 | r | m | 1 | m/s | m/s |
| 2 | θ | rad | m² rad⁻² | rad/s | m² rad⁻¹ s⁻¹ |
| 3 | φ | rad | m² rad⁻² | rad/s | m² rad⁻¹ s⁻¹ |

The contraction u^μ u_μ = g(u, u) has the unit m²/s² in each of its four terms, and equals −c² for a body's
4-velocity. The checker makes these checks with exact rational arithmetic on the exponents before the run, and none of
them costs the run anything.

### 2.4 Derivatives and the connection

T-27. `partial[_mu](T)` adds a lower index, and each component's unit is divided by u_μ; the base unit is unchanged.
The Christoffel symbols Γ^λ_μν of a chart's metric have the pattern (^, _, _) and the component units u_λ/(u_μ u_ν),
base unit 1; Γ^r_φφ = −(r − r_s) sin²θ is in m rad⁻². They are no tensor: under a change of chart they gain the term
(∂x′^λ/∂x^σ)(∂²x^σ/∂x′^μ ∂x′^ν). Their type is Conn(C), C the chart, and every value computed from a connection
outside `nabla` is chart-bound: its record names the chart, an `ask` of it prints the chart beside the value, and a
comparison or a sum of two chart-bound values of two charts is refused (E462). `nabla[_mu](T)` is a tensor: the
connection's terms make up for the partial derivative's change under a change of chart, so its result is bound to no
chart. The Riemann tensor R^ρ_σμν = ∂_μ Γ^ρ_νσ − ∂_ν Γ^ρ_μσ + Γ^ρ_μλ Γ^λ_νσ − Γ^ρ_νλ Γ^λ_μσ is a tensor of base unit
1 and pattern (^, _, _, _), antisymmetric in its last pair (Misner, Thorne and Wheeler, equation 11.12), a prelude
definition over the primitives.

### 2.5 Angles along coordinates

T-28. An angle is a kind of its own (D6), so a component along an angular coordinate carries the angle exponent the
factor rule gives: a covector's component along φ is per radian. The angular momentum per unit mass along a geodesic,
u_φ, is in m² rad⁻¹ s⁻¹; a program reads it in m²/s by writing `u[_3] * 1 rad`, the step S11 asks a program to write
wherever an angle is read as a number. The strict reading has a consequence for version 1's rotation. The engine holds
the radian as a plain number (`mathematics/units_rotation.py`: RADIAN = DIMENSIONLESS), and the language's checker
tracks k: ω is in rad/s and a moment of inertia in kg m², so L = Iω is in kg m² rad/s (k = 1), while the momentum
conjugate to an angle, p_φ = ∂L/∂φ̇, is in J s rad⁻¹ (k = −1). The two agree when the moment of inertia is in kg m²
rad⁻², the assignment that keeps ½Iω² in joules and the torque in J/rad (P. J. Mohr and W. D. Phillips, "Dimensionless
units in the SI", *Metrologia* 52, 40 (2015)). The choice is the owner's (section 7, decision 3); the programs of
section 4 use the strict reading and write each conversion.

### 2.6 Complex values, operators and half-integer exponents

T-29. A complex quantity's parts share its unit (T-8), and a linear map's unit multiplies (T-15). The exponential of a
map needs a dimensionless argument of angle exponent 0 (A14a.11): exp(−iHt/ħ) is accepted because H t / ħ is J s / (J
s), and `exp(H)` is refused (E405, the help naming ħ). The function spaces of section 1.10 bring half-integer
exponents: a normalised state in three axes is in m^(−3/2). The checker's group of dimensions takes exponents in ½ℤ.
The engine's `Dimension` holds whole exponents and refuses others (`mathematics/quantity.py`), so a value of a
half-integer dimension is lowered with its dimension erased and kept in the record, as the angle exponent k is erased
at the lowering today. A half-integer exponent enters only by the written unit of a function space or a field
(`m^(-3/2)`) and leaves by a product (|ψ|² in m⁻³); a value with one that reaches a slot of a Scene call is refused
(E463). `sqrt` keeps S17's rule: `sqrt(2 m)` is refused as now.

T-30. The checks of this section are synthesis on the leaves' types, as S10's are: each operation's unit is the rule's
function of its operands' units, found once, with no unknown to solve. A literal of n^r components costs n^r unit
comparisons; an index expression with c contractions costs one comparison per factor. The compiler's time budget of Q8
is kept: a scene's tensors are few and of rank at most 4.

## 3. Symmetry in programs

### 3.1 Declaring a symmetry

T-31. A program states a symmetry with the statement `symmetry`: the scene, or a named value (an operator, a chart, a
space), is invariant under the group G acting by T-22.

```
symmetry time_shift
symmetry translation along (1, 0)
symmetry rotation about Sun.x
symmetry dihedral(6) about (0, 0) m
symmetry SO(3) of H
symmetry U(1) of States
symmetry parity of H
```

`time_shift`, `translation along d`, `rotation about p` and `galilean_boost along d` name one-parameter groups of the
scene; a group value (`SO(3)`, `dihedral(6)`) names its whole group. The statement is a claim the checker proves or
refuses; it changes no Scene call, and its proof's verdict is recorded beside the program's assumptions.

### 3.2 What the checker proves

T-32. The checker computes the scene's group of invariance as the intersection of the groups of its constructs. Each
law row of `next/tables/laws.toml` (K-4) gains the field `symmetries`: the group its statement is invariant under,
with the assumption that states it; each fixed object, each scheduled window and each bend row has the same field. The
initial state is no part of it: a symmetry of the laws gives a conservation law whatever the state, and the state's
own symmetry gives the run a check (T-35). The rows of Tiers 0 to 10:

| Construct | Its group | What it breaks | Assumption |
|---|---|---|---|
| `gravitation on`, pairs of bodies | the Galilei group: translations, rotations, time shifts, Galilean boosts | nothing | A5.3, A2.18 |
| `planet earth` (the planet's real pull, a fixed source) | rotations about the planet's centre; time shifts | translations, boosts | A5.27 |
| a fixed body or source (`ideal fixed`, `add_fixed_source`) | rotations about it; time shifts | translations, boosts | A5.27, A5.47 |
| a law or force with a window, `from 2 s to 4 s` | translations and rotations, where its own form keeps them | time shifts | A5.15 |
| a spring between two bodies | the Galilei group | nothing | A9.1 |
| `collisions elastic` | the Galilei group | nothing | A4.3 |
| a frame that turns (A2.20) | rotations about the axis; time shifts | translations across the axis, boosts | A2.20 |

A stated symmetry that lies in the computed group is proven; one outside it is refused at the statement, with the
constructs that break it (E464):

```
...
tier 10
axes 2
body Sun
  gm 1.32712442099e20 m^3/s^2 +- 1e10 m^3/s^2
ideal fixed Sun
body Mercury
  mass 3.3011e23 kg +- 0.0001e23 kg
  x (46001008.9, 0) km
symmetry rotation about Sun.x
symmetry time_shift
```

accepted. Refused, the same program with a translation the fixed Sun breaks in place of its last line:

```
...
tier 10
axes 2
body Sun
  gm 1.32712442099e20 m^3/s^2 +- 1e10 m^3/s^2
ideal fixed Sun
body Mercury
  mass 3.3011e23 kg +- 0.0001e23 kg
  x (46001008.9, 0) km
symmetry rotation about Sun.x
symmetry translation along (1, 0)
```

```
kepler.scene:12:1-33: error E464: the scene is not invariant under translation along (1, 0): the fixed body Sun
  (line 7, A5.27) holds its place under every translation.
  help: leave the statement out, or leave out ideal fixed Sun, so that the pair is translated whole.
```

The Sun's G M is the IERS figure Tier 5 reads (IERS Conventions 2010, table 1.1, 1.32712442099 × 10²⁰ m³/s² with σ
10¹⁰ m³/s²); Mercury's mass is a figure of the program, with the range the program states. The place is Mercury's
perihelion distance a(1 − e) from section 4.4.

The rows are proven when they are written: each row's group is checked by the Noether test of
`physics/analytical/noether.py` on the law's Lagrangian, whose verdict is "promised" where the slope of L along the
group's generator is exactly zero, "evidence" where its range holds zero, and "broken" where it surely differs from
zero (A10.6). A row whose verdict is "evidence" enters the scene's group with that label, and a symmetry proven from it
carries the label into the record.

### 3.3 Noether's theorem in the checker

T-33. Each one-parameter group of the scene's proven group gives a conserved quantity (E. Noether, "Invariante
Variationsprobleme", *Nachrichten von der Gesellschaft der Wissenschaften zu Göttingen, Mathematisch-Physikalische
Klasse* 1918, 235), on two premises: the dynamics is Lagrangian (A10.1), and L is invariant under the group up to a
total derivative (A10.6). The checker writes each quantity into the run's Laws table (S29) with its group, its
premises and the integrator's declared error; a `laws` line need not name it. A `laws` line that names a quantity with
no proven symmetry behind it, or whose premises fail, is refused (E465), naming the construct or the bend that breaks
it.

| One-parameter group | Conserved quantity | Unit | Tier |
|---|---|---|---|
| time shift | the energy function h = Σ q̇ ∂L/∂q̇ − L (Jacobi's integral, A10.5) | J | 3, as `laws energy` |
| translation along d | P · d | kg m/s | 4, as `laws momentum` |
| rotation about p in the plane of axes i and j | L^{ij} about p, an antisymmetric tensor of N(N − 1)/2 components; in three axes its dual, the vector L | kg m² rad/s by the strict reading (T-28) | 6, as `laws angular_momentum` |
| Galilean boost along d | M (x_cm · d) − (P · d) t, the centre of mass moving uniformly | kg m | 10 |
| the hidden SO(4) of the inverse square | the Laplace–Runge–Lenz vector A = p × L − G M m² r̂ | kg² m³ s⁻² | 10, as `laws runge_lenz` |
| Lorentz boost along d | (E/c²)(x · d) − (p · d) t, the centre of energy moving uniformly | kg m | 13b |
| U(1) phase of a state | the norm ⟨ψ, ψ⟩, the probability | 1 | 14a |
| a Killing vector ξ of a chart's metric | p_μ ξ^μ along a geodesic | the factor rule's | 15b |

The run checks each quantity within the integrator's declared error and the rounding. Velocity Verlet keeps the total
momentum and angular momentum of central pair forces to rounding, since a symplectic partitioned Runge–Kutta method
keeps every quadratic invariant of the form pᵀCq; it keeps the energy to a bounded oscillation of order h² (E. Hairer,
C. Lubich and G. Wanner, *Geometric Numerical Integration*, 2nd edition, 2006, chapters IV and IX). A quantity whose
drift leaves that budget is a fault of the engine, reported as E863 with the step where it left.

### 3.4 Discrete symmetries

T-34. A finite group gives no conserved current. It gives a selection rule, and the checker states it where an
operator commutes with the group: an operator odd under parity has matrix elements only between states of opposite
parity, so a dipole transition changes l by an odd number, and with the rule of the spherical harmonics by ±1 (A14b.6,
A14b.15).

T-35. Under laws invariant under a group G, a state invariant under G stays invariant. The checker proves the initial
state's invariance on its ranges where a `symmetry` statement names a finite group, and the run measures each step the
largest distance between the state and its image under each generator. Six equal bodies at the corners of a regular
hexagon under their mutual gravitation stay a hexagon in exact arithmetic; the run reports the moment the measured
distance first exceeds the scene's narrowest range, the time rounding needs to break a symmetry the laws keep. The
reading is labelled estimated, since it depends on the rounding of each step.

### 3.5 Spontaneous breaking

T-36. Where the laws are invariant and the state is not, Noether's quantity is still conserved, and the checker
records the two groups apart: the laws', and the state's. A local gauge symmetry cannot break spontaneously: the
ensemble mean of a gauge-variant reading is zero (S. Elitzur, *Physical Review D* 12, 3978 (1975); A17c.10). An `ask`
of a gauge-variant reading on a lattice scene takes zero as its prediction and the ensemble's mean as its reading,
compared within the ensemble's standard uncertainty (A12.7).

### 3.6 A broken symmetry, written as a bend

T-37. Each bend's row (`simulation.universe.BENDS`, `register_bend`) gains the field `breaks`: the symmetries and the
premises the bent law loses. The checker removes them from the scene's group, refuses a `symmetry` statement the bend
breaks (E507, naming the bend), and lists in the record each conserved quantity the alternate universe gives up, with
the bend as its cause:

| Bend | Our law | The bent law | Lost | Quantity lost | Kept |
|---|---|---|---|---|---|
| A2.19 off | a push acts on both bodies, equal and opposite | a push acts on one body | the pair law's invariance under translations, and the Lagrangian premise | momentum, and energy in general | nothing that rests on these |
| A5.3, power 3 | G m₁ m₂ / r² | G m₁ m₂ / r³ | the hidden SO(4) of the inverse square (W. Pauli, *Zeitschrift für Physik* 36, 336 (1926); V. Fock, *Zeitschrift für Physik* 98, 145 (1935)) | the Runge–Lenz vector: the orbit's ellipse turns | angular momentum, energy |
| A2.21, δ ≠ 0 | a body's inertia is one number | inertia differs by direction | rotations: the kinetic energy depends on the direction of v | angular momentum | momentum along each axis, energy |
| A1.3, taxicab | Euclid's metric | the taxicab norm | SO(N), leaving the 8 symmetries of the square in a plane | angular momentum | momentum, and energy where the force derives from a potential of the bent distance |
| A1.14, four axes | three axes | four | SO(3) becomes SO(4) | nothing; the angular momentum has 6 components, and `cross` is refused (S17) | every quantity |
| A7.6, above 1 | restitution from 0 to 1 | restitution up to 2 | the Lagrangian premise at a collision | energy, which grows at each bounce | momentum: the impulses stay a pair (A4.3) |
| A2.3, R > 0 | the law of motion | a resisting medium | Galilean boosts (the medium has a frame), and the Lagrangian premise | energy, momentum | nothing that rests on these |

An alternate universe of the inverse cube, in two programs one line apart:

```
...
tier 10
axes 2
bend A5.3 3
symmetry rotation about Sun.x
laws angular_momentum
```

accepted: the angular momentum is checked each step. Refused:

```
...
bend A5.3 3
laws runge_lenz
```

```
cube.scene:4:6-15: error E465: runge_lenz is conserved only under the inverse square, and the bend of A5.3 to the
  power 3 breaks its symmetry, the hidden SO(4) of the Kepler problem.
  help: ask the Runge-Lenz vector as a reading (ask Mercury.runge_lenz at each perihelion) to watch it turn.
```

## 4. The forethought test

Four programs of later tiers, written in the syntax of sections 1 to 3 and 5. Each is followed by what the checker
proves before the run, and by what the run answers, with its numbers. The programs use functions of the table that
the build rows of section 6 add; each is named with its row.

### 4.1 The field tensor of a moving charge, and its invariants (Tier 13b)

A proton crosses the origin at t = 0 moving along x at 0.6 c, so γ = 1.25 exactly. The field point P is 1 m from the
line of flight, at (0, 1, 0) m, at the same moment in the lab. The field there is Heaviside's field of a charge in
uniform motion, E = γ k e / b² along y with b = 1 m, and B = v × E / c² along z (O. Heaviside, *The Electrician* 22,
1 (1888); the engine's `physics/electromagnetism/fields_that_move/retarded.py` holds it beside Liénard and Wiechert's
field, A11.43).

```
language 1
scene "The field tensor of a proton at 0.6 c"
  no_evidence "a check of the field tensor's type and invariants against Heaviside's closed form; its one measured input, the magnetic constant, sets every range"
tier 13b
axes 3
spacetime minkowski
let c = 299792458 m/s
let q = 1.602176634e-19 C
let k_e = dataset CODATA_2022 "magnetic constant" * c^2 / (4 * pi)
let v = (179875474.8, 0, 0) m/s
let P = event(0 s, (0, 1, 0) m)
let E = heaviside_E(q, v, at = P)
let B = cross(v, E) / c^2
let F: tensor (_, _) on spacetime T antisymmetric = field_tensor(E, B)
let I1 = F[_mu, _nu] * F[^mu, ^nu]
let I2 = F[_mu, _nu] * hodge(F)[^mu, ^nu]
let rest = -2 * (k_e * q / (1 m)^2 / c)^2
let Fp = transform(F, by = boost(v))
ask I1
ask I2
compare I1 with rest
ask Fp[_0, _2]
ask Fp[_1, _2]
stop at 0 s
```

What the checker proves, each before the run:

| Claim | How | Rule |
|---|---|---|
| E is in V/m and B in T | `heaviside_E`'s row in the function table; `cross(v, E) / c^2` is (m/s)(V/m)/(m²/s²) = V s/m² = T | S17, S13 |
| F is a tensor of pattern (_, _) on spacetime, base unit T m², antisymmetric | `field_tensor`'s definition (section 1.13), checked once at its own place; its 16 components in teslas by the factor rule; the diagonal stored as exact zeros, F[_j, _i] stored as −F[_i, _j] | T-10, T-11, T-24, K-16 |
| I1 is a quantity in T² | F[^mu, ^nu] raised by η twice (recorded), so each pair is one upper and one lower index; base unit T m² · T m² / (m²)² = T² | T-14, T-25, T-26 |
| I1 is invariant under the Lorentz group | a rank-0 tensor built by full contraction; `I1 in Train` for any frame is the same value, with no second computation | T-22 |
| I2 is in T², with the orientation of spacetime's `lab` | `hodge` needs a metric and an orientation (A1.27) | T-13 |
| `transform(F, by = boost(v))` is a tensor of the same type | Lorentz acts on spacetime; ρ(g⁻¹)ᵀ on each lower index; dimensionless, so the unit is kept | T-22 |
| `boost(v)` is a member of the Lorentz group | |v| = 0.6 c, below c (A13.4); ΛᵀηΛ − η holds zero on its ranges | T-20 |

What the run answers, in the engine's arithmetic, with k_e from the magnetic constant's 3σ range (CODATA 2022, μ₀ =
1.256 637 061 27(20) × 10⁻⁶ N/A², relative σ 1.6 × 10⁻¹⁰):

| Reading | Value (ends) | Closed form |
|---|---|---|
| E.y | 1.7999556835856255e-9 (1.7999556827262083e-9 to 1.7999556844450424e-9) V/m | γ k e / b² |
| B.z | 3.602403533952063e-18 (3.6024035322320354e-18 to 3.602403535672088e-18) T | β E_y / c |
| I1 | −4.6141551009529993e-35 (−4.6141551103161816e-35 to −4.614155091589814e-35) T² | 2(B² − E²/c²) |
| rest | −4.614155100952999e-35 (−4.6141551053592016e-35 to −4.614155096546795e-35) T² | −2 (k e / (b² c))² |
| I1 − rest | −5.3e-51, range −1.38e-43 to 1.38e-43 T², which holds zero | the invariant equals its rest-frame value |
| I2 | 0, exactly | E · B = 0: E along y, B along z, every other component exactly zero |
| Fp[_0, _2] | −4.8032047119360835e-18 (−4.803204716809488e-18 to −4.803204707062677e-18) T | −k e / (b² c): Coulomb's field in the proton's own frame, over c |
| Fp[_1, _2] | 0, range −4.3e-27 to 4.3e-27 T | B′_z = γ(B_z − v E_y / c²) = 0: the proton's own frame sees no magnetic field |

The invariant I1 = 2(B² − E²/c²) is the same in the lab and in the proton's frame, and it equals there −2(E′/c)²
with E′ Coulomb's field at 1 m: the field of a moving charge is Coulomb's field seen from a moving frame, and the
program shows it through one contraction that holds in every frame. I1 < 0 with I2 = 0 says that a frame exists in
which B = 0, and the boost to the charge's frame finds it, with B′_z's range holding zero.

### 4.2 A hydrogen eigenstate as an operator's eigenvalue problem (Tier 14b)

Hydrogen's Hamiltonian, with the proton held fixed at the origin (A14b.2), acts on the states of one electron in
three axes. Its two lowest levels of angular momentum 0 and 1 give the Lyman-alpha line.

```
language 1
scene "Lyman-alpha from hydrogen's 1s and 2p levels"
tier 14b
axes 3
let m_e = dataset CODATA_2022 "electron mass"
let m_p = dataset CODATA_2022 "proton mass"
let e = 1.602176634e-19 C (exactly)
let h = 6.62607015e-34 J s (exactly)
let c = 299792458 m/s (exactly)
let hbar = h / (2 * pi)
let k_e = dataset CODATA_2022 "magnetic constant" * c^2 / (4 * pi)
space States = L2(E, value = m^(-3/2))
  normalised
  carrying SO(3)
  boundary decays beyond 2.6 nm
function coulomb(x: vector m) = -k_e * e^2 / norm(x)
let H: map States to States J = -(hbar^2 / (2 * m_e)) * laplacian + multiply(coulomb)
symmetry SO(3) of H
let E_1s = spectrum(H, sector = spin(0), above = -14 eV, below = -13 eV)[1]
let E_2p = spectrum(H, sector = spin(1), above = -3.5 eV, below = -3.3 eV)[1]
let lyman_alpha = h * c / (E_2p - E_1s)
model error "infinitely heavy proton" lyman_alpha * m_e / m_p by "first omitted term" from "A14b.2; the reduced mass, H. A. Bethe and E. E. Salpeter, Quantum Mechanics of One- and Two-Electron Atoms, 1957, section 2"
ask E_1s
ask E_2p
ask lyman_alpha
evidence "Schrodinger's hydrogen with a fixed proton": lyman_alpha against dataset HYDROGEN_SERIES "Lyman-alpha, vacuum, observed (both components)" with model "infinitely heavy proton"
stop at 0 s
```

What the checker proves:

| Claim | How | Rule |
|---|---|---|
| ⟨ψ, ψ⟩ is dimensionless, so `normalised` can hold | (m^(−3/2))² · m³ = 1 | T-18, T-29 |
| H maps States to States with the unit J | ħ²/(2 m_e) is J m², and `laplacian` divides by m²; `coulomb` is in J; a sum of two maps of one unit | T-15, T-18 |
| H is Hermitian | `laplacian` is symmetric under the boundary `decays`, `multiply` of a real function is symmetric, and a real sum of symmetric maps is symmetric | T-18 |
| H is invariant under SO(3), so `symmetry SO(3) of H` holds | `laplacian` is invariant under O(3) by its table row; `coulomb` reads its argument only through `norm(x)`, which O(3) keeps (A1.26), a fact the checker reads from the function's body | T-31, T-32 |
| `sector = spin(l)` is valid, and each level of sector l has multiplicity 2l + 1 | Schur's lemma: H commutes with SO(3), so H keeps each part of States that carries spin(l); there H is the radial operator −ħ²/(2m_e)(d²/dr² − l(l + 1)/r²) + V(r) on u = rR | T-21, A14b.5 |
| the bounds `above` and `below` are energies | eV is J | S12 |
| `lyman_alpha` is a length, and the model error and the record are lengths | h c / J = m; the record's dimension is WAVELENGTH | S25, S28 |

What the run answers. The engine solves each sector's radial equation by Numerov's method and finds the level by
counting nodes (A14b.5, `physics/quantum/atom/radial_l.py`), an estimate labelled so; with the proton fixed, the
exact levels are −½ and −⅛ of the hartree, and the hartree from the CODATA 2022 figures above is 27.211 386 246 eV
(binary64):

| Reading | Value | Kind |
|---|---|---|
| E_1s | −13.605 693 123 eV | the grid's level, estimated (A14b.5); exact value −E_h/2 |
| E_2p | −3.401 423 281 eV, multiplicity 3 | estimated; exact value −E_h/8 |
| lyman_alpha | 121.502 273 nm | from the two levels |
| its model error | 0.066 172 nm | λ m_e/m_p, the reduced mass's first-order term |
| the record | 121.566 99 ± 0.000 20 nm | NIST ASD, observed, vacuum (`HYDROGEN_SERIES`) |
| the verdict | 0.98 σ apart, the σ combining the record's 0.000 20 nm and the model error | agrees within 3 σ (A0.40) |

The model error is the program's own figure for what it leaves out: the proton's motion. A second program, one line
changed (`let mu = m_e * m_p / (m_e + m_p)` and `mu` in H's kinetic term), gives 121.568 446 nm. Its first omitted
term is Dirac's α² shift of the levels (A14b.7): λ (5/16) α² = 0.002 023 nm for the 1s to 2p 3/2 component, α from
the same figures, 7.297 352 564 × 10⁻³. Against the record the second program is 0.72 σ apart, with that model error.
Without the model error the second program's line lies 7.3 of the record's σ from it, the size of the fine structure
the Schrödinger levels leave out (A14b.3).

### 4.3 SU(2) acting on a spin-one-half beam (Tier 14c)

A beam of spin-one-half atoms prepared spin up along z is turned by an element of SU(2) about y, and analysed along z.
A second part of the program prepares two spins in the singlet and reads their CHSH figure.

```
language 1
scene "A spin-one-half beam turned by SU(2)"
tier 14c
axes 3
space Spin = complex 2
  carrying spin(1/2) of SU(2)
let up: vector in Spin = spinor(1, 0)
let down: vector in Spin = spinor(0, 1)
let U60 = rotation(60 deg, about = (0, 1, 0), group = SU(2))
let U360 = rotation(360 deg, about = (0, 1, 0), group = SU(2))
ask p60 = probability(U60 * up, up)
compare U360 * up with -up
compare cover(U360) with identity(E)
compare probability(U360 * up, up) with 1
space Pair = product(Spin, Spin)
let singlet: vector in Pair = (kron(up, down) - kron(down, up)) / sqrt(2)
symmetry SU(2) of singlet
let S = chsh(singlet, a = 0 deg, a2 = 90 deg, b = 45 deg, b2 = 135 deg)
ask S
evidence "quantum mechanics, the singlet": S against dataset BELL_TESTS "CHSH S, electron spins 1.3 km apart (Hensen et al., 2015)"
stop at 0 s
```

What the checker proves:

| Claim | How | Rule |
|---|---|---|
| `U60 * up` is an action SU(2) has on Spin | Spin carries `spin(1/2)` of SU(2) | T-22 |
| U60 and U360 are elements of SU(2) | U†U − 1 and det U − 1 hold zero on their discs | T-20 |
| every amplitude and probability is dimensionless, every probability in [0, 1] | elements of SU(2) are dimensionless (T-22); the Born rule's range is clipped to [0, 1] only where its ends lie within rounding of it, else refused (E406) | T-22, A14c.1 |
| `cover(U360)` is an element of SO(3) | the map R_ij = ½ tr(σ_i U σ_j U†) has SO(3) as its target | T-19 |
| the singlet is invariant under SU(2) acting on both spins | `decompose(kron(spin(1/2), spin(1/2)))` is `spin(0) + spin(1)`, and the singlet's components (0, 1, −1, 0)/√2 equal the spin(0) Clebsch–Gordan vector within their ranges; spin(0) is the trivial representation | T-21, T-31 |
| `chsh`'s value depends on the four angles through their differences only | from the invariance just proven | T-32 |
| S and the record are both dimensionless | S25 | S25 |

The program that turns a spinor by an element of SO(3) is refused at the action (E460, section 1.12), with the help
naming `lift`.

What the run answers:

| Reading | Value | Closed form |
|---|---|---|
| p60 | 0.75, its range one rounding of cos²(30°) wide | cos²(θ/2) |
| U360 * up against −up | the ranges overlap: a turn of 360° changes the state's sign | exp(−iπσ_y) = −1 |
| cover(U360) against identity(E) | overlap: the same turn is the identity of space | the kernel of `cover` is {1, −1} |
| probability(U360 * up, up) | 1 within its range | |−1|² = 1 |
| S | 2.828 427 124 746 190 (one rounding of 2√2 wide) | 2√2, Tsirelson's bound (B. S. Cirel'son, *Letters in Mathematical Physics* 4, 93 (1980)) |
| the record | 2.42 ± 0.20 | Hensen et al., *Nature* 526, 682 (2015), from 245 trials |
| the verdict | 2.04 σ apart | agrees within 3 σ (A0.40) |

The sign under a whole turn cannot be read from a probability: it is a relative phase, and an interferometer that
splits a beam and turns one half shows it. The neutron experiments that measured it (H. Rauch, A. Zeilinger, G.
Badurek, A. Wilfing, W. Bauspiess and U. Bonse, *Physics Letters A* 54, 425 (1975); S. A. Werner, R. Colella, A. W.
Overhauser and C. F. Eagen, *Physical Review Letters* 35, 1053 (1975)) are in no dataset of `simulation/datasets` yet,
and the build row BM13 adds them, each figure read from its paper with its σ. The local bound 2 lies 2.1 σ below the
record's 2.42, so the record alone does not exclude it at 3 σ; the paper's own analysis gives p = 0.019 (`BELL_TESTS`'s
source note).

### 4.4 Geodesic motion in a Schwarzschild metric (Tier 15b)

Mercury moves as a test particle (A15b.1) on a timelike geodesic of the Sun's Schwarzschild field (A15b.2). The
program states the chart, its metric and its domain, and lets the geodesic law move the body. The solving part's
`spacetime schwarzschild` (U-35) is a prelude definition whose expansion is this chart and this law (T-1).

```
language 1
scene "Mercury on a geodesic of the Sun's field"
tier 15b
axes 3
let c = 299792458 m/s (exactly)
let GM = 1.32712442099e20 m^3/s^2 +- 1e10 m^3/s^2
let r_s = 2 * GM / c^2
let a = 57909226.5 km +- 0.75 km
let ecc = 0.20563593 +- 0.000000005
model error "the Sun's quadrupole" 0.03 by "sourced estimate" from "A15b.2, physics.relativity.general.perihelion.sun_quadrupole_bound"
chart Sch on spacetime = (ct: m, r: m, theta: rad, phi: rad)
  metric diag(-(1 - r_s / r), 1 / (1 - r_s / r), r^2 / (1 rad)^2, (r * sin(theta))^2 / (1 rad)^2)
  domain r in [1e9 m, 1e12 m]
  domain theta in [10 deg, 170 deg]
symmetry time_shift of Sch
symmetry SO(3) of Sch
body Mercury
  x point(Sch, ct = 0 m, r = a * (1 - ecc), theta = 90 deg, phi = 0 deg)
  u perihelion_velocity(Sch, a = a, e = ecc)
law geodesic on Mercury in Sch
watch perihelion: Mercury.r in Sch min
stop at 180 day
let period = perihelion[2].time - perihelion[1].time
let turn = Mercury.phi in Sch at perihelion[2] - Mercury.phi in Sch at perihelion[1] - 360 deg
ask advance = turn / (1 deg / 3600) * (36525 day / period)
evidence "general relativity, a test particle": advance against dataset MERCURY_PERIHELION "Mercury's perihelion advance not explained by the planets" with model "the Sun's quadrupole"
```

The figures: G M of the Sun from IERS Conventions 2010, table 1.1, with its σ (Tier 5's figure); a and e from JPL's
table of mean elements at J2000 as `MERCURY_PERIHELION` holds them, 0.387 099 27 au and 0.205 635 93, printed with no
uncertainty, so the program states a range of half the last printed digit (E713's help, D13): 0.75 km for a, from 0.5
× 10⁻⁸ au, and 5 × 10⁻⁹ for e.

What the checker proves:

| Claim | How | Rule |
|---|---|---|
| each metric component has the unit the factor rule asks with ds² in m² | g_tt and g_rr dimensionless; g_θθ and g_φφ in m² rad⁻², written with `/ (1 rad)^2`; a component written `r^2` alone is refused | T-24, T-26, E461 |
| every component is defined on the domain | 1 − r_s/r on r ∈ [10⁹, 10¹²] m holds [1 − 2.95 × 10⁻⁶, 1 − 2.95 × 10⁻⁹], which excludes zero: the horizon at r_s = 2953.25 m lies outside it; sin θ on θ ∈ [10°, 170°] excludes zero (the poles) | S19, E406 |
| the signature is (−, +, +, +) on the domain | g_tt's range lies below zero and the other three above zero | T-26 |
| `time_shift` and SO(3) are symmetries of Sch | the metric's components read neither ct nor φ, so ∂_t and ∂_φ are Killing vectors; the angular part is r² times the metric of the sphere, which SO(3) keeps | T-31, T-32 |
| two conserved quantities along the geodesic, entered in the Laws table | −u_t in m/s (time shift) and u_φ in m² rad⁻¹ s⁻¹ (rotation); Noether's premise holds for the geodesic Lagrangian ½ g_μν u^μ u^ν (A10.1, A10.6) | T-33, T-28 |
| the initial 4-velocity is timelike and normalised | `perihelion_velocity` returns u with g(u, u) = −c² within its range, checked at the start | T-26, A13.2 |
| the geodesic law's acceleration is chart-bound to Sch, and the readings `Mercury.r in Sch` and `Mercury.phi in Sch` read the same chart | the law's definition reads `christoffel(metric(Sch))`, and every value from it carries Sch | T-27 |
| `advance` is dimensionless, as the record is | (rad / rad) · (s / s): `turn / (1 deg / 3600)` removes the angle exponent | S11, S25 |

What the run answers. The closed form for a test particle to first order in r_s/a is Δφ = 6π G M / (c² a (1 − e²))
per orbit, 5.018 660 5 × 10⁻⁷ rad, and 415.200 89 orbits a century at the Keplerian period of 87.969 465 days, so
42.980 arcseconds a century (binary64; the ranges of G M, a and e move it by less than 10⁻⁵ arcseconds). The run
integrates the geodesic by the classical fourth-order Runge–Kutta method with its step-doubling estimate (A15b.4); its
answer is the closed form's within that estimate, labelled estimated. The verdict: 42.98 against 42.56 ± 0.94 (Clemence's
residual as `MERCURY_PERIHELION` holds it), with the 0.03 of the quadrupole's model error combined, 0.45 σ apart,
agreeing within 3 σ (A0.40). The run's Laws table shows −u_t and u_φ each constant within the integrator's estimate,
the proof of the two symmetries carried into the motion.

The same scene under `spacetime newton` with `gravitation on` closes its ellipse: the inverse square's hidden SO(4)
keeps the Runge–Lenz vector, and `laws runge_lenz` is accepted there. Under Sch the checker refuses `laws runge_lenz`
(E465): the metric's term 3 G M u² / c² in the orbit equation (`physics/relativity/general/orbit.py`) breaks that
symmetry, and the broken symmetry is the perihelion's advance.

### 4.5 What the four programs show

The type system carries each program from its literals to its answer with every unit and every index checked before
the run: the field tensor's units in teslas and its invariant in T² (4.1), a wave function's unit m^(−3/2) and an
operator's unit J (4.2), a group's action on the one space that carries it (4.3), and a metric of mixed coordinate
units with its angle exponents (4.4). Each program's symmetry is a claim the checker proves from the program's text,
and each gives the run something to check: an invariant that is frame-free (4.1), a sector and a multiplicity (4.2),
the sign of a whole turn (4.3), two conserved quantities along a geodesic (4.4). Each answer meets its record with its
σ and, where the theory is cut, its model error. The language needs three keywords and the productions of section 5
for all four; the engine needs the modules of section 6, most of them on the list of what is missing today
(`docs/project/mathematics_map.md`, items 18 to 31 of that list).

## 5. Fit with today's language

### 5.1 What a program of today keeps

T-38. A program valid today keeps its meaning, its lowering and its run under this part, and the parity run of each
cut-over tier (Q6) stays "equal". Each change to the lexicon and the grammar, and the reason no program of today
changes under it:

| Change | Before | Why no program of today changes | Counted on 2026-12-02 |
|---|---|---|---|
| `space`, `chart`, `symmetry` become keywords (L9) | names | a program that names a let, a body or a param by one of them is migrated by note 163's rule in the commit that reserves it | 0 of the 882 `.scene` files of the repository use one of the three as a name; their 11 occurrences stand in strings and comments |
| an identifier begins with a letter, and `_` alone is an operator token (L7) | an identifier could begin with `_` | the same migration renames a name that begins with `_` | 0 of the 882 files hold such a name |
| the token IMAGINARY, a NUMBER followed at once by `i` (`4i`, `0.5i`), stands before LABEL in L7's list | `4i` was a LABEL, which only a `tier` line reads | no tier of the ladder has the letter i (`physics/tiers.py`: a to e) | none possible |
| a unit power takes a rational exponent, `m^(-3/2)` (G16) | `m^(` was refused | the form was an error | none possible |
| `let NAME [index_list] [: type] = expr` | `let NAME = expr` | the colon and the bracket after a let's name were errors (E200) | none possible |
| an index list, `[^mu]`, `[_mu]`, after a name | `[` took an expression, which never begins with `^` or `_` | the form was an error | none possible |
| a nested vector literal under a tensor's annotation | refused (E403) | it is still refused where no annotation or slot asks for a tensor | none possible |
| a call after an index list, `partial[_mu](A)` | an error | the form was an error | none possible |
| `dot` of two vectors of spacetime is Minkowski's | spacetime had no vectors in a program | the rule reaches only the new types | none possible |

The type V(n, D, k) and its rules S13, S17 and S34 read as V(E, D, k) (T-6). The functions of S17 keep their rows;
the new functions are new rows of the function table (`next/tables/functions.toml`), each with its tier, so a program
of a lower tier that names one is refused as before (E502). The line `language 1` stays the file's format mark (note
163).

### 5.2 The grammar

T-39. The keywords added are `space`, `chart` and `symmetry`. The words the productions below expect at their places
(`'complex'`, `'real'`, `'vector'`, `'tensor'`, `'map'`, `'field'`, `'element'`, `'algebra'`, `'rep'`, `'group'`,
`'of'`, `'about'`, `'along'`, `'carrying'`, `'normalised'`, `'boundary'`, `'metric'`, `'domain'`, `'symmetric'`,
`'antisymmetric'`, `'L2'`, `'dual'`, `'product'`) stay names, in single quotes by section 2.1's notation, so a program
may still name a let `metric` or `field`. The productions extend sections 2.2, 2.5 and 2.6, in the EBNF of section
2.1:

```ebnf
(* Lexical, section 1.2: one token class, one operator, one change. *)
IMAGINARY     = NUMBER "i" ;                    (* no space between; it stands before LABEL in L7's list *)
identifier    = letter { letter | digit | "_" } ;   (* begins with a letter *)
operator      = ... | "_" ;                     (* L7's operators, with "_" *)

(* Statements, section 2.2: three more. *)
statement     = ... | space_decl | chart_decl | symmetry ;
let           = "let" NAME [ index_list ] [ ":" type ] "=" expr NEWLINE ;

space_decl    = "space" NAME "=" space_expr NEWLINE [ INDENT space_item { space_item } DEDENT ] ;
space_expr    = ( 'real' | 'complex' ) INTEGER
              | 'L2' "(" NAME { "," binding } ")"
              | 'dual' "(" NAME ")"
              | 'product' "(" NAME "," NAME ")" ;
space_item    = 'carrying' expr { "," expr } NEWLINE
              | 'normalised' NEWLINE
              | 'boundary' NAME phrase NEWLINE ;

chart_decl    = "chart" NAME "on" NAME "=" "(" coordinate { "," coordinate } ")" NEWLINE
                [ INDENT chart_item { chart_item } DEDENT ] ;
coordinate    = NAME ":" unit ;
chart_item    = 'metric' expr [ "in" unit ] NEWLINE                 (* "in" gives ds^2's unit; m^2 by default *)
              | 'domain' NAME "in" "[" expr "," expr "]" NEWLINE ;

symmetry      = "symmetry" expr [ 'of' NAME ] [ ( 'about' | 'along' ) expr ] NEWLINE ;

(* Types, for a let's annotation, a slot (K-14) and a function's parameter (U-24). *)
type          = [ 'complex' ] ( unit | ONE )
              | 'vector' "in" NAME ( unit | ONE )
              | 'tensor' pattern "on" NAME ( unit | ONE ) { 'symmetric' | 'antisymmetric' }
              | 'map' NAME "to" NAME ( unit | ONE )
              | 'field' 'of' type "on" NAME
              | 'element' 'of' expr
              | 'algebra' 'of' expr
              | 'rep' 'of' expr "on" NAME
              | 'group'
              | 'metric' ;
pattern       = "(" mark { "," mark } ")" ;
mark          = "^" | "_" ;

(* Expressions, section 2.5: indices, and the imaginary literal. *)
index_list    = "[" index { "," index } "]" ;
index         = mark ( NAME | INTEGER ) ;
primary       = ...
              | NAME index_list [ arguments ]                      (* F[_mu, _nu], partial[_mu](A[_nu]) *)
              | IMAGINARY [ unit ] [ uncertainty ] ;              (* 4i V *)

(* Units, section 2.6: a rational exponent. *)
unit_power    = UNIT [ "^" ( [ "-" ] INTEGER | "(" [ "-" ] INTEGER "/" INTEGER ")" ) ] ;
```

T-40. A definition whose form is a call, `define christoffel "christoffel(<g>)"`, defines a function of the function
table: its slots are the call's arguments, and its body ends with `let result`, the value the call returns. Its body is
checked once at the slot types (K-16). A slot of type `metric`, or of a tensor type on a chart the slot leaves open,
is checked with the chart's coordinate units as symbols: by the factor rule every unit in the body is a monomial in
them, so one check covers every chart. This is the one way a definition's slot is polymorphic, and K-14's refusal of
`quantity any` stands.

### 5.3 The new places of decision

The grammar stays LL(1) at each new place, with the left factoring of section 2.10:

| Place | Alternatives | Decided by |
|---|---|---|
| 14. after `"let" NAME` | an index list; an annotation; the value | `"["`, `":"` or `"="` |
| 15. after a NAME and `"["` in an expression | an index list; a reading's index (G14) | the next token: `"^"` or `"_"` gives the index list; FIRST(`expr`) holds neither |
| 16. after `NAME index_list` | a call; the end of the primary | `"("` |
| 17. `type` | ten forms | the first token: UNIT or ONE gives a real quantity, `'complex'` a complex one, and each other form opens on its own word |
| 18. `space_expr` | four forms | the first token, `'real'`, `'complex'`, `'L2'`, `'dual'` or `'product'` |
| 19. a unit power after `"^"` | a whole exponent; a rational one | `"-"` or INTEGER; `"("` |
| 20. `symmetry`, after its expression | `'of'`; `'about'` or `'along'`; the end | the next token: a NAME after an expression continues no expression (G9) |
| 21. a NUMBER or an IMAGINARY | lexical | maximal munch: the IMAGINARY is one character longer |

### 5.4 The codes of this part

| Code | Phase | Rule | Message (the template) | Help |
|---|---|---|---|---|
| E313 | names | T-14 | the index variable N shadows the declared name N | another index letter |
| E314 | names | T-23 | the coordinate N of the chart C shadows the declared name N | another coordinate name |
| E450 | types | T-7, T-26 | the space S has no inner product (its metric M), and OP needs one | the metric the operation needs, or the operation the metric allows |
| E451 | types | T-3 | the type of E is not fixed by its leaves | an annotation, `let NAME: TYPE = ...` |
| E452 | types | T-9 | the annotation says T, and the expression is T′ | the annotation, or the expression |
| E453 | types | T-9, T-13 | the operation joins a value of S and a value of S′ | values of one space |
| E454 | types | T-11 | the declared symmetry of T fails at (i, j): the ranges R and R′ do not overlap | the components, or the declaration |
| E455 | types | T-13, T-14, T-25 | the index I is paired with an index of its own variance, or appears more than twice | raise one with the metric; rename the third |
| E456 | types | T-14 | the free indices of the right-hand side are I..., and the left-hand side names J... | the left-hand side's indices |
| E457 | types | T-18 | a normalised state of S has the unit U, so that ⟨ψ, ψ⟩ is in U′; a normalised state needs it dimensionless | the value unit m^(−N/2) |
| E458 | types | T-18 | the operator O acts on S, which states no boundary | a `boundary` line in S's block |
| E459 | types | T-20 | the value is no member of G: the defect D of its ranges excludes zero | the construction |
| E460 | types | T-22 | S carries G′, and g is an element of G | the representation, or `lift` |
| E461 | types | T-24, T-26 | the component C is in U, and the factor rule asks U′ | the unit the rule asks |
| E462 | types | T-27 | V is bound to the chart C and W to the chart C′ | one chart, or a value bound to none (`nabla`) |
| E463 | types | T-29 | the half-integer dimension D reaches the slot S of a Scene call | a product that makes the exponent whole |
| E464 | types | T-32 | the scene is not invariant under G: the constructs X... break it | leave the statement out, or the construct |
| E465 | types | T-33 | Q is conserved only under G, which X breaks (or whose premise P fails) | ask Q as a reading |
| E466 | types | T-18 | the sector spin(l) needs a group O commutes with, and no `symmetry` statement proves one | the symmetry statement |
| E507 | tiers | T-37 | the bend B breaks the symmetry G the program states | leave out one of the two |
| E860 | run | T-18 | the spectrum of O holds K eigenvalues in [a, b], and the program reads the k-th | a wider interval |
| E861 | run | T-18 | two eigenvalues' ranges overlap, so their order and multiplicity are undecided | a finer grid, or a sector |
| E862 | run | T-27 | the body B left the domain of the chart C at T | a wider domain |
| E863 | run | T-33 | the conserved quantity Q drifted beyond its declared error at step K | none: a fault of the engine, reported |

## 6. Build rows

The rows run after B41 (the cutover of Tier 1) and after the rows of part 3 that give the types they name (BK4 for
definitions, BT3 for `spacetime minkowski`, BT6 for the Schwarzschild spacetime, BT7 for the expanding universe). Each
is a sprint of 30 to 45 minutes for one builder, with one checkable result; the touched tests run once at its end
(owner note of 2026-12-01 on sprints). A row of the engine's mathematics (BM3, BM5, BM11, BM13, BM15 to BM17) writes
its module with the proofs in its docstrings and its tier's notes, a logged re-opening where it moves an existing
module, and needs no compiler row; the stop named is the stop of the march (`docs/project/plans/roadmap.md`, M3 and
M4) whose tier first needs the row. The rows are in the march's order of stops: Stop 10 (Tiers 15a to 15d) comes
before Stop 12 (Tiers 14a to 14e), and no row of Stop 10 needs a type of Tier 14.

| Id | Result, the check that closes it | Files | Tests | Programs | After |
|---|---|---|---|---|---|
| BM1 | After B41: the lexicon and grammar of section 5.2: `space`, `chart`, `symmetry` reserved (L9); identifiers begin with a letter and `_` is an operator (L7); IMAGINARY before LABEL; the rational unit exponent; `grammar.ebnf` holds the productions (Q9); places 14 to 21 decided both ways; the 882 programs lex and parse as before, the counts of section 5.1 written by the test | `next/tables/lexicon.toml`, `next/tables/grammar.ebnf`, `next/lexer.py`, `next/parser.py` | `tests/test_language_lexer.py`, `tests/test_language_parser.py` (part 4), `tests/test_language_conformance.py` | this part's accepted examples, the corpus | B41, BK3 |
| BM2 | After B41: the lattice in the checker: the spaces E and `space`, V(S, D, k) read as version 1's V(n, D, k) on E, the typed `let` (E451, E452), the embeddings and joins of T-4, E450 and E453; the two programs of T-7 and the program of T-9, whose `dot(u, u)` holds −c² | `next/types.py`, `next/spaces.py` | `tests/test_language_types.py` (part 4) | T-7's, T-9's | BM1, BK4 |
| BM3 | Stop 4 (Tier 6): `mathematics/tensor.py`, `Tensor(space, pattern, unit, symmetries)` with T-11's storage (A1.31), `contract`, `outer`, `trace`, `sym`, `antisym`, `raise` and `lower` by a metric tensor, `transform` by a matrix, `delta`, `levi_civita`, `TIER = (6, "")`; `InertiaTensor` of `physics/rotation/space.py` held as a symmetric (_, _) tensor in a logged re-opening of Tier 6; a box's inertia tensor summed from the outer products of its lumps agrees with `InertiaTensor`'s, and L = Iω equals `Matrix`'s product component by component | `mathematics/tensor.py`, `physics/rotation/space.py`, `docs/notes/tier_notes/tier6.md` | `tests/test_mathematics_tensor.py`, the Tier 6 modules of the inertia tensor | none | B41 |
| BM4 | Stop 4: index expressions and the tensor functions in the checker and the evaluator (T-12 to T-14; the factor rule on charts of one unit): summation, the metric inserted and recorded, free indices; E454, E455, E456, E461, E313; T-14's program gives L = (0, 0, 3) kg m² rad/s exactly, and its refused program E456 at its span | `next/indices.py`, `next/evaluate.py`, `next/tables/functions.toml` | `tests/test_language_tensors.py` | T-14's two | BM2, BM3 |
| BM5 | Stop 4: `mathematics/groups.py`: SO(2), SO(3), O(N), Euclidean(N), Galilei, cyclic, dihedral, parity, time reversal, hyperoctahedral; elements with `*`, `inverse`, membership on ranges (T-20) and the action on E (T-22); `physics/quantum/thomas/groups.py` reads its SO(3) from it, a logged re-opening of Tier 16c; a turn of 90° about z composed four times holds the identity, and dihedral(6)'s 12 elements map a hexagon's corners onto its corners within their ranges | `mathematics/groups.py`, `physics/quantum/thomas/groups.py` | `tests/test_mathematics_groups.py`, the Tier 16c modules touched | none | B41 |
| BM6 | Stop 5 (Tier 10): the `symmetry` statement (T-31); the field `symmetries` on the law rows of Tiers 0 to 10 and `breaks` on the bend rows of section 3.6, each law row checked by `noether.py`'s verdict where the law has a Lagrangian (A10.6); the scene's group (T-32); Noether's quantities in the Laws table (T-33) with `laws runge_lenz`; E464, E465, E507; the programs of sections 3.2 and 3.6, and `NOETHER_WITH_A_BENT_LAW`'s program with its `symmetry` and `laws` lines | `next/symmetry.py`, `next/tables/laws.toml`, `simulation/universe.py`, `simulation/bends.py`, `next/answers.py` | `tests/test_language_symmetry.py` | the Kepler and inverse-cube programs, `tests/language/corpus/tier10/NOETHER_WITH_A_BENT_LAW.scene` | BM5, BK1 |
| BM7 | Stop 5: the run's check of a finite symmetry (T-35): six equal bodies on a regular hexagon under their gravitation, the largest distance to the state's image under each of dihedral(6)'s generators measured each step, and the moment it first exceeds the scene's narrowest range reported, labelled estimated; E863 on an injected drift | `simulation/symmetry.py`, `next/answers.py` | `tests/test_language_symmetry.py` (the hexagon) | a Tier 10 program of the hexagon | BM6 |
| BM8 | The stop of Tier 11d: complex quantities (T-8): IMAGINARY literals, `complex`, `phasor`, `conj`, `re`, `im`, `abs`, `arg`, `expi`, `exp`, evaluated by `mathematics.complex_numbers`; E405 at `exp(i * omega * t)`; a thin film's reflection written as a sum of phasors equals the Tier 11d preset's within its range | `next/types.py`, `next/evaluate.py`, `next/tables/functions.toml` | `tests/test_language_complex.py` | a Tier 11d program of a thin film | BM2 |
| BM9 | Stop 9 (Tier 13b): spacetime as a space with the chart `lab` and η; raising and lowering with T-26's units; `FourVector` as V(spacetime); the Lorentz and Poincaré groups as values with `boost` and membership; their action on tensors; the signature fixed at (−, +, +, +) for the language, `physics/quantum/thomas/groups.py`'s Lorentz matrices converted from (+, −, −, −) in a logged re-opening of Tier 16c, the Wigner rotation of A16c.1 unchanged within its ranges | `mathematics/groups.py`, `mathematics/spacetime.py`, `next/spaces.py`, `physics/quantum/thomas/groups.py` | `tests/test_mathematics_groups.py`, `tests/test_language_spacetime.py`, the Tier 16c modules touched | T-9's | BM4, BM5, BT3 |
| BM10 | Stop 9: `field_tensor` and `hodge` in the prelude; `heaviside_E`, the law function of A11.43 read from `retarded.py`; program 4.1 gives its eight readings to the ends of section 4.1, and section 2.2's refused literal its E461 | `next/prelude/tier13b.scene`, `next/tables/functions.toml`, `next/tables/intrinsics.toml` | `tests/test_language_tier13b_tensors.py` | 4.1's | BM9 |
| BM11 | Stop 10 (Tiers 15a to 15d): charts of mixed units (T-23), the metric's components checked by the factor rule (T-24, T-26), the domain proven by evaluation over its box, the Christoffel symbols by nested duals (`mathematics.calculus`) with their chart-bound type (T-27, E462, E314), the Riemann tensor, the Killing vectors read from a metric's text; Schwarzschild's Kretschmann scalar R_abcd R^abcd = 12 r_s² / r⁶ holds within its range at r = 10 r_s | `mathematics/curvature.py`, `next/charts.py` | `tests/test_mathematics_curvature.py`, `tests/test_language_charts.py` | none | BM9, BT6 |
| BM12 | Stop 10: the geodesic law (`law geodesic on B in C`), `point` and `perihelion_velocity`; the Killing quantities in the Laws table (T-33); program 4.4 gives 42.98 arcseconds a century within RK4's estimate (A15b.4) and its verdict, 0.45 σ; under `spacetime newton` `laws runge_lenz` is accepted, and under Sch refused (E465); E862 on a plunge through the domain's edge | `physics/relativity/general/geodesic.py`, `next/prelude/tier15b.scene`, `next/tables/constructs/tier15b.toml` | `tests/test_tier15b_geodesic.py`, `tests/test_language_tier15b.py` | 4.4's | BM11, BM6 |
| BM13 | Stop 12 (Tier 14a): the complex type held as a disc from Tier 14a (`complex_disc`); complex maps (`operators.Operator`) with T-15's operations; L² spaces with their value unit, `normalised` (E457), the checker's half-integer exponents (T-29, E463) and the space's boundary (E458); `on_grid` with its recorded error; the shared type of a field on a grid (`mathematics_map.md`, section 8) | `mathematics/function_space.py`, `next/types.py`, `next/evaluate.py` | `tests/test_mathematics_function_space.py`, `tests/test_language_operators.py` | a Tier 14a program of a packet in a box | BM8, BM4 |
| BM14 | Stop 12 (Tier 14b): `laplacian`, `partial`, `multiply` and `momentum` as operators with the Hermitian proof from their parts; `spectrum` with `sector` by Schur's lemma (T-18, T-21, E466), lowered to `radial_l` (estimated) and to `spectrum.eigenvalue_enclosures` for a matrix (proven); E860, E861; program 4.2 and its second program give the readings and verdicts of section 4.2 | `mathematics/operators.py`, `mathematics/spectrum.py`, `next/prelude/tier14b.scene` | `tests/test_language_tier14b_spectrum.py` | 4.2's two | BM13 |
| BM15 | Stop 12 (Tier 14c): SU(2), its algebra su(2) spanned by −iσ_k/2, `exp` with its remainder, `spin(j)` built by the ladder operators of `physics/quantum/atom/angular.py`, `cover` and `lift`; `Spinor` and the Pauli matrices moved onto complex discs; E459, E460; program 4.3 gives its readings, and section 1.12's refused program E460 | `mathematics/groups.py`, `mathematics/lie.py`, `physics/quantum/spin/spinor.py`, `pauli.py` | `tests/test_mathematics_lie.py`, `tests/test_language_tier14c.py`, the Tier 14c modules touched | 4.3's, section 1.12's | BM13, BM5 |
| BM16 | Stop 12: `decompose` with exact Clebsch–Gordan coefficients (`mathematics_map.md`, item 27); the singlet's invariance of section 4.3 proven by it; the dataset of the sign of a spinor under a whole turn, each figure of Rauch et al. (1975) and Werner et al. (1975) read from its paper with its σ (`docs/guides/data.md`), and an interferometer variant of program 4.3 with its evidence line | `mathematics/clebsch_gordan.py`, `simulation/datasets/spinor_rotation.py` | `tests/test_mathematics_clebsch_gordan.py` | 4.3's variant | BM15 |
| BM17 | Stop 14 (Tiers 16a to 16c): SL(2, C) and its two-to-one map onto the Lorentz group; the Dirac representation; the gamma matrices as a Clifford algebra, {γ^μ, γ^ν} = −2η^{μν} under the signature (−, +, +, +) (M. Srednicki, *Quantum Field Theory*, 2007, chapter 36), proven entry by entry (`mathematics_map.md`, items 25 and 26); the Wigner rotation of A16c.1 read from the group | `mathematics/lie.py`, `mathematics/clifford.py`, `physics/quantum/relativistic/dirac.py` | `tests/test_mathematics_clifford.py`, the Tier 16a modules touched | a Tier 16a program of a Dirac packet | BM15, BM9 |
| BM18 | Stop 15 (Tiers 17a to 17d): U(1) links as elements (the angles of `u1_lattice.py`), a gauge transformation as a group action on fields, `symmetry U(1) of Links` proven by the plaquette's cancellation (A17c.2), Elitzur's zero as T-36's prediction (A17c.10); SU(3) with its eight generators and the octet's representation (A17d.12); the CKM matrix as an element of U(3) whose unitarity is proven on its discs (A17d.11) | `mathematics/groups.py`, `mathematics/lie.py`, `physics/fields/lattice/u1_lattice.py`, `physics/fields/standard_model/ckm.py` | `tests/test_language_tier17.py`, the Tier 17c and 17d modules touched | a Tier 17c program of the U(1) lattice | BM15 |
| BM19 | Stop 16 (Tier 18a): the expanding universe's chart, its scale factor a function of cosmic time; its symmetries (the spatial isometries, and no time shift, so a comoving photon's energy is not conserved and its redshift is read in its place); a comoving galaxy's redshift equals the Tier 18a preset's within its range | `next/prelude/tier18a.scene`, `next/charts.py` | `tests/test_language_tier18a.py` | the corpus of Tier 18a | BM11, BT7 |
| BM20 | After BM2: section 1.3's table as data (each type's type text, functions, tier and module), read from this file by the conformance test as Q9 reads section 2; the manual's pages of the types generated (T10) | `next/tables/types.toml`, `tests/test_language_conformance.py` (types), `next/manual/` | `tests/test_language_conformance.py` | none | BM2 |

## 7. The open decisions for the owner

Each is taken under the decision rule (item 94) with its reason; the owner may overrule any. Those marked owner-level
change what a person writes.

| Id | Decision | Reason | Owner-level |
|---|---|---|---|
| P4.1 | `space`, `chart` and `symmetry` are keywords of the one language, each reserved in the commit that builds it, with note 163's migration. | Each opens a statement with a grammar of its own (a type, a chart's coordinates); no program of the 882 names one of them. | yes |
| P4.2 | The language's signature is (−, +, +, +), the one `mathematics/spacetime.py` holds (A13.2); `physics/quantum/thomas/groups.py`'s (+, −, −, −) is converted at BM9. | One signature for every program; the engine's 4-vectors already hold this one; the conversion is a logged re-opening of Tier 16c. | yes |
| P4.3 | Angles along coordinates keep their exponent (the strict reading, T-28), and a program writes each conversion; a moment of inertia stays in kg m² until the owner rules on Mohr and Phillips's kg m² rad⁻². | D6 made the angle a kind; the strict reading finds every place a radian is read as one, and the alternative changes Tier 6's units. | yes |
| P4.4 | Half-integer exponents live in the checker alone and are erased at the lowering, as k is (T-29). | The engine's `Dimension` holds whole exponents (`mathematics/quantity.py`), a Tier 0 type; only wave functions need halves. | no |
| P4.5 | An index expression raises and lowers by the space's metric where a variable repeats with one variance, and records each metric it inserts (T-14). | The theory writes F_μν F^μν with one F; an explicit `raise` stays for a program that wants it written. | yes |
| P4.6 | One complex type with two enclosures, a rectangle to Tier 14a and a disc from it (T-8). | A person writes one complex number; the enclosure is the method's choice, and its change is recorded with its widening. | no |
| P4.7 | An operator's domain is its function space's boundary, one per space (T-18). | The boundary condition belongs to the states; two operators on one space with two boundaries would not compose. | yes |
| P4.8 | A tensor's type text gives the unit of its components in the space's own chart; the base unit is the checker's (T-24). | The person writes the unit the textbook writes (T for F, kg m² for I); the base unit (Wb for F) is derived. | yes |
| P4.9 | Law rows gain `symmetries` and bends gain `breaks`; Noether's quantities enter the Laws table on their own, and `laws runge_lenz` is added at Tier 10 (T-32, T-33, T-37). | A conserved quantity is a theorem of a symmetry and its premise; the checker can state both. | no |
| P4.10 | An identifier begins with a letter, and `_` alone is an operator (T-39). | The lower index needs a mark; no program of today begins a name with `_`. | yes |
| P4.11 | The tensor type enters at Tier 6 (the inertia tensor, A6.15), its variance at 13b, charts of mixed units at 15b; complex numbers at 11d; groups as values at 6, the scene's symmetries at 10 (T-2). | Each enters with the first physics that needs it, keeping the ladder. | no |
| P4.12 | The imaginary unit is the literal `4i`, with `complex(a, b)` beside it. | Physics writes i; the literal needs no reserved name, and `i` stays free for a repeat's index. | yes |
| P4.13 | The groups move to `mathematics/groups.py` (BM5), and `physics/relativity/special/lorentz.py`'s boost and `thomas/groups.py`'s are one function after BM9. | The map of the mathematics lists the duplicate (`mathematics_map.md`, section 6); the owner's rule is one named function. | no |

The questions for the owner, each with the decision taken meanwhile:

1. The three keywords in the one language (P4.1)? Taken: yes.
2. The angle's exponent through tensors: strict, as taken (P4.3), or a moment of inertia in kg m² rad⁻² so that Iω
   and Noether's p_φ share one unit? Taken: strict with conversions written; the second choice waits for the owner.
3. Automatic raising in index expressions (P4.5)? Taken: yes, recorded.
4. The signature (−, +, +, +) for every program (P4.2)? Taken: yes.
5. The order of the rows follows the stops (Stop 10 before Stop 12, section 6). Taken: yes; BM11 and BM12 need no
   row of Tier 14.
