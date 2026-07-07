def format_report(results: dict, spec_path: str, code_path: str) -> str:
    lines = []
    lines.append("=" * 55)
    lines.append("  COLONY VERIFICATION REPORT")
    lines.append("=" * 55)
    lines.append(f"  Spec: {spec_path}")
    lines.append(f"  Code: {code_path}")
    lines.append(f"  Status: {_overall_status(results)}")
    lines.append("")

    gate_order = ["scope", "clarity", "completeness", "validation"]
    gate_labels = {
        "scope": "Gate 1: SCOPE",
        "clarity": "Gate 2: CLARITY",
        "completeness": "Gate 3: COMPLETENESS",
        "validation": "Gate 4: VALIDATION",
    }

    pass_count = 0
    fail_count = 0
    warn_count = 0

    for gate_name in gate_order:
        gate_result = results.get(gate_name, {})
        label = gate_labels.get(gate_name, gate_name.upper())
        status = gate_result.get("status", "SKIP")
        checks = gate_result.get("checks", [])

        if status == "PASS":
            pass_count += 1
        elif status == "FAIL":
            fail_count += 1
        else:
            warn_count += 1

        lines.append(f"  {label:<25} {_status_badge(status)}")

        for check in checks:
            c_status = check.get("status", "")
            detail = check.get("detail", "")
            name = check.get("name", "")
            if detail:
                lines.append(f"    {'':>25} {_status_marker(c_status)} {name:<25} {detail}")
            else:
                lines.append(f"    {'':>25} {_status_marker(c_status)} {name}")

        lines.append("")

    lines.append("-" * 55)
    total_gates = len(gate_order)
    lines.append(f"  SUMMARY:  {pass_count} PASS  /  {fail_count} FAIL  /  {warn_count} WARN  /  {total_gates} TOTAL")

    if fail_count > 0:
        lines.append("")
        lines.append("  FAILED GATES:")
        for gate_name in gate_order:
            gate_result = results.get(gate_name, {})
            if gate_result.get("status") == "FAIL":
                for check in gate_result.get("checks", []):
                    if check.get("status") == "FAIL":
                        lines.append(f"    ! {check.get('name', '?')}: {check.get('detail', '')}")

    lines.append("=" * 55)
    return "\n".join(lines)


def _overall_status(results: dict) -> str:
    for gate in ["scope", "clarity", "completeness", "validation"]:
        if results.get(gate, {}).get("status") == "FAIL":
            return "FAIL"
    for gate in ["scope", "clarity", "completeness", "validation"]:
        if results.get(gate, {}).get("status") in ("WARN", "ERROR"):
            return "WARN"
    return "PASS"


def _status_badge(status: str) -> str:
    if status == "PASS":
        return "[PASS]"
    elif status == "FAIL":
        return "[FAIL]"
    elif status == "WARN":
        return "[WARN]"
    return "[SKIP]"


def _status_marker(status: str) -> str:
    if status == "PASS":
        return "OK"
    elif status == "FAIL":
        return "XX"
    elif status == "WARN":
        return "~~"
    elif status == "ERROR":
        return "!!"
    elif status == "SKIP":
        return "--"
    return "??"
