class SetPoint:
    def __init__(self, field: str, value, tolerance=0.0, strength=1.0):
        self.field = field
        self.value = value
        self.tolerance = tolerance
        self.strength = strength


class ConstraintEnforcer:
    def __init__(self):
        self.set_points = {}
        self.history = []

    def establish(self, spec: dict):
        for key, value in spec.items():
            if key == "Max lines":
                num = ''.join(c for c in value if c.isdigit())
                self.set_points["max_lines"] = SetPoint(
                    "max_lines", int(num) if num else 30, tolerance=0, strength=10.0
                )
            elif key == "Standard lib only":
                self.set_points["stdlib_only"] = SetPoint(
                    "stdlib_only", value, tolerance=0, strength=5.0
                )

    def measure_and_correct(self, code_lines: int, code_text: str) -> list[dict]:
        corrections = []
        for name, sp in self.set_points.items():
            if name == "max_lines":
                actual = code_lines
                expected = int(sp.value)
                deviation = actual - expected
                if deviation > sp.tolerance:
                    corrections.append({
                        "field": "max_lines",
                        "expected": expected,
                        "actual": actual,
                        "deviation": deviation,
                        "status": "FAIL" if deviation > expected * 0.5 else "WARN",
                    })
            elif name == "stdlib_only":
                imports = self._extract_imports(code_text)
                total = len(imports)
                non_stdlib = [i for i in imports if not i.startswith(("os", "re", "csv", "io", "threading", "time", "functools", "socket", "math", "json", "hashlib"))]
                if non_stdlib:
                    corrections.append({
                        "field": "stdlib_only",
                        "expected": "stdlib only",
                        "actual": f"{len(non_stdlib)}/{total} non-stdlib imports",
                        "imports": non_stdlib,
                        "status": "FAIL",
                    })
        self.history.extend(corrections)
        return corrections

    def _extract_imports(self, code: str) -> list[str]:
        imports = []
        for line in code.split("\n"):
            line = line.strip()
            if line.startswith("import "):
                parts = line[7:].split(",")
                for p in parts:
                    imports.append(p.strip().split()[0])
            elif line.startswith("from "):
                imports.append(line.split()[1])
        return imports
