class PriorityRouter:
    CRITICALITY_WEIGHTS = {
        "Error handling": 10.0,
        "Error": 9.0,
        "Must check": 8.0,
        "Must preserve": 8.0,
        "Must have": 7.0,
        "Thread safety": 6.0,
        "Edge case": 5.0,
        "Behavior": 4.0,
        "Export": 3.0,
        "Return type": 3.0,
        "Function name": 3.0,
        "Class name": 3.0,
        "Parameter 1": 2.0,
        "Parameter 2": 2.0,
        "Parameter 3": 1.0,
        "Parameter 4": 1.0,
        "Method 1": 2.0,
        "Method 2": 2.0,
        "Method 3": 1.0,
        "Method 4": 1.0,
        "Method 5": 1.0,
        "Method 6": 1.0,
        "Method 7": 1.0,
        "Internal storage": 5.0,
        "Max lines": 3.0,
        "Standard lib only": 4.0,
        "Decorator usage": 3.0,
        "Optional check": 1.0,
    }

    def weight(self, field_name: str) -> float:
        return self.CRITICALITY_WEIGHTS.get(field_name, 2.0)

    def allocate(self, spec: dict) -> list[tuple[str, str, float]]:
        weighted = []
        for key, value in spec.items():
            w = self.weight(key)
            weighted.append((key, value, w))
        weighted.sort(key=lambda x: -x[2])
        return weighted

    def score(self, field_results: list[dict]) -> float:
        total_weight = 0.0
        preserved_weight = 0.0
        for r in field_results:
            w = self.weight(r.get("field", ""))
            total_weight += w
            if r.get("preserved", False):
                preserved_weight += w
        if total_weight == 0:
            return 1.0
        return preserved_weight / total_weight
