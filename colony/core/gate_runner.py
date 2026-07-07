from concurrent.futures import ThreadPoolExecutor, as_completed


class GateRunner:
    def __init__(self):
        self._nodes = {}
        self._executor = ThreadPoolExecutor(max_workers=8)

    def register(self, name: str, fn: callable):
        self._nodes[name] = fn

    def run_all(self, **context) -> list[dict]:
        futures = {}
        for name, fn in self._nodes.items():
            futures[self._executor.submit(fn, **context)] = name
        results = []
        for future in as_completed(futures):
            name = futures[future]
            try:
                result = future.result()
                results.append({"gate": name, **result})
            except Exception as e:
                results.append({"gate": name, "status": "ERROR", "detail": str(e)})
        return results
