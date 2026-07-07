from ..core.field_preserver import FieldPreserver
from ..core.change_log import ChangeLog
from ..core.priority_router import PriorityRouter


def run(spec: dict, code: str, config: dict) -> dict:
    cfg = config["validation"]

    preserver = FieldPreserver()
    sorted_spec = preserver.sort(spec)
    irr = preserver.measure(spec, code)
    field_results = preserver.field_report(spec, code)

    router = PriorityRouter()
    weighted_score = router.score(field_results)
    weighted_fields = router.allocate(spec)

    changelog = ChangeLog()
    changelog.commit({"spec_fields": list(spec.keys())})
    changelog.commit({"code_preserved": [r["field"] for r in field_results if r["preserved"]]})
    chain_violations = changelog.verify()

    checks = [
        {
            "name": "irr",
            "status": "PASS" if irr >= cfg["irr_threshold"] else "FAIL" if irr < cfg["irr_warn"] else "WARN",
            "detail": f"IRR {irr:.0%} (threshold {cfg['irr_threshold']:.0%})",
            "irr": irr,
        },
        {
            "name": "field_coverage",
            "status": "PASS" if irr >= cfg["irr_threshold"] else "WARN",
            "detail": f"{sum(1 for r in field_results if r['preserved'])}/{len(field_results)} fields preserved",
        },
        {
            "name": "weighted_score",
            "status": "PASS" if weighted_score >= cfg["irr_threshold"] else "WARN",
            "detail": f"Weighted preservation: {weighted_score:.0%}",
        },
    ]

    if chain_violations:
        for v in chain_violations[:3]:
            checks.append({
                "name": f"drift:{v.get('field', 'chain')}",
                "status": "WARN",
                "detail": v["detail"],
            })

    overall = "PASS" if all(c["status"] == "PASS" for c in checks) else \
              "WARN" if any(c["status"] == "WARN" for c in checks) else "FAIL"

    return {
        "status": overall,
        "checks": checks,
        "field_results": field_results,
        "sorted_spec": sorted_spec,
    }
