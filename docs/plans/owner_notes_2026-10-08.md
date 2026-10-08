# The owner's notes of 2026-10-08

Read from the `main` the owner last pulled. Each is a rule for every session and agent from now on; the book session
(or whichever session holds the book) plans them into `docs/book/REWORK.md`.

## The book: self-contained, every experiment in full

1. Self-contained. Everything that can be learned about the physics is in the book; the reader goes outside it only
   to check a reference or read further. Mathematics may be cited; physics may not.
2. A historical result is never named and then replaced by its modern form. The original experiment or observation
   is told in full: the question, the setup and apparatus (drawn, with dimensions), the procedure, the numbers as
   recorded (a table from the source), the reduction from the numbers to the result, the result with its uncertainty
   as the author gave it and as we would give it, what was wrong or limited, and only then the modern form mapped term
   by term (`docs/book/STYLE.md`).
3. No quantity appears without how it was found. "The distance to the Moon" comes with its measurements: Aristarchus
   and Hipparchus (eclipse geometry), Ptolemy's parallax, the 17th- to 19th-century parallaxes, radar and lunar laser
   ranging, each with its numbers and uncertainty. The same for every constant and datum the book uses (g, G, the
   astronomical unit, c, e, the masses of the planets, Avogadro's number).
4. Every leap of perspective worked out at length, at the tier where it arises:
   - mass: inertial mass (the response to a force), gravitational mass (the source and receiver of gravity), and why
     there is no "spring mass" (a spring's stiffness belongs to the spring) while there is an "electric mass" (charge,
     the electric analogue of gravitational mass, with no equivalence to inertia); the equivalence of inertial and
     gravitational mass as a measured fact (Newton's pendulums, Bessel, Eötvös, MICROSCOPE) and a principle;
   - force as cause of change of motion, against force as the gradient of a potential (both views, owner notes
     2026-10-07);
   - forces and fields; conservation laws as consequences of the force laws, against conservation assumed and the
     force laws derived from it (symmetries, Noether);
   - and every similar shift (absolute and relative motion, instantaneous action and fields, determinism and
     statistics).
5. References: a citation goes in one click to the source's link. The present two-step path (citation to a list of
   reference links, then to another page with the actual link) is removed in `tools/build_book.py`.
6. More oomph: figures and diagrams of every apparatus; screenshots of the simulation at the moments a passage
   discusses (owner notes 2026-10-07); worked examples with numbers; the story told with the people and the stakes.

## Merges in tier order

Branches merge into `main` in tier order (0, 1, 2, ... 11a, 11b, 11c, 11d, 12, 13b), within a tier in dependency
order: a later tier's branch waits for every passed branch of an earlier tier that is ready. The order of the open
branches is in `HANDOVER.md`, section 8.
