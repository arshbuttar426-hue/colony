# Colony — Structured Verification for Code Generation

> Code that tells you where it'll break, before it breaks.

Colony is a structured verification protocol for AI-assisted code generation, with a CLI tool that automates the gates. Replaces "hope it's right" with explicit checks at every stage.

```
pip install colony
colony verify spec.md --code solution.py
```

## The 4-Phase Pattern

Every coding task passes through four phases in sequence:

```
Predetermine → Normalize → Optimize → Verify
```

Each phase has its own sub-gates. Nothing ships until all gates pass.

## CLI Tool

```bash
colony verify task.md --code solution.py
```

Reads a specification file (markdown table), runs 4 verification gates against your code, and produces a structured report:

- **Scope** — are size and constraints satisfied?
- **Clarity** — is complexity within bounds?
- **Completeness** — are assertions, error handling, and edge cases covered?
- **Validation** — are all spec fields preserved in the output?

See `METHODOLOGY.md` for the full framework.

## Quick Start (Methodology)

Drop `OVERLAY.md` into your project as `AGENTS.md`, `CLAUDE.md`, or `.cursorrules` to activate Colony methodology on any agent harness.

## Benchmark

The `benchmark/` directory contains a competitive comparison against Ponytail and CrewAI across 5 common coding tasks. Run:

```bash
cd benchmark
python3 colony_runner.py tasks
python3 ponytail_runner.py tasks
python3 crewai_runner.py tasks
python3 measure.py
```

## License

MIT. Free. Use it, fork it, improve it.
