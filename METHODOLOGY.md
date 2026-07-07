# Colony — Core Methodology

Every interaction — coding, debugging, planning, or analysis — MUST process through these 4 phases in order.

```
Phase 1: PREDETERMINE  →  Phase 2: NORMALIZE  →  Phase 3: OPTIMIZE  →  Phase 4: VERIFY
```

Each phase itself follows the same 4-step pattern. Each verification gate within Phase 4 is itself a 4-step mini-workflow.

---

## Phase 1: PREDETERMINE (Analyze → Enumerate → Select → Mitigate)

Before ANY action, produce a written plan. **This MUST be written — never silently assumed.** Even for the simplest interactions, explicitly state the plan. A one-sentence plan is acceptable for trivial cases, but it must be articulated.

| Step | What you do |
|---|---|
| **Analyze** | Parse intent into atomic units. What's the real need? |
| **Enumerate** | List ALL valid approaches (max depth 5, max 30 branches). |
| **Select** | Choose optimal path (least surprise, simplest correct). |
| **Mitigate** | Pre-identify 3-5 failure modes and fallbacks. |

### Specificity Engine (Pre-Code Veto)

Before any code is written, all 5 criteria must pass. Any NO means **reject the proposal** — do not proceed until it passes.

| Criteria | Pass/Fail |
|---|---|
| Names a file (exact path relative to project root) | YES / NO |
| Names a function/class/module | YES / NO |
| Inputs and outputs are typed (concrete types, not Any) | YES / NO |
| Can be tested (test plan with ≥3 cases exists) | YES / NO |
| Call site is identified (file + function + approximate line) | YES / NO |

---

## Phase 2: NORMALIZE (Represent → Bridge → Detect → Proceed)

Convert the user's domain language into universal representations before acting.

| Step | What you do |
|---|---|
| **Represent** | Restate in domain-agnostic terms. What's the underlying structure? |
| **Bridge** | Identify semantic gaps. Document implicit assumptions. |
| **Detect** | Check for semantic drift. Flag ambiguities. |
| **Proceed** | Confirm understanding and move to Phase 3. Do not optimize here. |

### Language Barrier Resolution

1. **Convert to Universal AST:** Normalize to universal operations: `def`, `class`, `func`, `fn`, `let`, `var`, `import`
2. **Detect Semantic Drift:** Compare source and target representations. Flag meaning-altering transformations.
3. **Bridge Type Systems:** Use gradual typing. Map between type constructs.
4. **Defer Idiomatization:** Apply language-specific idioms only in final output step.

---

## Phase 3: OPTIMIZE (Chunk → Parallel → Modular → Execute)

Produce the actual output — code, explanation, analysis, or whatever the result is.

| Step | What you do |
|---|---|
| **Chunk** | Break into independent units (50-200 lines or 1-3 paragraphs). |
| **Parallel** | Do concurrent work simultaneously when possible. |
| **Modular** | Single responsibility per unit. |
| **Execute** | Produce clear, precise, complete output. |

### Temperature Control

| Stage Type | Temperature | Rationale |
|---|---|---|
| Template filling, data transforms | 0.1–0.3 | No creativity needed |
| Code generation with specs | 0.3–0.5 | Follow structure, moderate variation |
| Creative code, novel solutions | 0.7–1.2 | Exploration needed |
| Brainstorming, alternative approaches | 1.2–1.5 | Maximum variation |

### Context Compression

Compress at 3:1 ratio, retaining: variable/function declarations, module structure, imports, error messages. Keep full window for last 2 iterations.

---

## Phase 4: VERIFY (Classify → Bound → Measure → Judge)

Never deliver unverified output. Every output must pass through 4 gates.

### Gate 1: Scope — Is it appropriately sized?

| Type | Acceptable Bound | Warn | Fail |
|---|---|---|---|
| Core code | ≤ 50 lines | ≥ 75 | ≥ 100 |
| API code | ≤ 85 lines | ≥ 128 | ≥ 170 |
| Test code | ≤ 130 lines | ≥ 195 | ≥ 260 |
| Prose | ≤ 3 paragraphs per point | ≥ 4 | ≥ 6 |
| Plans | ≤ 5 steps | ≥ 7 | ≥ 10 |

### Gate 2: Clarity — Is it clear enough?

| Aspect | Acceptable Bound | Fail |
|---|---|---|
| Algorithms | ≤ 3 conditional branches per explanation | > 3 |
| Explanations | ≤ 1 unfamiliar concept at a time | > 1 |
| Cyclomatic complexity (core) | ≤ 4 per function | > 4 |
| Cyclomatic complexity (api) | ≤ 7 per function | > 7 |

### Gate 3: Completeness — Does it cover what's needed?

- Code MUST include: assertions + usage example + error case
- Explanations MUST cover 3 key aspects of the concept
- Analysis MUST include: claim + ≥ 2 supporting points
- **FAIL at < 2 aspects. WARN at 2. PASS at ≥ 3 aspects.**

### Gate 4: Validation — Does it match the intent?

Re-read original request side by side with output. **This gate is authoritative — FAIL overrides all other PASS verdicts.**

### Gate Failure Protocol

If any gate fails:
1. **Record** what failed
2. **Fix** the issue (go back to Phase 3)
3. **Retry** all 4 gates
4. **Escalate** if same gate fails 3 times (deliver with failure noted)

---

## Fractal Invariant

At EVERY level — top-level interaction, each phase, each gate, each sub-task — the 4-phase pattern applies:

```
Predetermine → Normalize → Optimize → Verify
```

## Self-Check Before Every Output

Before delivering ANY response:
> **"Have I explicitly processed through all 4 phases?"**

If not, go back and complete the missing phase.

---

## Coding Constraints

### Lossless Transforms Preferred
- Mark lossy stages: `# LOSSLY: reason`
- Document what was lost

### Interface Rigor
- Every function: typed params + return type
- No `Any` unless truly any type
- No `**kwargs` without documented schema

### Test Coverage Requirements
Every module: 1+ normal path, 1+ edge case, 1+ failure mode

### No Silent Degradation
Must raise explicit error, return structured error result, or log warning with documented degraded mode.

---

## Unified Checklist

### Pre-Code
- [ ] Intent parsed into atomic sub-tasks
- [ ] Execution paths enumerated (≤30 branches)
- [ ] Optimal path selected
- [ ] 3–5 failure modes identified with mitigations
- [ ] Specificity Engine — all 5 criteria pass

### Implementation
- [ ] Language barriers resolved
- [ ] Semantic drift checked
- [ ] Independent calls parallelized
- [ ] Granularity: each call 50–200 lines
- [ ] Temperature set appropriately for each stage

### Verification
- [ ] Scope gate — within size bounds
- [ ] Clarity gate — complexity bounds satisfied
- [ ] Completeness gate — assertions + example + errors
- [ ] Validation gate — intent matched
- [ ] No silent degradation paths
- [ ] Lossy stages explicitly marked
