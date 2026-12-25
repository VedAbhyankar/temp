# Collision of lattice blocks

`LATTICE_BLOCKS_COLLIDE.scene` and its twin `LATTICE_BLOCKS_COLLIDE_TAXICAB.scene` (bend A1.3 manhattan).
Each block is a 3 by 3 lattice of particles bound by springs (edges and diagonals) and dashpots. The blocks touch
through particle-to-particle contact springs with friction (A9.12, A9.33: 20000 N/m, reach 0.06 m, mu = 0.4, creep
speed 0.1 m/s). Shape, spin, moment of inertia and the bounce come from the particles and bonds. Block A is stiff and
heavy (4.5 kg, bonds 4000 N/m); block B is soft and light (1.8 kg, bonds 1500 N/m) and spins at 3 rad/s. They meet
0.12 m off-centre at 1 m/s each. In the twin the rest lengths of the diagonal bonds are the taxicab lengths (0.2 m),
so the lattice starts unstressed in that metric.

Both worlds step by `integrator stormer_verlet` (A9.34) at dt = 0.2 ms to 0.9 s.

## The energy ledger

Kinetic + stored + heat, from the reference engine (`world.py render`, the run kept in the film's run.json), with
the range the run declares (A9.6, an estimate from its shadow run at half the step, plus rounding):

| World | Before (2026-12-14, explicit Euler) | Now (the Stormer-Verlet split) |
|---|---|---|
| Euclid's | 3.258 J at the start, 3.33 J at 0.4 s, 4.26 J at 0.7 s; refused at 0.7974 s (ranges 0.1 m) | 3.257603 J +- 0.025 J at 0.9 s: drift -4.0e-4 J |
| Taxicab | 3.35 J at 0.35 s (before the touch), 6.13 J at 0.8 s | 3.258714 J at 0.9 s: drift +7.1e-4 J; 1387 kinks cut, none left whole |

The taxicab run's range grows from +-5.7e-3 J at 0.4 s to +-1.7 J at 0.9 s: the shadow run takes the kinks at other
moments and the two runs part. The nominal ledger closes to 2e-4 of the energy.

## The cause, measured

A float copy of the forces gives the engine's own numbers (3.33 J at 0.4 s, 4.26 J at 0.7 s). On it (Tier 9 notes,
"Re-openings", A9.34):

- dt, dt/2, dt/4 under explicit Euler, the scene's default: +1.25, +0.39, +0.16 J by 0.8 s in Euclid's world. The
  error is first order in the step. The cause is forward Euler on the bonds' oscillations: each step multiplies their
  energy by 1 + omega^2 h^2.
- Each term's work against its energy (Euclid's world, 0.8 s): Euler's kinetic term +0.63 J, the bonds +0.57 J, the
  contacts +0.05 J, the heat's booking +0.0004 J.
- The friction grip kappa mu N / v_c dt is at most 0.26 (0.91 at 20000 N/m): below Euler's limit 2. Friction is not
  the cause.
- The taxicab twin before any touch: +0.095 J by 0.35 s, all from the bonds under Euler. Velocity Verlet leaves 1e-3 J
  that does not fall with dt: |dx| + |dy| has a kink where a component is zero, and a step across it loses the
  energy bound of a symplectic step. With the step cut at each kink, the error falls about fourfold when dt halves.

## What the bent metric does

The exact flow of a potential with kinks keeps the energy: the potential does not depend on time. The taxicab
twin's growth was the integrator's. The metric's own effect is on angular momentum: |dx| + |dy| is not the same in
every direction, so a turn changes the bonds' lengths. Before the touch block B's spin rocks, -2.1 rad/s at 0.05 s and +1.5 rad/s
at 0.1 s, and dies away to 0.3 rad/s by 0.3 s; its energy goes to the lattice's vibrations and the dashpots' heat. In Euclid's world B spins at 3.0 rad/s until the
touch. Momentum, (2.7, 0) kg m/s, is kept in both worlds.

## Films

`~/Desktop/renderings/2026-12-15_lattice_blocks_collide_3d/`, `..._taxicab_3d/` and `..._split/`. The split film is
the program `LATTICE_BLOCKS_COLLIDE_SPLIT.scene`: its `split world "LATTICE_BLOCKS_COLLIDE.scene" | world
"LATTICE_BLOCKS_COLLIDE_TAXICAB.scene"` line runs the two programs side by side at one clock, each in its half with its
own readings and captions (`viz/film/split.py`). The back end of each half is `viz/film/lattice_space.py`.

By 0.9 s the heat is 1.254 J of 3.258 J in Euclid's world (38 %) and 2.181 J of 3.259 J in the taxicab world (67 %);
each program's caption states its own share.
