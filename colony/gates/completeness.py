from ..core.state_tracker import StateTracker


def run(spec: dict, code: str, config: dict) -> dict:
    cfg = config["completeness"]

    aspects = {
        "assertions": _has_assertions(code),
        "error_case": _has_error_handling(code),
        "edge_cases": _has_edge_cases(code, spec),
        "usage_example": _has_usage_example(code),
    }

    checks = []
    passed = sum(1 for v in aspects.values() if v)

    for name, present in aspects.items():
        checks.append({
            "name": name,
            "status": "PASS" if present else "FAIL",
            "detail": "present" if present else "missing",
        })

    tracker = StateTracker()
    state_results = tracker.check_state_persistence(code)
    for r in state_results:
        checks.append({
            "name": r["check"],
            "status": r["status"],
            "detail": r["detail"],
        })

    aspects_found = sum(1 for v in aspects.values() if v)
    if aspects_found < cfg["fail_aspects"]:
        overall = "FAIL"
    elif aspects_found < cfg["min_aspects"]:
        overall = "WARN"
    else:
        overall = "PASS"

    return {"status": overall, "checks": checks}


def _has_assertions(code: str) -> bool:
    return any(kw in code for kw in ["assert", "if .* raise", "if .* return False", "if .* return None"])


def _has_error_handling(code: str) -> bool:
    return "except" in code or "raise" in code or "throw" in code


def _has_edge_cases(code: str, spec: dict) -> bool:
    edge_fields = [v for k, v in spec.items() if "edge" in k.lower() or "Edge" in k]
    if not edge_fields:
        return True
    for val in edge_fields:
        tokens = val.lower().split()
        for t in tokens[:3]:
            if t in code.lower():
                return True
    return False


def _has_usage_example(code: str) -> bool:
    lines = code.split("\n")
    for line in lines:
        stripped = line.strip()
        if stripped.startswith("# ") or stripped.startswith("//"):
            if any(kw in stripped.lower() for kw in ["example", "usage", ">>>", "input", "output"]):
                return True
        if ">>>" in stripped:
            return True
    return False
