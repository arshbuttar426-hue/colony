import re


class PatternMatcher:
    PATTERNS = {
        "function_def": r"def \w+\([^)]*\)\s*(->\s*\w+)?:",
        "class_def": r"class \w+",
        "decorator": r"@\w+",
        "export": r"export\s+default",
        "type_annotation": r":\s*\w+(?:\[[^\]]*\])?",
        "docstring": r'""".*?""".',
        "exception": r"raise\s+\w+",
        "error_handler": r"except\s+\w+",
        "import_stmt": r"(?:import|from)\s+\w+",
        "lock_stmt": r"threading\.Lock\(\)",
    }

    TRANSLATION_TABLE = {
        "function_def": ["Function name", "Parameter 1", "Parameter 2"],
        "export": ["Export"],
        "exception": ["Error handling", "Error"],
        "error_handler": ["Error handling"],
        "lock_stmt": ["Thread safety"],
        "import_stmt": ["Standard lib only"],
    }

    def match(self, code: str, spec: dict) -> list[dict]:
        results = []
        found_patterns = {}
        for name, pattern in self.PATTERNS.items():
            matches = re.findall(pattern, code)
            found_patterns[name] = len(matches)

        for pattern_name, spec_fields in self.TRANSLATION_TABLE.items():
            for field in spec_fields:
                if field in spec:
                    count = found_patterns.get(pattern_name, 0)
                    if count == 0 and pattern_name in ["lock_stmt"]:
                        results.append({
                            "pattern": pattern_name,
                            "spec_field": field,
                            "status": "FAIL",
                            "detail": f"Expected {pattern_name} but none found",
                        })
                    elif count > 0:
                        results.append({
                            "pattern": pattern_name,
                            "spec_field": field,
                            "status": "PASS",
                            "count": count,
                        })
        return results
