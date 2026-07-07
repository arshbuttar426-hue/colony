import hashlib
import json


class ChangeLog:
    def __init__(self):
        self.chain = []

    def commit(self, state: dict) -> str:
        block = {
            "state": state,
            "previous_hash": self._last_hash(),
        }
        block_bytes = json.dumps(block, sort_keys=True).encode()
        block_hash = hashlib.sha256(block_bytes).hexdigest()
        block["hash"] = block_hash
        self.chain.append(block)
        return block_hash

    def verify(self) -> list[dict]:
        violations = []
        for i in range(1, len(self.chain)):
            current = self.chain[i]
            previous = self.chain[i - 1]
            prev_block = {k: v for k, v in previous.items() if k != "hash"}
            expected = hashlib.sha256(json.dumps(prev_block, sort_keys=True).encode()).hexdigest()
            if current["previous_hash"] != expected:
                violations.append({
                    "step": i,
                    "type": "hash_mismatch",
                    "detail": "Chain integrity broken",
                })
            for field in current.get("state", {}):
                if field in previous.get("state", {}):
                    if current["state"][field] != previous["state"][field]:
                        violations.append({
                            "step": i,
                            "type": "drift",
                            "field": field,
                            "detail": f"'{field}' changed from '{previous['state'][field]}' to '{current['state'][field]}'",
                        })
        return violations

    def trace(self, field: str) -> list[tuple[int, str]]:
        history = []
        for block in self.chain:
            value = block.get("state", {}).get(field)
            if value is not None and (not history or history[-1][1] != value):
                history.append((len(history), str(value)))
        return history

    def _last_hash(self) -> str:
        return self.chain[-1]["hash"] if self.chain else "GENESIS"
