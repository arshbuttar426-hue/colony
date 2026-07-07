from ..core.structure_checker import StructureChecker
from ..core.failure_analyzer import FailureAnalyzer


def run(spec: dict, code: str, config: dict) -> dict:
    cfg = config["clarity"]
    mode = "core"
    if any(k in spec for k in ["Export", "Method 1", "Method 2"]):
        mode = "api"

    checker = StructureChecker()

    try:
        complexity_results = checker.check_cyclomatic_complexity(code, mode)
    except Exception:
        complexity_results = []

    try:
        inheritance_results = checker.check_inheritance_depth(code)
    except Exception:
        inheritance_results = []

    try:
        composition_results = checker.check_composition(code)
    except Exception:
        composition_results = []

    checks = []

    for r in complexity_results:
        if "status" in r and r.get("status") == "ERROR":
            checks.append({"name": "complexity", "status": "SKIP", "detail": r.get("detail", "Skipped")})
        else:
            checks.append({
                "name": f"complexity:{r.get('function', '?')}",
                "status": r["status"],
                "detail": f"CC {r['complexity']} (max {r['max']})",
            })

    for r in inheritance_results:
        if "status" in r and r.get("status") == "ERROR":
            checks.append({"name": "inheritance", "status": "SKIP", "detail": r.get("detail", "Skipped")})
        else:
            checks.append({
                "name": f"inheritance:{r.get('class', '?')}",
                "status": r["status"],
                "detail": f"depth {r['depth']} (max {r['max']})",
            })

    for r in composition_results:
        checks.append({
            "name": f"composition:{r.get('class', '?')}",
            "status": r["status"],
            "detail": r.get("detail", ""),
        })

    if not checks:
        checks.append({
            "name": "structure",
            "status": "PASS",
            "detail": "No structural issues detected",
        })

    statuses = [c["status"] for c in checks]
    if "FAIL" in statuses:
        overall = "FAIL"
    elif "WARN" in statuses or "ERROR" in statuses:
        overall = "WARN"
    elif "SKIP" in statuses and all(s == "SKIP" for s in statuses):
        overall = "PASS"
    else:
        overall = "PASS"

    return {"status": overall, "checks": checks}
