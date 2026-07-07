import re


class StateTracker:
    def __init__(self):
        self.known_objects = {}

    def register(self, obj_id: str, description: str):
        self.known_objects[obj_id] = {
            "description": description,
            "seen": True,
            "last_seen": 0,
        }

    def check_state_persistence(self, code: str) -> list[dict]:
        results = []
        lines = code.split("\n")
        class_state = {}

        for i, line in enumerate(lines):
            stripped = line.strip()
            if re.match(r"self\._\w+\s*=\s*\{?\s*$", stripped):
                var_name = stripped.split("=")[0].strip().replace("self.", "")
                class_state[var_name] = {"defined": i + 1, "seen": True}
            elif re.match(r"self\._\w+\s*=\s*None", stripped):
                var_name = stripped.split("=")[0].strip().replace("self.", "")
                class_state[var_name] = {"defined": i + 1, "seen": True, "initialized_none": True}
            elif re.search(r"self\._\w+\s*\.(clear|pop)\(", stripped):
                var_name = stripped.split(".")[0].strip().replace("self.", "")
                if var_name in class_state:
                    results.append({
                        "check": "state_reset",
                        "variable": var_name,
                        "line": i + 1,
                        "status": "INFO",
                        "detail": "State explicitly reset (good)",
                    })

        if not class_state:
            results.append({
                "check": "persistent_state",
                "status": "INFO",
                "detail": "No persistent state detected",
            })

        return results
