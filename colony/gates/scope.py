from ..core.pattern_matcher import PatternMatcher
from ..core.constraint_enforcer import ConstraintEnforcer
from ..core.priority_router import PriorityRouter


def run(spec: dict, code: str, config: dict) -> dict:
    cfg = config["scope"]
    lines = code.split("\n")
    code_line_count = len([l for l in lines if l.strip()])

    max_allowed = cfg["core_max"]
    if "Class name" in spec:
        max_allowed = cfg["api_max"]
    if "test" in spec.get("Export", "").lower():
        max_allowed = cfg["test_max"]

    warn_at = int(max_allowed * cfg["warn_multiple"])
    fail_at = int(max_allowed * cfg["fail_multiple"])

    if code_line_count >= fail_at:
        size_status = "FAIL"
    elif code_line_count >= warn_at:
        size_status = "WARN"
    else:
        size_status = "PASS"

    matcher = PatternMatcher()
    pattern_results = matcher.match(code, spec)

    enforcer = ConstraintEnforcer()
    enforcer.establish(spec)
    constraint_results = enforcer.measure_and_correct(code_line_count, code)

    checks = [
        {
            "name": "size",
            "status": size_status,
            "detail": f"{code_line_count} lines (limit: {max_allowed})",
            "actual": code_line_count,
            "limit": max_allowed,
        },
    ]

    failed_patterns = [p for p in pattern_results if p["status"] == "FAIL"]
    if failed_patterns:
        for p in failed_patterns:
            checks.append({
                "name": f"pattern_{p['pattern']}",
                "status": "FAIL",
                "detail": p["detail"],
            })

    for c in constraint_results:
        checks.append({
            "name": c["field"],
            "status": c["status"],
            "detail": f"expected {c['expected']}, got {c['actual']}",
        })

    statuses = [c["status"] for c in checks]
    if "FAIL" in statuses:
        overall = "FAIL"
    elif "WARN" in statuses or "ERROR" in statuses:
        overall = "WARN"
    else:
        overall = "PASS"

    return {"status": overall, "checks": checks}
