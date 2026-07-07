# Colony — Methodology Overlay

> Drop this file into any project as CLAUDE.md, .cursorrules, or AGENTS.md to activate Colony methodology on top of your existing agent harness.

## Core Metric: Information Retention Ratio (IRR)

```
IRR = preserved_fields / total_input_fields
```

Every pipeline stage that converts structured data to text MUST have IRR measured. IRR < 0.3 = FAIL, IRR < 0.5 = WARN.
- **Template filling at T=0.3 instead of T=1.5 recovers ~55% of lost data** — this is the single highest-impact change you can make.

## Pre-Code Veto (Specificity Engine)

Before writing ANY code, ALL 5 must pass:

| Criteria | Check |
|---|---|
| Exact file path named | YES/NO |
| Function/class named | YES/NO |
| Inputs/outputs typed | YES/NO |
| ≥3 test cases planned | YES/NO |
| Call site identified | YES/NO |

Any NO → reject proposal. Don't proceed until all pass.

## Temperature Control

| Stage | Temp | Why |
|---|---|---|
| Template filling, transforms | 0.1–0.3 | No creativity needed |
| Code generation with specs | 0.3–0.5 | Follow structure |
| Creative / novel solutions | 0.7–1.2 | Exploration |
| Brainstorming | 1.2–1.5 | Maximum variation |

## Verification Gates

1. **Scope** — code ≤50 lines, api ≤85, test ≤130. WARN at 1.5x, FAIL at 2x.
2. **Clarity** — cyclomatic complexity ≤4 (core), ≤7 (api). ≤1 unfamiliar concept per explanation.
3. **Completeness** — assertions + usage example + error case for code. 3 aspects for explanations.
4. **Validation** — does output match original intent? **FAIL overrides all other gates.**

## Gate Failure Protocol

```
Record what failed → Fix (back to Phase 3) → Retry all 4 gates → Escalate if 3rd failure
```

## Fractal Invariant

Every sub-task, phase, and gate follows: **Predetermine → Normalize → Optimize → Verify**

---

*Every insight terminates in code. Every path is predetermined before execution. No abstraction without a file path.*
