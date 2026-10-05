# Physics Engine From Scratch — Project Instructions

Full spec (tier-by-tier physics scope, math additions, forbidden items, acceptance
scenarios, literature citations, assumptions registry, telemetry layer):
/Users/brokencryptex/Desktop/physics-engine/Physics Engine From Scratch — Tiered Build Specification.md

Read that doc in full before writing any code. It is the source of truth; this file
is just the distilled operating rules so you don't have to re-fetch it every turn.

## Non-negotiable rules

1. No `numpy`, `scipy`, or any third-party vector/matrix/physics library in `engine/`.
   `math` stdlib only. Visualization (`viz/`) is a separate package that only reads
   engine state — never computes physics, never gets imported by `engine/`.
2. No abstraction before its triggering failure, with ONE stated exception: `Vector`
   is dimension-parametric from Tier 1 onward (2D/3D is a config choice, not a later
   refactor) — this is Rule 8 in the spec, an explicit foundational assumption, not
   premature engineering. Every other class/concept waits for a failing test.
3. One physics concept per tier. A tier's module never imports a module from a later
   tier. Check this before writing code for tier N.
4. Every tier starts with a failing test, written in the *current* tier's vocabulary,
   that encodes the tier's "trigger to leave" scenario from the spec. Only then write
   the minimum code to pass it.
5. A tier is closed once its scenarios pass. Don't pre-emptively generalize a closed
   tier while working on a later one — if tier N+2 needs tier N's class extended,
   that's a new, logged, deliberate re-opening of tier N (its own commit).
6. Commit format:
   ```
   tier<N>: <capability this adds>

   Failure: <the exact scenario tier N-1 could not handle>
   Adds: <new class/function, named explicitly>
   Excludes: <what was deliberately NOT added even though tempting>
   Ref: <literature source + lecture/section>
   ```
7. Cite the literature (course, instructor, lecture number) in `docs/tier_notes/tierN.md`
   for every tier, per the Literature Map in the spec.
8. If a tier boundary turns out wrong while implementing, say so explicitly with the
   concrete code-level reason — don't quietly reorder tiers.
9. When genuinely unsure about a tolerance, numerical method, or scope call (e.g.
   "does this need Vector3 yet"), stop and ask rather than guessing.

## Repo layout

```
engine/
  tier0_kinematics_scalar/
  tier1_vectors/
  tier2_dynamics/
  ... (one package per tier, see spec for full list through tier13_stretch/)
tests/
  <mirrors engine/, one test module per tier, scenario-named>
viz/
docs/
  tier_notes/<tierN>.md
```

## Start here

Work tier 0 first. Do not read ahead into later tiers' implementation details beyond
what's needed to know tier 0's boundary. Write `tests/test_tier0_ball_drop.py` first
(the free-fall scenario from the spec), watch it fail, then write
`engine/tier0_kinematics_scalar/` to pass it.
