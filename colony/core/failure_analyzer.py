class FailureAnalyzer:
    INTERPRETATIONS = {
        "complexity": [
            "Function is doing too many things — split into smaller units",
            "Nested conditionals can be flattened with guard clauses",
            "Consider extracting helper functions for each branch",
        ],
        "size": [
            "Module exceeds recommended size — extract related logic",
            "Consider separating core logic from ancillary concerns",
            "Some inline code may be redundant with library functions",
        ],
        "coverage": [
            "Missing assertions — edge cases may cause runtime errors",
            "Consider adding a main guard or test entry point",
            "Error paths should be tested explicitly",
        ],
        "drift": [
            "Spec field not reflected in output — may have been renamed",
            "Check if the field value appears under a different key",
            "The implementation may not have incorporated this requirement",
        ],
        "stdlib": [
            "Non-standard library import detected — verify it's necessary",
            "Consider replacing with stdlib equivalent where possible",
            "If the dependency is essential, document the rationale",
        ],
    }

    def analyze(self, failures: list[dict]) -> list[dict]:
        diagnoses = []
        for failure in failures:
            check = failure.get("check", failure.get("gate", ""))
            interpretations = self.INTERPRETATIONS.get(check, [
                "Review the failing gate output for specifics",
                "The spec may need clarification",
                "The implementation may need structural changes",
            ])
            diagnoses.append({
                "field": failure.get("field", failure.get("gate", "unknown")),
                "status": failure.get("status", "FAIL"),
                "detail": failure.get("detail", ""),
                "interpretations": interpretations[:3],
                "escalation_count": 1,
            })
        return diagnoses
