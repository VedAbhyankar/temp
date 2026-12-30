# The product: a physics compiler with its IDE (owner note 174, 2026-12-06)

The project becomes one product: a language that writes worlds as physics does, a compiler that checks them
against physical principles and emits fast code with proven error bounds, and the sandbox as its IDE. Two tracks
run at once. Track A gates every release.

## Track A: the product

1. Every program works when a person opens it. `tools/program_sweep.py` opens, plays and photographs every
   program; a release has no broken program in it.
2. The sandbox is calm and fast. Every click takes less than 100 ms. Light worlds play at 60 fps.
3. The compiler is complete: lex, parse, link, check, action, emit, lower, run. Back ends sit behind one
   interface (reference, emitted Python, emitted C, later WebAssembly). The reference engine stays the truth;
   every back end's enclosures must hold the reference's values.
4. The sandbox becomes the IDE: an editor for the program, run, the views, the principles report, the theory map.
5. Packaging: a desktop application first, then the web through the WebAssembly back end.

A release is checked the way the owner uses it: open, play, look, read.

## Track B: depth

Tiers 15 to 19 on the action form; the idealized parts library; phase-space diagrams; every Markdown file to
ASD-STE100; the book. Track B works at a smaller share of usage, and its results enter Track A's releases.

## Films

Films are programs. The camera, the frame of reference (`frame rest of <body>`, drawn through the Lorentz
transformation), split screens and captions are language rows; the renderer is a back end that executes them.
