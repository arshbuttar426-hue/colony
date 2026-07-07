import re


class FieldPreserver:
    DIMENSION_MAP = {
        "Function name": "signature",
        "Class name": "signature",
        "Return type": "signature",
        "Export": "signature",
        "Parameter 1": "signature",
        "Parameter 2": "signature",
        "Parameter 3": "signature",
        "Parameter 4": "signature",
        "Method 1": "interface",
        "Method 2": "interface",
        "Method 3": "interface",
        "Method 4": "interface",
        "Method 5": "interface",
        "Method 6": "interface",
        "Method 7": "interface",
        "Must check": "validation",
        "Must preserve": "validation",
        "Must have": "validation",
        "Behavior": "behavior",
        "Thread safety": "behavior",
        "Internal storage": "behavior",
        "Error handling": "errors",
        "Error": "errors",
        "Edge case": "edges",
        "Max lines": "constraint",
        "Standard lib only": "constraint",
        "Decorator usage": "constraint",
        "Optional check": "optional",
    }

    def sort(self, spec: dict) -> dict[str, list[tuple[str, str]]]:
        sorted_spec = {}
        for field_name, field_value in spec.items():
            dimension = self.DIMENSION_MAP.get(field_name, "unknown")
            if dimension not in sorted_spec:
                sorted_spec[dimension] = []
            sorted_spec[dimension].append((field_name, field_value))
        return sorted_spec

    def measure(self, spec: dict, code: str) -> float:
        if not spec:
            return 1.0
        preserved = 0
        for key, value in spec.items():
            if self._field_preserved(key, value, code):
                preserved += 1
        return preserved / len(spec)

    def field_report(self, spec: dict, code: str) -> list[dict]:
        results = []
        for key, value in spec.items():
            ok = self._field_preserved(key, value, code)
            results.append({"field": key, "value": value, "preserved": ok})
        return results

    def _field_preserved(self, key: str, value: str, code: str) -> bool:
        if key.startswith("Method"):
            method_name = value.split("(")[0].strip().split("self")[-1].strip()
            if method_name:
                return method_name in code
            return value.split("(")[0].strip() in code
        if key.startswith("Parameter"):
            pname = value.split(":")[0].strip().split("=")[0].strip()
            return pname in code
        if key.startswith("Behavior"):
            return value.lower() in code.lower()
        if key == "Max lines" or key == "Standard lib only":
            return True
        if key == "Export":
            return "export default" in code
        if key == "Return type":
            return value in code
        if value in code:
            return True
        key_lower = key.lower()
        if "check" in key_lower:
            tokens = value.split()
            if tokens:
                return tokens[0].lower() in code.lower()
        return False
