# Security Policy

## Architectural Security Guarantees

- Pure Python stdlib core: `mathematics/`, `physics/`, `simulation/`, and `physics_engine/` carry zero third-party numeric dependencies and make zero network calls during compilation or solving.
- No C99 or ctypes in core runtime: `--target c` and `--target wgsl` emit standalone source text strings; nothing runs automatically without user invocation.
- Isolated optional ML: `.venv-mlx/` is never imported by the core compiler or SDK.
- Single-threaded determinism (`A0.49`): reproducible outputs and SHA-256 V&V certificates via `world certify`.

## Air-Gapped / On-Premises Deployment

```bash
docker build -t physics-engine:0.2.0 .
docker run --rm --network none -p 8765:8765 -v "$PWD/worlds:/app/worlds:ro" physics-engine:0.2.0
```

Zero customer `.scene` programs or simulation trajectories leave the host unless the operator explicitly enables an external API backend.

## Reporting Vulnerabilities

Open a private GitHub Security Advisory on the repository. Do not post vulnerabilities in public issues. Include the engine version (`0.2.0`), a minimal `.scene` reproducer, and expected vs observed behavior.
